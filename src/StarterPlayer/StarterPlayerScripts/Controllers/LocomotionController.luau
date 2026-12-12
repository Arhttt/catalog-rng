--!strict
-- LocomotionController.luau
-- Input de combate (M1/M2/Skills/Bloqueio/Dash), sprint, shift lock e feedback de combate
-- (VFX, SFX, hitstop, rastro da arma, números de dano) do lado do cliente.
-- Animação de personagem: NENHUMA própria. O personagem usa o Animate nativo do Roblox (R6)
-- até as novas animações de combate/locomoção serem integradas.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))
local Packages = ReplicatedStorage:WaitForChild("Packages")
local Config = ReplicatedStorage:WaitForChild("Config")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local Trove = require(Packages:WaitForChild("Trove"))
local VFXHelper = require(Utility:WaitForChild("VFXHelper"))
local SoundManager = require(Utility:WaitForChild("SoundManager"))
local GearGripProfiles = require(Config:WaitForChild("GearGripProfiles"))
local GearVFXDirector = require(Utility:WaitForChild("GearVFXDirector"))
local GearSFXProfiles = require(Utility:WaitForChild("GearSFXProfiles"))
local CombatFeel = Utility:WaitForChild("CombatFeel")
local CombatVFXBridge = require(CombatFeel:WaitForChild("CombatVFXBridge"))
local CombatSFXBridge = require(CombatFeel:WaitForChild("CombatSFXBridge"))
local DamageNumberController = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("DamageNumberController"))
local BoomboxUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("BoomboxUI"))
local ZoneController = require(script.Parent:WaitForChild("ZoneController"))

local LocomotionController = {}

-- Janela de ação armada: só tempo (sem pose). Serve ao buffer de combo e ao rastro da arma.
type ActionWindow = {
	StartTime: number,
	Duration: number,
}

type RigEntry = {
	Character: Model,
	Humanoid: Humanoid,
	RootPart: BasePart,
	RigTrove: any,
	HitstopTrove: any,
	TrailToken: number,
	LastGearId: string,
	LastTime: number,
	ActiveAction: ActionWindow?,
	HitstopUntil: number,
}

local WALK_SPEED = 14
local SPRINT_SPEED = 24
local SLOW_WALK_SPEED = 9.5
local CTRL_LOCK_OFFSET = Vector3.new(1.75, 0, 0)

-- Duração base das ações armadas (s), divididas pela velocidade de swing da arma.
local M1_ACTION_DUR = 0.42
local M2_ACTION_DUR = 0.62
local SKILL_ACTION_DUR = 0.70
local INPUT_BUFFER_WINDOW = 0.15

local localPlayer = Players.LocalPlayer
local rigs: { [Model]: RigEntry } = {}
local started = false
local isWalkingSlow = false
local isSprinting = false
local isCtrlLocked = false
local isHoldingBlock = false
local crosshairGui: ScreenGui? = nil
local lastFrontDashTime = 0
local lastSideDashTime = 0
local bufferedAction: { Action: string, HoldingSpace: boolean?, IsAirborne: boolean? }? = nil
local bufferedActionExpires = 0
local updateLocalMoveSpeed: () -> ()

local function isLocalChar(m: Model?): boolean
	local lp = localPlayer.Character
	return lp ~= nil and m == lp
end

local function isAliveRigModel(m: Model?): boolean
	if not m or not m.Parent then return false end
	local hum = m:FindFirstChildOfClass("Humanoid")
	return hum ~= nil and hum.Health > 0
end

local function swingDuration(base: number, swingSpeed: number?): number
	return base / math.clamp(swingSpeed or 1.0, 0.72, 1.40)
end

local function dispatchOrBufferGearAction(action: string, holdingSpace: boolean?, isAirborne: boolean?)
	local char = localPlayer.Character
	local entry = if char then rigs[char] else nil
	local isArmed = char ~= nil and char:GetAttribute("GearVisible") == true
	if isArmed and entry and entry.ActiveAction ~= nil then
		bufferedAction = {
			Action = action,
			HoldingSpace = holdingSpace,
			IsAirborne = isAirborne,
		}
		bufferedActionExpires = os.clock() + INPUT_BUFFER_WINDOW
		return
	end
	RemotesRegistry.Get().Combat.CombatAction:FireServer({
		Action = action,
		HoldingSpace = holdingSpace,
		IsAirborne = isAirborne,
	})
end

local function setGearTrailTokenized(entry: RigEntry, enabled: boolean, duration: number?)
	entry.TrailToken += 1
	local token = entry.TrailToken
	local char = entry.Character
	local actualEnabled = enabled
	if actualEnabled then
		local gid = tostring(char:GetAttribute("EquippedGearId") or "")
		if gid == "" or not GearGripProfiles.Get(gid).UseTrail then actualEnabled = false end
	end

	for _, gearName in ipairs({ "EquippedGearVisual", "EquippedGearVisual_Left" }) do
		local vis = char:FindFirstChild(gearName)
		if vis then
			for _, desc in ipairs(vis:GetDescendants()) do
				if desc:IsA("Trail") then desc.Enabled = actualEnabled end
			end
		end
	end

	if actualEnabled and duration and duration > 0 then
		task.delay(duration, function()
			if entry.TrailToken == token and rigs[char] == entry then setGearTrailTokenized(entry, false) end
		end)
	end
end

local function registerCharacter(character: Model)
	if rigs[character] then return end
	local torsoInst = character:FindFirstChild("Torso")
	if not torsoInst or not torsoInst:IsA("BasePart") or character:FindFirstChild("UpperTorso") then
		return -- Apenas R6
	end
	local hum = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not hum or hum.Health <= 0 or not root or not root:IsA("BasePart") then return end

	local rigTrove = Trove.new()
	local initGearId = if character:GetAttribute("GearVisible") == true
		then tostring(character:GetAttribute("EquippedGearId") or "")
		else ""
	local entry: RigEntry = {
		Character = character,
		Humanoid = hum,
		RootPart = root,
		RigTrove = rigTrove,
		HitstopTrove = rigTrove:Extend(),
		TrailToken = 0,
		LastGearId = initGearId,
		LastTime = os.clock(),
		ActiveAction = nil,
		HitstopUntil = 0,
	}
	rigs[character] = entry

	rigTrove:Connect(character.DescendantAdded, function(desc: Instance)
		if desc:IsA("Trail") then desc.Enabled = false end
	end)

	local function handleGearSwap()
		entry.ActiveAction = nil
		entry.HitstopTrove:Clean()
		setGearTrailTokenized(entry, false)
		local vis = character:GetAttribute("GearVisible") == true
		local gid = tostring(character:GetAttribute("EquippedGearId") or "")
		if vis and gid ~= "" then
			GearVFXDirector.AttachPassiveGearAura(character, gid)
			if gid ~= entry.LastGearId then
				entry.LastGearId = gid
				GearSFXProfiles.PlayEquip(gid, entry.RootPart.Position)
			end
		else
			entry.LastGearId = ""
			GearVFXDirector.ClearPassiveGearAura(character)
		end
	end
	if initGearId ~= "" then
		task.defer(function()
			if character.Parent and character:GetAttribute("GearVisible") == true then
				GearVFXDirector.AttachPassiveGearAura(character, initGearId)
			end
		end)
	end
	rigTrove:Connect(character:GetAttributeChangedSignal("GearVisible"), handleGearSwap)
	rigTrove:Connect(character:GetAttributeChangedSignal("EquippedGearId"), handleGearSwap)

	local function handleInterrupt()
		if character:GetAttribute("CombatStunned") == true or character:GetAttribute("CombatRagdolled") == true then
			entry.ActiveAction = nil
			entry.HitstopTrove:Clean()
			setGearTrailTokenized(entry, false)
			if isLocalChar(character) and isHoldingBlock then
				isHoldingBlock = false
				RemotesRegistry.Get().Combat.CombatAction:FireServer({ Action = "BlockEnd" })
			end
		end
	end
	rigTrove:Connect(character:GetAttributeChangedSignal("CombatStunned"), handleInterrupt)
	rigTrove:Connect(character:GetAttributeChangedSignal("CombatRagdolled"), handleInterrupt)

	if isLocalChar(character) then
		for _, attrName in ipairs({ "CombatStunned", "CombatAttacking", "CombatBlocking", "CombatSpeedBonus" }) do
			rigTrove:Connect(character:GetAttributeChangedSignal(attrName), function()
				updateLocalMoveSpeed()
			end)
		end
	end

	local function cleanupRig()
		if rigs[character] == entry then rigs[character] = nil end
		entry.ActiveAction = nil
		setGearTrailTokenized(entry, false)
		GearVFXDirector.ClearPassiveGearAura(character)
		rigTrove:Destroy()
	end

	rigTrove:Connect(hum.Died, cleanupRig)
	rigTrove:Connect(character.AncestryChanged, function(_, newParent)
		if not newParent then cleanupRig() end
	end)
end

local function onStepped()
	local now = os.clock()

	for _, player in ipairs(Players:GetPlayers()) do
		local char = player.Character
		if char and not rigs[char] and isAliveRigModel(char) then registerCharacter(char) end
	end
	local arenaBot = workspace:FindFirstChild("ArenaCombatBot")
	if arenaBot and arenaBot:IsA("Model") and not rigs[arenaBot] and isAliveRigModel(arenaBot) then
		registerCharacter(arenaBot)
	end

	for character, entry in pairs(rigs) do
		if not character.Parent or entry.Humanoid.Health <= 0 then
			setGearTrailTokenized(entry, false)
			GearVFXDirector.ClearPassiveGearAura(character)
			entry.RigTrove:Destroy()
			rigs[character] = nil
			continue
		end

		local dt = math.clamp(now - entry.LastTime, 0, 0.1)
		entry.LastTime = now

		local act = entry.ActiveAction
		if not act then continue end
		-- Hitstop congela a janela da ação para o buffer não disparar cedo demais.
		if now < entry.HitstopUntil then
			act.StartTime += dt
		end
		if now - act.StartTime < act.Duration then continue end

		entry.ActiveAction = nil
		setGearTrailTokenized(entry, false)
		if character == localPlayer.Character and bufferedAction ~= nil then
			local queued = bufferedAction
			local expires = bufferedActionExpires
			bufferedAction = nil
			if now <= expires and not isHoldingBlock then
				RemotesRegistry.Get().Combat.CombatAction:FireServer(queued)
			end
		end
	end
end

updateLocalMoveSpeed = function()
	local char = localPlayer.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	local isLockedSlow = char ~= nil
		and (
			char:GetAttribute("CombatStunned") == true
			or char:GetAttribute("CombatAttacking") == true
			or char:GetAttribute("CombatBlocking") == true
		)
	if hum and hum.Health > 0 and not isLockedSlow then
		local bonus = if char then (tonumber(char:GetAttribute("CombatSpeedBonus")) or 0) else 0
		if isSprinting then
			hum.WalkSpeed = SPRINT_SPEED + bonus
		elseif isWalkingSlow then
			hum.WalkSpeed = SLOW_WALK_SPEED + bonus * 0.5
		else
			hum.WalkSpeed = WALK_SPEED + bonus
		end
	end
	VFXHelper.SetBaseFOV(if isSprinting and not isLockedSlow then 78 else 70)
end

local function ensureCrosshair(): ScreenGui
	if crosshairGui and crosshairGui.Parent then return crosshairGui end
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "CtrlLockCrosshair"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 50
	gui.Enabled = false

	local holder = Instance.new("Frame")
	holder.Name = "CenterV"
	holder.Size = UDim2.fromOffset(18, 14)
	holder.Position = UDim2.fromScale(0.5, 0.5)
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.BackgroundTransparency = 1
	holder.BorderSizePixel = 0

	local function makeArm(name: string, xOffset: number, rotDeg: number)
		local arm = Instance.new("Frame")
		arm.Name = name
		arm.Size = UDim2.fromOffset(9, 2.6)
		arm.Position = UDim2.new(0.5, xOffset, 0.5, 0)
		arm.AnchorPoint = Vector2.new(0.5, 0.5)
		arm.Rotation = rotDeg
		arm.BackgroundColor3 = Color3.new(1, 1, 1)
		arm.BorderSizePixel = 0

		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = arm

		local stroke = Instance.new("UIStroke")
		stroke.Color = Color3.fromRGB(15, 18, 26)
		stroke.Thickness = 1.3
		stroke.Parent = arm

		arm.Parent = holder
	end

	makeArm("LeftArm", -2.8, 48)
	makeArm("RightArm", 2.8, -48)

	holder.Parent = gui
	gui.Parent = playerGui
	crosshairGui = gui
	return gui
end

local function applyCtrlLockState()
	local char = localPlayer.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	if hum and hum.Health > 0 then
		hum.AutoRotate = not isCtrlLocked
		TweenService:Create(hum, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			CameraOffset = if isCtrlLocked then CTRL_LOCK_OFFSET else Vector3.zero,
		}):Play()
	end
	UserInputService.MouseBehavior = if isCtrlLocked then Enum.MouseBehavior.LockCenter else Enum.MouseBehavior.Default
	UserInputService.MouseIconEnabled = not isCtrlLocked
	local gui = ensureCrosshair()
	gui.Enabled = isCtrlLocked
end

local function onRenderStepped(dt: number)
	CombatVFXBridge.Step(dt)
	if not isCtrlLocked then return end
	if UserInputService.MouseBehavior ~= Enum.MouseBehavior.LockCenter then
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
	end
	local char = localPlayer.Character
	if not char or char:GetAttribute("CombatRagdolled") == true then return end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	if
		not hum
		or hum.Health <= 0
		or hum.PlatformStand
		or hum.Sit
		or not root
		or not root:IsA("BasePart")
		or not cam
	then
		return
	end
	local look = cam.CFrame.LookVector
	local flatLook = Vector3.new(look.X, 0, look.Z)
	if flatLook.Magnitude > 0.01 then
		local pos = root.Position
		root.CFrame = CFrame.lookAt(pos, pos + flatLook.Unit)
	end
end

local function applySafeHitstop(char: Model?, duration: number)
	if not char then return end
	local entry = rigs[char]
	if not entry or not entry.ActiveAction then return end
	entry.HitstopUntil = math.max(entry.HitstopUntil, os.clock() + duration)
end

local function cancelRigCombatAction(target: Model?)
	if not target then return end
	local tEntry = rigs[target]
	if not tEntry then return end
	tEntry.ActiveAction = nil
	tEntry.HitstopTrove:Clean()
	setGearTrailTokenized(tEntry, false)
end

local function ensureEntry(model: Model?): RigEntry?
	if not model then return nil end
	if not rigs[model] and isAliveRigModel(model) then registerCharacter(model) end
	return rigs[model]
end

local function onCombatSync(payload: unknown)
	if type(payload) ~= "table" then return end
	local data = payload :: { [string]: any }
	local ev = data.Type

	if ev == "Attack" then
		local attacker = data.Attacker :: Model?
		local entry = ensureEntry(attacker)
		if not attacker or not entry then return end

		local rawWepId = data.WeaponId or attacker:GetAttribute("EquippedGearId")
		local weaponId: string? = if type(rawWepId) == "string" and rawWepId ~= "" then rawWepId else nil
		local isArmedAttack = (weaponId ~= nil) or (attacker:GetAttribute("GearVisible") == true)
		local root = attacker:FindFirstChild("HumanoidRootPart")
		local kind = if data.Kind == "M2" then "M2" else "M1"

		entry.HitstopTrove:Clean()
		if isArmedAttack then
			local step = math.max(1, tonumber(data.Step) or 1)
			local variant = if type(data.FinisherVariant) == "string" then data.FinisherVariant else nil
			local dur = swingDuration(if kind == "M2" then M2_ACTION_DUR else M1_ACTION_DUR, tonumber(data.SwingSpeed))
			entry.ActiveAction = { StartTime = os.clock(), Duration = dur }
			entry.HitstopUntil = 0
			setGearTrailTokenized(entry, GearGripProfiles.Get(weaponId or "").UseTrail == true, dur * 0.85)
			GearVFXDirector.PlayAttackVFX(attacker, weaponId, kind, step, variant, tonumber(data.Range))
			if root and root:IsA("BasePart") then
				GearSFXProfiles.PlayAttack(weaponId, kind, step, variant, root.Position)
				CombatSFXBridge.PlayAttack(weaponId, kind, step, root.Position)
			end
		else
			entry.ActiveAction = nil
			if root and root:IsA("BasePart") then
				SoundManager.PlaySound3D(if kind == "M2" then "HeavySwing" else "DaggerSlash", root.Position, 0.14)
			end
		end

		if isLocalChar(attacker) then
			updateLocalMoveSpeed()
			task.delay(if kind == "M2" then 0.80 else 0.68, updateLocalMoveSpeed)
		end
	elseif ev == "Skill" then
		local attacker = data.Attacker :: Model?
		local entry = ensureEntry(attacker)
		if not attacker or not entry then return end

		local rawWepId = data.WeaponId or attacker:GetAttribute("EquippedGearId")
		local weaponId: string? = if type(rawWepId) == "string" and rawWepId ~= "" then rawWepId else nil
		local skillSlot = if tonumber(data.Slot) == 2 then 2 else 1
		local skillKind = tostring(data.SkillKind or "Nova")
		local rangeVal = tonumber(data.Range) or 12
		local startPos = if typeof(data.StartPos) == "Vector3" then data.StartPos :: Vector3 else nil
		local targetPos = if typeof(data.TargetPos) == "Vector3" then data.TargetPos :: Vector3 else nil
		local isArmed = (weaponId ~= nil) or (attacker:GetAttribute("GearVisible") == true)

		entry.HitstopTrove:Clean()
		if isArmed then
			entry.ActiveAction = { StartTime = os.clock(), Duration = SKILL_ACTION_DUR }
			entry.HitstopUntil = 0
			local useTrail = GearGripProfiles.Get(weaponId or "").UseTrail == true and skillKind ~= "DrinkBuff"
			setGearTrailTokenized(entry, useTrail, SKILL_ACTION_DUR * 0.88)
		end

		GearVFXDirector.PlaySkillVFX(attacker, weaponId, skillSlot, skillKind, rangeVal, startPos, targetPos)
		local root = attacker:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			GearSFXProfiles.PlaySkill(weaponId, skillKind, root.Position, skillSlot)
			CombatSFXBridge.PlaySkill(weaponId, skillSlot, skillKind, root.Position)
		end
		if isLocalChar(attacker) then
			updateLocalMoveSpeed()
			task.delay(0.75, updateLocalMoveSpeed)
			VFXHelper.PunchFOV(3.2, 0.22)
		end
	elseif ev == "Hit" then
		local attacker = data.Attacker :: Model?
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		local isFinisher = data.IsFinisher == true
		local isCrit = data.IsCrit == true
		local critReason = if type(data.CritReason) == "string" then data.CritReason else nil
		local isLocalAttacker = isLocalChar(attacker)
		local isLocalTarget = isLocalChar(target)
		local rawStop = if isCrit then 0.08 elseif isFinisher then 0.085 else 0.045
		local grantedStop = CombatVFXBridge.RequestHitStop(rawStop, isFinisher or isCrit)

		if grantedStop > 0 then applySafeHitstop(attacker, grantedStop) end
		cancelRigCombatAction(target)
		GearVFXDirector.PlayHitVFX(target, weaponId, pos or Vector3.zero, isFinisher, nil, attacker, isCrit, critReason)
		if pos then
			DamageNumberController.ShowHit(target, pos, tonumber(data.Damage) or 0, isCrit, isFinisher, false)
			GearSFXProfiles.PlayImpact(weaponId, isFinisher, nil, pos)
			CombatSFXBridge.PlayHit(weaponId, pos, isFinisher, isCrit, isLocalAttacker, isLocalTarget)
		end
		if isLocalAttacker then
			VFXHelper.PunchFOV(if isFinisher or isCrit then -3.8 else -1.6, if isFinisher then 0.22 else 0.12)
		elseif isLocalTarget then
			updateLocalMoveSpeed()
		end
	elseif ev == "WallCombo" then
		local attacker = data.Attacker :: Model?
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		local isCrit = data.IsCrit == true
		local isLocalAttacker = isLocalChar(attacker)
		local isLocalTarget = isLocalChar(target)
		cancelRigCombatAction(attacker)
		cancelRigCombatAction(target)
		if pos then
			GearVFXDirector.PlayHitVFX(target, weaponId, pos, true, "Downslam", attacker, isCrit)
			DamageNumberController.ShowHit(target, pos, tonumber(data.Damage) or 16, isCrit, true, false)
			DamageNumberController.ShowLabel(target or pos, "WALL COMBO!", Color3.fromRGB(255, 145, 65))
			GearSFXProfiles.PlayImpact(weaponId, true, "WallCombo", pos)
			CombatSFXBridge.PlayHit(weaponId, pos, true, isCrit, isLocalAttacker, isLocalTarget)
		end
		if isLocalAttacker or isLocalTarget then VFXHelper.PunchFOV(-5.0, 0.28) end
	elseif ev == "Blocked" then
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		if pos then
			VFXHelper.PlayHitSpark(pos, Color3.fromRGB(150, 215, 255))
			DamageNumberController.ShowLabel(target or pos, "BLOQUEADO", Color3.fromRGB(150, 215, 255))
			GearSFXProfiles.PlayBlock(weaponId, false, pos)
			CombatSFXBridge.PlayBlocked(pos)
		end
	elseif ev == "Parried" then
		local attacker = data.Attacker :: Model?
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		local isLocalInvolved = isLocalChar(attacker) or isLocalChar(target)
		cancelRigCombatAction(attacker)
		local grantedStop = CombatVFXBridge.RequestHitStop(0.085, true)
		if grantedStop > 0 then applySafeHitstop(target or attacker, grantedStop) end
		if pos then
			GearVFXDirector.PlayParryVFX(target, attacker, pos, weaponId)
			DamageNumberController.ShowLabel(target or pos, "PARRY!", Color3.fromRGB(90, 245, 255))
			CombatSFXBridge.PlayParry(pos, isLocalInvolved)
		end
		if isLocalInvolved then VFXHelper.PunchFOV(-4.0, 0.20) end
	elseif ev == "Dash" then
		local char = data.Character :: Model?
		if not char or not ensureEntry(char) then return end
		cancelRigCombatAction(char)
		local root = char:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then SoundManager.PlaySound3D("DashWhoosh", root.Position, 0.12) end
		if isLocalChar(char) then VFXHelper.PunchFOV(4.2, 0.22) end
	elseif ev == "Downslam" or ev == "Uppercut" then
		local pos = data.Position :: Vector3?
		local target = data.Target :: Model?
		local attacker = data.Attacker :: Model?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		local isCrit = data.IsCrit == true
		local isLocalAttacker = isLocalChar(attacker)
		local isLocalTarget = isLocalChar(target)
		local isSlam = ev == "Downslam"
		local grantedStop = CombatVFXBridge.RequestHitStop(if isSlam then 0.095 else 0.09, true)
		if grantedStop > 0 then applySafeHitstop(attacker, grantedStop) end
		cancelRigCombatAction(target)
		if pos then
			GearVFXDirector.PlayHitVFX(target, weaponId, pos, true, ev, attacker, isCrit)
			DamageNumberController.ShowHit(target, pos, tonumber(data.Damage) or 0, isCrit, true, false)
			GearSFXProfiles.PlayImpact(weaponId, true, ev, pos)
			CombatSFXBridge.PlayHit(weaponId, pos, true, isCrit, isLocalAttacker, isLocalTarget)
		end
		if isSlam and (isLocalAttacker or isLocalTarget) then
			VFXHelper.PunchFOV(-4.5, 0.24)
		elseif not isSlam and isLocalAttacker then
			VFXHelper.PunchFOV(4.0, 0.22)
		end
	elseif ev == "GuardBreak" then
		local target = data.Target :: Model?
		local attacker = data.Attacker :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		local isLocalTarget = isLocalChar(target)
		local isLocalInvolved = isLocalTarget or isLocalChar(attacker)
		if isLocalTarget and isHoldingBlock then isHoldingBlock = false end
		cancelRigCombatAction(target)
		GearVFXDirector.PlayGuardBreakVFX(target, pos or Vector3.zero, weaponId, attacker)
		if pos then
			DamageNumberController.ShowHit(target, pos, tonumber(data.Damage) or 0, false, true, true)
			GearSFXProfiles.PlayBlock(weaponId, true, pos)
			CombatSFXBridge.PlayGuardBreak(pos, isLocalInvolved)
		end
		if isLocalInvolved then VFXHelper.PunchFOV(-4.5, 0.24) end
	end
end

local function setBlockState(active: boolean)
	local char = localPlayer.Character
	local entry = if char then rigs[char] else nil
	if active then
		if not char or not entry then return end
		local hum = char:FindFirstChildOfClass("Humanoid")
		if not hum or hum.Health <= 0 then return end
		if char:GetAttribute("CombatStunned") == true or char:GetAttribute("CombatRagdolled") == true then return end
		if char:GetAttribute("CombatAttacking") == true or entry.ActiveAction ~= nil then return end
		if (tonumber(char:GetAttribute("CombatStamina")) or 100) < 6 then return end
	end
	isHoldingBlock = active
	RemotesRegistry.Get().Combat.CombatAction:FireServer({
		Action = if active then "BlockStart" else "BlockEnd",
	})
	updateLocalMoveSpeed()
end

local function performLocalDash()
	local char = localPlayer.Character
	if not char or isHoldingBlock then return end
	local isRagdolled = char:GetAttribute("CombatRagdolled") == true
	if not isRagdolled and char:GetAttribute("CombatStunned") == true then return end
	local root = char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	if not root or not root:IsA("BasePart") then return end

	local look = if cam then cam.CFrame.LookVector else root.CFrame.LookVector
	local flatLook = Vector3.new(look.X, 0, look.Z)
	if flatLook.Magnitude < 0.01 then
		flatLook = Vector3.new(0, 0, -1)
	else
		flatLook = flatLook.Unit
	end
	local flatRight = Vector3.new(-flatLook.Z, 0, flatLook.X)

	local dashDir = "Front"
	local worldDir = flatLook
	local speed = 72
	local duration = 0.24

	local hasKeyInput = UserInputService:IsKeyDown(Enum.KeyCode.W)
		or UserInputService:IsKeyDown(Enum.KeyCode.A)
		or UserInputService:IsKeyDown(Enum.KeyCode.D)
		or UserInputService:IsKeyDown(Enum.KeyCode.S)

	if UserInputService:IsKeyDown(Enum.KeyCode.A) then
		dashDir = "Left"
		worldDir = -flatRight
		speed = 68
		duration = 0.20
	elseif UserInputService:IsKeyDown(Enum.KeyCode.D) then
		dashDir = "Right"
		worldDir = flatRight
		speed = 68
		duration = 0.20
	elseif UserInputService:IsKeyDown(Enum.KeyCode.S) then
		dashDir = "Back"
		worldDir = -flatLook
		speed = 64
		duration = 0.20
	elseif not hasKeyInput then
		-- Mobile / joystick: usa Humanoid.MoveDirection quando não há tecla WASD pressionada
		local hum = char:FindFirstChildOfClass("Humanoid")
		if hum and hum.MoveDirection.Magnitude > 0.15 then
			local moveFlat = Vector3.new(hum.MoveDirection.X, 0, hum.MoveDirection.Z)
			if moveFlat.Magnitude > 0.15 then
				local moveUnit = moveFlat.Unit
				local fwd = moveUnit:Dot(flatLook)
				local side = moveUnit:Dot(flatRight)
				if math.abs(side) > math.abs(fwd) then
					if side < 0 then
						dashDir = "Left"
						worldDir = -flatRight
					else
						dashDir = "Right"
						worldDir = flatRight
					end
					speed = 68
					duration = 0.20
				elseif fwd < -0.25 then
					dashDir = "Back"
					worldDir = -flatLook
					speed = 64
					duration = 0.20
				end
			end
		end
	end

	if isRagdolled then
		local evEnd = tonumber(char:GetAttribute("EvasiveCdEnd")) or 0
		if workspace:GetServerTimeNow() < evEnd then return end
	else
		local now = os.clock()
		if dashDir == "Left" or dashDir == "Right" then
			if now - lastSideDashTime < 1.8 then return end
			lastSideDashTime = now
		else
			if now - lastFrontDashTime < 3.6 then return end
			lastFrontDashTime = now
		end
	end

	local att = Instance.new("Attachment")
	att.Name = "LocalDashAtt"
	att.Parent = root

	local lv = Instance.new("LinearVelocity")
	lv.Attachment0 = att
	lv.MaxForce = 54000
	lv.VectorVelocity = worldDir * speed
	lv.Parent = root

	task.delay(duration, function()
		if lv.Parent then lv:Destroy() end
		if att.Parent then att:Destroy() end
	end)

	RemotesRegistry.Get().Combat.CombatAction:FireServer({
		Action = "Dash",
		DashDir = dashDir,
		DashStyle = "Battle",
	})
end

local function isNearProximityPrompt(): boolean
	local char = localPlayer.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") else nil
	if not root or not root:IsA("BasePart") then return false end
	local pos = root.Position
	for _, desc in ipairs(workspace:GetDescendants()) do
		if desc:IsA("ProximityPrompt") and desc.Enabled then
			local p = desc.Parent
			local worldPos: Vector3? = if p and p:IsA("BasePart")
				then p.Position
				elseif p and p:IsA("Attachment") then p.WorldPosition
				else nil
			if worldPos and (worldPos - pos).Magnitude <= (desc.MaxActivationDistance + 1.5) then return true end
		end
	end
	return false
end

local function triggerM1()
	local char = localPlayer.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	dispatchOrBufferGearAction(
		"M1",
		UserInputService:IsKeyDown(Enum.KeyCode.Space),
		hum ~= nil and hum.FloorMaterial == Enum.Material.Air
	)
end

function LocomotionController.TriggerAttack()
	if not started or isHoldingBlock or not ZoneController.IsInBattleZone() then return end
	triggerM1()
end

function LocomotionController.TriggerHeavy()
	if not started or isHoldingBlock or not ZoneController.IsInBattleZone() then return end
	dispatchOrBufferGearAction("M2", nil, nil)
end

function LocomotionController.TriggerDash()
	if not started or not ZoneController.IsInBattleZone() then return end
	performLocalDash()
end

function LocomotionController.SetBlocking(active: boolean)
	if not started then return end
	if active and not ZoneController.IsInBattleZone() then return end
	setBlockState(active)
end

function LocomotionController.ToggleShiftLock(): boolean
	if not started then return false end
	isCtrlLocked = not isCtrlLocked
	applyCtrlLockState()
	return isCtrlLocked
end

function LocomotionController.IsShiftLocked(): boolean
	return isCtrlLocked
end

function LocomotionController.ToggleSprint(): boolean
	if not started then return false end
	isSprinting = not isSprinting
	updateLocalMoveSpeed()
	return isSprinting
end

function LocomotionController.SetSprinting(active: boolean)
	if not started then return end
	isSprinting = active
	updateLocalMoveSpeed()
end

function LocomotionController.IsSprinting(): boolean
	return isSprinting
end

function LocomotionController.Init()
	if started then return end
	started = true

	local remotes = RemotesRegistry.Get()
	remotes.Combat.CombatSync.OnClientEvent:Connect(onCombatSync)

	UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
		if gameProcessed then return end
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			if ZoneController.IsInBattleZone() and not isHoldingBlock then triggerM1() end
		elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
			if ZoneController.IsInBattleZone() and not isHoldingBlock then
				dispatchOrBufferGearAction("M2", nil, nil)
			end
		elseif input.KeyCode == Enum.KeyCode.E then
			local char = localPlayer.Character
			if
				ZoneController.IsInBattleZone()
				and char
				and char:GetAttribute("GearVisible") == true
				and not isHoldingBlock
				and not isNearProximityPrompt()
			then
				dispatchOrBufferGearAction("Skill1", nil, nil)
			end
		elseif input.KeyCode == Enum.KeyCode.R then
			local char = localPlayer.Character
			if
				ZoneController.IsInBattleZone()
				and char
				and char:GetAttribute("GearVisible") == true
				and not isHoldingBlock
			then
				dispatchOrBufferGearAction("Skill2", nil, nil)
			end
		elseif input.KeyCode == Enum.KeyCode.Q then
			if ZoneController.IsInBattleZone() then performLocalDash() end
		elseif input.KeyCode == Enum.KeyCode.F then
			if ZoneController.IsInBattleZone() then setBlockState(true) end
		elseif input.KeyCode == Enum.KeyCode.LeftShift or input.KeyCode == Enum.KeyCode.RightShift then
			isSprinting = true
			updateLocalMoveSpeed()
		elseif input.KeyCode == Enum.KeyCode.LeftControl or input.KeyCode == Enum.KeyCode.RightControl then
			isCtrlLocked = not isCtrlLocked
			applyCtrlLockState()
		elseif input.KeyCode == Enum.KeyCode.LeftAlt then
			isWalkingSlow = not isWalkingSlow
			updateLocalMoveSpeed()
		end
	end)

	UserInputService.InputEnded:Connect(function(input: InputObject, _gameProcessed: boolean)
		if input.KeyCode == Enum.KeyCode.LeftShift or input.KeyCode == Enum.KeyCode.RightShift then
			isSprinting = false
			updateLocalMoveSpeed()
		elseif input.KeyCode == Enum.KeyCode.F then
			setBlockState(false)
		end
	end)

	UserInputService.WindowFocusReleased:Connect(function()
		if isSprinting then
			isSprinting = false
			updateLocalMoveSpeed()
		end
		if isHoldingBlock then setBlockState(false) end
	end)

	localPlayer.CharacterAdded:Connect(function(char: Model)
		isWalkingSlow = false
		isSprinting = false
		isHoldingBlock = false
		task.defer(function()
			registerCharacter(char)
			updateLocalMoveSpeed()
			applyCtrlLockState()
		end)
		BoomboxUI.BindCharacter(char)
	end)

	if localPlayer.Character then
		registerCharacter(localPlayer.Character)
		updateLocalMoveSpeed()
		applyCtrlLockState()
		BoomboxUI.BindCharacter(localPlayer.Character)
	end

	RunService.Stepped:Connect(onStepped)
	RunService.RenderStepped:Connect(onRenderStepped)
end

return LocomotionController
