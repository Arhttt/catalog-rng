--!strict
-- CombatService.luau
-- Sistema de combate R6 limpo e server-authoritative (do zero):
--   • M1 Combo 5 hits (Hit1..Hit5) + M2 Pesado (Guard Break) + Bloqueio Direcional Frontal (F)
--   • Hit-Stun real nos hits (trava ataque/corrida e reduz velocidade para 2.0)
--   • Attack Slowdown ao socar (reduz WalkSpeed do atacante para 5.5 durante o golpe)
--   • Bonecos de Treino R6 na Arena para testar dano, stun e knockback sozinho

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local ZoneService = require(script.Parent.ZoneService)
local CustomizerService = require(script.Parent.CustomizerService)
local ProfileDataService = require(script.Parent.ProfileDataService)
local GearVisualService = require(script.Parent.GearVisualService)
local CombatRagdoll = require(script.Parent.CombatRagdoll)

local CombatService = {}

type PlayerCombatState = {
	ComboStep: number,
	LastAttackTime: number,
	NextAttackAllowed: number,
	NextSkillAllowed: number,
	AttackSlowEnd: number,
	StunEnd: number,
	IFramesEnd: number,
	FrontDashCooldownEnd: number,
	SideDashCooldownEnd: number,
	EvasiveCooldownEnd: number,
	Skill1CooldownEnd: number,
	Skill2CooldownEnd: number,
	Stamina: number,
	MaxStamina: number,
	LastStaminaSpend: number,
	SpeedBuffEnd: number,
	BerserkBuffEnd: number,
	DefenseBuffEnd: number,
	IsBlocking: boolean,
}

type DummyEntry = {
	Model: Model?,
	SpawnCF: CFrame,
	Label: string,
	ShirtColor: Color3,
}

local COMBO_RESET_WINDOW = 2.10
local M1_STEP_COOLDOWN = 0.46
local M1_FINISHER_COOLDOWN = 2.05
local M2_COOLDOWN = 1.50
local ATTACK_SLOW_DURATION = 0.48
local M2_SLOW_DURATION = 0.78
local M1_DAMAGE = 7
local M1_FINISHER_DAMAGE = 10
local M2_DAMAGE = 14
local M1_STUN = 0.75
local M1_FINISHER_STUN = 1.05
local M2_STUN = 0.90
local GUARD_BREAK_STUN = 1.45

local WALK_SPEED_STUNNED = 0.0
local WALK_SPEED_ATTACKING = 4.0
local WALK_SPEED_BLOCKING = 6.0
local FRONT_DASH_COOLDOWN = 3.6
local SIDE_DASH_COOLDOWN = 1.8
local EVASIVE_COOLDOWN = 25.0
local MAX_STAMINA = 100
local STAMINA_REGEN_RATE = 18
local STAMINA_BLOCK_DRAIN = 8
local STAMINA_DASH_COST = 16

local states: { [Player]: PlayerCombatState } = {}
local dummies: { DummyEntry } = {}

local function getState(player: Player): PlayerCombatState
	local s = states[player]
	if not s then
		s = {
			ComboStep = 0,
			LastAttackTime = 0,
			NextAttackAllowed = 0,
			NextSkillAllowed = 0,
			AttackSlowEnd = 0,
			StunEnd = 0,
			IFramesEnd = 0,
			FrontDashCooldownEnd = 0,
			SideDashCooldownEnd = 0,
			EvasiveCooldownEnd = 0,
			Skill1CooldownEnd = 0,
			Skill2CooldownEnd = 0,
			Stamina = MAX_STAMINA,
			MaxStamina = MAX_STAMINA,
			LastStaminaSpend = 0,
			SpeedBuffEnd = 0,
			BerserkBuffEnd = 0,
			DefenseBuffEnd = 0,
			IsBlocking = false,
		}
		states[player] = s
	end
	return s
end

local function spendStamina(player: Player, s: PlayerCombatState, amount: number): boolean
	if amount <= 0 then
		return true
	end
	if s.Stamina < amount then
		RemotesRegistry.Get().Combat.CombatSync:FireClient(player, {
			Type = "StaminaDenied",
		})
		return false
	end
	s.Stamina = math.max(0, s.Stamina - amount)
	s.LastStaminaSpend = os.clock()
	local char = player.Character
	if char then
		char:SetAttribute("CombatStamina", math.floor(s.Stamina + 0.5))
	end
	return true
end

local function getActiveWeapon(player: Player): WeaponsData.WeaponEntry?
	local inv = ProfileDataService.GetInventory(player)
	if not inv or not inv.EquippedGearId then
		return nil
	end
	local char = player.Character
	if not char or char:GetAttribute("GearVisible") ~= true then
		return nil
	end
	return WeaponsData.GetById(inv.EquippedGearId)
end

local function syncPlayerGearVisual(player: Player)
	local char = player.Character
	if not char or not char.Parent then return end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then
		GearVisualService.ClearCharacterGear(char)
		return
	end
	local inBattle = ZoneService.IsInBattleZone(player)
	local showLobby = (inv.ShowGearInLobby ~= false)
	local shouldShow = (inBattle or showLobby) and inv.EquippedGearId ~= nil and inv.Gears[inv.EquippedGearId :: string] ~= nil
	GearVisualService.AttachGear(char, inv.EquippedGearId, shouldShow)

	-- Limpa antiga Tool GoldenBoombox se existir de sessão anterior
	local bp = player:FindFirstChildOfClass("Backpack")
	if bp then
		local oldTool = bp:FindFirstChild("GoldenBoombox")
		if oldTool then oldTool:Destroy() end
	end
	local oldCharTool = char:FindFirstChild("GoldenBoombox")
	if oldCharTool then oldCharTool:Destroy() end
end

local function applyVelocityImpulse(character: Model, velocity: Vector3, duration: number)
	local root = character:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then return end

	local att = Instance.new("Attachment")
	att.Name = "CombatImpulseAtt"
	att.Parent = root

	local lv = Instance.new("LinearVelocity")
	lv.Attachment0 = att
	lv.MaxForce = 48000
	lv.VectorVelocity = velocity
	lv.Parent = root

	task.delay(duration, function()
		if lv.Parent then lv:Destroy() end
		if att.Parent then att:Destroy() end
	end)
end

local function resolveArenaOrigin(): Vector3
	for _, part in ipairs(CollectionService:GetTagged("BattleZone")) do
		if part:IsA("BasePart") then
			return part.Position + Vector3.new(0, 1.3, 0)
		end
	end
	return Vector3.new(900, 1.3, 0)
end

local function disableNativeAnimate(model: Model)
	local function purge(child: Instance)
		if child.Name == "Animate" and (child:IsA("BaseScript") or child:IsA("Folder")) then
			if child:IsA("BaseScript") then
				child.Disabled = true
			end
			child:Destroy()
		end
	end
	for _, child in ipairs(model:GetChildren()) do
		purge(child)
	end
	model.ChildAdded:Connect(purge)
	local hum = model:FindFirstChildOfClass("Humanoid")
	local animator = if hum then hum:FindFirstChildOfClass("Animator") else nil
	if animator then
		for _, track in ipairs(animator:GetPlayingAnimationTracks()) do
			track:Stop(0)
		end
	end
end

local function spawnDummy(entry: DummyEntry)
	if entry.Model and entry.Model.Parent then
		entry.Model:Destroy()
	end

	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = Color3.fromRGB(224, 226, 234)
	desc.LeftArmColor = Color3.fromRGB(54, 60, 74)
	desc.RightArmColor = Color3.fromRGB(54, 60, 74)
	desc.TorsoColor = entry.ShirtColor
	desc.LeftLegColor = Color3.fromRGB(34, 38, 48)
	desc.RightLegColor = Color3.fromRGB(34, 38, 48)

	local ok, model = pcall(function()
		return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)
	end)
	if not ok or not model then return end

	model.Name = entry.Label
	model:SetAttribute("IsTrainingDummy", true)
	model:SetAttribute("DummyLastHit", 0)
	model:SetAttribute("DummyStunEnd", 0)

	local hum = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	if hum and root and root:IsA("BasePart") then
		hum.DisplayName = "Boneco de Treino (R6)"
		hum.MaxHealth = 220
		hum.Health = 220
		hum.WalkSpeed = 0
		hum.JumpPower = 0
		hum.UseJumpPower = true
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.Viewer
		hum.HealthDisplayDistance = 70

		model.PrimaryPart = root
		model:PivotTo(entry.SpawnCF)

		hum.Died:Connect(function()
			task.delay(3.0, function()
				spawnDummy(entry)
			end)
		end)
	end

	disableNativeAnimate(model)
	model.Parent = workspace
	entry.Model = model
end

local function initDummies()
	local origin = resolveArenaOrigin()
	dummies = {
		{
			Model = nil,
			SpawnCF = CFrame.new(origin + Vector3.new(16, 3.2, -12)) * CFrame.Angles(0, math.rad(90), 0),
			Label = "ArenaDummy_1",
			ShirtColor = Color3.fromRGB(72, 118, 210),
		},
		{
			Model = nil,
			SpawnCF = CFrame.new(origin + Vector3.new(16, 3.2, 12)) * CFrame.Angles(0, math.rad(90), 0),
			Label = "ArenaDummy_2",
			ShirtColor = Color3.fromRGB(195, 78, 92),
		},
	}
	for _, entry in ipairs(dummies) do
		spawnDummy(entry)
	end
end

local function isBlockedFromFront(attackerRoot: BasePart, targetRoot: BasePart): boolean
	local lookFlat = Vector3.new(targetRoot.CFrame.LookVector.X, 0, targetRoot.CFrame.LookVector.Z)
	local toAttacker = Vector3.new(attackerRoot.Position.X - targetRoot.Position.X, 0, attackerRoot.Position.Z - targetRoot.Position.Z)
	if lookFlat.Magnitude < 0.01 or toAttacker.Magnitude < 0.01 then
		return true
	end
	return lookFlat.Unit:Dot(toAttacker.Unit) >= -0.15
end

local function applyStatusEffect(
	attackerChar: Model,
	attackerHum: Humanoid,
	targetChar: Model,
	targetHum: Humanoid,
	statusEffect: string?,
	dealtDamage: number
)
	if not statusEffect or dealtDamage <= 0 then return end
	if statusEffect == "Lifesteal" then
		attackerHum.Health = math.min(attackerHum.MaxHealth, attackerHum.Health + dealtDamage * 0.25)
	elseif statusEffect == "Burn" or statusEffect == "Poison" then
		local tickDmg = if statusEffect == "Burn" then 3 else 2.5
		for tickIdx = 1, 3 do
			task.delay(0.8 * tickIdx, function()
				if targetChar.Parent and targetHum.Health > 0 then
					targetHum:TakeDamage(tickDmg)
				end
			end)
		end
	elseif statusEffect == "Frost" then
		local prevSpeed = targetHum.WalkSpeed
		targetHum.WalkSpeed = math.max(5, prevSpeed * 0.55)
		task.delay(2.0, function()
			if targetChar.Parent and targetHum.Health > 0 and targetChar:GetAttribute("CombatStunned") ~= true then
				targetHum.WalkSpeed = math.max(14, prevSpeed)
			end
		end)
	end
end

local function scanAndResolveHit(
	attacker: Player,
	attackerChar: Model,
	attackerRoot: BasePart,
	damage: number,
	stunDuration: number,
	knockbackSpeed: number,
	liftY: number,
	isFinisher: boolean,
	guardBreak: boolean,
	finisherVariant: string?,
	comboStep: number?,
	overrideBoxCF: CFrame?,
	overrideBoxSize: Vector3?,
	statusEffect: string?,
	allowRadialWallBypass: boolean?
): boolean
	local remotes = RemotesRegistry.Get()
	local overlapParams = OverlapParams.new()
	overlapParams.FilterType = Enum.RaycastFilterType.Exclude
	overlapParams.FilterDescendantsInstances = { attackerChar }

	local boxCF = overrideBoxCF or (attackerRoot.CFrame * CFrame.new(0, 0.2, -3.6))
	local boxSize = overrideBoxSize or Vector3.new(6.8, 6.2, 6.2)
	local parts = workspace:GetPartBoundsInBox(boxCF, boxSize, overlapParams)
	local attackerHum = attackerChar:FindFirstChildOfClass("Humanoid")

	local hitModels: { [Model]: boolean } = {}
	local hitAnyUnblocked = false
	local now = os.clock()

	for _, part in ipairs(parts) do
		local targetChar = part:FindFirstAncestorOfClass("Model")
		if not targetChar or hitModels[targetChar] then continue end
		local targetHum = targetChar:FindFirstChildOfClass("Humanoid")
		local targetRoot = targetChar:FindFirstChild("HumanoidRootPart")
		if not targetHum or targetHum.Health <= 0 or not targetRoot or not targetRoot:IsA("BasePart") then continue end

		local targetPlayer = Players:GetPlayerFromCharacter(targetChar)
		if targetPlayer == attacker then continue end

		local isDummy = targetChar:GetAttribute("IsTrainingDummy") == true
		if targetPlayer and (not ZoneService.IsInBattleZone(attacker) or not ZoneService.IsInBattleZone(targetPlayer)) then
			continue
		end
		if not targetPlayer and not isDummy then
			continue
		end

		local wallParams = RaycastParams.new()
		wallParams.FilterType = Enum.RaycastFilterType.Exclude
		wallParams.FilterDescendantsInstances = { attackerChar, targetChar }
		if not allowRadialWallBypass and workspace:Raycast(attackerRoot.Position, targetRoot.Position - attackerRoot.Position, wallParams) then
			continue
		end

		hitModels[targetChar] = true

		local rawDir = targetRoot.Position - attackerRoot.Position
		local flatDir = Vector3.new(rawDir.X, 0, rawDir.Z)
		local unitDir = if flatDir.Magnitude > 0.01 then flatDir.Unit else attackerRoot.CFrame.LookVector

		local targetState = if targetPlayer then getState(targetPlayer) else nil
		if (targetState and now < targetState.IFramesEnd) or CombatRagdoll.IsRagdolled(targetChar) then
			continue
		end
		local finalDamage = damage
		if targetState and now < targetState.DefenseBuffEnd then
			finalDamage = math.max(1, damage * 0.55)
		end

		local rawWeaponId = attackerChar:GetAttribute("EquippedGearId")
		local attackerWeaponId: string? = if type(rawWeaponId) == "string" and rawWeaponId ~= "" then rawWeaponId else nil

		local targetIsBlocking = (targetState ~= nil and targetState.IsBlocking)
			or (isDummy and targetChar:GetAttribute("CombatBlocking") == true)
		if targetIsBlocking and isBlockedFromFront(attackerRoot, targetRoot) then
			local staminaBroken = false
			if targetState then
				targetState.Stamina = math.max(0, targetState.Stamina - 12)
				targetState.LastStaminaSpend = now
				targetChar:SetAttribute("CombatStamina", math.floor(targetState.Stamina + 0.5))
				if targetState.Stamina <= 0 then
					staminaBroken = true
				end
			end

			if guardBreak or finisherVariant == "Downslam" or staminaBroken then
				if targetState then
					targetState.IsBlocking = false
					targetState.StunEnd = math.max(targetState.StunEnd, now + GUARD_BREAK_STUN)
				elseif isDummy then
					targetChar:SetAttribute("DummyStunEnd", now + GUARD_BREAK_STUN)
					targetChar:SetAttribute("DummyLastHit", now)
				end
				targetChar:SetAttribute("CombatBlocking", false)
				targetChar:SetAttribute("CombatStunned", true)
				targetHum:TakeDamage(finalDamage * 0.75)
				applyVelocityImpulse(targetChar, unitDir * 24 + Vector3.new(0, 8, 0), 0.16)
				remotes.Combat.CombatSync:FireAllClients({
					Type = "GuardBreak",
					Attacker = attackerChar,
					Target = targetChar,
					Position = part.Position,
					Damage = math.floor(finalDamage * 0.75),
					WeaponId = attackerWeaponId,
				})
				hitAnyUnblocked = true
			else
				applyVelocityImpulse(targetChar, unitDir * 10 + Vector3.new(0, 2, 0), 0.12)
				remotes.Combat.CombatSync:FireAllClients({
					Type = "Blocked",
					Attacker = attackerChar,
					Target = targetChar,
					Position = part.Position,
					WeaponId = attackerWeaponId,
				})
			end
			continue
		end

		hitAnyUnblocked = true
		targetHum:TakeDamage(finalDamage)
		if attackerHum and attackerHum.Health > 0 then
			applyStatusEffect(attackerChar, attackerHum, targetChar, targetHum, statusEffect, finalDamage)
		end

		if targetState then
			targetState.StunEnd = math.max(targetState.StunEnd, now + stunDuration)
			targetState.IsBlocking = false
			targetChar:SetAttribute("CombatBlocking", false)
			targetChar:SetAttribute("CombatStunned", true)
		elseif isDummy then
			targetChar:SetAttribute("DummyLastHit", now)
			targetChar:SetAttribute("DummyStunEnd", now + stunDuration)
			targetChar:SetAttribute("CombatStunned", true)
		end

		-- Mecânicas exatas do Roblox_TSBG_Combat.rbxl (Downslam / Uppercut / M4 Ragdoll Knockback)
		if finisherVariant == "Downslam" then
			local rayParams = RaycastParams.new()
			rayParams.FilterType = Enum.RaycastFilterType.Exclude
			rayParams.FilterDescendantsInstances = { targetChar, attackerChar }
			local groundRay = workspace:Raycast(targetRoot.Position, Vector3.new(0, -50, 0), rayParams)
			local impactPos = if groundRay then groundRay.Position else (targetRoot.Position - Vector3.new(0, 2.5, 0))
			if groundRay then
				targetRoot.CFrame = CFrame.new(groundRay.Position + Vector3.new(0, 1.2, 0)) * CFrame.Angles(math.rad(96), 0, 0)
			end
			CombatRagdoll.Apply(targetChar, 1.25)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "Downslam",
				Attacker = attackerChar,
				Target = targetChar,
				Position = impactPos,
				Damage = math.floor(finalDamage),
				WeaponId = attackerWeaponId,
			})
		elseif finisherVariant == "Uppercut" then
			applyVelocityImpulse(targetChar, unitDir * 12 + Vector3.new(0, math.max(55, liftY), 0), 0.20)
			CombatRagdoll.Apply(targetChar, 1.35)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "Uppercut",
				Attacker = attackerChar,
				Target = targetChar,
				Position = part.Position,
				Damage = math.floor(finalDamage),
				WeaponId = attackerWeaponId,
			})
		elseif isFinisher or guardBreak then
			-- Wall Combo (BATTLECOMBATR6): se houver parede até 6.5 studs atrás do alvo no 4º M1
			local wallCheck = if isFinisher and not guardBreak
				then workspace:Raycast(targetRoot.Position, unitDir * 6.5, wallParams)
				else nil
			if wallCheck then
				local wallPos = wallCheck.Position - unitDir * 1.6
				targetRoot.CFrame = CFrame.lookAt(wallPos, wallPos - unitDir)
				attackerRoot.CFrame = CFrame.lookAt(wallPos - unitDir * 3.2, wallPos)
				local wallStun = 2.0
				if targetState then
					targetState.StunEnd = math.max(targetState.StunEnd, now + wallStun)
				elseif isDummy then
					targetChar:SetAttribute("DummyStunEnd", now + wallStun)
				end
				remotes.Combat.CombatSync:FireAllClients({
					Type = "WallCombo",
					Attacker = attackerChar,
					Target = targetChar,
					Position = wallCheck.Position,
					Damage = math.floor(finalDamage + 6),
					WeaponId = attackerWeaponId,
				})
				task.delay(0.45, function()
					if targetHum.Health > 0 then targetHum:TakeDamage(3) end
				end)
				task.delay(0.95, function()
					if targetHum.Health > 0 then targetHum:TakeDamage(3) end
				end)
				task.delay(1.45, function()
					if targetChar.Parent and targetRoot.Parent then
						applyVelocityImpulse(targetChar, -unitDir * 28 + Vector3.new(0, 12, 0), 0.24)
						CombatRagdoll.Apply(targetChar, 1.25)
					end
				end)
			else
				applyVelocityImpulse(targetChar, unitDir * knockbackSpeed + Vector3.new(0, liftY, 0), 0.28)
				CombatRagdoll.Apply(targetChar, 1.40)
				remotes.Combat.CombatSync:FireAllClients({
					Type = "Hit",
					Attacker = attackerChar,
					Target = targetChar,
					Position = part.Position,
					Damage = math.floor(finalDamage),
					StunDuration = stunDuration,
					IsFinisher = true,
					HitStep = comboStep or 4,
					WeaponId = attackerWeaponId,
				})
			end
		else
			applyVelocityImpulse(targetChar, unitDir * knockbackSpeed + Vector3.new(0, liftY, 0), 0.14)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "Hit",
				Attacker = attackerChar,
				Target = targetChar,
				Position = part.Position,
				Damage = math.floor(finalDamage),
				StunDuration = stunDuration,
				IsFinisher = false,
				HitStep = comboStep or 1,
				WeaponId = attackerWeaponId,
			})
		end
	end

	return hitAnyUnblocked
end

local function handleAttack(player: Player, kind: string, holdingSpace: boolean, isAirborne: boolean)
	local s = getState(player)
	local now = os.clock()
	local char = player.Character
	if not char or CombatRagdoll.IsRagdolled(char) then return end
	if now < s.StunEnd or now < s.NextAttackAllowed or s.IsBlocking then
		return
	end

	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	if not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then
		return
	end

	local remotes = RemotesRegistry.Get()
	local weapon = getActiveWeapon(player)
	local swingMult = if weapon then math.clamp(weapon.SwingSpeed, 0.72, 1.40) else 1.0
	local isM2 = (kind == "M2")
	local step = 1
	local isFinisher = false
	local finisherVariant: string? = nil

	if isM2 then
		s.NextAttackAllowed = now + (M2_COOLDOWN / swingMult)
		s.NextSkillAllowed = now + (M2_COOLDOWN / swingMult)
		s.AttackSlowEnd = now + (M2_SLOW_DURATION / swingMult)
	else
		s.ComboStep = if now - s.LastAttackTime > COMBO_RESET_WINDOW then 1 else ((s.ComboStep % 4) + 1)
		s.LastAttackTime = now
		step = s.ComboStep
		isFinisher = (step == 4)
		if isFinisher then
			local serverAirborne = (hum.FloorMaterial == Enum.Material.Air) or (math.abs(root.AssemblyLinearVelocity.Y) > 1.5)
			if holdingSpace then
				finisherVariant = "Uppercut"
			elseif isAirborne and serverAirborne then
				finisherVariant = "Downslam"
			else
				finisherVariant = "Knockback"
			end
		end
		local stepCd = M1_STEP_COOLDOWN / swingMult
		local finCd = math.max(1.75, M1_FINISHER_COOLDOWN / math.sqrt(swingMult))
		s.NextAttackAllowed = now + (if isFinisher then finCd else stepCd)
		s.NextSkillAllowed = now + (if isFinisher then 1.0 else stepCd)
		s.AttackSlowEnd = now + ((if isFinisher then 0.68 else ATTACK_SLOW_DURATION) / swingMult)
	end

	char:SetAttribute("CombatAttacking", true)
	hum.WalkSpeed = WALK_SPEED_ATTACKING

	local isRanged = weapon ~= nil and weapon.AttackMode == "Ranged"
	local skipLunge = isRanged or (weapon ~= nil and weapon.Id == "healing_potion")
	local flatLook = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	if not skipLunge and flatLook.Magnitude > 0.01 then
		applyVelocityImpulse(char, flatLook.Unit * (if isFinisher or isM2 then 16 else 10), 0.09)
	end

	local rangeDist = if weapon then weapon.Range else 7.0

	remotes.Combat.CombatSync:FireAllClients({
		Type = "Attack",
		Attacker = char,
		Kind = if isM2 then "M2" else "M1",
		Step = step,
		FinisherVariant = finisherVariant,
		WeaponId = if weapon then weapon.Id else nil,
		Archetype = if weapon then weapon.Archetype else nil,
		AttackMode = if weapon then weapon.AttackMode else "Melee",
		SwingSpeed = if weapon then weapon.SwingSpeed else 1.0,
		Range = rangeDist,
		AccentColor = if weapon then weapon.AccentColor else nil,
	})

	local berserkMult = if now < s.BerserkBuffEnd then 1.25 else 1.0
	local dmg: number
	if weapon then
		local mult = if isM2 then 1.35 elseif isFinisher then 1.15 else 0.78
		dmg = math.max(5, math.floor(weapon.BaseDamage * mult * berserkMult + 0.5))
	else
		dmg = math.floor((if isM2 then M2_DAMAGE elseif isFinisher then M1_FINISHER_DAMAGE else M1_DAMAGE) * berserkMult)
	end

	local baseStun = if weapon then weapon.StunDuration else M1_STUN
	local stepCdForStun = M1_STEP_COOLDOWN / swingMult
	local hitDelay = (if isM2 then 0.24 elseif isFinisher then 0.22 else 0.15) / swingMult
	local minTrueComboStun = stepCdForStun + hitDelay + 0.14
	local stun = if isM2
		then math.max(M2_STUN, baseStun + 0.35)
		elseif isFinisher then math.max(M1_FINISHER_STUN, baseStun + 0.45)
		else math.max(baseStun, minTrueComboStun)
	local kb = if isM2 then 36 elseif isFinisher then 34 else 10
	local lift = if isM2 then 16 elseif isFinisher then 14 else 1.5

	task.delay(hitDelay, function()
		if not char.Parent or not root.Parent or hum.Health <= 0 then return end
		if os.clock() < s.StunEnd or CombatRagdoll.IsRagdolled(char) then return end

		local boxCF: CFrame? = nil
		local boxSize: Vector3? = nil
		if weapon then
			if isRanged then
				local rLen = math.clamp(weapon.Range, 14, 52)
				boxCF = root.CFrame * CFrame.new(0, 0.2, -rLen * 0.5)
				boxSize = Vector3.new(5.5, 5.5, rLen)
			else
				local reach = math.clamp(weapon.Range, 6.5, 13.0)
				local width = math.clamp(weapon.HitboxLength + 2.8, 6.4, 9.5)
				boxCF = root.CFrame * CFrame.new(0, 0.2, -reach * 0.52)
				boxSize = Vector3.new(width, 6.4, reach)
			end
		end

		local statusEff = if weapon then weapon.StatusEffect else nil
		local landed = scanAndResolveHit(player, char, root, dmg, stun, kb, lift, isFinisher, isM2, finisherVariant, step, boxCF, boxSize, statusEff, false)
		-- Endlag estilo TSBG se errar o 4º golpe (whiff punish)
		if isFinisher and not landed then
			s.AttackSlowEnd = math.max(s.AttackSlowEnd, os.clock() + 0.55)
		end
	end)
end

local function handleSkill(player: Player, slot: number)
	local s = getState(player)
	local now = os.clock()
	local char = player.Character
	if not char or CombatRagdoll.IsRagdolled(char) then return end
	if now < s.StunEnd or s.IsBlocking or now < s.NextSkillAllowed then
		return
	end

	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	if not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then
		return
	end

	local weapon = getActiveWeapon(player)
	if not weapon then
		return
	end
	local skill = if slot == 1 then weapon.Skill1 else weapon.Skill2
	local cdEnd = if slot == 1 then s.Skill1CooldownEnd else s.Skill2CooldownEnd
	if now < cdEnd then
		return
	end
	if not spendStamina(player, s, skill.StaminaCost) then
		return
	end

	local remotes = RemotesRegistry.Get()
	local serverNow = workspace:GetServerTimeNow()
	if slot == 1 then
		s.Skill1CooldownEnd = now + skill.Cooldown
		char:SetAttribute("Skill1CdEnd", serverNow + skill.Cooldown)
		char:SetAttribute("Skill1CdDur", skill.Cooldown)
	else
		s.Skill2CooldownEnd = now + skill.Cooldown
		char:SetAttribute("Skill2CdEnd", serverNow + skill.Cooldown)
		char:SetAttribute("Skill2CdDur", skill.Cooldown)
	end

	s.NextAttackAllowed = now + 0.65
	s.NextSkillAllowed = now + 0.65
	s.AttackSlowEnd = now + 0.62
	char:SetAttribute("CombatAttacking", true)
	hum.WalkSpeed = WALK_SPEED_ATTACKING

	local berserkMult = if now < s.BerserkBuffEnd then 1.25 else 1.0
	local skillDmg = math.max(8, math.floor(weapon.BaseDamage * skill.DamageMultiplier * berserkMult + 0.5))
	local kb = skill.Knockback or 32
	local lift = skill.LiftForce or 14
	local guardBreak = skill.GuardBreak == true
	local flatLook = Vector3.new(root.CFrame.LookVector.X, 0, root.CFrame.LookVector.Z)
	local fwd = if flatLook.Magnitude > 0.01 then flatLook.Unit else Vector3.new(0, 0, -1)

	local kind = skill.Kind
	local startPos = root.Position
	local precomputedTargetPos: Vector3? = nil
	if kind == "ExplosiveShot" or kind == "SplashBomb" or kind == "Tripmine" then
		if kind == "Tripmine" then
			precomputedTargetPos = root.Position + fwd * 5.0
		else
			local rayParams = RaycastParams.new()
			rayParams.FilterType = Enum.RaycastFilterType.Exclude
			rayParams.FilterDescendantsInstances = { char }
			local dist = math.clamp(skill.Range, 16, 52)
			local ray = workspace:Raycast(root.Position + Vector3.new(0, 1.0, 0), fwd * dist, rayParams)
			precomputedTargetPos = if ray then ray.Position else (root.Position + fwd * dist)
		end
	elseif kind == "Beam" or kind == "FlameCone" or kind == "Barrage" then
		local beamLen = math.clamp(skill.Range, 16, 56)
		local rayParams = RaycastParams.new()
		rayParams.FilterType = Enum.RaycastFilterType.Exclude
		rayParams.FilterDescendantsInstances = { char }
		local ray = workspace:Raycast(root.Position + Vector3.new(0, 0.4, 0), fwd * beamLen, rayParams)
		precomputedTargetPos = if ray then ray.Position else (root.Position + Vector3.new(0, 0.4, 0) + fwd * beamLen)
	elseif kind == "BlinkStrike" then
		local rayParams = RaycastParams.new()
		rayParams.FilterType = Enum.RaycastFilterType.Exclude
		rayParams.FilterDescendantsInstances = { char }
		local rayDist = math.clamp(skill.Range, 12, 28)
		local ray = workspace:Raycast(root.Position, fwd * rayDist, rayParams)
		precomputedTargetPos = if ray then (ray.Position - fwd * 2.5) else (root.Position + fwd * rayDist)
	elseif kind == "MeteorSlam" and weapon.Id == "crimson_staff" then
		precomputedTargetPos = root.Position + fwd * 8.0
	end

	remotes.Combat.CombatSync:FireAllClients({
		Type = "Skill",
		Attacker = char,
		Slot = slot,
		WeaponId = weapon.Id,
		Archetype = weapon.Archetype,
		SkillKind = skill.Kind,
		SkillName = skill.Name,
		Range = skill.Range,
		StartPos = startPos,
		TargetPos = precomputedTargetPos,
		AccentColor = weapon.AccentColor,
		SecondaryColor = weapon.SecondaryColor,
	})
	if kind == "Lunge" then
		applyVelocityImpulse(char, fwd * 62, 0.22)
		task.delay(0.14, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			local cf = root.CFrame * CFrame.new(0, 0.2, -5.0)
			local hit = scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, lift, false, guardBreak, nil, 2, cf, Vector3.new(7.5, 6.4, 9.5), weapon.StatusEffect, false)
			if hit and skill.ExtendsCombo then
				s.ComboStep = 0
				s.NextAttackAllowed = os.clock() + 0.22
			end
		end)
	elseif kind == "BlinkStrike" then
		local destPos = precomputedTargetPos or (root.Position + fwd * math.clamp(skill.Range, 12, 28))
		task.delay(0.10, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			root.CFrame = CFrame.lookAt(destPos, destPos + fwd)
			local cf = root.CFrame * CFrame.new(0, 0.2, -2.5)
			local hit = scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, lift, false, guardBreak, nil, 3, cf, Vector3.new(9.0, 6.6, 11.0), weapon.StatusEffect, false)
			if hit and skill.ExtendsCombo then
				s.ComboStep = 0
				s.NextAttackAllowed = os.clock() + 0.20
			end
		end)
	elseif kind == "Uppercut" then
		applyVelocityImpulse(char, fwd * 22, 0.12)
		task.delay(0.18, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			local cf = root.CFrame * CFrame.new(0, 0.5, -4.4)
			scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, 14, math.max(60, lift), true, guardBreak, "Uppercut", 4, cf, Vector3.new(7.5, 7.2, 8.2), weapon.StatusEffect, false)
		end)
	elseif kind == "Slam" or kind == "MeteorSlam" then
		if kind == "MeteorSlam" and weapon.Id ~= "crimson_staff" then
			applyVelocityImpulse(char, Vector3.new(0, 40, 0) + fwd * 18, 0.20)
		end
		local hitTime = if kind == "MeteorSlam" then 0.36 else 0.24
		local impactCF = if weapon.Id == "crimson_staff" and precomputedTargetPos then CFrame.new(precomputedTargetPos) else nil
		task.delay(hitTime, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			local rad = math.clamp(skill.Range, 9, 20)
			scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, 16, true, true, "Downslam", 4, impactCF or root.CFrame, Vector3.new(rad * 2, 10, rad * 2), weapon.StatusEffect, true)
		end)
	elseif kind == "Cyclone" or kind == "Nova" then
		local ticks = if kind == "Cyclone" then 2 else 1
		local rad = math.clamp(skill.Range, 8, 22)
		local perDmg = math.max(5, math.floor(skillDmg / ticks + 0.5))
		for tIdx = 1, ticks do
			task.delay(0.16 * tIdx, function()
				if not char.Parent or not root.Parent or hum.Health <= 0 then return end
				local lastTick = (tIdx == ticks)
				scanAndResolveHit(player, char, root, perDmg, skill.StunDuration, if lastTick then kb else 8, if lastTick then 16 else 2, lastTick, lastTick and guardBreak, nil, tIdx, root.CFrame, Vector3.new(rad * 2, 9, rad * 2), weapon.StatusEffect, true)
			end)
		end
	elseif kind == "ShieldBastion" then
		s.DefenseBuffEnd = math.max(s.DefenseBuffEnd, now + (skill.BuffDuration or 4.5))
		hum.Health = math.min(hum.MaxHealth, hum.Health + (skill.HealAmount or 12))
		task.delay(0.16, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			local rad = math.clamp(skill.Range, 9, 16)
			scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, 14, true, guardBreak, nil, 4, root.CFrame, Vector3.new(rad * 2, 8, rad * 2), weapon.StatusEffect, true)
		end)
	elseif kind == "Beam" or kind == "FlameCone" then
		local beamLen = math.clamp(skill.Range, 16, 48)
		local beamWidth = if kind == "FlameCone" then 9.5 else 6.5
		local ticks = if kind == "Beam" then 2 else 1
		local perDmg = math.max(5, math.floor(skillDmg / ticks + 0.5))
		for tIdx = 1, ticks do
			task.delay(0.18 * tIdx, function()
				if not char.Parent or not root.Parent or hum.Health <= 0 then return end
				local cf = root.CFrame * CFrame.new(0, 0.2, -beamLen * 0.5)
				scanAndResolveHit(player, char, root, perDmg, skill.StunDuration, kb, lift, tIdx == ticks, guardBreak and (tIdx == ticks), nil, tIdx, cf, Vector3.new(beamWidth, 6.5, beamLen), weapon.StatusEffect, false)
			end)
		end
	elseif kind == "Barrage" then
		local count = math.clamp(skill.ProjectileCount or 4, 3, 5)
		local reach = if weapon.AttackMode == "Ranged" then math.clamp(skill.Range, 22, 52) else math.clamp(skill.Range, 7, 13)
		local perDmg = math.max(4, math.floor(skillDmg / count + 0.5))
		for tIdx = 1, count do
			task.delay(0.09 * tIdx, function()
				if not char.Parent or not root.Parent or hum.Health <= 0 then return end
				local cf = root.CFrame * CFrame.new(0, 0.2, -reach * 0.5)
				scanAndResolveHit(player, char, root, perDmg, skill.StunDuration, if tIdx == count then kb else 6, if tIdx == count then 12 else 1, tIdx == count, guardBreak and (tIdx == count), nil, tIdx, cf, Vector3.new(6.2, 6.0, reach), weapon.StatusEffect, false)
			end)
		end
	elseif kind == "ExplosiveShot" or kind == "SplashBomb" or kind == "Tripmine" then
		local splash = math.clamp(skill.SplashRadius or 11, 8, 18)
		local targetPos = precomputedTargetPos or (root.Position + fwd * math.clamp(skill.Range, 16, 52))
		task.delay(if kind == "Tripmine" then 0.36 else 0.16, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, 22, true, guardBreak, nil, 4, CFrame.new(targetPos), Vector3.new(splash * 2, 12, splash * 2), weapon.StatusEffect, true)
		end)
	elseif kind == "RocketJump" then
		applyVelocityImpulse(char, Vector3.new(0, 56, 0) + fwd * 36, 0.24)
		task.delay(0.10, function()
			if not char.Parent or not root.Parent or hum.Health <= 0 then return end
			local rad = math.clamp(skill.SplashRadius or 12, 8, 18)
			scanAndResolveHit(player, char, root, skillDmg, skill.StunDuration, kb, 20, true, guardBreak, nil, 4, root.CFrame, Vector3.new(rad * 2, 11, rad * 2), weapon.StatusEffect, true)
		end)
	elseif kind == "DrinkBuff" then
		if skill.HealAmount and skill.HealAmount > 0 then
			hum.Health = math.min(hum.MaxHealth, hum.Health + skill.HealAmount)
		end
		if skill.StaminaRestore and skill.StaminaRestore > 0 then
			s.Stamina = math.min(s.MaxStamina, s.Stamina + skill.StaminaRestore)
			char:SetAttribute("CombatStamina", math.floor(s.Stamina + 0.5))
		end
		local dur = skill.BuffDuration or 6.0
		if skill.BuffKind == "Speed" then
			s.SpeedBuffEnd = math.max(s.SpeedBuffEnd, now + dur)
		elseif skill.BuffKind == "Berserk" then
			s.BerserkBuffEnd = math.max(s.BerserkBuffEnd, now + dur)
		elseif skill.BuffKind == "Defense" then
			s.DefenseBuffEnd = math.max(s.DefenseBuffEnd, now + dur)
		end
	end
end

local botActive = false
local botModel: Model? = nil
local botComboStep = 0
local botLastAttackTime = 0
local botNextAttackAllowed = 0
local botAttackSlowEnd = 0
local botNextDashAllowed = 0
local botEvasiveCooldownEnd = 0
local botBlockEnd = 0
local botNextBlockAllowed = 0
local botSpawnOrigin = Vector3.new(900, 1.3, 0)
local botButtonPart: BasePart? = nil
local botButtonLabel: TextLabel? = nil
local botPrompt: ProximityPrompt? = nil

local function updateBotButtonVisual()
	if botButtonPart and botButtonPart.Parent then
		botButtonPart.Color = if botActive then Color3.fromRGB(235, 62, 74) else Color3.fromRGB(52, 215, 118)
	end
	if botButtonLabel and botButtonLabel.Parent then
		botButtonLabel.Text = if botActive
			then "BOT LUTADOR (TSB): ATIVO\n[E] Desativar"
			else "BOT LUTADOR (TSB): DESATIVADO\n[E] Ativar"
		botButtonLabel.TextColor3 = if botActive then Color3.fromRGB(255, 120, 128) else Color3.fromRGB(130, 255, 175)
	end
	if botPrompt and botPrompt.Parent then
		botPrompt.ActionText = if botActive then "Desativar Bot" else "Ativar Bot"
	end
end

local function destroyCombatBot()
	if botModel and botModel.Parent then
		botModel:Destroy()
	end
	botModel = nil
	botComboStep = 0
end

local function spawnCombatBot()
	destroyCombatBot()
	if not botActive then return end

	local desc = Instance.new("HumanoidDescription")
	desc.HeadColor = Color3.fromRGB(230, 220, 212)
	desc.TorsoColor = Color3.fromRGB(28, 30, 40)
	desc.LeftArmColor = Color3.fromRGB(168, 36, 48)
	desc.RightArmColor = Color3.fromRGB(168, 36, 48)
	desc.LeftLegColor = Color3.fromRGB(22, 24, 32)
	desc.RightLegColor = Color3.fromRGB(22, 24, 32)

	local ok, model = pcall(function()
		return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)
	end)
	if not ok or not model then return end

	model.Name = "ArenaCombatBot"
	model:SetAttribute("IsTrainingDummy", true)
	model:SetAttribute("IsCombatBot", true)
	model:SetAttribute("DummyLastHit", 0)
	model:SetAttribute("DummyStunEnd", 0)
	model:SetAttribute("CombatStunned", false)
	model:SetAttribute("CombatBlocking", false)

	local hum = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	if hum and root and root:IsA("BasePart") then
		hum.DisplayName = "Bot Lutador (TSB)"
		hum.MaxHealth = 180
		hum.Health = 180
		hum.WalkSpeed = 16
		hum.JumpPower = 50
		hum.UseJumpPower = true
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.Viewer
		hum.HealthDisplayDistance = 90

		model.PrimaryPart = root
		model:PivotTo(CFrame.new(botSpawnOrigin + Vector3.new(0, 3.2, 0)))

		hum.Died:Connect(function()
			task.delay(4.0, function()
				if botActive and botModel == model then
					spawnCombatBot()
				end
			end)
		end)
	end

	disableNativeAnimate(model)
	model.Parent = workspace
	botModel = model
	botComboStep = 0
	botNextAttackAllowed = os.clock() + 0.8
	botNextDashAllowed = os.clock() + 1.5
end

local function createBotToggleButton(origin: Vector3)
	botSpawnOrigin = origin
	local old = workspace:FindFirstChild("ArenaBotToggleStand")
	if old then old:Destroy() end

	local stand = Instance.new("Model")
	stand.Name = "ArenaBotToggleStand"

	local base = Instance.new("Part")
	base.Name = "Pedestal"
	base.Size = Vector3.new(4.2, 3.2, 4.2)
	base.CFrame = CFrame.new(origin + Vector3.new(-20, 1.6, -20))
	base.Anchored = true
	base.Material = Enum.Material.SmoothPlastic
	base.Color = Color3.fromRGB(28, 32, 44)
	base.Parent = stand

	local btn = Instance.new("Part")
	btn.Name = "ToggleButton"
	btn.Size = Vector3.new(2.8, 0.7, 2.8)
	btn.CFrame = CFrame.new(origin + Vector3.new(-20, 3.55, -20))
	btn.Anchored = true
	btn.Material = Enum.Material.Neon
	btn.Color = Color3.fromRGB(52, 215, 118)
	btn.Parent = stand
	botButtonPart = btn

	local bb = Instance.new("BillboardGui")
	bb.Name = "LabelGui"
	bb.Size = UDim2.fromOffset(230, 56)
	bb.StudsOffset = Vector3.new(0, 3.4, 0)
	bb.AlwaysOnTop = true
	bb.MaxDistance = 85
	bb.Parent = btn

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundColor3 = Color3.fromRGB(16, 20, 30)
	lbl.BackgroundTransparency = 0.2
	lbl.Font = Enum.Font.GothamBlack
	lbl.TextSize = 13
	lbl.TextWrapped = true
	lbl.TextStrokeTransparency = 0.35
	lbl.Parent = bb
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 8)
	corner.Parent = lbl
	botButtonLabel = lbl

	local prompt = Instance.new("ProximityPrompt")
	prompt.ObjectText = "Arena TSB"
	prompt.ActionText = "Ativar Bot"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 14
	prompt.RequiresLineOfSight = false
	prompt.Parent = btn
	botPrompt = prompt

	prompt.Triggered:Connect(function()
		botActive = not botActive
		updateBotButtonVisual()
		if botActive then
			spawnCombatBot()
		else
			destroyCombatBot()
		end
	end)

	stand.Parent = workspace
	updateBotButtonVisual()
end

local function botHitTarget(botChar: Model, botRoot: BasePart, targetPlayer: Player, damage: number, stunDur: number, isFinisher: boolean, variant: string?, step: number)
	local targetChar = targetPlayer.Character
	if not targetChar then return end
	local targetHum = targetChar:FindFirstChildOfClass("Humanoid")
	local targetRoot = targetChar:FindFirstChild("HumanoidRootPart")
	if not targetHum or targetHum.Health <= 0 or not targetRoot or not targetRoot:IsA("BasePart") then return end

	local dist = (targetRoot.Position - botRoot.Position).Magnitude
	if dist > 8.2 then return end

	local remotes = RemotesRegistry.Get()
	local now = os.clock()
	local targetState = getState(targetPlayer)
	if now < targetState.IFramesEnd or CombatRagdoll.IsRagdolled(targetChar) then return end

	local rawDir = targetRoot.Position - botRoot.Position
	local flatDir = Vector3.new(rawDir.X, 0, rawDir.Z)
	local unitDir = if flatDir.Magnitude > 0.01 then flatDir.Unit else botRoot.CFrame.LookVector

	if targetState.IsBlocking and isBlockedFromFront(botRoot, targetRoot) then
		if variant == "Downslam" then
			targetState.IsBlocking = false
			targetState.StunEnd = math.max(targetState.StunEnd, now + GUARD_BREAK_STUN)
			targetChar:SetAttribute("CombatBlocking", false)
			targetChar:SetAttribute("CombatStunned", true)
			targetHum:TakeDamage(damage * 0.75)
			applyVelocityImpulse(targetChar, unitDir * 24 + Vector3.new(0, 8, 0), 0.16)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "GuardBreak",
				Attacker = botChar,
				Target = targetChar,
				Position = targetRoot.Position,
				Damage = math.floor(damage * 0.75),
			})
		else
			applyVelocityImpulse(targetChar, unitDir * 10 + Vector3.new(0, 2, 0), 0.12)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "Blocked",
				Attacker = botChar,
				Target = targetChar,
				Position = targetRoot.Position,
			})
		end
		return
	end

	targetHum:TakeDamage(damage)
	targetState.StunEnd = math.max(targetState.StunEnd, now + stunDur)
	targetState.IsBlocking = false
	targetChar:SetAttribute("CombatBlocking", false)
	targetChar:SetAttribute("CombatStunned", true)

	if variant == "Downslam" then
		local rayParams = RaycastParams.new()
		rayParams.FilterType = Enum.RaycastFilterType.Exclude
		rayParams.FilterDescendantsInstances = { targetChar, botChar }
		local groundRay = workspace:Raycast(targetRoot.Position, Vector3.new(0, -50, 0), rayParams)
		local impactPos = if groundRay then groundRay.Position else (targetRoot.Position - Vector3.new(0, 2.5, 0))
		if groundRay then
			targetRoot.CFrame = CFrame.new(groundRay.Position + Vector3.new(0, 1.2, 0)) * CFrame.Angles(math.rad(96), 0, 0)
		end
		CombatRagdoll.Apply(targetChar, 1.20)
		remotes.Combat.CombatSync:FireAllClients({
			Type = "Downslam",
			Attacker = botChar,
			Target = targetChar,
			Position = impactPos,
			Damage = math.floor(damage),
		})
	elseif variant == "Uppercut" then
		applyVelocityImpulse(targetChar, unitDir * 12 + Vector3.new(0, 62, 0), 0.20)
		CombatRagdoll.Apply(targetChar, 1.25)
		remotes.Combat.CombatSync:FireAllClients({
			Type = "Uppercut",
			Attacker = botChar,
			Target = targetChar,
			Position = targetRoot.Position,
			Damage = math.floor(damage),
		})
	elseif isFinisher then
		applyVelocityImpulse(targetChar, unitDir * 34 + Vector3.new(0, 14, 0), 0.26)
		CombatRagdoll.Apply(targetChar, 1.30)
		remotes.Combat.CombatSync:FireAllClients({
			Type = "Hit",
			Attacker = botChar,
			Target = targetChar,
			Position = targetRoot.Position,
			Damage = math.floor(damage),
			StunDuration = stunDur,
			IsFinisher = true,
			HitStep = 4,
		})
	else
		applyVelocityImpulse(targetChar, unitDir * 10 + Vector3.new(0, 1.5, 0), 0.14)
		remotes.Combat.CombatSync:FireAllClients({
			Type = "Hit",
			Attacker = botChar,
			Target = targetChar,
			Position = targetRoot.Position,
			Damage = math.floor(damage),
			StunDuration = stunDur,
			IsFinisher = false,
			HitStep = step,
		})
	end
end

local function stepCombatBot(now: number)
	if not botActive then return end
	local model = botModel
	if not model or not model.Parent then return end
	local hum = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart")
	if not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then return end

	if root.Position.Y < -25 then
		model:PivotTo(CFrame.new(botSpawnOrigin + Vector3.new(0, 3.2, 0)))
		root.AssemblyLinearVelocity = Vector3.zero
		return
	end

	-- Evasive do Bot se estiver em Ragdoll
	if CombatRagdoll.IsRagdolled(model) then
		if now >= botEvasiveCooldownEnd then
			botEvasiveCooldownEnd = now + EVASIVE_COOLDOWN
			model:SetAttribute("DummyStunEnd", 0)
			model:SetAttribute("CombatStunned", false)
			CombatRagdoll.Rebuild(model)
			applyVelocityImpulse(model, -root.CFrame.LookVector * 56, 0.20)
			RemotesRegistry.Get().Combat.CombatSync:FireAllClients({
				Type = "Dash",
				Character = model,
				DashDir = "Back",
				DashStyle = "Battle",
				IsEvasive = true,
			})
		end
		return
	end

	local stunEnd = tonumber(model:GetAttribute("DummyStunEnd")) or 0
	if now < stunEnd then
		hum.WalkSpeed = 0
		model:SetAttribute("CombatStunned", true)
		model:SetAttribute("CombatBlocking", false)
		return
	else
		if model:GetAttribute("CombatStunned") == true then
			model:SetAttribute("CombatStunned", false)
		end
	end

	-- Encontra o jogador vivo mais próximo na Arena
	local bestPlayer: Player? = nil
	local bestRoot: BasePart? = nil
	local bestDist = 95
	for _, p in ipairs(Players:GetPlayers()) do
		local ch = p.Character
		local ph = if ch then ch:FindFirstChildOfClass("Humanoid") else nil
		local pr = if ch then ch:FindFirstChild("HumanoidRootPart") else nil
		if ch and ph and ph.Health > 0 and pr and pr:IsA("BasePart") then
			local dFromArena = (pr.Position - botSpawnOrigin).Magnitude
			if ZoneService.IsInBattleZone(p) or dFromArena < 85 then
				local d = (pr.Position - root.Position).Magnitude
				if d < bestDist then
					bestDist = d
					bestPlayer = p
					bestRoot = pr
				end
			end
		end
	end

	if not bestPlayer or not bestRoot then
		model:SetAttribute("CombatBlocking", false)
		hum.WalkSpeed = 14
		if (root.Position - botSpawnOrigin).Magnitude > 6 then
			hum:MoveTo(botSpawnOrigin)
		end
		return
	end

	local toTarget = bestRoot.Position - root.Position
	local flatTo = Vector3.new(toTarget.X, 0, toTarget.Z)
	if flatTo.Magnitude > 0.2 then
		root.CFrame = CFrame.lookAt(root.Position, root.Position + flatTo.Unit)
	end

	-- Bloqueio ativo do Bot
	if now < botBlockEnd then
		hum.WalkSpeed = WALK_SPEED_BLOCKING
		model:SetAttribute("CombatBlocking", true)
		hum:MoveTo(bestRoot.Position)
		return
	elseif model:GetAttribute("CombatBlocking") == true then
		model:SetAttribute("CombatBlocking", false)
	end

	-- Se o jogador estiver atacando colado, chance do bot defender
	local pChar = bestPlayer.Character
	if bestDist < 8.5 and pChar and pChar:GetAttribute("CombatAttacking") == true and now >= botNextBlockAllowed and now >= botAttackSlowEnd then
		botNextBlockAllowed = now + 6.5
		if math.random() < 0.22 then
			botBlockEnd = now + 0.65
			model:SetAttribute("CombatBlocking", true)
			hum.WalkSpeed = WALK_SPEED_BLOCKING
			return
		end
	end

	-- Dash para fechar distância
	if bestDist > 13.5 and bestDist < 34 and now >= botNextDashAllowed and now >= botAttackSlowEnd then
		botNextDashAllowed = now + 6.0
		if flatTo.Magnitude > 0.1 then
			applyVelocityImpulse(model, flatTo.Unit * 66, 0.22)
		end
		RemotesRegistry.Get().Combat.CombatSync:FireAllClients({
			Type = "Dash",
			Character = model,
			DashDir = "Front",
			DashStyle = "Battle",
		})
		return
	end

	-- Movimento de perseguição / velocidade de ataque
	if now < botAttackSlowEnd then
		hum.WalkSpeed = WALK_SPEED_ATTACKING
	elseif bestDist > 11 then
		hum.WalkSpeed = 19
	else
		hum.WalkSpeed = 14.5
	end
	if bestDist > 4.2 then
		hum:MoveTo(bestRoot.Position)
	else
		hum:MoveTo(root.Position)
	end

	-- Combo M1 de 4 cliques + Finishers TSB (Uppercut / Downslam / Knockback)
	if bestDist <= 6.8 and now >= botNextAttackAllowed then
		botComboStep = if now - botLastAttackTime > COMBO_RESET_WINDOW then 1 else ((botComboStep % 4) + 1)
		botLastAttackTime = now
		local step = botComboStep
		local isFinisher = (step == 4)
		local variant: string? = nil
		if isFinisher then
			local roll = math.random(1, 3)
			if roll == 1 then
				variant = "Uppercut"
			elseif roll == 2 then
				variant = "Downslam"
			else
				variant = "Knockback"
			end
		end

		botNextAttackAllowed = now + (if isFinisher then 2.15 else 0.72)
		botAttackSlowEnd = now + (if isFinisher then 0.65 else 0.50)

		if flatTo.Magnitude > 0.1 then
			applyVelocityImpulse(model, flatTo.Unit * (if isFinisher then 15 else 9), 0.09)
		end

		RemotesRegistry.Get().Combat.CombatSync:FireAllClients({
			Type = "Attack",
			Attacker = model,
			Kind = "M1",
			Step = step,
			FinisherVariant = variant,
		})

		local dmg = if isFinisher then 7 else 5
		local stunDur = if isFinisher then 0.85 else 0.55
		local targetSnap = bestPlayer
		task.delay(if isFinisher then 0.22 else 0.15, function()
			if not botActive or botModel ~= model or not model.Parent or hum.Health <= 0 then return end
			local curStun = tonumber(model:GetAttribute("DummyStunEnd")) or 0
			if os.clock() < curStun or CombatRagdoll.IsRagdolled(model) then return end
			botHitTarget(model, root, targetSnap, dmg, stunDur, isFinisher, variant, step)
		end)
	end
end

function CombatService.Init()
	local remotes = RemotesRegistry.Get()
	initDummies()
	createBotToggleButton(resolveArenaOrigin())

	CustomizerService.OnGearSelected(function(player: Player)
		syncPlayerGearVisual(player)
	end)
	CustomizerService.OnAppearanceApplied(function(player: Player)
		task.delay(0.15, function()
			syncPlayerGearVisual(player)
		end)
	end)
	ZoneService.OnZoneChanged(function(player: Player)
		syncPlayerGearVisual(player)
	end)
	ProfileDataService.OnProfileLoaded(function(player: Player)
		task.delay(0.25, function()
			syncPlayerGearVisual(player)
		end)
	end)

	remotes.Combat.ToggleLobbyGear.OnServerInvoke = function(player: Player)
		local inv = ProfileDataService.GetInventory(player)
		if not inv then
			return { Success = false, Error = "Perfil ainda não carregado." }
		end
		inv.ShowGearInLobby = not (inv.ShowGearInLobby ~= false)
		ProfileDataService.NotifyClient(player)
		syncPlayerGearVisual(player)
		return {
			Success = true,
			ShowGearInLobby = inv.ShowGearInLobby,
		}
	end

	local function bindGearRespawn(player: Player)
		player.CharacterAdded:Connect(function(char: Model)
			disableNativeAnimate(char)
			local s = getState(player)
			s.Stamina = MAX_STAMINA
			s.IsBlocking = false
			s.StunEnd = 0
			char:SetAttribute("CombatStamina", MAX_STAMINA)
			char:SetAttribute("CombatMaxStamina", MAX_STAMINA)
			local hum = char:FindFirstChildOfClass("Humanoid")
			if hum then
				hum.Died:Connect(function()
					GearVisualService.ClearCharacterGear(char)
				end)
			end
			task.delay(0.55, function()
				if player.Character == char then
					syncPlayerGearVisual(player)
				end
			end)
		end)
		player.CharacterRemoving:Connect(function(char: Model)
			GearVisualService.ClearCharacterGear(char)
		end)
		if player.Character then
			disableNativeAnimate(player.Character)
			task.defer(function()
				syncPlayerGearVisual(player)
			end)
		end
	end
	Players.PlayerAdded:Connect(bindGearRespawn)
	for _, p in ipairs(Players:GetPlayers()) do
		bindGearRespawn(p)
	end

	remotes.Combat.CombatAction.OnServerEvent:Connect(function(player: Player, payload: unknown)
		if type(payload) ~= "table" then return end
		local action = (payload :: any).Action
		local s = getState(player)
		local now = os.clock()
		local char = player.Character

		if action == "M1" then
			local holdingSpace = (payload :: any).HoldingSpace == true
			local isAirborne = (payload :: any).IsAirborne == true
			handleAttack(player, "M1", holdingSpace, isAirborne)
		elseif action == "M2" then
			handleAttack(player, "M2", false, false)
		elseif action == "Skill1" then
			handleSkill(player, 1)
		elseif action == "Skill2" then
			handleSkill(player, 2)
		elseif action == "Dash" and char then
			local dashDir = (payload :: any).DashDir
			local dashStyle = (payload :: any).DashStyle
			local serverNow = workspace:GetServerTimeNow()
			-- Evasive TSBG: apertar Q enquanto ragdollado cancela o ragdoll imediatamente!
			if CombatRagdoll.IsRagdolled(char) then
				if now >= s.EvasiveCooldownEnd then
					s.EvasiveCooldownEnd = now + EVASIVE_COOLDOWN
					s.StunEnd = 0
					s.IFramesEnd = now + 0.45
					char:SetAttribute("EvasiveCdEnd", serverNow + EVASIVE_COOLDOWN)
					char:SetAttribute("EvasiveCdDur", EVASIVE_COOLDOWN)
					CombatRagdoll.Rebuild(char)
					remotes.Combat.CombatSync:FireAllClients({
						Type = "Dash",
						Character = char,
						DashDir = dashDir or "Back",
						DashStyle = dashStyle,
						IsEvasive = true,
					})
				end
				return
			end
			if now < s.StunEnd or s.IsBlocking then return end
			if dashDir == "Left" or dashDir == "Right" then
				if now < s.SideDashCooldownEnd then return end
				if not spendStamina(player, s, STAMINA_DASH_COST) then return end
				s.SideDashCooldownEnd = now + SIDE_DASH_COOLDOWN
				s.IFramesEnd = now + 0.24
				char:SetAttribute("DashCdEnd", serverNow + SIDE_DASH_COOLDOWN)
				char:SetAttribute("DashCdDur", SIDE_DASH_COOLDOWN)
				remotes.Combat.CombatSync:FireAllClients({
					Type = "Dash",
					Character = char,
					DashDir = dashDir,
					DashStyle = dashStyle,
				})
			else
				if now < s.FrontDashCooldownEnd then return end
				if not spendStamina(player, s, STAMINA_DASH_COST) then return end
				s.FrontDashCooldownEnd = now + FRONT_DASH_COOLDOWN
				char:SetAttribute("DashCdEnd", serverNow + FRONT_DASH_COOLDOWN)
				char:SetAttribute("DashCdDur", FRONT_DASH_COOLDOWN)
				local isBack = (dashDir == "Back")
				if isBack then
					s.IFramesEnd = now + 0.24
				end
				remotes.Combat.CombatSync:FireAllClients({
					Type = "Dash",
					Character = char,
					DashDir = if isBack then "Back" else "Front",
					DashStyle = dashStyle,
				})
				-- Front Dash Attack (Modo 2: Full BATTLECOMBATR6)
				if not isBack and dashStyle == "Battle" then
					local root = char:FindFirstChild("HumanoidRootPart")
					local hum = char:FindFirstChildOfClass("Humanoid")
					if root and root:IsA("BasePart") and hum then
						task.delay(0.22, function()
							if not char.Parent or not root.Parent or hum.Health <= 0 then return end
							if os.clock() < s.StunEnd or CombatRagdoll.IsRagdolled(char) then return end
							scanAndResolveHit(player, char, root, 6, 0.65, 14, 3, false, false, nil, 1)
						end)
					end
				end
			end
		elseif action == "BlockStart" then
			if now < s.StunEnd or now < s.AttackSlowEnd or s.Stamina < 6 then return end
			s.IsBlocking = true
			if char then char:SetAttribute("CombatBlocking", true) end
		elseif action == "BlockEnd" then
			s.IsBlocking = false
			if char then char:SetAttribute("CombatBlocking", false) end
		elseif action == "BoomboxPlay" then
			if not ProfileDataService.HasGear(player, "golden_boombox") then return end
			local rawId = tostring((payload :: any).SongId or "")
			local digits = string.match(rawId, "(%d+)")
			if not digits or #digits < 5 or #digits > 16 then return end
			local snd = GearVisualService.FindBoomboxSound(player.Character)
			if snd then
				snd:Stop()
				snd.SoundId = "rbxassetid://" .. digits
				snd.TimePosition = 0
				snd:Play()
			end
		elseif action == "BoomboxStop" then
			local snd = GearVisualService.FindBoomboxSound(player.Character)
			if snd then
				snd:Stop()
			end
		end
	end)

	Players.PlayerRemoving:Connect(function(player: Player)
		states[player] = nil
	end)

	local dummyAccum = 0
	RunService.Heartbeat:Connect(function(dt: number)
		local now = os.clock()

		for player, s in pairs(states) do
			local char = player.Character
			local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
			if not char or not hum or hum.Health <= 0 then continue end

			local isStunned = now < s.StunEnd
			local isAttacking = now < s.AttackSlowEnd
			local isBlocking = s.IsBlocking and not isStunned

			if isBlocking then
				s.Stamina = math.max(0, s.Stamina - STAMINA_BLOCK_DRAIN * dt)
				s.LastStaminaSpend = now
				if s.Stamina <= 0 then
					s.IsBlocking = false
					isBlocking = false
					s.StunEnd = math.max(s.StunEnd, now + 0.85)
					isStunned = true
				end
			elseif now - s.LastStaminaSpend >= 0.7 and not isAttacking and not isStunned then
				s.Stamina = math.min(s.MaxStamina, s.Stamina + STAMINA_REGEN_RATE * dt)
			end

			local stamInt = math.floor(s.Stamina + 0.5)
			if char:GetAttribute("CombatStamina") ~= stamInt then
				char:SetAttribute("CombatStamina", stamInt)
			end
			if char:GetAttribute("CombatMaxStamina") ~= s.MaxStamina then
				char:SetAttribute("CombatMaxStamina", s.MaxStamina)
			end
			if char:GetAttribute("CombatStunned") ~= isStunned then
				char:SetAttribute("CombatStunned", isStunned)
			end
			if char:GetAttribute("CombatAttacking") ~= isAttacking then
				char:SetAttribute("CombatAttacking", isAttacking)
			end
			if char:GetAttribute("CombatBlocking") ~= isBlocking then
				char:SetAttribute("CombatBlocking", isBlocking)
			end

			local weapon = getActiveWeapon(player)
			local jumpBonus = if weapon and weapon.PassiveJumpBonus then weapon.PassiveJumpBonus else 0
			local speedBonus = (if weapon and weapon.PassiveSpeedBonus then weapon.PassiveSpeedBonus else 0)
				+ (if now < s.SpeedBuffEnd then 6 else 0)
			if char:GetAttribute("CombatSpeedBonus") ~= speedBonus then
				char:SetAttribute("CombatSpeedBonus", speedBonus)
			end

			if isStunned then
				hum.WalkSpeed = WALK_SPEED_STUNNED
				hum.JumpPower = 0
			elseif isAttacking then
				hum.WalkSpeed = WALK_SPEED_ATTACKING
				hum.JumpPower = 35
			elseif isBlocking then
				hum.WalkSpeed = WALK_SPEED_BLOCKING
				hum.JumpPower = 25
			else
				hum.JumpPower = 50 + jumpBonus
			end
		end

		-- Atualiza IA do Bot Lutador (TSB) se estiver ativado pelo botão na arena
		stepCombatBot(now)

		-- Atualiza Bonecos de Treino (limpa stun, regenera vida fora de combate e traz de volta se cair)
		dummyAccum += dt
		if dummyAccum >= 0.4 then
			dummyAccum = 0
			for _, entry in ipairs(dummies) do
				local model = entry.Model
				if not model or not model.Parent then continue end
				local hum = model:FindFirstChildOfClass("Humanoid")
				local root = model:FindFirstChild("HumanoidRootPart")
				if not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then continue end

				local stunEnd = tonumber(model:GetAttribute("DummyStunEnd")) or 0
				if now >= stunEnd and model:GetAttribute("CombatStunned") == true then
					model:SetAttribute("CombatStunned", false)
				end

				if root.Position.Y < -25 then
					model:PivotTo(entry.SpawnCF)
					root.AssemblyLinearVelocity = Vector3.zero
				end

				local lastHit = tonumber(model:GetAttribute("DummyLastHit")) or 0
				if now - lastHit > 5.0 then
					if hum.Health < hum.MaxHealth then
						hum.Health = math.min(hum.MaxHealth, hum.Health + 30)
					end
					if (root.Position - entry.SpawnCF.Position).Magnitude > 14 then
						model:PivotTo(entry.SpawnCF)
						root.AssemblyLinearVelocity = Vector3.zero
					end
				end
			end
		end
	end)
end

return CombatService
