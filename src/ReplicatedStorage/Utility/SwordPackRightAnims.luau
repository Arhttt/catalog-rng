--!strict
-- SwordPackRightAnims.luau
-- Gera e registra em tempo de execução as 5 KeyframeSequences R6 do pacote
-- "Sword Animation Pack Right" (Idle, Walk, Run, Jump, Fall) para uso como AnimationTrack real.

local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")

local SwordPackRightAnims = {}

export type SwordPackIds = {
	Idle: string?,
	Walk: string?,
	Run: string?,
	Jump: string?,
	Fall: string?,
}

local cachedIds: SwordPackIds? = nil

-- Rotações C0 padrão do R6
local C0_ROOT = CFrame.Angles(-math.pi / 2, 0, math.pi)
local C0_NECK = CFrame.Angles(-math.pi / 2, 0, math.pi)
local C0_RIGHT = CFrame.Angles(0, math.pi / 2, 0)
local C0_LEFT = CFrame.Angles(0, -math.pi / 2, 0)

local function fromBlenderEuler(pitchX: number, rollY: number, yawZ: number): CFrame
	return CFrame.fromEulerAnglesYXZ(-math.rad(pitchX), math.rad(yawZ), math.rad(rollY))
end

local function toMotorCF(c0Rot: CFrame, pitchX: number, rollY: number, yawZ: number, posOffset: Vector3?): CFrame
	local rot = c0Rot:Inverse() * fromBlenderEuler(pitchX, rollY, yawZ) * c0Rot
	if posOffset then
		local posLocal = c0Rot:Inverse() * posOffset
		return CFrame.new(posLocal) * rot
	end
	return rot
end

type FrameSpec = {
	RootPos: Vector3,
	RootYaw: number,
	Torso: { number },
	Head: { number },
	RightArm: { number },
	LeftArm: { number },
	RightLeg: { number },
	LeftLeg: { number },
}

local function makePose(name: string, cf: CFrame): Pose
	local p = Instance.new("Pose")
	p.Name = name
	p.CFrame = cf
	p.Weight = 1
	p.EasingStyle = Enum.PoseEasingStyle.Linear
	p.EasingDirection = Enum.PoseEasingDirection.InOut
	return p
end

local function buildSequence(
	name: string,
	looped: boolean,
	priority: Enum.AnimationPriority,
	frames: number,
	fps: number,
	evalFn: (number) -> FrameSpec
): string?
	local kfs = Instance.new("KeyframeSequence")
	kfs.Name = name
	kfs.Loop = looped
	kfs.Priority = priority

	for f = 0, frames do
		local spec = evalFn(f)
		local kf = Instance.new("Keyframe")
		kf.Name = "KF_" .. tostring(f)
		kf.Time = f / fps

		local hrpPose = makePose("HumanoidRootPart", CFrame.identity)
		local torsoPose = makePose(
			"Torso",
			toMotorCF(C0_ROOT, spec.Torso[1], spec.Torso[2], spec.Torso[3] + spec.RootYaw, spec.RootPos)
		)
		local headPose = makePose("Head", toMotorCF(C0_NECK, spec.Head[1], spec.Head[2], spec.Head[3]))
		local rArmPose =
			makePose("Right Arm", toMotorCF(C0_RIGHT, spec.RightArm[1], spec.RightArm[2], spec.RightArm[3]))
		local lArmPose = makePose("Left Arm", toMotorCF(C0_LEFT, spec.LeftArm[1], spec.LeftArm[2], spec.LeftArm[3]))
		local rLegPose = makePose(
			"Right Leg",
			toMotorCF(C0_RIGHT, spec.RightLeg[1], spec.RightLeg[2], spec.RightLeg[3] + spec.RootYaw)
		)
		local lLegPose =
			makePose("Left Leg", toMotorCF(C0_LEFT, spec.LeftLeg[1], spec.LeftLeg[2], spec.LeftLeg[3] + spec.RootYaw))

		headPose.Parent = torsoPose
		rArmPose.Parent = torsoPose
		lArmPose.Parent = torsoPose
		rLegPose.Parent = torsoPose
		lLegPose.Parent = torsoPose
		torsoPose.Parent = hrpPose
		hrpPose.Parent = kf
		kf.Parent = kfs
	end

	local ok, id = pcall(function()
		return KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)
	end)
	kfs:Destroy()
	if ok and type(id) == "string" and id ~= "" then return id end
	return nil
end

function SwordPackRightAnims.GetIds(): SwordPackIds
	if cachedIds then return cachedIds end

	local tau = math.pi * 2

	-- 1. Sword Idle: postura firme, braço direito aberto para fora/trás segurando a espada em diagonal baixa
	local idleId = buildSequence(
		"SwordPackRight_Idle",
		true,
		Enum.AnimationPriority.Idle,
		30,
		30,
		function(f: number): FrameSpec
			local t = f / 30
			local b = math.sin(t * tau)
			return {
				RootPos = Vector3.new(0, -0.04 - 0.03 * b, 0),
				RootYaw = 8,
				Torso = { -3 - 1.5 * b, 0, 0 },
				Head = { 2 + 1.0 * b, 0, -8 },
				RightArm = { 12 + 2.0 * b, 26 + 2.0 * b, -12 },
				LeftArm = { -6 - 1.5 * b, -12, 6 },
				RightLeg = { -5, 6, -4 },
				LeftLeg = { 6, -6, 4 },
			}
		end
	)

	-- 2. Sword Walk: passada limpa carregando a espada ao lado direito-trás
	local walkId = buildSequence(
		"SwordPackRight_Walk",
		true,
		Enum.AnimationPriority.Movement,
		24,
		30,
		function(f: number): FrameSpec
			local t = f / 24
			local s = math.sin(t * tau)
			local bob = math.abs(s) * 0.08
			return {
				RootPos = Vector3.new(0, -0.05 + bob, 0),
				RootYaw = 4,
				Torso = { -8, 0, -5 * s },
				Head = { 5, 0, -4 + 3 * s },
				RightArm = { 20 + 5 * s, 28, -14 },
				LeftArm = { -26 * s, -10, 4 },
				RightLeg = { -28 * s, 4, 0 },
				LeftLeg = { 28 * s, -4, 0 },
			}
		end
	)

	-- 3. Sword Run: corrida anime inclinada para frente com braço direito/espada puxados para trás-direita
	local runId = buildSequence(
		"SwordPackRight_Run",
		true,
		Enum.AnimationPriority.Movement,
		16,
		30,
		function(f: number): FrameSpec
			local t = f / 16
			local s = math.sin(t * tau)
			local bob = math.abs(s) * 0.14
			return {
				RootPos = Vector3.new(0, -0.14 + bob, 0),
				RootYaw = 0,
				Torso = { -24, 0, -8 * s },
				Head = { 18, 0, 6 * s },
				RightArm = { 48 + 6 * s, 36, -18 },
				LeftArm = { -46 * s - 12, -14, 8 },
				RightLeg = { -46 * s, 4, 0 },
				LeftLeg = { 46 * s, -4, 0 },
			}
		end
	)

	-- 4. Sword Jump
	local jumpId = buildSequence(
		"SwordPackRight_Jump",
		false,
		Enum.AnimationPriority.Action,
		14,
		30,
		function(f: number): FrameSpec
			local t = math.min(1, f / 14)
			local lift = math.sin(t * math.pi) * 0.25
			return {
				RootPos = Vector3.new(0, 0.05 + lift, 0),
				RootYaw = 6,
				Torso = { -12, 0, 0 },
				Head = { 8, 0, -6 },
				RightArm = { 36, 34, -14 },
				LeftArm = { -54, -18, 10 },
				RightLeg = { -26, 5, 0 },
				LeftLeg = { 22, -5, 0 },
			}
		end
	)

	-- 5. Sword Fall
	local fallId = buildSequence(
		"SwordPackRight_Fall",
		true,
		Enum.AnimationPriority.Action,
		20,
		30,
		function(f: number): FrameSpec
			local t = f / 20
			local s = math.sin(t * tau)
			return {
				RootPos = Vector3.new(0, 0.08 + 0.04 * s, 0),
				RootYaw = 6,
				Torso = { -8, 0, 0 },
				Head = { 10, 0, -6 },
				RightArm = { 26 + 4 * s, 38, -16 },
				LeftArm = { -34 - 4 * s, -22, 8 },
				RightLeg = { -18 + 4 * s, 6, 0 },
				LeftLeg = { 16 - 4 * s, -6, 0 },
			}
		end
	)

	local result: SwordPackIds = {
		Idle = idleId,
		Walk = walkId,
		Run = runId,
		Jump = jumpId,
		Fall = fallId,
	}
	cachedIds = result
	return result
end

return SwordPackRightAnims
