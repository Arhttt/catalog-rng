--!strict
-- CombatBotService.luau
-- Bot Lutador R6 da Arena (TSB) e pedestal de ativação, extraído de CombatService.luau.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local ZoneService = require(script.Parent.ZoneService)
local CombatRagdoll = require(script.Parent.CombatRagdoll)

export type PlayerCombatStateLike = {
	StunEnd: number,
	IFramesEnd: number,
	IsBlocking: boolean,
}

export type BotDeps = {
	GetPlayerState: (player: Player) -> PlayerCombatStateLike,
	IsBlockedFromFront: (attackerRoot: BasePart, targetRoot: BasePart) -> boolean,
	ApplyVelocityImpulse: (character: Model, velocity: Vector3, duration: number) -> (),
	DisableNativeAnimate: (model: Model) -> (),
	WalkSpeedBlocking: number,
	WalkSpeedAttacking: number,
	GuardBreakStun: number,
	EvasiveCooldown: number,
	ComboResetWindow: number,
}

local CombatBotService = {}

local deps: BotDeps? = nil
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
	if botModel and botModel.Parent then botModel:Destroy() end
	botModel = nil
	botComboStep = 0
end

local function spawnCombatBot()
	destroyCombatBot()
	if not botActive or not deps then return end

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
				if botActive and botModel == model then spawnCombatBot() end
			end)
		end)
	end

	deps.DisableNativeAnimate(model)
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

local function botHitTarget(
	botChar: Model,
	botRoot: BasePart,
	targetPlayer: Player,
	damage: number,
	stunDur: number,
	isFinisher: boolean,
	variant: string?,
	step: number
)
	if not deps then return end
	local targetChar = targetPlayer.Character
	if not targetChar then return end
	local targetHum = targetChar:FindFirstChildOfClass("Humanoid")
	local targetRoot = targetChar:FindFirstChild("HumanoidRootPart")
	if not targetHum or targetHum.Health <= 0 or not targetRoot or not targetRoot:IsA("BasePart") then return end

	local dist = (targetRoot.Position - botRoot.Position).Magnitude
	if dist > 8.2 then return end

	local remotes = RemotesRegistry.Get()
	local now = os.clock()
	local targetState = deps.GetPlayerState(targetPlayer)
	if now < targetState.IFramesEnd or CombatRagdoll.IsRagdolled(targetChar) then return end

	local rawDir = targetRoot.Position - botRoot.Position
	local flatDir = Vector3.new(rawDir.X, 0, rawDir.Z)
	local unitDir = if flatDir.Magnitude > 0.01 then flatDir.Unit else botRoot.CFrame.LookVector

	if targetState.IsBlocking and deps.IsBlockedFromFront(botRoot, targetRoot) then
		if variant == "Downslam" then
			targetState.IsBlocking = false
			targetState.StunEnd = math.max(targetState.StunEnd, now + deps.GuardBreakStun)
			targetChar:SetAttribute("CombatBlocking", false)
			targetChar:SetAttribute("CombatStunned", true)
			targetHum:TakeDamage(damage * 0.75)
			deps.ApplyVelocityImpulse(targetChar, unitDir * 24 + Vector3.new(0, 8, 0), 0.16)
			remotes.Combat.CombatSync:FireAllClients({
				Type = "GuardBreak",
				Attacker = botChar,
				Target = targetChar,
				Position = targetRoot.Position,
				Damage = math.floor(damage * 0.75),
			})
		else
			deps.ApplyVelocityImpulse(targetChar, unitDir * 10 + Vector3.new(0, 2, 0), 0.12)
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
			targetRoot.CFrame = CFrame.new(groundRay.Position + Vector3.new(0, 1.2, 0))
				* CFrame.Angles(math.rad(96), 0, 0)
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
		deps.ApplyVelocityImpulse(targetChar, unitDir * 12 + Vector3.new(0, 62, 0), 0.20)
		CombatRagdoll.Apply(targetChar, 1.25)
		remotes.Combat.CombatSync:FireAllClients({
			Type = "Uppercut",
			Attacker = botChar,
			Target = targetChar,
			Position = targetRoot.Position,
			Damage = math.floor(damage),
		})
	elseif isFinisher then
		deps.ApplyVelocityImpulse(targetChar, unitDir * 34 + Vector3.new(0, 14, 0), 0.26)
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
		deps.ApplyVelocityImpulse(targetChar, unitDir * 10 + Vector3.new(0, 1.5, 0), 0.14)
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

function CombatBotService.Init(origin: Vector3?, botDeps: BotDeps)
	deps = botDeps
	-- Sem Arena (PvP no lobby), o botão do bot não é criado.
	if origin then createBotToggleButton(origin) end
end

function CombatBotService.Step(now: number)
	if not botActive or not deps then return end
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

	if CombatRagdoll.IsRagdolled(model) then
		if now >= botEvasiveCooldownEnd then
			botEvasiveCooldownEnd = now + deps.EvasiveCooldown
			model:SetAttribute("DummyStunEnd", 0)
			model:SetAttribute("CombatStunned", false)
			CombatRagdoll.Rebuild(model)
			deps.ApplyVelocityImpulse(model, -root.CFrame.LookVector * 56, 0.20)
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
	elseif model:GetAttribute("CombatStunned") == true then
		model:SetAttribute("CombatStunned", false)
	end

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
		if (root.Position - botSpawnOrigin).Magnitude > 6 then hum:MoveTo(botSpawnOrigin) end
		return
	end

	local toTarget = bestRoot.Position - root.Position
	local flatTo = Vector3.new(toTarget.X, 0, toTarget.Z)
	if flatTo.Magnitude > 0.2 then root.CFrame = CFrame.lookAt(root.Position, root.Position + flatTo.Unit) end

	if now < botBlockEnd then
		hum.WalkSpeed = deps.WalkSpeedBlocking
		model:SetAttribute("CombatBlocking", true)
		hum:MoveTo(bestRoot.Position)
		return
	elseif model:GetAttribute("CombatBlocking") == true then
		model:SetAttribute("CombatBlocking", false)
	end

	local pChar = bestPlayer.Character
	if
		bestDist < 8.5
		and pChar
		and pChar:GetAttribute("CombatAttacking") == true
		and now >= botNextBlockAllowed
		and now >= botAttackSlowEnd
	then
		botNextBlockAllowed = now + 6.5
		if math.random() < 0.22 then
			botBlockEnd = now + 0.65
			model:SetAttribute("CombatBlocking", true)
			hum.WalkSpeed = deps.WalkSpeedBlocking
			return
		end
	end

	if bestDist > 13.5 and bestDist < 34 and now >= botNextDashAllowed and now >= botAttackSlowEnd then
		botNextDashAllowed = now + 6.0
		if flatTo.Magnitude > 0.1 then deps.ApplyVelocityImpulse(model, flatTo.Unit * 66, 0.22) end
		RemotesRegistry.Get().Combat.CombatSync:FireAllClients({
			Type = "Dash",
			Character = model,
			DashDir = "Front",
			DashStyle = "Battle",
		})
		return
	end

	if now < botAttackSlowEnd then
		hum.WalkSpeed = deps.WalkSpeedAttacking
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

	if bestDist <= 6.8 and now >= botNextAttackAllowed then
		botComboStep = if now - botLastAttackTime > deps.ComboResetWindow then 1 else ((botComboStep % 4) + 1)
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
			deps.ApplyVelocityImpulse(model, flatTo.Unit * (if isFinisher then 15 else 9), 0.09)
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

return CombatBotService
