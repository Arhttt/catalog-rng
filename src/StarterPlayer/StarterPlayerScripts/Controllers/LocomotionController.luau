--!strict
-- LocomotionController.luau
-- Reproduz no Roblox Studio (R6) as animações aprovadas no Blender (r6_locomotion.blend):
--   • Run_Loop    (18f @ 30fps = 0.60s) — Corrida explosiva estilo Battlegrounds
--   • Walk_Loop   (32f @ 30fps = 1.07s) — Caminhada confiante (Alt esquerdo ou velocidade baixa)
--   • Idle_Breath (48f @ 30fps = 1.60s) — Respiração base
-- Usa conjugação matemática exata (C0.Rotation:Inverse() * R * C0.Rotation) e blend suave.

local Debris = game:GetService("Debris")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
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
local GearAnimRegistry = require(Utility:WaitForChild("GearAnimRegistry"))
local GearVFXDirector = require(Utility:WaitForChild("GearVFXDirector"))
local GearSFXProfiles = require(Utility:WaitForChild("GearSFXProfiles"))

local LocomotionController = {}

type JointSample = {
	Rot: CFrame,
	Pos: Vector3?,
}

type PoseMap = {
	RootPos: Vector3,
	Torso: CFrame,
	Head: JointSample,
	RightLeg: JointSample,
	LeftLeg: JointSample,
	RightArm: JointSample,
	LeftArm: JointSample,
}

type ArmedActionState = {
	Kind: string,
	WeaponId: string?,
	Family: string,
	Step: number,
	Variant: string?,
	SkillKind: string?,
	SkillSlot: number?,
	StartTime: number,
	Duration: number,
	SwingSpeed: number,
}

type RigEntry = {
	Character: Model,
	Humanoid: Humanoid,
	RootPart: BasePart,
	Torso: BasePart,
	RootJoint: Motor6D?,
	Motors: { [string]: Motor6D },
	RigTrove: any,
	HitstopTrove: any,
	TrailToken: number,
	NominalTrackSpeed: number,
	LastGearId: string,
	EquipAnimStart: number,
	EquipAnimDur: number,
	BlockedHitEnd: number,
	ActiveAction: ArmedActionState?,
	Phase: number,
	LastTime: number,
	BlendWeight: number,
	CurrentTransforms: { [string]: CFrame },
	RunTrack: AnimationTrack?,
	JumpTrack: AnimationTrack?,
	FallTrack: AnimationTrack?,
	PunchTracks: { AnimationTrack },
	M2Track: AnimationTrack?,
	UptiltTrack: AnimationTrack?,
	DownsmashTrack: AnimationTrack?,
	WallComboTrack: AnimationTrack?,
	KnockbackTrack: AnimationTrack?,
	HurtTracks: { AnimationTrack },
	BlockTrack: AnimationTrack?,
	BlockedHitTrack: AnimationTrack?,
	CombatIdleTrack: AnimationTrack?,
	DashFrontTrack: AnimationTrack?,
	DashBackTrack: AnimationTrack?,
	DashLeftTrack: AnimationTrack?,
	DashRightTrack: AnimationTrack?,
	BattleDashFrontTrack: AnimationTrack?,
	BattleDashBackTrack: AnimationTrack?,
	BattleDashLeftTrack: AnimationTrack?,
	BattleDashRightTrack: AnimationTrack?,
	BattleIdleTrack: AnimationTrack?,
	BattleWalkTrack: AnimationTrack?,
	ActiveDashTrack: AnimationTrack?,
	ActivePunchTrack: AnimationTrack?,
	ActiveHurtTrack: AnimationTrack?,
	CombatStanceEnd: number,
	ArmedActionKind: string?,
	ArmedActionStep: number,
	ArmedActionVariant: string?,
	ArmedSkillKind: string?,
	ArmedActionStart: number,
	ArmedActionDur: number,
	ArmedActionHitstopUntil: number,
	WasUsingAnimTrack: boolean,
	WasInAir: boolean,
	ActiveAirTrack: AnimationTrack?,
}

local TRACKED_MOTORS = {
	"RootJoint",
	"Root Hip",
	"Neck",
	"Right Shoulder",
	"Left Shoulder",
	"Right Hip",
	"Left Hip",
	"RightGearGrip",
	"LeftGearGrip",
}

local RUN_CYCLE_SECONDS = 18 / 30 -- 0.60s (18f @ 30fps)
local WALK_CYCLE_SECONDS = 32 / 30 -- 1.067s (32f @ 30fps)
local IDLE_CYCLE_SECONDS = 48 / 30 -- 1.60s (48f @ 30fps)

local WALK_SPEED = 14
local SPRINT_SPEED = 24
local SLOW_WALK_SPEED = 9.5
local CTRL_LOCK_OFFSET = Vector3.new(1.75, 0, 0)
-- Se publicar as animações no Roblox para servidores públicos, cole os "rbxassetid://ID" abaixo:
local RUN_ANIMATION_ID = ""
local JUMP_ANIMATION_ID = ""
local FALL_ANIMATION_ID = ""

local localPlayer = Players.LocalPlayer
local rigs: { [Model]: RigEntry } = {}
local started = false
local isWalkingSlow = false
local isSprinting = false
local isCtrlLocked = false
local crosshairGui: ScreenGui? = nil
local resolvedRunAnimId: string? = nil
local resolvedJumpAnimId: string? = nil
local resolvedFallAnimId: string? = nil
local resolvedPunchIds: { string } = {}
local resolvedM2Id: string? = nil
local resolvedUptiltId: string? = nil
local resolvedDownsmashId: string? = nil
local resolvedWallComboId: string? = nil
local resolvedKnockbackId: string? = nil
local resolvedHurtIds: { string } = {}
local resolvedBlockId: string? = nil
local resolvedBlockedHitId: string? = nil
local resolvedCombatIdleId: string? = nil
local resolvedDashFrontId: string? = nil
local resolvedDashBackId: string? = nil
local resolvedDashLeftId: string? = nil
local resolvedDashRightId: string? = nil
local resolvedBattleDashFrontId: string? = nil
local resolvedBattleDashBackId: string? = nil
local resolvedBattleDashLeftId: string? = nil
local resolvedBattleDashRightId: string? = nil
local resolvedBattleIdleId: string? = nil
local resolvedBattleWalkId: string? = nil
local lastFrontDashTime = 0
local lastSideDashTime = 0
local isHoldingBlock = false
-- Padrão definitivo: 2 = Full BATTLECOMBATR6 (TSB)
local battleMode = 2

-- Converte ângulos do Blender (Frente=-Y, Cima=+Z, Esq=+X) para o espaço limpo do personagem no Roblox (+X Dir, +Y Cima, -Z Frente)
local function fromBlenderEuler(pitchX: number, rollY: number, yawZ: number): CFrame
	return CFrame.fromEulerAnglesYXZ(-math.rad(pitchX), math.rad(yawZ), math.rad(rollY))
end

local function toMotorSpace(motor: Motor6D, charRot: CFrame): CFrame
	local c0Rot = motor.C0.Rotation
	return c0Rot:Inverse() * charRot * c0Rot
end

-- Converte deslocamento do Blender (+X Esq, +Y Trás, +Z Cima) para Roblox (+X Dir, +Y Cima, +Z Trás)
local function fromBlenderPos(bx: number, by: number, bz: number): Vector3
	return Vector3.new(-bx, bz, by)
end

local function evalRunPose(phase: number): PoseMap
	local s = math.sin(phase)
	local c = math.cos(phase)
	local s2 = math.sin(2.0 * phase)
	local c2 = math.cos(2.0 * phase)

	local stride = s + 0.18 * math.sin(3.0 * phase)
	local rDrive = stride + 0.10 * s2
	local lDrive = -stride - 0.10 * s2

	local bobZ = 0.11 + 0.23 * (-c2) - 0.05 * s2
	local surgeY = -0.14 * (-c2)
	local swayX = -0.13 * s

	-- Truque TSB de Quadril (simula dobra de joelho levantando a perna na passagem)
	local rKneeTuck = math.max(0.0, c) ^ 1.3
	local lKneeTuck = math.max(0.0, -c) ^ 1.3
	local rLegPos = fromBlenderPos(0.04 * rKneeTuck, -0.18 * rKneeTuck + 0.08 * math.max(0.0, -s), 0.30 * rKneeTuck - 0.05 * math.max(0.0, -s))
	local lLegPos = fromBlenderPos(-0.04 * lKneeTuck, -0.18 * lKneeTuck + 0.08 * math.max(0.0, s), 0.30 * lKneeTuck - 0.05 * math.max(0.0, s))

	local rLegPitch = -66.0 * rDrive + 5.0
	local lLegPitch = -66.0 * lDrive + 5.0
	local rLegRoll = 4.5 + 3.5 * c
	local lLegRoll = -4.5 + 3.5 * c
	local rLegYaw = -6.0 * rKneeTuck
	local lLegYaw = 6.0 * lKneeTuck

	-- Truque TSB de Ombros (protração/retração acompanhando a torção do tronco)
	local rArmFwd = math.max(0.0, -s)
	local rArmBwd = math.max(0.0, s)
	local lArmFwd = math.max(0.0, s)
	local lArmBwd = math.max(0.0, -s)

	local rArmPos = fromBlenderPos(0.11 * rArmFwd - 0.04 * rArmBwd, -0.22 * rArmFwd + 0.16 * rArmBwd, 0.13 * rArmFwd - 0.06 * rArmBwd)
	local lArmPos = fromBlenderPos(-0.11 * lArmFwd + 0.04 * lArmBwd, -0.22 * lArmFwd + 0.16 * lArmBwd, 0.13 * lArmFwd - 0.06 * lArmBwd)

	local rArmPitch = 70.0 * stride + 6.0
	local lArmPitch = -70.0 * stride + 6.0
	local rArmRoll = 13.0 + 5.0 * rArmFwd - 3.0 * rArmBwd
	local lArmRoll = -13.0 - 5.0 * lArmFwd + 3.0 * lArmBwd
	local rArmYaw = -20.0 * rArmFwd + 8.0 * rArmBwd
	local lArmYaw = 20.0 * lArmFwd - 8.0 * lArmBwd

	local torsoPitch = 30.0 + 4.5 * (-c2)
	local torsoYaw = -22.0 * s
	local torsoRoll = 8.5 * s

	local headLag = math.cos(2.0 * (phase - 0.45))
	local headPitch = -24.0 - 3.5 * (-headLag)
	local headYaw = 16.0 * s
	local headRoll = -5.5 * s
	local headPos = fromBlenderPos(0.0, -0.08, -0.03 + 0.04 * (-headLag))

	return {
		RootPos = fromBlenderPos(swayX, surgeY, bobZ),
		Torso = fromBlenderEuler(torsoPitch, torsoRoll, torsoYaw),
		Head = { Rot = fromBlenderEuler(headPitch, headRoll, headYaw), Pos = headPos },
		RightLeg = { Rot = fromBlenderEuler(rLegPitch, rLegRoll, rLegYaw), Pos = rLegPos },
		LeftLeg = { Rot = fromBlenderEuler(lLegPitch, lLegRoll, lLegYaw), Pos = lLegPos },
		RightArm = { Rot = fromBlenderEuler(rArmPitch, rArmRoll, rArmYaw), Pos = rArmPos },
		LeftArm = { Rot = fromBlenderEuler(lArmPitch, lArmRoll, lArmYaw), Pos = lArmPos },
	}
end

local function evalWalkPose(phase: number): PoseMap
	local s = math.sin(phase)
	local c = math.cos(phase)
	local c2 = math.cos(2.0 * phase)

	local bobZ = 0.02 + 0.08 * (-c2)
	local swayX = -0.08 * s

	local rTuck = math.max(0.0, c) ^ 1.4
	local lTuck = math.max(0.0, -c) ^ 1.4

	local rLegPitch = -30.0 * s + 1.5
	local lLegPitch = 30.0 * s + 1.5

	local rArmPitch = 24.0 * s + 2.0
	local lArmPitch = -24.0 * s + 2.0
	local rArmRoll = 5.5 + 1.5 * (-s)
	local lArmRoll = -5.5 - 1.5 * s

	local torsoPitch = 5.5 + 1.2 * (-c2)
	local torsoYaw = -8.0 * s
	local torsoRoll = 3.2 * s

	local headPitch = -3.5 - 0.8 * (-c2)
	local headYaw = 5.5 * s
	local headRoll = -2.0 * s

	return {
		RootPos = fromBlenderPos(swayX, 0, bobZ),
		Torso = fromBlenderEuler(torsoPitch, torsoRoll, torsoYaw),
		Head = { Rot = fromBlenderEuler(headPitch, headRoll, headYaw) },
		RightLeg = { Rot = fromBlenderEuler(rLegPitch, 1.5, 0), Pos = fromBlenderPos(0, -0.07 * rTuck, 0.12 * rTuck) },
		LeftLeg = { Rot = fromBlenderEuler(lLegPitch, -1.5, 0), Pos = fromBlenderPos(0, -0.07 * lTuck, 0.12 * lTuck) },
		RightArm = { Rot = fromBlenderEuler(rArmPitch, rArmRoll, -5.0 * math.max(0.0, -s)), Pos = fromBlenderPos(0.03 * math.max(0.0, -s), -0.07 * math.max(0.0, -s) + 0.05 * math.max(0.0, s), 0.04 * math.max(0.0, -s)) },
		LeftArm = { Rot = fromBlenderEuler(lArmPitch, lArmRoll, 5.0 * math.max(0.0, s)), Pos = fromBlenderPos(-0.03 * math.max(0.0, s), -0.07 * math.max(0.0, s) + 0.05 * math.max(0.0, -s), 0.04 * math.max(0.0, s)) },
	}
end

local function evalIdlePose(phase: number): PoseMap
	local s = math.sin(phase)
	local c = math.cos(phase)

	return {
		RootPos = Vector3.new(0, 0.03 * s, 0),
		Torso = fromBlenderEuler(2.5 + 1.2 * s, 0.8 * c, -6.0 + 1.0 * c),
		Head = { Rot = fromBlenderEuler(-1.5 - 0.8 * s, -0.5 * c, 6.0 - 0.8 * c) },
		RightLeg = { Rot = fromBlenderEuler(4.0, 3.0, -4.0) },
		LeftLeg = { Rot = fromBlenderEuler(-4.0, -3.0, 4.0) },
		RightArm = { Rot = fromBlenderEuler(-4.0 + 2.5 * s, 7.0 + 1.5 * s, -4.0) },
		LeftArm = { Rot = fromBlenderEuler(3.0 - 2.5 * s, -7.0 - 1.5 * s, 4.0) },
	}
end

local function evalAirPose(velY: number): PoseMap
	local rising = velY > 2.0
	local torsoPitch = if rising then 14.0 else 22.0
	local rLegPitch = if rising then -32.0 else -18.0
	local lLegPitch = if rising then 22.0 else 28.0
	local armPitch = if rising then -42.0 else -75.0
	return {
		RootPos = Vector3.zero,
		Torso = fromBlenderEuler(torsoPitch, 0, -6.0),
		Head = { Rot = fromBlenderEuler(-torsoPitch * 0.65, 0, 6.0) },
		RightLeg = { Rot = fromBlenderEuler(rLegPitch, 4.0, 0), Pos = if rising then fromBlenderPos(0, -0.10, 0.20) else nil },
		LeftLeg = { Rot = fromBlenderEuler(lLegPitch, -4.0, 0) },
		RightArm = { Rot = fromBlenderEuler(armPitch, 18.0, -8.0) },
		LeftArm = { Rot = fromBlenderEuler(armPitch * 0.85, -18.0, 8.0) },
	}
end

local function scanR6Motors(character: Model, root: BasePart, torso: BasePart): ({ [string]: Motor6D }, Motor6D?)
	local map: { [string]: Motor6D } = {}
	local rootJoint: Motor6D? = nil
	for _, desc in ipairs(character:GetDescendants()) do
		if desc:IsA("Motor6D") then
			if (desc.Part0 == root and desc.Part1 == torso) or desc.Name == "RootJoint" or desc.Name == "Root Hip" then
				rootJoint = desc
				map.RootJoint = desc
			elseif table.find(TRACKED_MOTORS, desc.Name) then
				map[desc.Name] = desc
			end
		end
	end
	return map, rootJoint
end

local function resolveRunAnimId(): string?
	if resolvedRunAnimId then return resolvedRunAnimId end
	if RUN_ANIMATION_ID ~= "" then
		resolvedRunAnimId = RUN_ANIMATION_ID
		return resolvedRunAnimId
	end
	local folder = ReplicatedStorage:FindFirstChild("BestRunAnimationsR6")
	local kfs = if folder then folder:FindFirstChild("Run3") else nil
	if kfs and kfs:IsA("KeyframeSequence") then
		local ok, hashId = pcall(function()
			return KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)
		end)
		if ok and type(hashId) == "string" and hashId ~= "" then
			resolvedRunAnimId = hashId
			return resolvedRunAnimId
		end
	end
	return nil
end

local function loadRunTrackForHumanoid(hum: Humanoid): AnimationTrack?
	local animId = resolveRunAnimId()
	if not animId then return nil end
	local animator = hum:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = hum
	end
	local anim = Instance.new("Animation")
	anim.Name = "Run3"
	anim.AnimationId = animId
	local ok, track = pcall(function()
		return (animator :: Animator):LoadAnimation(anim)
	end)
	anim:Destroy()
	if ok and track then
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = true
		return track
	end
	return nil
end

local function registerKfs(folder: Instance?, name: string): string?
	local kfs = if folder then folder:FindFirstChild(name) else nil
	if kfs and kfs:IsA("KeyframeSequence") then
		local ok, hashId = pcall(function()
			return KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)
		end)
		if ok and type(hashId) == "string" and hashId ~= "" then
			return hashId
		end
	end
	return nil
end

local function loadTrackFromId(animator: Animator, name: string, animId: string?, looped: boolean): AnimationTrack?
	if not animId or animId == "" then return nil end
	local anim = Instance.new("Animation")
	anim.Name = name
	anim.AnimationId = animId
	local ok, track = pcall(function()
		return animator:LoadAnimation(anim)
	end)
	anim:Destroy()
	if ok and track then
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = looped
		return track
	end
	return nil
end

local function resolveJumpAnimIds()
	if not resolvedJumpAnimId then
		if JUMP_ANIMATION_ID ~= "" then
			resolvedJumpAnimId = JUMP_ANIMATION_ID
		else
			resolvedJumpAnimId = registerKfs(ReplicatedStorage:FindFirstChild("JumpAnimTest"), "Pack2_Jump")
		end
	end
	if not resolvedFallAnimId then
		if FALL_ANIMATION_ID ~= "" then
			resolvedFallAnimId = FALL_ANIMATION_ID
		else
			resolvedFallAnimId = registerKfs(ReplicatedStorage:FindFirstChild("JumpAnimTest"), "Pack2_Fall")
		end
	end
end

local function loadJumpTracksForHumanoid(hum: Humanoid): (AnimationTrack?, AnimationTrack?)
	resolveJumpAnimIds()
	local animator = hum:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = hum
	end
	local animObj = animator :: Animator
	return loadTrackFromId(animObj, "Jump", resolvedJumpAnimId, false),
		loadTrackFromId(animObj, "Fall", resolvedFallAnimId, true)
end

local function resolveCombatTestIds()
	if #resolvedPunchIds > 0 or resolvedBlockId or resolvedM2Id then return end
	local bFolder = ReplicatedStorage:FindFirstChild("BattleCombatR6Anims")
	local oldFolder = ReplicatedStorage:FindFirstChild("CombatAnimTest")

	if bFolder then
		for _, n in ipairs({ "LMB1", "LMB2", "LMB3", "LMB4" }) do
			local id = registerKfs(bFolder, n)
			if id then table.insert(resolvedPunchIds, id) end
		end
		resolvedM2Id = registerKfs(bFolder, "DashAttack") or registerKfs(oldFolder, "M2")
		resolvedUptiltId = registerKfs(bFolder, "Uptilt")
		resolvedDownsmashId = registerKfs(bFolder, "Downsmash")
		resolvedWallComboId = registerKfs(bFolder, "WallCombo_Barrage")
		resolvedKnockbackId = registerKfs(bFolder, "Knockback")
		for _, n in ipairs({ "Hurt1", "Hurt2", "Hurt3" }) do
			local id = registerKfs(bFolder, n)
			if id then table.insert(resolvedHurtIds, id) end
		end
		resolvedBlockId = registerKfs(bFolder, "Blocking") or registerKfs(oldFolder, "Block")
		resolvedBlockedHitId = registerKfs(bFolder, "BlockHit") or registerKfs(oldFolder, "BlockedHit")
		resolvedCombatIdleId = registerKfs(bFolder, "Idle1") or registerKfs(oldFolder, "CombatIdle")
		resolvedBattleDashFrontId = registerKfs(bFolder, "FrontDash")
		resolvedBattleDashBackId = registerKfs(bFolder, "BackDash")
		resolvedBattleDashLeftId = registerKfs(bFolder, "LeftDash")
		resolvedBattleDashRightId = registerKfs(bFolder, "RightDash")
		resolvedBattleIdleId = registerKfs(bFolder, "Idle1")
		resolvedBattleWalkId = registerKfs(bFolder, "Walk")
	elseif oldFolder then
		for _, n in ipairs({ "Hit3", "Hit1", "Hit4", "Hit5" }) do
			local id = registerKfs(oldFolder, n)
			if id then table.insert(resolvedPunchIds, id) end
		end
		resolvedM2Id = registerKfs(oldFolder, "M2")
		resolvedBlockId = registerKfs(oldFolder, "Block")
		resolvedBlockedHitId = registerKfs(oldFolder, "BlockedHit")
		resolvedCombatIdleId = registerKfs(oldFolder, "CombatIdle")
	end
end

local function loadCombatTestTracks(hum: Humanoid)
	resolveCombatTestIds()
	local punches: { AnimationTrack } = {}
	local hurts: { AnimationTrack } = {}
	local animator = hum:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = hum
	end
	local animObj = animator :: Animator
	for i, id in ipairs(resolvedPunchIds) do
		local t = loadTrackFromId(animObj, "LMB" .. tostring(i), id, false)
		if t then
			t.Priority = Enum.AnimationPriority.Action3
			table.insert(punches, t)
		end
	end
	for i, id in ipairs(resolvedHurtIds) do
		local t = loadTrackFromId(animObj, "Hurt" .. tostring(i), id, false)
		if t then
			t.Priority = Enum.AnimationPriority.Action3
			table.insert(hurts, t)
		end
	end
	local m2Track = loadTrackFromId(animObj, "M2", resolvedM2Id, false)
	if m2Track then m2Track.Priority = Enum.AnimationPriority.Action3 end
	local uptiltTrack = loadTrackFromId(animObj, "Uptilt", resolvedUptiltId, false)
	if uptiltTrack then uptiltTrack.Priority = Enum.AnimationPriority.Action4 end
	local downsmashTrack = loadTrackFromId(animObj, "Downsmash", resolvedDownsmashId, false)
	if downsmashTrack then downsmashTrack.Priority = Enum.AnimationPriority.Action4 end
	local wallComboTrack = loadTrackFromId(animObj, "WallCombo", resolvedWallComboId, false)
	if wallComboTrack then wallComboTrack.Priority = Enum.AnimationPriority.Action4 end
	local knockbackTrack = loadTrackFromId(animObj, "Knockback", resolvedKnockbackId, false)
	if knockbackTrack then knockbackTrack.Priority = Enum.AnimationPriority.Action4 end
	local blockTrack = loadTrackFromId(animObj, "Block", resolvedBlockId, true)
	if blockTrack then blockTrack.Priority = Enum.AnimationPriority.Action3 end
	local blockedHitTrack = loadTrackFromId(animObj, "BlockedHit", resolvedBlockedHitId, false)
	if blockedHitTrack then blockedHitTrack.Priority = Enum.AnimationPriority.Action4 end
	local combatIdleTrack = loadTrackFromId(animObj, "CombatIdle", resolvedCombatIdleId, true)
	if combatIdleTrack then combatIdleTrack.Priority = Enum.AnimationPriority.Action end
	local bDashF = loadTrackFromId(animObj, "BattleDashFront", resolvedBattleDashFrontId, false)
	local bDashB = loadTrackFromId(animObj, "BattleDashBack", resolvedBattleDashBackId, false)
	local bDashL = loadTrackFromId(animObj, "BattleDashLeft", resolvedBattleDashLeftId, false)
	local bDashR = loadTrackFromId(animObj, "BattleDashRight", resolvedBattleDashRightId, false)
	for _, t in ipairs({ bDashF, bDashB, bDashL, bDashR }) do
		if t then t.Priority = Enum.AnimationPriority.Action4 end
	end
	local bIdle = loadTrackFromId(animObj, "BattleIdle", resolvedBattleIdleId, true)
	if bIdle then bIdle.Priority = Enum.AnimationPriority.Idle end
	local bWalk = loadTrackFromId(animObj, "BattleWalk", resolvedBattleWalkId, true)
	if bWalk then bWalk.Priority = Enum.AnimationPriority.Movement end
	return {
		Punches = punches,
		M2 = m2Track,
		Uptilt = uptiltTrack,
		Downsmash = downsmashTrack,
		WallCombo = wallComboTrack,
		Knockback = knockbackTrack,
		Hurts = hurts,
		Block = blockTrack,
		BlockedHit = blockedHitTrack,
		CombatIdle = combatIdleTrack,
		BattleDashFront = bDashF,
		BattleDashBack = bDashB,
		BattleDashLeft = bDashL,
		BattleDashRight = bDashR,
		BattleIdle = bIdle,
		BattleWalk = bWalk,
	}
end

local R6_ROOT_C0 = CFrame.Angles(-math.pi / 2, 0, math.pi)

-- Cria variante direcional do rolamento Pack 4 conjugando o eixo de giro do Torso em torno de +Y:
-- yaw = +pi/2 -> rola p/ esquerda | yaw = -pi/2 -> rola p/ direita | yaw = pi -> rola p/ trás
local function buildDirectionalRollKfs(sourceKfs: KeyframeSequence, yawAngle: number): KeyframeSequence
	local clone = sourceKfs:Clone()
	clone.Loop = false
	clone.Priority = Enum.AnimationPriority.Action4
	local yRot = CFrame.Angles(0, yawAngle, 0)
	local yRotInv = yRot:Inverse()
	local c0Inv = R6_ROOT_C0:Inverse()

	for _, kf in ipairs(clone:GetKeyframes()) do
		local torsoPose = kf:FindFirstChild("Torso", true)
		if torsoPose and torsoPose:IsA("Pose") then
			local mCF = torsoPose.CFrame
			local charRot = R6_ROOT_C0 * mCF.Rotation * c0Inv
			local charPos = R6_ROOT_C0:VectorToWorldSpace(mCF.Position)

			local newCharRot = yRot * charRot * yRotInv
			local newCharPos = yRot:VectorToWorldSpace(charPos)

			local newMotorRot = c0Inv * newCharRot * R6_ROOT_C0
			local newMotorPos = c0Inv:VectorToWorldSpace(newCharPos)
			torsoPose.CFrame = CFrame.new(newMotorPos) * newMotorRot
		end
	end
	return clone
end

local function registerKfsInstance(kfs: KeyframeSequence): string?
	local ok, hashId = pcall(function()
		return KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)
	end)
	if ok and type(hashId) == "string" and hashId ~= "" then
		return hashId
	end
	return nil
end

local function resolveDashAnimIds()
	if resolvedDashFrontId then return end
	local folder = ReplicatedStorage:FindFirstChild("DashAnimsR6")
	local src = if folder then folder:FindFirstChild("Pack4_Front") else nil
	if not src or not src:IsA("KeyframeSequence") then return end

	resolvedDashFrontId = registerKfsInstance(src)
	local backKfs = buildDirectionalRollKfs(src, math.pi)
	local leftKfs = buildDirectionalRollKfs(src, math.pi / 2)
	local rightKfs = buildDirectionalRollKfs(src, -math.pi / 2)
	resolvedDashBackId = registerKfsInstance(backKfs)
	resolvedDashLeftId = registerKfsInstance(leftKfs)
	resolvedDashRightId = registerKfsInstance(rightKfs)
	backKfs:Destroy()
	leftKfs:Destroy()
	rightKfs:Destroy()
end

local function loadDashTracks(hum: Humanoid): (AnimationTrack?, AnimationTrack?, AnimationTrack?, AnimationTrack?)
	resolveDashAnimIds()
	local animator = hum:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = hum
	end
	local animObj = animator :: Animator
	local ft = loadTrackFromId(animObj, "DashFront", resolvedDashFrontId, false)
	local bt = loadTrackFromId(animObj, "DashBack", resolvedDashBackId, false)
	local lt = loadTrackFromId(animObj, "DashLeft", resolvedDashLeftId, false)
	local rt = loadTrackFromId(animObj, "DashRight", resolvedDashRightId, false)
	for _, t in ipairs({ ft, bt, lt, rt }) do
		if t then t.Priority = Enum.AnimationPriority.Action4 end
	end
	return ft, bt, lt, rt
end

local function setGearTrailTokenized(entry: RigEntry, enabled: boolean, duration: number?)
	entry.TrailToken += 1
	local token = entry.TrailToken
	local char = entry.Character
	local actualEnabled = enabled
	if actualEnabled then
		local gid = tostring(char:GetAttribute("EquippedGearId") or "")
		if gid == "" or not GearGripProfiles.Get(gid).UseTrail then
			actualEnabled = false
		end
	end

	for _, gearName in ipairs({ "EquippedGearVisual", "EquippedGearVisual_Left" }) do
		local vis = char:FindFirstChild(gearName)
		if vis then
			for _, desc in ipairs(vis:GetDescendants()) do
				if desc:IsA("Trail") then
					desc.Enabled = actualEnabled
				end
			end
		end
	end

	if actualEnabled and duration and duration > 0 then
		task.delay(duration, function()
			if entry.TrailToken == token and rigs[char] == entry then
				setGearTrailTokenized(entry, false)
			end
		end)
	end
end

local function disableNativeAnimate(character: Model, rigTrove: any)
	local function purge(child: Instance)
		if child.Name == "Animate" and (child:IsA("BaseScript") or child:IsA("Folder")) then
			if child:IsA("BaseScript") then
				child.Disabled = true
			end
			child:Destroy()
		end
	end
	for _, child in ipairs(character:GetChildren()) do
		purge(child)
	end
	rigTrove:Connect(character.ChildAdded, purge)
end

local function stopAllAnimatorTracks(hum: Humanoid, fadeTime: number?)
	local animator = hum:FindFirstChildOfClass("Animator")
	if not animator then return end
	local fade = fadeTime or 0
	for _, track in ipairs(animator:GetPlayingAnimationTracks()) do
		track:Stop(fade)
	end
end

local function stopArmedConflictingTracks(entry: RigEntry)
	local list: { AnimationTrack? } = {
		entry.BattleIdleTrack,
		entry.BattleWalkTrack,
		entry.RunTrack,
		entry.JumpTrack,
		entry.FallTrack,
		entry.CombatIdleTrack,
		entry.BlockTrack,
		entry.ActivePunchTrack,
		entry.ActiveAirTrack,
	}
	for _, tr in ipairs(list) do
		if tr and tr.IsPlaying then
			tr:Stop(0.05)
		end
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
	if not hum or not root or not root:IsA("BasePart") then return end

	local rigTrove = Trove.new()
	local hitstopTrove = rigTrove:Extend()
	disableNativeAnimate(character, rigTrove)
	stopAllAnimatorTracks(hum, 0)

	local motors, rootJoint = scanR6Motors(character, root, torsoInst)
	local jumpTrack, fallTrack = loadJumpTracksForHumanoid(hum)
	local ct = loadCombatTestTracks(hum)
	local dashF, dashB, dashL, dashR = loadDashTracks(hum)
	local initGearId = if character:GetAttribute("GearVisible") == true then tostring(character:GetAttribute("EquippedGearId") or "") else ""
	local entry: RigEntry = {
		Character = character,
		Humanoid = hum,
		RootPart = root,
		Torso = torsoInst,
		RootJoint = rootJoint,
		Motors = motors,
		RigTrove = rigTrove,
		HitstopTrove = hitstopTrove,
		TrailToken = 0,
		NominalTrackSpeed = 1.0,
		LastGearId = initGearId,
		EquipAnimStart = 0,
		EquipAnimDur = 0.28,
		BlockedHitEnd = 0,
		ActiveAction = nil,
		Phase = 0,
		LastTime = os.clock(),
		BlendWeight = 1,
		CurrentTransforms = {},
		RunTrack = loadRunTrackForHumanoid(hum),
		JumpTrack = jumpTrack,
		FallTrack = fallTrack,
		PunchTracks = ct.Punches,
		M2Track = ct.M2,
		UptiltTrack = ct.Uptilt,
		DownsmashTrack = ct.Downsmash,
		WallComboTrack = ct.WallCombo,
		KnockbackTrack = ct.Knockback,
		HurtTracks = ct.Hurts,
		BlockTrack = ct.Block,
		BlockedHitTrack = ct.BlockedHit,
		CombatIdleTrack = ct.CombatIdle,
		DashFrontTrack = dashF,
		DashBackTrack = dashB,
		DashLeftTrack = dashL,
		DashRightTrack = dashR,
		BattleDashFrontTrack = ct.BattleDashFront,
		BattleDashBackTrack = ct.BattleDashBack,
		BattleDashLeftTrack = ct.BattleDashLeft,
		BattleDashRightTrack = ct.BattleDashRight,
		BattleIdleTrack = ct.BattleIdle,
		BattleWalkTrack = ct.BattleWalk,
		ActiveDashTrack = nil,
		ActivePunchTrack = nil,
		ActiveHurtTrack = nil,
		CombatStanceEnd = 0,
		ArmedActionKind = nil,
		ArmedActionStep = 1,
		ArmedActionVariant = nil,
		ArmedSkillKind = nil,
		ArmedActionStart = 0,
		ArmedActionDur = 0.4,
		ArmedActionHitstopUntil = 0,
		WasUsingAnimTrack = false,
		WasInAir = false,
		ActiveAirTrack = nil,
	}
	rigs[character] = entry

	rigTrove:Connect(character.DescendantAdded, function(desc: Instance)
		if desc:IsA("Motor6D") then
			if (desc.Part0 == root and desc.Part1 == torsoInst) or desc.Name == "RootJoint" or desc.Name == "Root Hip" then
				entry.RootJoint = desc
				entry.Motors.RootJoint = desc
			elseif table.find(TRACKED_MOTORS, desc.Name) then
				entry.Motors[desc.Name] = desc
			end
		elseif desc:IsA("Trail") then
			desc.Enabled = false
		end
	end)

	rigTrove:Connect(character.DescendantRemoving, function(desc: Instance)
		if desc:IsA("Motor6D") and entry.Motors[desc.Name] == desc then
			entry.Motors[desc.Name] = nil
			entry.CurrentTransforms[desc.Name] = nil
		end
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
				entry.EquipAnimStart = os.clock()
				entry.EquipAnimDur = 0.28
				GearSFXProfiles.PlayEquip(gid, entry.RootPart.Position)
			end
		else
			entry.LastGearId = ""
			entry.CurrentTransforms.RightGearGrip = nil
			entry.CurrentTransforms.LeftGearGrip = nil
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
		end
	end
	rigTrove:Connect(character:GetAttributeChangedSignal("CombatStunned"), handleInterrupt)
	rigTrove:Connect(character:GetAttributeChangedSignal("CombatRagdolled"), handleInterrupt)

	local function cleanupRig()
		if rigs[character] == entry then
			rigs[character] = nil
		end
		entry.ActiveAction = nil
		setGearTrailTokenized(entry, false)
		GearVFXDirector.ClearPassiveGearAura(character)
		rigTrove:Destroy()
	end

	rigTrove:Connect(hum.Died, cleanupRig)
	rigTrove:Connect(character.AncestryChanged, function(_, newParent)
		if not newParent then
			cleanupRig()
		end
	end)
end

local function applyPose(entry: RigEntry, pose: PoseMap, alpha: number)
	if not entry.RootJoint or not entry.RootJoint.Parent then
		local motors, rootJoint = scanR6Motors(entry.Character, entry.RootPart, entry.Torso)
		entry.Motors = motors
		entry.RootJoint = rootJoint
	end

	local motors = entry.Motors
	local rootJoint = entry.RootJoint or motors.RootJoint
	if rootJoint and rootJoint.Parent then
		local rotTarget = toMotorSpace(rootJoint, pose.Torso)
		local posLocal = rootJoint.C0.Rotation:Inverse() * pose.RootPos
		local target = CFrame.new(posLocal) * rotTarget
		local prev = entry.CurrentTransforms.RootJoint or rootJoint.Transform
		local nextCF = prev:Lerp(target, alpha)
		entry.CurrentTransforms.RootJoint = nextCF
		rootJoint.Transform = nextCF
	end

	local mapping: { { Name: string, Sample: JointSample } } = {
		{ Name = "Neck", Sample = pose.Head },
		{ Name = "Right Hip", Sample = pose.RightLeg },
		{ Name = "Left Hip", Sample = pose.LeftLeg },
		{ Name = "Right Shoulder", Sample = pose.RightArm },
		{ Name = "Left Shoulder", Sample = pose.LeftArm },
	}

	for _, item in ipairs(mapping) do
		local m = motors[item.Name]
		if m and m.Parent then
			local rotTarget = toMotorSpace(m, item.Sample.Rot)
			local target = rotTarget
			if item.Sample.Pos then
				local posLocal = m.C0.Rotation:Inverse() * item.Sample.Pos
				target = CFrame.new(posLocal) * rotTarget
			end
			local prev = entry.CurrentTransforms[item.Name] or m.Transform
			local nextCF = prev:Lerp(target, alpha)
			entry.CurrentTransforms[item.Name] = nextCF
			m.Transform = nextCF
		end
	end
end

local function onStepped()
	local now = os.clock()

	for _, player in ipairs(Players:GetPlayers()) do
		local char = player.Character
		if char and char.Parent and not rigs[char] then
			registerCharacter(char)
		end
	end
	local arenaBot = workspace:FindFirstChild("ArenaCombatBot")
	if arenaBot and arenaBot:IsA("Model") and not rigs[arenaBot] then
		registerCharacter(arenaBot)
	end

	for character, entry in pairs(rigs) do
		if not character.Parent or entry.Humanoid.Health <= 0 then
			setGearTrailTokenized(entry, false)
			entry.RigTrove:Destroy()
			rigs[character] = nil
			continue
		end

		if character:GetAttribute("CombatRagdolled") == true or entry.Humanoid.PlatformStand or entry.Humanoid.Sit then
			entry.ActiveAction = nil
			setGearTrailTokenized(entry, false)
			entry.LastTime = now
			continue
		end

		local dt = math.clamp(now - entry.LastTime, 0, 0.1)
		entry.LastTime = now

		local vel = entry.RootPart.AssemblyLinearVelocity
		local horizSpeed = Vector3.new(vel.X, 0, vel.Z).Magnitude
		local inAir = entry.Humanoid.FloorMaterial == Enum.Material.Air

		-- Prioridade Máxima (Action4): Dash, Hurt, Knockback e WallCombo pertencem ao Animator
		local isAction4Active = (entry.ActiveDashTrack and entry.ActiveDashTrack.IsPlaying)
			or (entry.ActiveHurtTrack and entry.ActiveHurtTrack.IsPlaying)
			or (entry.WallComboTrack and entry.WallComboTrack.IsPlaying)
		if isAction4Active then
			entry.WasUsingAnimTrack = true
			continue
		end

		local isArmed = character:GetAttribute("GearVisible") == true
		if isArmed then
			local isBlocking = if character == localPlayer.Character
				then isHoldingBlock
				else (character:GetAttribute("CombatBlocking") == true)
			local inEquipAnim = entry.EquipAnimStart > 0 and (now - entry.EquipAnimStart) < entry.EquipAnimDur
			local isOnlyMoving = (not inAir)
				and horizSpeed >= 1.2
				and (not isBlocking)
				and (now >= entry.BlockedHitEnd)
				and (entry.ActiveAction == nil)
				and (not inEquipAnim)

			if isOnlyMoving then
				if horizSpeed >= 18.0 and entry.RunTrack then
					entry.WasUsingAnimTrack = true
					if entry.BattleWalkTrack and entry.BattleWalkTrack.IsPlaying then entry.BattleWalkTrack:Stop(0.12) end
					if entry.BattleIdleTrack and entry.BattleIdleTrack.IsPlaying then entry.BattleIdleTrack:Stop(0.10) end
					local speedRatio = math.clamp(horizSpeed / SPRINT_SPEED, 0.85, 1.35)
					if not entry.RunTrack.IsPlaying then
						entry.RunTrack:Play(0.12, 1.0, speedRatio)
					else
						entry.RunTrack:AdjustSpeed(speedRatio)
					end
					continue
				elseif horizSpeed < 18.0 and entry.BattleWalkTrack then
					entry.WasUsingAnimTrack = true
					if entry.RunTrack and entry.RunTrack.IsPlaying then entry.RunTrack:Stop(0.14) end
					if entry.BattleIdleTrack and entry.BattleIdleTrack.IsPlaying then entry.BattleIdleTrack:Stop(0.10) end
					local spd = math.clamp(horizSpeed / WALK_SPEED, 0.7, 1.4)
					if not entry.BattleWalkTrack.IsPlaying then
						entry.BattleWalkTrack:Play(0.12, 1.0, spd)
					else
						entry.BattleWalkTrack:AdjustSpeed(spd)
					end
					continue
				end
			end

			-- Autoridade Única FK: nenhuma AnimationTrack disputa Motor6D.Transform nas ações/idle/bloqueio armado
			stopArmedConflictingTracks(entry)
			if entry.WasUsingAnimTrack then
				entry.CurrentTransforms = {}
				entry.WasUsingAnimTrack = false
			end
			if not entry.RootJoint or not entry.RootJoint.Parent then
				local motors, rootJoint = scanR6Motors(character, entry.RootPart, entry.Torso)
				entry.Motors = motors
				entry.RootJoint = rootJoint
			end

			local gearId = tostring(character:GetAttribute("EquippedGearId") or "")
			local family = GearGripProfiles.Get(gearId).AnimFamily

			local baseState: "Idle" | "Walk" | "Run" | "Jump" | "Fall" = "Idle"
			local smoothRate = 16.0
			if inAir then
				baseState = if vel.Y >= 2.0 then "Jump" else "Fall"
				smoothRate = 14.0
			elseif horizSpeed >= 18.0 then
				baseState = "Run"
				local speedRatio = math.clamp(horizSpeed / SPRINT_SPEED, 0.85, 1.45)
				entry.Phase = (entry.Phase + (dt / RUN_CYCLE_SECONDS) * speedRatio * 2.0 * math.pi) % (2.0 * math.pi)
				smoothRate = 22.0
			elseif horizSpeed >= 1.2 then
				baseState = "Walk"
				local speedRatio = math.clamp(horizSpeed / WALK_SPEED, 0.55, 1.35)
				entry.Phase = (entry.Phase + (dt / WALK_CYCLE_SECONDS) * speedRatio * 2.0 * math.pi) % (2.0 * math.pi)
				smoothRate = 18.0
			else
				entry.Phase = (entry.Phase + (dt / IDLE_CYCLE_SECONDS) * 2.0 * math.pi) % (2.0 * math.pi)
				smoothRate = 12.0
			end

			local basePose = GearAnimRegistry.EvalLocomotion(family, baseState, entry.Phase, vel.Y)
			local finalPose = basePose

			if now < entry.BlockedHitEnd then
				finalPose = GearAnimRegistry.EvalLocomotion(family, "BlockedHit", entry.Phase, vel.Y)
				smoothRate = 26.0
			elseif isBlocking and entry.ActiveAction == nil then
				finalPose = GearAnimRegistry.EvalLocomotion(family, "Block", entry.Phase, vel.Y)
				smoothRate = 22.0
			elseif entry.ActiveAction then
				local act = entry.ActiveAction
				if now < entry.ArmedActionHitstopUntil then
					act.StartTime += dt
				end
				local prog = (now - act.StartTime) / math.max(0.05, act.Duration)
				if prog >= 1.0 then
					entry.ActiveAction = nil
					setGearTrailTokenized(entry, false)
				else
					if act.Kind == "Skill" then
						finalPose = GearAnimRegistry.EvalSkill(act.Family, act.WeaponId or gearId, act.SkillKind or "Nova", prog, basePose, act.SkillSlot)
					else
						finalPose = GearAnimRegistry.EvalAttack(
							act.Family,
							act.WeaponId or gearId,
							if act.Kind == "M2" then "M2" else "M1",
							act.Step,
							act.Variant,
							prog,
							basePose
						)
					end
					smoothRate = 34.0
				end
			elseif inEquipAnim then
				local eqT = (now - entry.EquipAnimStart) / math.max(0.05, entry.EquipAnimDur)
				local eqPose = GearAnimRegistry.EvalEquip(family, eqT)
				eqPose.RightLeg = basePose.RightLeg
				eqPose.LeftLeg = basePose.LeftLeg
				eqPose.RootPos = basePose.RootPos
				finalPose = eqPose
				smoothRate = 24.0
			end

			local alpha = 1.0 - math.exp(-smoothRate * dt)
			GearAnimRegistry.ApplyPose(entry.Motors, entry.CurrentTransforms, finalPose, alpha)
			continue
		end

		-- MODO DESARMADO (TSB Battlegrounds AnimationTracks + Fallback FK)
		local inCombatStance = now < entry.CombatStanceEnd and (not inAir) and horizSpeed < 18.0
		if entry.CombatIdleTrack then
			if inCombatStance then
				if not entry.CombatIdleTrack.IsPlaying then
					entry.CombatIdleTrack:Play(0.14, 1.0, 1.0)
				end
			elseif entry.CombatIdleTrack.IsPlaying then
				entry.CombatIdleTrack:Stop(0.22)
			end
		end

		if not inAir and entry.ActiveAirTrack then
			if entry.ActiveAirTrack.IsPlaying then
				entry.ActiveAirTrack:Stop(0.10)
			end
			entry.ActiveAirTrack = nil
			entry.WasInAir = false
		end

		if character ~= localPlayer.Character and entry.BlockTrack then
			local shouldBlock = character:GetAttribute("CombatBlocking") == true
			if shouldBlock and not entry.BlockTrack.IsPlaying then
				entry.BlockTrack:Play(0.08, 1.0, 1.0)
			elseif not shouldBlock and entry.BlockTrack.IsPlaying then
				entry.BlockTrack:Stop(0.12)
			end
		end

		local activeIdleTrack = entry.BattleIdleTrack
		local activeWalkTrack = entry.BattleWalkTrack
		local activeRunTrack = entry.RunTrack
		local activeJumpTrack = entry.JumpTrack
		local activeFallTrack = entry.FallTrack

		if (entry.ActivePunchTrack and entry.ActivePunchTrack.IsPlaying)
			or (entry.BlockTrack and entry.BlockTrack.IsPlaying)
			or (inCombatStance and horizSpeed < 1.2)
		then
			entry.WasUsingAnimTrack = true
			if activeIdleTrack and activeIdleTrack.IsPlaying then activeIdleTrack:Stop(0.1) end
			if activeWalkTrack and activeWalkTrack.IsPlaying then activeWalkTrack:Stop(0.1) end
			if activeRunTrack and activeRunTrack.IsPlaying then activeRunTrack:Stop(0.1) end
			continue
		end

		if inAir and (activeJumpTrack or activeFallTrack) then
			entry.WasUsingAnimTrack = true
			if activeRunTrack and activeRunTrack.IsPlaying then
				activeRunTrack:Stop(0.1)
			end
			if activeIdleTrack and activeIdleTrack.IsPlaying then activeIdleTrack:Stop(0.1) end
			if activeWalkTrack and activeWalkTrack.IsPlaying then activeWalkTrack:Stop(0.1) end
			if not entry.WasInAir and vel.Y > 2.0 and activeJumpTrack then
				if entry.ActiveAirTrack and entry.ActiveAirTrack.IsPlaying then
					entry.ActiveAirTrack:Stop(0.08)
				end
				entry.ActiveAirTrack = activeJumpTrack
				activeJumpTrack:Play(0.08, 1.0, 1.0)
			elseif (vel.Y <= 2.0 or (entry.ActiveAirTrack and not entry.ActiveAirTrack.IsPlaying)) and activeFallTrack then
				if entry.ActiveAirTrack ~= activeFallTrack then
					if entry.ActiveAirTrack and entry.ActiveAirTrack.IsPlaying then
						entry.ActiveAirTrack:Stop(0.14)
					end
					entry.ActiveAirTrack = activeFallTrack
					activeFallTrack:Play(0.14, 1.0, 1.0)
				end
			end
			entry.WasInAir = true
			continue
		end

		-- Full BATTLECOMBATR6 (TSB)
		local useFullBattle = (battleMode == 2)
		if useFullBattle and not inAir and horizSpeed < 18.0 then
			if activeRunTrack and activeRunTrack.IsPlaying then
				activeRunTrack:Stop(0.14)
			end
			if horizSpeed >= 1.2 and activeWalkTrack then
				entry.WasUsingAnimTrack = true
				if activeIdleTrack and activeIdleTrack.IsPlaying then activeIdleTrack:Stop(0.12) end
				local spd = math.clamp(horizSpeed / WALK_SPEED, 0.7, 1.4)
				if not activeWalkTrack.IsPlaying then
					activeWalkTrack:Play(0.12, 1.0, spd)
				else
					activeWalkTrack:AdjustSpeed(spd)
				end
				continue
			elseif horizSpeed < 1.2 and activeIdleTrack then
				entry.WasUsingAnimTrack = true
				if activeWalkTrack and activeWalkTrack.IsPlaying then activeWalkTrack:Stop(0.14) end
				if not activeIdleTrack.IsPlaying then
					activeIdleTrack:Play(0.16, 1.0, 1.0)
				end
				continue
			end
		else
			if activeIdleTrack and activeIdleTrack.IsPlaying then activeIdleTrack:Stop(0.14) end
			if activeWalkTrack and activeWalkTrack.IsPlaying then activeWalkTrack:Stop(0.14) end
		end

		local runTrack = activeRunTrack
		if (not inAir) and horizSpeed >= 18.0 and runTrack then
			entry.WasUsingAnimTrack = true
			local speedRatio = math.clamp(horizSpeed / SPRINT_SPEED, 0.85, 1.35)
			if not runTrack.IsPlaying then
				runTrack:Play(0.12, 1.0, speedRatio)
			else
				runTrack:AdjustSpeed(speedRatio)
			end
			continue
		elseif runTrack and runTrack.IsPlaying then
			runTrack:Stop(0.14)
		end

		if entry.WasUsingAnimTrack then
			-- Zera cache antigo para fazer lerp suave a partir do Motor6D.Transform real atual (sem tranco!)
			entry.CurrentTransforms = {}
			entry.WasUsingAnimTrack = false
		end

		local pose: PoseMap
		local smoothRate = 18.0

		if inAir then
			pose = evalAirPose(vel.Y)
			smoothRate = 12.0
		elseif horizSpeed >= 18.0 then
			local speedRatio = math.clamp(horizSpeed / SPRINT_SPEED, 0.85, 1.45)
			entry.Phase = (entry.Phase + (dt / RUN_CYCLE_SECONDS) * speedRatio * 2.0 * math.pi) % (2.0 * math.pi)
			pose = evalRunPose(entry.Phase)
			smoothRate = 22.0
		elseif horizSpeed >= 1.2 then
			local speedRatio = math.clamp(horizSpeed / WALK_SPEED, 0.55, 1.35)
			entry.Phase = (entry.Phase + (dt / WALK_CYCLE_SECONDS) * speedRatio * 2.0 * math.pi) % (2.0 * math.pi)
			pose = evalWalkPose(entry.Phase)
			smoothRate = 16.0
		else
			entry.Phase = (entry.Phase + (dt / IDLE_CYCLE_SECONDS) * 2.0 * math.pi) % (2.0 * math.pi)
			pose = evalIdlePose(entry.Phase)
			smoothRate = 10.0
		end

		local alpha = 1.0 - math.exp(-smoothRate * dt)
		applyPose(entry, pose, alpha)
	end
end

local function updateLocalMoveSpeed()
	local char = localPlayer.Character
	local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
	local isLockedSlow = char ~= nil and (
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
	local cam = workspace.CurrentCamera
	if cam then
		TweenService:Create(cam, TweenInfo.new(0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			FieldOfView = if (isSprinting and not isLockedSlow) then 78 else 70,
		}):Play()
	end
end

local function ensureCrosshair(): ScreenGui
	if crosshairGui and crosshairGui.Parent then
		return crosshairGui
	end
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

local function onRenderStepped()
	if not isCtrlLocked then return end
	if UserInputService.MouseBehavior ~= Enum.MouseBehavior.LockCenter then
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
	end
	local char = localPlayer.Character
	if not char or char:GetAttribute("CombatRagdolled") == true then return end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	local cam = workspace.CurrentCamera
	if not hum or hum.Health <= 0 or hum.PlatformStand or hum.Sit or not root or not root:IsA("BasePart") or not cam then
		return
	end
	local look = cam.CFrame.LookVector
	local flatLook = Vector3.new(look.X, 0, look.Z)
	if flatLook.Magnitude > 0.01 then
		local pos = root.Position
		root.CFrame = CFrame.lookAt(pos, pos + flatLook.Unit)
	end
end

local function smoothBlend(a: number, b: number, t: number): number
	local s = math.clamp(t, 0, 1)
	local eased = s * s * (3 - 2 * s)
	return a + (b - a) * eased
end

local function spawnDamageText(position: Vector3, text: string, color: Color3)
	local anchor = Instance.new("Part")
	anchor.Size = Vector3.new(0.2, 0.2, 0.2)
	anchor.Position = position + Vector3.new(0, 1.4, 0)
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.Transparency = 1
	anchor.Parent = workspace

	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(110, 34)
	bb.AlwaysOnTop = true
	bb.Parent = anchor

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.GothamBlack
	lbl.Text = text
	lbl.TextColor3 = color
	lbl.TextStrokeTransparency = 0.25
	lbl.TextSize = 18
	lbl.Parent = bb

	TweenService:Create(anchor, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Position = anchor.Position + Vector3.new(0, 2.2, 0),
	}):Play()
	TweenService:Create(lbl, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
		TextTransparency = 1,
		TextStrokeTransparency = 1,
	}):Play()
	Debris:AddItem(anchor, 0.6)
end

local function applySafeHitstop(char: Model?, duration: number)
	if not char then return end
	local entry = rigs[char]
	if not entry then return end
	entry.HitstopTrove:Clean()
	if entry.ActiveAction then
		entry.ArmedActionHitstopUntil = math.max(entry.ArmedActionHitstopUntil, os.clock() + duration)
	end
	local track = entry.ActivePunchTrack
	if track and track.IsPlaying then
		local prevSpeed = if track.Speed > 0.05 then track.Speed else entry.NominalTrackSpeed
		entry.NominalTrackSpeed = prevSpeed
		track:AdjustSpeed(0)
		entry.HitstopTrove:Add(function()
			if track.IsPlaying then
				track:AdjustSpeed(prevSpeed)
			end
		end)
		entry.HitstopTrove:Add(task.delay(duration, function()
			entry.HitstopTrove:Clean()
		end))
	end
end

local function cancelRigCombatAction(target: Model?)
	if not target then return end
	local tEntry = rigs[target]
	if not tEntry then return end
	tEntry.ActiveAction = nil
	tEntry.HitstopTrove:Clean()
	setGearTrailTokenized(tEntry, false)
	if tEntry.ActivePunchTrack and tEntry.ActivePunchTrack.IsPlaying then
		tEntry.ActivePunchTrack:Stop(0.05)
	end
end

local function onCombatSync(payload: unknown)
	if type(payload) ~= "table" then return end
	local data = payload :: { [string]: any }
	local ev = data.Type

	if ev == "Attack" then
		local attacker = data.Attacker :: Model?
		if not attacker then return end
		if not rigs[attacker] then registerCharacter(attacker) end
		local entry = rigs[attacker]
		if not entry then return end

		local now = os.clock()
		entry.CombatStanceEnd = now + 2.4
		entry.HitstopTrove:Clean()
		if entry.ActivePunchTrack and entry.ActivePunchTrack.IsPlaying then
			entry.ActivePunchTrack:Stop(0.05)
		end

		local rawWepId = data.WeaponId or attacker:GetAttribute("EquippedGearId")
		local weaponId: string? = if type(rawWepId) == "string" and rawWepId ~= "" then rawWepId else nil
		local isArmedAttack = (weaponId ~= nil) or (attacker:GetAttribute("GearVisible") == true)
		local root = attacker:FindFirstChild("HumanoidRootPart")

		if isArmedAttack then
			local resolvedId = weaponId or ""
			local profile = GearGripProfiles.Get(resolvedId)
			local kind = if data.Kind == "M2" then "M2" else "M1"
			local step = math.max(1, tonumber(data.Step) or 1)
			local swingSpd = tonumber(data.SwingSpeed) or 1.0
			local dur = GearAnimRegistry.GetActionDuration(kind, profile.AnimFamily, nil, swingSpd)
			local variant = if type(data.FinisherVariant) == "string" then data.FinisherVariant else nil

			entry.ActiveAction = {
				Kind = kind,
				WeaponId = weaponId,
				Family = profile.AnimFamily,
				Step = step,
				Variant = variant,
				SkillKind = nil,
				StartTime = now,
				Duration = dur,
				SwingSpeed = swingSpd,
			}
			entry.ArmedActionHitstopUntil = 0
			if profile.UseTrail then
				setGearTrailTokenized(entry, true, dur * 0.85)
			else
				setGearTrailTokenized(entry, false)
			end
			GearVFXDirector.PlayAttackVFX(attacker, weaponId, kind, step, variant, tonumber(data.Range))
			if root and root:IsA("BasePart") then
				GearSFXProfiles.PlayAttack(weaponId, kind, step, variant, root.Position)
			end
		else
			entry.ActiveAction = nil
			local track: AnimationTrack? = nil
			local playSpeed = 0.88
			if data.Kind == "M2" then
				track = entry.M2Track
				playSpeed = 0.95
			elseif data.FinisherVariant == "Uppercut" and entry.UptiltTrack then
				track = entry.UptiltTrack
				playSpeed = 1.0
			elseif data.FinisherVariant == "Downslam" and entry.DownsmashTrack then
				track = entry.DownsmashTrack
				playSpeed = 1.0
			elseif #entry.PunchTracks > 0 then
				local step = math.clamp(tonumber(data.Step) or 1, 1, #entry.PunchTracks)
				track = entry.PunchTracks[step]
				playSpeed = 0.85
			end
			if track then
				entry.ActivePunchTrack = track
				entry.NominalTrackSpeed = playSpeed
				track:Play(0.06, 1.0, playSpeed)
			end
			if root and root:IsA("BasePart") then
				SoundManager.PlaySound3D(if data.Kind == "M2" then "HeavySwing" else "DaggerSlash", root.Position, 0.14)
			end
		end

		if attacker == localPlayer.Character then
			updateLocalMoveSpeed()
			task.delay(if data.Kind == "M2" then 0.80 else 0.68, updateLocalMoveSpeed)
		end

	elseif ev == "Skill" then
		local attacker = data.Attacker :: Model?
		if not attacker then return end
		if not rigs[attacker] then registerCharacter(attacker) end
		local entry = rigs[attacker]
		if not entry then return end

		local now = os.clock()
		entry.CombatStanceEnd = now + 2.4
		entry.HitstopTrove:Clean()
		if entry.ActivePunchTrack and entry.ActivePunchTrack.IsPlaying then
			entry.ActivePunchTrack:Stop(0.05)
		end

		local rawWepId = data.WeaponId or attacker:GetAttribute("EquippedGearId")
		local weaponId: string? = if type(rawWepId) == "string" and rawWepId ~= "" then rawWepId else nil
		local skillSlot = if tonumber(data.Slot) == 2 then 2 else 1
		local skillKind = tostring(data.SkillKind or "Nova")
		local rangeVal = tonumber(data.Range) or 12
		local startPos = if typeof(data.StartPos) == "Vector3" then (data.StartPos :: Vector3) else nil
		local targetPos = if typeof(data.TargetPos) == "Vector3" then (data.TargetPos :: Vector3) else nil
		local isArmed = (weaponId ~= nil) or (attacker:GetAttribute("GearVisible") == true)

		if isArmed then
			local resolvedId = weaponId or ""
			local profile = GearGripProfiles.Get(resolvedId)
			local dur = GearAnimRegistry.GetActionDuration("Skill", profile.AnimFamily, skillKind, 1.0)
			entry.ActiveAction = {
				Kind = "Skill",
				WeaponId = weaponId,
				Family = profile.AnimFamily,
				Step = 1,
				Variant = nil,
				SkillKind = skillKind,
				SkillSlot = skillSlot,
				StartTime = now,
				Duration = dur,
				SwingSpeed = 1.0,
			}
			entry.ArmedActionHitstopUntil = 0
			if profile.UseTrail and skillKind ~= "DrinkBuff" then
				setGearTrailTokenized(entry, true, dur * 0.88)
			else
				setGearTrailTokenized(entry, false)
			end
		else
			local skillTrack: AnimationTrack? = if skillKind == "Uppercut"
				then (entry.UptiltTrack or entry.M2Track)
				elseif skillKind == "Slam" or skillKind == "MeteorSlam" then (entry.DownsmashTrack or entry.M2Track)
				else (entry.M2Track or entry.PunchTracks[4] or entry.PunchTracks[1])
			if skillTrack then
				entry.ActivePunchTrack = skillTrack
				entry.NominalTrackSpeed = 1.0
				skillTrack:Play(0.05, 1.0, 1.0)
			end
		end

		GearVFXDirector.PlaySkillVFX(attacker, weaponId, skillSlot, skillKind, rangeVal, startPos, targetPos)
		local root = attacker:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			GearSFXProfiles.PlaySkill(weaponId, skillKind, root.Position, skillSlot)
		end
		if attacker == localPlayer.Character then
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
		local hitstopDur = if isFinisher then 0.09 else 0.05

		applySafeHitstop(attacker, hitstopDur)
		cancelRigCombatAction(target)
		if target then
			if not rigs[target] then registerCharacter(target) end
			local tEntry = rigs[target]
			if tEntry then
				if tEntry.ActiveHurtTrack and tEntry.ActiveHurtTrack.IsPlaying then
					tEntry.ActiveHurtTrack:Stop(0.05)
				end
				local hTrack: AnimationTrack? = nil
				if isFinisher and tEntry.KnockbackTrack then
					hTrack = tEntry.KnockbackTrack
				elseif #tEntry.HurtTracks > 0 then
					local idx = ((tonumber(data.HitStep) or 1) - 1) % #tEntry.HurtTracks + 1
					hTrack = tEntry.HurtTracks[idx]
				end
				if hTrack then
					tEntry.ActiveHurtTrack = hTrack
					hTrack:Play(0.04, 1.0, 1.0)
				end
			end
		end
		GearVFXDirector.PlayHitVFX(target, weaponId, pos or Vector3.zero, isFinisher, nil, attacker)
		if pos then
			spawnDamageText(pos, "-" .. tostring(data.Damage or 0), if isFinisher then Color3.fromRGB(255, 195, 70) else Color3.new(1, 1, 1))
			GearSFXProfiles.PlayImpact(weaponId, isFinisher, nil, pos)
		end
		if attacker == localPlayer.Character then
			VFXHelper.PunchFOV(if isFinisher then -4.0 else -1.8, if isFinisher then 0.22 else 0.12)
		elseif target == localPlayer.Character then
			updateLocalMoveSpeed()
		end

	elseif ev == "WallCombo" then
		local attacker = data.Attacker :: Model?
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		cancelRigCombatAction(attacker)
		cancelRigCombatAction(target)
		if attacker then
			if not rigs[attacker] then registerCharacter(attacker) end
			local aEntry = rigs[attacker]
			if aEntry and aEntry.WallComboTrack then
				aEntry.ActivePunchTrack = aEntry.WallComboTrack
				aEntry.WallComboTrack:Play(0.06, 1.0, 1.0)
			end
		end
		if target then
			if not rigs[target] then registerCharacter(target) end
			local tEntry = rigs[target]
			if tEntry and #tEntry.HurtTracks > 0 then
				tEntry.ActiveHurtTrack = tEntry.HurtTracks[1]
				tEntry.HurtTracks[1]:Play(0.04, 1.0, 0.9)
			end
		end
		if pos then
			GearVFXDirector.PlayHitVFX(target, weaponId, pos, true, "Downslam")
			spawnDamageText(pos, "WALL COMBO! -" .. tostring(data.Damage or 16), Color3.fromRGB(255, 145, 65))
			GearSFXProfiles.PlayImpact(weaponId, true, "WallCombo", pos)
		end
		if attacker == localPlayer.Character or target == localPlayer.Character then
			VFXHelper.PunchFOV(-5.0, 0.28)
		end

	elseif ev == "Blocked" then
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		if target and rigs[target] then
			local tEntry = rigs[target]
			if target:GetAttribute("GearVisible") == true then
				tEntry.BlockedHitEnd = os.clock() + 0.18
			elseif tEntry.BlockedHitTrack then
				tEntry.BlockedHitTrack:Play(0.04, 1.0, 1.0)
			end
		end
		if pos then
			VFXHelper.PlayHitSpark(pos, Color3.fromRGB(150, 215, 255))
			spawnDamageText(pos, "BLOQUEADO", Color3.fromRGB(150, 215, 255))
			GearSFXProfiles.PlayBlock(weaponId, false, pos)
		end

	elseif ev == "Dash" then
		local char = data.Character :: Model?
		if not char then return end
		if not rigs[char] then registerCharacter(char) end
		local entry = rigs[char]
		if not entry then return end

		cancelRigCombatAction(char)
		if entry.ActiveDashTrack and entry.ActiveDashTrack.IsPlaying then
			entry.ActiveDashTrack:Stop(0.06)
		end

		local dashDir = data.DashDir
		local useBattleDash = (data.DashStyle == "Battle")
		local track: AnimationTrack? = nil
		local dashSpeed = if useBattleDash then 1.15 else 1.55
		if useBattleDash then
			if dashDir == "Left" then
				track = entry.BattleDashLeftTrack or entry.DashLeftTrack
			elseif dashDir == "Right" then
				track = entry.BattleDashRightTrack or entry.DashRightTrack
			elseif dashDir == "Back" then
				track = entry.BattleDashBackTrack or entry.DashBackTrack
			else
				track = entry.BattleDashFrontTrack or entry.DashFrontTrack
			end
		else
			if dashDir == "Left" then
				track = entry.DashLeftTrack or entry.DashFrontTrack
			elseif dashDir == "Right" then
				track = entry.DashRightTrack or entry.DashFrontTrack
			elseif dashDir == "Back" then
				track = entry.DashBackTrack or entry.DashFrontTrack
			else
				track = entry.DashFrontTrack
			end
		end

		if track then
			entry.ActiveDashTrack = track
			track:Play(0.05, 1.0, dashSpeed)
		end

		local root = char:FindFirstChild("HumanoidRootPart")
		if root and root:IsA("BasePart") then
			SoundManager.PlaySound3D("DashWhoosh", root.Position, 0.12)
		end
		if char == localPlayer.Character then
			VFXHelper.PunchFOV(4.2, 0.22)
		end

	elseif ev == "Downslam" then
		local pos = data.Position :: Vector3?
		local target = data.Target :: Model?
		local attacker = data.Attacker :: Model?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		applySafeHitstop(attacker, 0.11)
		cancelRigCombatAction(target)
		if pos then
			GearVFXDirector.PlayHitVFX(target, weaponId, pos, true, "Downslam")
			spawnDamageText(pos, "DOWNSLAM! -" .. tostring(data.Damage or 0), Color3.fromRGB(255, 195, 75))
			GearSFXProfiles.PlayImpact(weaponId, true, "Downslam", pos)
		end
		if attacker == localPlayer.Character or target == localPlayer.Character then
			VFXHelper.PunchFOV(-4.5, 0.24)
		end

	elseif ev == "Uppercut" then
		local pos = data.Position :: Vector3?
		local target = data.Target :: Model?
		local attacker = data.Attacker :: Model?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		applySafeHitstop(attacker, 0.10)
		cancelRigCombatAction(target)
		if pos then
			GearVFXDirector.PlayHitVFX(target, weaponId, pos, true, "Uppercut")
			spawnDamageText(pos, "UPPERCUT! -" .. tostring(data.Damage or 0), Color3.fromRGB(130, 235, 255))
			GearSFXProfiles.PlayImpact(weaponId, true, "Uppercut", pos)
		end
		if attacker == localPlayer.Character then
			VFXHelper.PunchFOV(4.0, 0.22)
		end

	elseif ev == "GuardBreak" then
		local target = data.Target :: Model?
		local pos = data.Position :: Vector3?
		local weaponId = if type(data.WeaponId) == "string" then data.WeaponId else nil
		cancelRigCombatAction(target)
		GearVFXDirector.PlayGuardBreakVFX(target, pos or Vector3.zero)
		if pos then
			spawnDamageText(pos, "QUEBROU!", Color3.fromRGB(255, 75, 90))
			GearSFXProfiles.PlayBlock(weaponId, true, pos)
		end
		if target == localPlayer.Character or data.Attacker == localPlayer.Character then
			VFXHelper.PunchFOV(-4.5, 0.24)
		end
	end
end

local function setTestBlock(active: boolean)
	isHoldingBlock = active
	RemotesRegistry.Get().Combat.CombatAction:FireServer({
		Action = if active then "BlockStart" else "BlockEnd",
	})
	local char = localPlayer.Character
	local entry = if char then rigs[char] else nil
	if entry and char then
		entry.CombatStanceEnd = os.clock() + 2.2
		if char:GetAttribute("GearVisible") == true then
			if entry.BlockTrack and entry.BlockTrack.IsPlaying then
				entry.BlockTrack:Stop(0.05)
			end
		elseif entry.BlockTrack then
			if active then
				if not entry.BlockTrack.IsPlaying then
					entry.BlockTrack:Play(0.08, 1.0, 1.0)
				end
			elseif entry.BlockTrack.IsPlaying then
				entry.BlockTrack:Stop(0.14)
			end
		end
	end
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
	if flatLook.Magnitude < 0.01 then flatLook = Vector3.new(0, 0, -1) else flatLook = flatLook.Unit end
	local flatRight = Vector3.new(-flatLook.Z, 0, flatLook.X)

	local dashDir = "Front"
	local worldDir = flatLook
	local speed = 72
	local duration = 0.24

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
		DashStyle = if battleMode == 2 then "Battle" else "Pack4",
	})
end

local boomboxGui: ScreenGui? = nil

local function ensureBoomboxGui(): ScreenGui
	if boomboxGui and boomboxGui.Parent then
		return boomboxGui
	end
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "GoldenBoomboxUI"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 45
	gui.Enabled = false

	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.Size = UDim2.fromOffset(270, 128)
	panel.Position = UDim2.new(1, -288, 1, -152)
	panel.BackgroundColor3 = Color3.fromRGB(20, 22, 32)
	panel.BackgroundTransparency = 0.08
	panel.BorderSizePixel = 0
	local pCorner = Instance.new("UICorner")
	pCorner.CornerRadius = UDim.new(0, 12)
	pCorner.Parent = panel
	local pStroke = Instance.new("UIStroke")
	pStroke.Color = Color3.fromRGB(255, 210, 62)
	pStroke.Thickness = 1.8
	pStroke.Parent = panel
	panel.Parent = gui

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, -16, 0, 24)
	title.Position = UDim2.fromOffset(10, 6)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.GothamBlack
	title.TextSize = 13
	title.TextXAlignment = Enum.TextXAlignment.Left
	title.TextColor3 = Color3.fromRGB(255, 215, 78)
	title.Text = "GOLDEN BOOMBOX — MÚSICA"
	title.Parent = panel

	local box = Instance.new("TextBox")
	box.Name = "SongIdBox"
	box.Size = UDim2.new(1, -20, 0, 30)
	box.Position = UDim2.fromOffset(10, 34)
	box.BackgroundColor3 = Color3.fromRGB(32, 36, 52)
	box.Font = Enum.Font.GothamMedium
	box.TextSize = 13
	box.TextColor3 = Color3.new(1, 1, 1)
	box.PlaceholderColor3 = Color3.fromRGB(150, 160, 185)
	box.PlaceholderText = "Digite o ID da música (ex: 9040601928)"
	box.Text = ""
	box.ClearTextOnFocus = false
	box.BorderSizePixel = 0
	local bCorner = Instance.new("UICorner")
	bCorner.CornerRadius = UDim.new(0, 8)
	bCorner.Parent = box
	box.Parent = panel

	local playBtn = Instance.new("TextButton")
	playBtn.Size = UDim2.new(0.46, 0, 0, 28)
	playBtn.Position = UDim2.fromOffset(10, 70)
	playBtn.BackgroundColor3 = Color3.fromRGB(52, 210, 118)
	playBtn.Font = Enum.Font.GothamBlack
	playBtn.TextSize = 12
	playBtn.TextColor3 = Color3.fromRGB(14, 24, 18)
	playBtn.Text = "▶ Tocar"
	playBtn.BorderSizePixel = 0
	local plC = Instance.new("UICorner")
	plC.CornerRadius = UDim.new(0, 7)
	plC.Parent = playBtn
	playBtn.Parent = panel

	local stopBtn = Instance.new("TextButton")
	stopBtn.Size = UDim2.new(0.46, 0, 0, 28)
	stopBtn.Position = UDim2.new(0.54, -10, 0, 70)
	stopBtn.BackgroundColor3 = Color3.fromRGB(220, 68, 76)
	stopBtn.Font = Enum.Font.GothamBlack
	stopBtn.TextSize = 12
	stopBtn.TextColor3 = Color3.new(1, 1, 1)
	stopBtn.Text = "⏹ Parar"
	stopBtn.BorderSizePixel = 0
	local stC = Instance.new("UICorner")
	stC.CornerRadius = UDim.new(0, 7)
	stC.Parent = stopBtn
	stopBtn.Parent = panel

	local preset1 = Instance.new("TextButton")
	preset1.Size = UDim2.new(0.46, 0, 0, 20)
	preset1.Position = UDim2.fromOffset(10, 102)
	preset1.BackgroundColor3 = Color3.fromRGB(42, 48, 66)
	preset1.Font = Enum.Font.GothamBold
	preset1.TextSize = 11
	preset1.TextColor3 = Color3.fromRGB(235, 220, 155)
	preset1.Text = "♪ Beat 1"
	preset1.BorderSizePixel = 0
	local p1C = Instance.new("UICorner")
	p1C.CornerRadius = UDim.new(0, 6)
	p1C.Parent = preset1
	preset1.Parent = panel

	local preset2 = Instance.new("TextButton")
	preset2.Size = UDim2.new(0.46, 0, 0, 20)
	preset2.Position = UDim2.new(0.54, -10, 0, 102)
	preset2.BackgroundColor3 = Color3.fromRGB(42, 48, 66)
	preset2.Font = Enum.Font.GothamBold
	preset2.TextSize = 11
	preset2.TextColor3 = Color3.fromRGB(235, 220, 155)
	preset2.Text = "♪ Beat 2"
	preset2.BorderSizePixel = 0
	local p2C = Instance.new("UICorner")
	p2C.CornerRadius = UDim.new(0, 6)
	p2C.Parent = preset2
	preset2.Parent = panel

	local function firePlay(idStr: string)
		RemotesRegistry.Get().Combat.CombatAction:FireServer({
			Action = "BoomboxPlay",
			SongId = idStr,
		})
	end

	playBtn.MouseButton1Click:Connect(function()
		firePlay(box.Text)
	end)
	stopBtn.MouseButton1Click:Connect(function()
		RemotesRegistry.Get().Combat.CombatAction:FireServer({ Action = "BoomboxStop" })
	end)
	preset1.MouseButton1Click:Connect(function()
		box.Text = "9040601928"
		firePlay("9040601928")
	end)
	preset2.MouseButton1Click:Connect(function()
		box.Text = "7147484622"
		firePlay("7147484622")
	end)

	gui.Parent = playerGui
	boomboxGui = gui
	return gui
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
			if worldPos and (worldPos - pos).Magnitude <= (desc.MaxActivationDistance + 1.5) then
				return true
			end
		end
	end
	return false
end

local function bindBoomboxToolWatcher(char: Model)
	local function updateVis()
		local gearVisible = char:GetAttribute("GearVisible") == true
		local gearId = tostring(char:GetAttribute("EquippedGearId") or "")
		local gui = ensureBoomboxGui()
		gui.Enabled = gearVisible and (gearId == "golden_boombox")
	end
	char:GetAttributeChangedSignal("GearVisible"):Connect(updateVis)
	char:GetAttributeChangedSignal("EquippedGearId"):Connect(updateVis)
	updateVis()
end

function LocomotionController.Init()
	if started then return end
	started = true

	local remotes = RemotesRegistry.Get()
	remotes.Combat.CombatSync.OnClientEvent:Connect(onCombatSync)

	UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
		if gameProcessed then return end
		if input.UserInputType == Enum.UserInputType.MouseButton1 then
			if not isHoldingBlock then
				local char = localPlayer.Character
				local hum = if char then char:FindFirstChildOfClass("Humanoid") else nil
				remotes.Combat.CombatAction:FireServer({
					Action = "M1",
					HoldingSpace = UserInputService:IsKeyDown(Enum.KeyCode.Space),
					IsAirborne = hum ~= nil and hum.FloorMaterial == Enum.Material.Air,
				})
			end
		elseif input.UserInputType == Enum.UserInputType.MouseButton2 then
			if not isHoldingBlock then
				remotes.Combat.CombatAction:FireServer({ Action = "M2" })
			end
		elseif input.KeyCode == Enum.KeyCode.E then
			local char = localPlayer.Character
			if char and char:GetAttribute("GearVisible") == true and not isHoldingBlock and not isNearProximityPrompt() then
				remotes.Combat.CombatAction:FireServer({ Action = "Skill1" })
			end
		elseif input.KeyCode == Enum.KeyCode.R then
			local char = localPlayer.Character
			if char and char:GetAttribute("GearVisible") == true and not isHoldingBlock then
				remotes.Combat.CombatAction:FireServer({ Action = "Skill2" })
			end
		elseif input.KeyCode == Enum.KeyCode.Q then
			performLocalDash()
		elseif input.KeyCode == Enum.KeyCode.F then
			setTestBlock(true)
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
			setTestBlock(false)
		end
	end)

	UserInputService.WindowFocusReleased:Connect(function()
		if isSprinting then
			isSprinting = false
			updateLocalMoveSpeed()
		end
	end)

	localPlayer.CharacterAdded:Connect(function(char: Model)
		isWalkingSlow = false
		isSprinting = false
		task.defer(function()
			registerCharacter(char)
			updateLocalMoveSpeed()
			applyCtrlLockState()
		end)
		bindBoomboxToolWatcher(char)
	end)

	if localPlayer.Character then
		registerCharacter(localPlayer.Character)
		updateLocalMoveSpeed()
		applyCtrlLockState()
		bindBoomboxToolWatcher(localPlayer.Character)
	end

	RunService.Stepped:Connect(onStepped)
	RunService.RenderStepped:Connect(onRenderStepped)
end

return LocomotionController
