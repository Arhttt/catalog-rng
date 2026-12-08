--!strict
-- R6GearCombatBridge.luau
-- Ponte de animações de combate R6 entre R6AnimationLibrary (57 fichas 60 FPS) e LocomotionController.
-- NUNCA altera a locomoção base do personagem nem toca em GearWeld* (Grip Lock inviolável).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local R6AnimationLibrary = require(script.Parent:WaitForChild("R6AnimationLibrary"))
local R6PoseMath = R6AnimationLibrary.PoseMath

local Utility = ReplicatedStorage:WaitForChild("Utility")
local GearAnimRegistry = require(Utility:WaitForChild("GearAnimRegistry"))

export type ActionCue = {
	T: number,
	Kind: string,
}

type CompiledJoint = {
	Times: { number },
	RVs: { { number } },
	Pos: { { number } },
	Styles: { R6PoseMath.EasingStyleName },
	Dirs: { R6PoseMath.EasingDirectionName },
	VA: { { number } },
	VB: { { number } },
}

type CompiledClip = {
	Spec: R6PoseMath.ClipSpec,
	Joints: { [string]: CompiledJoint },
	Cues: { ActionCue },
}

local R6GearCombatBridge = {}

local PART_TO_MOTOR: { [string]: string } = {
	["Torso"] = "RootJoint",
	["Head"] = "Neck",
	["Right Arm"] = "Right Shoulder",
	["Left Arm"] = "Left Shoulder",
	["Right Leg"] = "Right Hip",
	["Left Leg"] = "Left Hip",
}

local compiledCache: { [string]: CompiledClip } = {}

local function compileClip(name: string): CompiledClip?
	local cached = compiledCache[name]
	if cached then return cached end

	local spec = R6AnimationLibrary.GetClip(name)
	if not spec then return nil end

	local joints: { [string]: CompiledJoint } = {}
	for _, kf in ipairs(spec.Keyframes) do
		for partName, jp in pairs(kf.Joints) do
			if PART_TO_MOTOR[partName] then
				local jt = joints[partName]
				if not jt then
					jt = {
						Times = {},
						RVs = {},
						Pos = {},
						Styles = {},
						Dirs = {},
						VA = {},
						VB = {},
					}
					joints[partName] = jt
				end
				table.insert(jt.Times, kf.Time)
				table.insert(jt.RVs, jp.RV)
				table.insert(jt.Pos, jp.Pos)
				table.insert(jt.Styles, jp.Style)
				table.insert(jt.Dirs, jp.Dir)
			end
		end
	end

	for _, jt in pairs(joints) do
		local n = #jt.Times
		for i = 1, n - 1 do
			local va, vb = R6PoseMath.NearestRotVecPair(jt.RVs[i], jt.RVs[i + 1])
			jt.VA[i] = va
			jt.VB[i] = vb
		end
	end

	local cues: { ActionCue } = {}
	local dur = math.max(0.05, spec.Duration)
	for _, mk in ipairs(spec.Markers) do
		local tFrac = math.clamp(mk.Time / dur, 0, 1)
		local kind = mk.Name
		if mk.Name == "Hit" or mk.Name == "Impact" then
			kind = "Hit"
		elseif mk.Name == "TrailOn" then
			kind = "TrailOn"
		elseif mk.Name == "TrailOff" then
			kind = "TrailOff"
		elseif mk.Name == "VFX" then
			kind = "VFX"
		elseif mk.Name == "SFX" then
			kind = "SFX"
		elseif mk.Name == "Deflect" then
			kind = "Deflect"
		end
		table.insert(cues, { T = tFrac, Kind = kind })
	end
	table.sort(cues, function(a, b)
		return a.T < b.T
	end)

	local compiled: CompiledClip = {
		Spec = spec,
		Joints = joints,
		Cues = cues,
	}
	compiledCache[name] = compiled
	return compiled
end

local function sampleJointCFrame(jt: CompiledJoint, t: number): CFrame
	local n = #jt.Times
	local rv: { number }
	local pos: { number }

	if n <= 1 or t <= jt.Times[1] then
		rv = jt.RVs[1]
		pos = jt.Pos[1]
	elseif t >= jt.Times[n] then
		rv = if n >= 2 and jt.VB[n - 1] then jt.VB[n - 1] else jt.RVs[n]
		pos = jt.Pos[n]
	else
		local lo = 1
		for i = 1, n - 1 do
			if t <= jt.Times[i + 1] then
				lo = i
				break
			end
		end
		local hi = lo + 1
		local span = math.max(1e-5, jt.Times[hi] - jt.Times[lo])
		local u = math.clamp((t - jt.Times[lo]) / span, 0, 1)
		local alpha = R6PoseMath.Ease(jt.Styles[lo], jt.Dirs[lo], u)
		local va, vb = jt.VA[lo], jt.VB[lo]
		rv = {
			va[1] + (vb[1] - va[1]) * alpha,
			va[2] + (vb[2] - va[2]) * alpha,
			va[3] + (vb[3] - va[3]) * alpha,
		}
		local pA, pB = jt.Pos[lo], jt.Pos[hi]
		pos = {
			pA[1] + (pB[1] - pA[1]) * alpha,
			pA[2] + (pB[2] - pA[2]) * alpha,
			pA[3] + (pB[3] - pA[3]) * alpha,
		}
	end

	return R6PoseMath.ToRobloxCFrame(rv[1], rv[2], rv[3], pos[1], pos[2], pos[3]) :: CFrame
end

local function toMotorSpace(motor: Motor6D, charRot: CFrame): CFrame
	local c0Rot = motor.C0.Rotation
	return c0Rot:Inverse() * charRot * c0Rot
end

local HEAVY_BLOCK_WEAPONS: { [string]: boolean } = {
	ban_hammer = true,
	sledge_hammer = true,
	darkheart = true,
	rainbow_periastron = true,
	ivory_periastron = true,
}

local DUAL_BLOCK_WEAPONS: { [string]: boolean } = {
	dual_darkhearts = true,
	ice_dagger = true,
}

local SWORD_M1_CLIPS = {
	"Escudo_M1",
	"DualDarkheart_M2",
	"Escudo_M3",
	"DualDarkheart_M4",
}

function R6GearCombatBridge.GetClipName(
	weaponId: string?,
	family: string?,
	kind: string,
	step: number?,
	variant: string?,
	skillSlot: number?
): string?
	local wId = weaponId or ""
	local fam = family or ""

	if kind == "Parry" then
		return "Global_ParrySuccess"
	elseif kind == "GuardBreak" then
		return "Global_GuardBreak"
	elseif kind == "Block" or kind == "BlockedHit" then
		local isHit = (kind == "BlockedHit")
		if HEAVY_BLOCK_WEAPONS[wId] or fam == "Hammer" or fam == "Greatsword" then
			return if isHit then "BanHammer_BlockHit" else "BanHammer_Block"
		elseif DUAL_BLOCK_WEAPONS[wId] or fam == "Daggers" then
			return if isHit then "DualDarkheart_BlockHit" else "DualDarkheart_Block"
		end
		return if isHit then "Escudo_BlockHit" else "Escudo_Block"
	end

	local s = math.clamp(step or 1, 1, 4)

	-- 1) Hammer & Greatsword (BanHammer + Sledge + Darkheart + Rainbow/Ivory Periastron)
	if wId == "ban_hammer" or fam == "Hammer" or fam == "Greatsword" then
		if kind == "Skill" then return if skillSlot == 2 then "BanHammer_Skill2" else "BanHammer_Skill1" end
		if kind == "M2" then return "BanHammer_M4" end
		if variant == "Uppercut" then return "BanHammer_Uppercut" end
		if variant == "Downslam" then return "BanHammer_Downslam" end
		return "BanHammer_M" .. tostring(s)
	end

	-- 2) Daggers (Dual Darkhearts + Icedagger)
	if wId == "dual_darkhearts" or fam == "Daggers" then
		if kind == "Skill" then return if skillSlot == 2 then "DualDarkheart_Skill2" else "DualDarkheart_Skill1" end
		if kind == "M2" then return "DualDarkheart_Skill3" end
		if variant == "Uppercut" then return "DualDarkheart_Uppercut" end
		if variant == "Downslam" then return "DualDarkheart_Downslam" end
		return "DualDarkheart_M" .. tostring(s)
	end

	-- 3) Shield (Korblox Sword & Shield)
	if wId == "korblox_shield" or fam == "Shield" then
		if kind == "Skill" then return if skillSlot == 2 then "Escudo_Skill2" else "Escudo_Skill1" end
		if kind == "M2" then return "Escudo_M4" end
		if variant == "Uppercut" then return "Escudo_Uppercut" end
		if variant == "Downslam" then return "Escudo_Downslam" end
		return "Escudo_M" .. tostring(s)
	end

	-- 4) Swords & Katana (Linked Sword, Firebrand, Ronin Katana, Venomshank, Illumina, Azure Periastron)
	if fam == "Sword" or fam == "Katana" then
		if kind == "Skill" then return if skillSlot == 2 then "DualDarkheart_Skill4" else "DualDarkheart_Skill1" end
		if kind == "M2" then return "BanHammer_M3" end
		if variant == "Uppercut" then return "DualDarkheart_Uppercut" end
		if variant == "Downslam" then return "DualDarkheart_Downslam" end
		return SWORD_M1_CLIPS[s]
	end

	-- 5) Ranged / Staff / Potion / Coil preservam poses dedicadas em GearAnimRegistry para M1/M2/Skill
	return nil
end

function R6GearCombatBridge.GetClip(name: string): R6PoseMath.ClipSpec?
	return R6AnimationLibrary.GetClip(name)
end

function R6GearCombatBridge.GetActionDuration(clipName: string, swingSpeed: number?): number
	local spec = R6AnimationLibrary.GetClip(clipName)
	local baseDur = if spec then math.max(0.18, spec.Duration) else 0.42
	local spd = math.clamp(swingSpeed or 1.0, 0.5, 2.2)
	return baseDur / spd
end

function R6GearCombatBridge.GetActionCues(clipName: string): { ActionCue }
	local compiled = compileClip(clipName)
	if not compiled then return {} end
	return compiled.Cues
end

function R6GearCombatBridge.ApplyCombatClipPose(
	motors: { [string]: Motor6D },
	cache: { [string]: CFrame },
	clipName: string,
	prog: number,
	basePose: GearAnimRegistry.RigPose,
	alpha: number,
	keepLegsFromBase: boolean?
): boolean
	local compiled = compileClip(clipName)
	if not compiled then return false end

	local spec = compiled.Spec
	local p = math.clamp(prog, 0, 1)
	local t = p * spec.Duration

	-- Calcula blend suave nas pontas quando não for loop contínuo (Block)
	local clipWeight = 1.0
	if not spec.Loop then
		if p < 0.08 then
			clipWeight = p / 0.08
		elseif p > 0.88 then
			clipWeight = (1.0 - p) / 0.12
		end
		clipWeight = math.clamp(clipWeight, 0, 1)
	end

	local rootJoint = motors.RootJoint or motors["Root Hip"]
	if rootJoint and rootJoint.Parent then
		local baseRot = toMotorSpace(rootJoint, basePose.Torso)
		local basePosLocal = rootJoint.C0.Rotation:Inverse() * basePose.RootPos
		local baseCF = CFrame.new(basePosLocal) * baseRot

		local jt = compiled.Joints["Torso"]
		local targetCF = if jt then baseCF:Lerp(sampleJointCFrame(jt, t), clipWeight) else baseCF
		local prev = cache.RootJoint or rootJoint.Transform
		local nextCF = prev:Lerp(targetCF, alpha)
		cache.RootJoint = nextCF
		rootJoint.Transform = nextCF
	end

	local jointDefs: { { Part: string, Motor: string, BaseRot: CFrame, IsLeg: boolean } } = {
		{ Part = "Head", Motor = "Neck", BaseRot = basePose.Head, IsLeg = false },
		{ Part = "Right Arm", Motor = "Right Shoulder", BaseRot = basePose.RightArm, IsLeg = false },
		{ Part = "Left Arm", Motor = "Left Shoulder", BaseRot = basePose.LeftArm, IsLeg = false },
		{ Part = "Right Leg", Motor = "Right Hip", BaseRot = basePose.RightLeg, IsLeg = true },
		{ Part = "Left Leg", Motor = "Left Hip", BaseRot = basePose.LeftLeg, IsLeg = true },
	}

	for _, info in ipairs(jointDefs) do
		local m = motors[info.Motor]
		if m and m.Parent then
			local baseCF = toMotorSpace(m, info.BaseRot)
			local jt = compiled.Joints[info.Part]
			local targetCF: CFrame
			if jt and not (keepLegsFromBase and info.IsLeg) then
				targetCF = baseCF:Lerp(sampleJointCFrame(jt, t), clipWeight)
			else
				targetCF = baseCF
			end
			local prev = cache[info.Motor] or m.Transform
			local nextCF = prev:Lerp(targetCF, alpha)
			cache[info.Motor] = nextCF
			m.Transform = nextCF
		end
	end

	-- Mantém pulsos virtuais do GearAnimRegistry em alinhamento suave (nunca toca em GearWeld*)
	for _, wInfo in ipairs({
		{ Name = "RightGearGrip", Rot = basePose.RightWrist },
		{ Name = "LeftGearGrip", Rot = basePose.LeftWrist },
	}) do
		local wm = motors[wInfo.Name]
		if wm and wm.Parent then
			local targetCF = toMotorSpace(wm, wInfo.Rot)
			local prev = cache[wInfo.Name] or wm.Transform
			local nextCF = prev:Lerp(targetCF, alpha)
			cache[wInfo.Name] = nextCF
			wm.Transform = nextCF
		end
	end

	return true
end

return R6GearCombatBridge
