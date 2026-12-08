--!strict

--[=[
	R6PoseMath — Matemática pura de juntas R6 (Motor6D) compatível com Roblox e Lune.
	Converte rotações e translações intuitivas em espaço do personagem (`pitch/yaw/roll` em graus)
	para o espaço local de `Motor6D.Transform` de cada uma das 6 partes R6 permitidas:
	`Torso` (RootJoint), `Head` (Neck), `Right Arm`, `Left Arm`, `Right Leg`, `Left Leg`.
	- Nunca inclui `HumanoidRootPart` (Zero Root Motion).
	- Nunca toca em juntas de armas (`GearWeld*`).
]=]

local isRoblox = typeof(game) == "Instance"

export type EasingStyleName = "Linear" | "CubicV2" | "Constant"
export type EasingDirectionName = "In" | "Out" | "InOut"

export type Quat = { number } -- { x, y, z, w }
export type Vec3Table = { number } -- { x, y, z }

export type JointPoseSpec = {
	RV: { number }, -- Rotation vector (axis * angle in radians, Motor6D local frame)
	Quat: Quat, -- Unit quaternion in Motor6D local frame
	Pos: Vec3Table, -- Translation offset in Motor6D local frame
	Style: EasingStyleName,
	Dir: EasingDirectionName,
}

export type KeyframeSpec = {
	Time: number,
	Name: string?,
	Joints: { [string]: JointPoseSpec },
}

export type MarkerSpec = {
	Time: number,
	Name: string,
	Value: string,
}

export type ClipSpec = {
	Name: string,
	Duration: number,
	Loop: boolean,
	Priority: string,
	NoTrail: boolean?,
	Keyframes: { KeyframeSpec },
	Markers: { MarkerSpec },
}

local R6PoseMath = {}

R6PoseMath.FRAME_TIME = 1 / 60

R6PoseMath.ALLOWED_R6_PARTS = table.freeze({
	["Torso"] = true,
	["Head"] = true,
	["Right Arm"] = true,
	["Left Arm"] = true,
	["Right Leg"] = true,
	["Left Leg"] = true,
})

R6PoseMath.PARENT_BY_PART = table.freeze({
	["Torso"] = "HumanoidRootPart",
	["Head"] = "Torso",
	["Right Arm"] = "Torso",
	["Left Arm"] = "Torso",
	["Right Leg"] = "Torso",
	["Left Leg"] = "Torso",
})

local TWO_PI = 2 * math.pi

local function qMul(a: Quat, b: Quat): Quat
	local ax, ay, az, aw = a[1], a[2], a[3], a[4]
	local bx, by, bz, bw = b[1], b[2], b[3], b[4]
	return {
		aw * bx + ax * bw + ay * bz - az * by,
		aw * by - ax * bz + ay * bw + az * bx,
		aw * bz + ax * by - ay * bx + az * bw,
		aw * bw - ax * bx - ay * by - az * bz,
	}
end

local function qConj(q: Quat): Quat
	return { -q[1], -q[2], -q[3], q[4] }
end

local function qNormalize(q: Quat): Quat
	local x, y, z, w = q[1], q[2], q[3], q[4]
	local len = math.sqrt(x * x + y * y + z * z + w * w)
	if len < 1e-12 then
		return { 0, 0, 0, 1 }
	end
	return { x / len, y / len, z / len, w / len }
end

local function qAxisAngle(ax: number, ay: number, az: number, rad: number): Quat
	local half = rad * 0.5
	local s = math.sin(half)
	return { ax * s, ay * s, az * s, math.cos(half) }
end

-- Euler XYZ (pitch X, yaw Y, roll Z) em radianos -> Quaternion R_x * R_y * R_z (ordem Roblox CFrame.Angles)
local function qFromEulerXYZ(rx: number, ry: number, rz: number): Quat
	local qx = qAxisAngle(1, 0, 0, rx)
	local qy = qAxisAngle(0, 1, 0, ry)
	local qz = qAxisAngle(0, 0, 1, rz)
	return qNormalize(qMul(qMul(qx, qy), qz))
end

local function qRotateVec(q: Quat, vx: number, vy: number, vz: number): Vec3Table
	local p: Quat = { vx, vy, vz, 0 }
	local r = qMul(qMul(q, p), qConj(q))
	return { r[1], r[2], r[3] }
end

local function qToRotVec(q: Quat): { number }
	local n = qNormalize(q)
	local s = math.sqrt(n[1] * n[1] + n[2] * n[2] + n[3] * n[3])
	if s < 1e-12 then
		return { 0, 0, 0 }
	end
	local angle = 2 * math.atan2(s, n[4])
	if angle > math.pi then
		angle -= TWO_PI
	elseif angle < -math.pi then
		angle += TWO_PI
	end
	return { (n[1] / s) * angle, (n[2] / s) * angle, (n[3] / s) * angle }
end

-- Orientações C0 padrão do R6 (Motor6D C0_rot == C1_rot em todas as 6 juntas)
local Q_ROOT_C0 = qFromEulerXYZ(-math.pi / 2, 0, math.pi)
local Q_RIGHT_C0 = qFromEulerXYZ(0, math.pi / 2, 0)
local Q_LEFT_C0 = qFromEulerXYZ(0, -math.pi / 2, 0)

local JOINT_C0_QUAT: { [string]: Quat } = {
	["Torso"] = Q_ROOT_C0,
	["Head"] = Q_ROOT_C0,
	["Right Arm"] = Q_RIGHT_C0,
	["Left Arm"] = Q_LEFT_C0,
	["Right Leg"] = Q_RIGHT_C0,
	["Left Leg"] = Q_LEFT_C0,
}

function R6PoseMath.RoundTime(seconds: number): number
	return math.floor(seconds * 1000 + 0.5) / 1000
end

function R6PoseMath.FrameTime(frameIndex: number): number
	return R6PoseMath.RoundTime(math.max(0, frameIndex) * R6PoseMath.FRAME_TIME)
end

--[=[
	Cria uma pose no espaço local do Motor6D correspondente à parte `partName`
	a partir de rotação em espaço do personagem (`pitchDeg`, `yawDeg`, `rollDeg`)
	e translação opcional (`tx`, `ty`, `tz`, apenas `Torso`).
]=]
function R6PoseMath.Pose(
	partName: string,
	pitchDeg: number,
	yawDeg: number,
	rollDeg: number,
	tx: number?,
	ty: number?,
	tz: number?,
	style: EasingStyleName?,
	dir: EasingDirectionName?
): JointPoseSpec
	assert(R6PoseMath.ALLOWED_R6_PARTS[partName], `Invalid R6 part for animation pose: {tostring(partName)}`)
	local c0q = JOINT_C0_QUAT[partName]
	local c0Inv = qConj(c0q)

	local charQuat = qFromEulerXYZ(math.rad(pitchDeg), math.rad(yawDeg), math.rad(rollDeg))
	local localQuat = qNormalize(qMul(qMul(c0Inv, charQuat), c0q))
	local localPos = qRotateVec(c0Inv, tx or 0, ty or 0, tz or 0)
	local rv = qToRotVec(localQuat)

	return table.freeze({
		RV = table.freeze(rv),
		Quat = table.freeze(localQuat),
		Pos = table.freeze(localPos),
		Style = style or "CubicV2",
		Dir = dir or "InOut",
	})
end

--- Constrói pose neutra (identidade) em qualquer parte R6 permitida.
function R6PoseMath.Rest(partName: string, style: EasingStyleName?, dir: EasingDirectionName?): JointPoseSpec
	return R6PoseMath.Pose(partName, 0, 0, 0, 0, 0, 0, style, dir)
end

--- Retorna o menor ângulo (em graus, `[0, 180]`) entre duas poses locais.
function R6PoseMath.AngleBetweenDeg(poseA: JointPoseSpec, poseB: JointPoseSpec): number
	local qa, qb = poseA.Quat, poseB.Quat
	local dot = math.abs(qa[1] * qb[1] + qa[2] * qb[2] + qa[3] * qb[3] + qa[4] * qb[4])
	dot = math.clamp(dot, 0, 1)
	return math.deg(2 * math.acos(dot))
end

function R6PoseMath.QuaternionOfRotVec(rvx: number, rvy: number, rvz: number): (number, number, number, number)
	local a = math.sqrt(rvx * rvx + rvy * rvy + rvz * rvz)
	if a < 1e-12 then
		return 0, 0, 0, 1
	end
	local s = math.sin(a * 0.5) / a
	return rvx * s, rvy * s, rvz * s, math.cos(a * 0.5)
end

function R6PoseMath.RotVecOfQuaternion(x: number, y: number, z: number, w: number): (number, number, number)
	local s = math.sqrt(x * x + y * y + z * z)
	if s < 1e-12 then
		return 0, 0, 0
	end
	local scale = 2 * math.atan2(s, w) / s
	return x * scale, y * scale, z * scale
end

function R6PoseMath.FlipRotVec(rv: { number }): { number }
	local a = math.sqrt(rv[1] * rv[1] + rv[2] * rv[2] + rv[3] * rv[3])
	if a < 1e-12 then
		return rv
	end
	local factor = -(TWO_PI - a) / a
	return { rv[1] * factor, rv[2] * factor, rv[3] * factor }
end

function R6PoseMath.NearestRotVecPair(va: { number }, vb: { number }): ({ number }, { number })
	local fa = R6PoseMath.FlipRotVec(va)
	local fb = R6PoseMath.FlipRotVec(vb)
	local function distSq(p: { number }, q: { number }): number
		local dx = p[1] - q[1]
		local dy = p[2] - q[2]
		local dz = p[3] - q[3]
		return dx * dx + dy * dy + dz * dz
	end
	local tie = 1e-5
	local best = distSq(va, vb)
	local pa, pb = va, vb
	local d1 = distSq(fa, vb)
	if d1 < best - tie then
		best, pa, pb = d1, fa, vb
	end
	local d2 = distSq(va, fb)
	if d2 < best - tie then
		best, pa, pb = d2, va, fb
	end
	local d3 = distSq(fa, fb)
	if d3 < best - tie then
		pa, pb = fa, fb
	end
	return pa, pb
end

function R6PoseMath.Ease(style: EasingStyleName, dir: EasingDirectionName, u: number): number
	local clamped = math.clamp(u, 0, 1)
	if style == "Linear" then
		return clamped
	elseif style == "Constant" then
		if dir == "In" then
			return if clamped > 0 then 1 else 0
		elseif dir == "Out" then
			return if clamped >= 1 then 1 else 0
		else
			return if clamped >= 0.5 then 1 else 0
		end
	elseif style == "CubicV2" then
		if dir == "In" then
			return clamped * clamped * clamped
		elseif dir == "Out" then
			local inv = 1 - clamped
			return 1 - inv * inv * inv
		else
			if clamped < 0.5 then
				return 4 * clamped * clamped * clamped
			else
				local k = -2 * clamped + 2
				return 1 - (k * k * k) * 0.5
			end
		end
	end
	return clamped
end

function R6PoseMath.ToRobloxCFrame(rvx: number, rvy: number, rvz: number, px: number, py: number, pz: number): any
	local mag = math.sqrt(rvx * rvx + rvy * rvy + rvz * rvz)
	if isRoblox then
		if mag < 1e-12 then
			return CFrame.new(px, py, pz)
		end
		local axis = Vector3.new(rvx / mag, rvy / mag, rvz / mag)
		return CFrame.fromAxisAngle(axis, mag) + Vector3.new(px, py, pz)
	end
	return {
		RV = { rvx, rvy, rvz },
		Position = { X = px, Y = py, Z = pz },
	}
end

--- Helper conciso para montar um Keyframe alinhado em frames (60 FPS).
function R6PoseMath.Key(frameIndex: number, joints: { [string]: JointPoseSpec }, name: string?): KeyframeSpec
	local frozenJoints = if table.isfrozen(joints) then joints else table.freeze(joints)
	return table.freeze({
		Time = R6PoseMath.FrameTime(frameIndex),
		Name = name,
		Joints = frozenJoints,
	})
end

function R6PoseMath.Mk(frameIndex: number, name: string, value: string?): MarkerSpec
	return table.freeze({
		Time = R6PoseMath.FrameTime(frameIndex),
		Name = name,
		Value = value or "",
	})
end

function R6PoseMath.Clip(def: {
	Name: string,
	TotalFrames: number,
	Loop: boolean?,
	Priority: string,
	NoTrail: boolean?,
	Keyframes: { KeyframeSpec },
	Markers: { MarkerSpec }?,
}): ClipSpec
	local kfs = table.clone(def.Keyframes)
	table.sort(kfs, function(a, b)
		return a.Time < b.Time
	end)
	local markers = if def.Markers ~= nil then table.clone(def.Markers) else {}
	table.sort(markers, function(a, b)
		return a.Time < b.Time
	end)
	return table.freeze({
		Name = def.Name,
		Duration = R6PoseMath.FrameTime(def.TotalFrames),
		Loop = def.Loop == true,
		Priority = def.Priority,
		NoTrail = def.NoTrail == true,
		Keyframes = table.freeze(kfs),
		Markers = table.freeze(markers),
	})
end

return table.freeze(R6PoseMath)
