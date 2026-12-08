--!strict
-- ClipPlayer.luau
-- Pré-bake de ClipSpec -> BakedClip no boot e amostragem R6 O(log N)/O(N<=16) sem alocação extra.

local ClipTypes = require(script.Parent:WaitForChild("ClipTypes"))

local ClipPlayer = {}

local function euler(pitchX: number, rollY: number, yawZ: number): CFrame
	return CFrame.fromEulerAnglesYXZ(-math.rad(pitchX), math.rad(yawZ), math.rad(rollY))
end

local function blendPoses(
	a: ClipTypes.RigPose,
	b: ClipTypes.RigPose,
	alpha: number,
	allowSpin: boolean?
): ClipTypes.RigPose
	local t = math.clamp(alpha, 0, 1)
	return {
		RootPos = a.RootPos:Lerp(b.RootPos, t),
		Torso = a.Torso:Lerp(b.Torso, t),
		Head = a.Head:Lerp(b.Head, t),
		RightArm = a.RightArm:Lerp(b.RightArm, t),
		LeftArm = a.LeftArm:Lerp(b.LeftArm, t),
		RightLeg = a.RightLeg:Lerp(b.RightLeg, t),
		LeftLeg = a.LeftLeg:Lerp(b.LeftLeg, t),
		RightWrist = a.RightWrist:Lerp(b.RightWrist, t),
		LeftWrist = a.LeftWrist:Lerp(b.LeftWrist, t),
		AllowSpin = allowSpin or a.AllowSpin or b.AllowSpin,
	}
end

function ClipPlayer.Bake(spec: ClipTypes.ClipSpec): ClipTypes.BakedClip
	local bakedFrames: { ClipTypes.BakedFrame } = table.create(#spec.Frames)
	for i, row in ipairs(spec.Frames) do
		bakedFrames[i] = {
			T = row[1],
			RootPos = Vector3.new(row[2], row[3], row[4]),
			Torso = euler(row[5], row[6], row[7]),
			Head = euler(row[8], row[9], row[10]),
			RightArm = euler(row[11], row[12], row[13]),
			LeftArm = euler(row[14], row[15], row[16]),
			RightLeg = euler(row[17], row[18], row[19]),
			LeftLeg = euler(row[20], row[21], row[22]),
			RightWrist = euler(row[23], row[24], row[25]),
			LeftWrist = euler(row[26], row[27], row[28]),
		}
	end

	return {
		Id = spec.Id,
		Duration = spec.Duration,
		HitTimeFrac = spec.HitTimeFrac,
		AllowSpin = spec.AllowSpin,
		Cues = spec.Cues,
		Frames = bakedFrames,
	}
end

function ClipPlayer.Sample(clip: ClipTypes.BakedClip, prog: number, basePose: ClipTypes.RigPose): ClipTypes.RigPose
	local frames = clip.Frames
	local n = #frames
	if n == 0 then return basePose end

	local p = math.clamp(prog, 0, 1)
	local pose: ClipTypes.RigPose

	if p <= frames[1].T or n == 1 then
		local f = frames[1]
		pose = {
			RootPos = f.RootPos,
			Torso = f.Torso,
			Head = f.Head,
			RightArm = f.RightArm,
			LeftArm = f.LeftArm,
			RightLeg = f.RightLeg,
			LeftLeg = f.LeftLeg,
			RightWrist = f.RightWrist,
			LeftWrist = f.LeftWrist,
			AllowSpin = clip.AllowSpin,
		}
	elseif p >= frames[n].T then
		local f = frames[n]
		pose = {
			RootPos = f.RootPos,
			Torso = f.Torso,
			Head = f.Head,
			RightArm = f.RightArm,
			LeftArm = f.LeftArm,
			RightLeg = f.RightLeg,
			LeftLeg = f.LeftLeg,
			RightWrist = f.RightWrist,
			LeftWrist = f.LeftWrist,
			AllowSpin = clip.AllowSpin,
		}
	else
		local lo = 1
		for i = 1, n - 1 do
			if p <= frames[i + 1].T then
				lo = i
				break
			end
		end
		local a = frames[lo]
		local b = frames[lo + 1]
		local span = math.max(1e-4, b.T - a.T)
		local k = math.clamp((p - a.T) / span, 0, 1)
		pose = {
			RootPos = a.RootPos:Lerp(b.RootPos, k),
			Torso = a.Torso:Lerp(b.Torso, k),
			Head = a.Head:Lerp(b.Head, k),
			RightArm = a.RightArm:Lerp(b.RightArm, k),
			LeftArm = a.LeftArm:Lerp(b.LeftArm, k),
			RightLeg = a.RightLeg:Lerp(b.RightLeg, k),
			LeftLeg = a.LeftLeg:Lerp(b.LeftLeg, k),
			RightWrist = a.RightWrist:Lerp(b.RightWrist, k),
			LeftWrist = a.LeftWrist:Lerp(b.LeftWrist, k),
			AllowSpin = clip.AllowSpin,
		}
	end

	-- Blend suave entrada/saída com basePose (Idle/Walk/Run)
	if p < 0.08 then
		return blendPoses(basePose, pose, p / 0.08, clip.AllowSpin)
	elseif p > 0.88 then
		return blendPoses(pose, basePose, (p - 0.88) / 0.12, clip.AllowSpin)
	end
	return pose
end

return ClipPlayer
