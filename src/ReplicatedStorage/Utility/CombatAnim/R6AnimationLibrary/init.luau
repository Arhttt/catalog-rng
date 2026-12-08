--!strict

--[=[
	R6AnimationLibrary — Catálogo completo das 57 fichas R6 (GDD 08).
	- 15 fichas `Global_*`
	- 14 fichas `DualDarkheart_*`
	- 14 fichas `BanHammer_*`
	- 14 fichas `Escudo_*`
	Expõe consultas imutáveis e `BuildKeyframeSequence(name)` seguindo o padrão
	LihFolk `Authoring Clips in Code.md` (`HumanoidRootPart` weight 0 no topo).
]=]

local isRoblox = typeof(game) == "Instance"

local R6PoseMath = if isRoblox then require(script:WaitForChild("R6PoseMath")) else require("./R6PoseMath")
local GlobalClips = if isRoblox then require(script:WaitForChild("GlobalClips")) else require("./GlobalClips")
local DualDarkheartClips = if isRoblox
	then require(script:WaitForChild("DualDarkheartClips"))
	else require("./DualDarkheartClips")
local BanHammerClips = if isRoblox then require(script:WaitForChild("BanHammerClips")) else require("./BanHammerClips")
local EscudoClips = if isRoblox then require(script:WaitForChild("EscudoClips")) else require("./EscudoClips")

export type ClipSpec = R6PoseMath.ClipSpec

local clipsMap: { [string]: ClipSpec } = {}

local function registerBank(bank: { [string]: ClipSpec })
	for name, spec in pairs(bank) do
		assert(clipsMap[name] == nil, `Duplicate R6 clip name: {name}`)
		clipsMap[name] = spec
	end
end

registerBank(GlobalClips)
registerBank(DualDarkheartClips)
registerBank(BanHammerClips)
registerBank(EscudoClips)

local allNames: { string } = {}
for name in pairs(clipsMap) do
	table.insert(allNames, name)
end
table.sort(allNames)

local PRIORITY_ENUM_BY_NAME: { [string]: any } = if isRoblox
	then {
		Core = Enum.AnimationPriority.Core,
		Idle = Enum.AnimationPriority.Idle,
		Movement = Enum.AnimationPriority.Movement,
		Action = Enum.AnimationPriority.Action,
		Action2 = Enum.AnimationPriority.Action2,
		Action3 = Enum.AnimationPriority.Action3,
		Action4 = Enum.AnimationPriority.Action4,
	}
	else {}

local STYLE_ENUM_BY_NAME: { [string]: any } = if isRoblox
	then {
		Linear = Enum.PoseEasingStyle.Linear,
		CubicV2 = Enum.PoseEasingStyle.CubicV2,
		Constant = Enum.PoseEasingStyle.Constant,
	}
	else {}

local DIR_ENUM_BY_NAME: { [string]: any } = if isRoblox
	then {
		In = Enum.PoseEasingDirection.In,
		Out = Enum.PoseEasingDirection.Out,
		InOut = Enum.PoseEasingDirection.InOut,
	}
	else {}

local R6AnimationLibrary = {}
R6AnimationLibrary.PoseMath = R6PoseMath
R6AnimationLibrary.Clips = table.freeze(clipsMap)

function R6AnimationLibrary.GetClip(name: string): ClipSpec?
	if type(name) ~= "string" then return nil end
	return clipsMap[name]
end

function R6AnimationLibrary.GetAllClipNames(): { string }
	return table.clone(allNames)
end

function R6AnimationLibrary.GetClipCount(): number
	return #allNames
end

function R6AnimationLibrary.GetClipsByPrefix(prefix: string): { ClipSpec }
	local list: { ClipSpec } = {}
	for _, name in ipairs(allNames) do
		if string.sub(name, 1, #prefix) == prefix then table.insert(list, clipsMap[name]) end
	end
	return list
end

--[=[
	Constrói uma `KeyframeSequence` Roblox oficial a partir de uma ficha R6
	(seguindo `Authoring Clips in Code.md`: root `HumanoidRootPart` weight 0,
	`Torso` filho, demais membros sob `Torso`, grid `1ms` e `CubicV2`).
]=]
function R6AnimationLibrary.BuildKeyframeSequence(name: string): KeyframeSequence?
	if not isRoblox then return nil end
	local spec = clipsMap[name]
	if spec == nil then return nil end

	local ks = Instance.new("KeyframeSequence")
	ks.Name = spec.Name
	ks.Loop = spec.Loop
	ks.Priority = PRIORITY_ENUM_BY_NAME[spec.Priority] or Enum.AnimationPriority.Action
	if spec.NoTrail then ks:SetAttribute("VFXNoTrail", true) end

	local byTime: { [number]: Keyframe } = {}
	local function keyframeAt(t: number): Keyframe
		local rt = R6PoseMath.RoundTime(t)
		local existing = byTime[rt]
		if existing ~= nil then return existing end
		local kf = Instance.new("Keyframe")
		kf.Time = rt
		ks:AddKeyframe(kf)
		byTime[rt] = kf
		return kf
	end

	for _, kfSpec in ipairs(spec.Keyframes) do
		local kf = keyframeAt(kfSpec.Time)
		if type(kfSpec.Name) == "string" and kfSpec.Name ~= "" then kf.Name = kfSpec.Name end

		local madePoses: { [string]: Pose } = {}
		local function ensurePose(partName: string): Pose
			local existing = madePoses[partName]
			if existing ~= nil then return existing end
			local p = Instance.new("Pose")
			p.Name = partName
			p.Weight = 0
			local parentName = (R6PoseMath.PARENT_BY_PART :: any)[partName]
			if parentName ~= nil then
				ensurePose(parentName):AddSubPose(p)
			else
				kf:AddPose(p)
			end
			madePoses[partName] = p
			return p
		end

		for partName, jointPose in pairs(kfSpec.Joints) do
			if (R6PoseMath.ALLOWED_R6_PARTS :: any)[partName] then
				local pose = ensurePose(partName)
				pose.CFrame = R6PoseMath.ToRobloxCFrame(
					jointPose.RV[1],
					jointPose.RV[2],
					jointPose.RV[3],
					jointPose.Pos[1],
					jointPose.Pos[2],
					jointPose.Pos[3]
				)
				pose.Weight = 1
				pose.EasingStyle = STYLE_ENUM_BY_NAME[jointPose.Style] or Enum.PoseEasingStyle.CubicV2
				pose.EasingDirection = DIR_ENUM_BY_NAME[jointPose.Dir] or Enum.PoseEasingDirection.InOut
			end
		end
	end

	for _, mkSpec in ipairs(spec.Markers) do
		local mk = Instance.new("KeyframeMarker")
		mk.Name = mkSpec.Name
		mk.Value = mkSpec.Value
		keyframeAt(mkSpec.Time):AddMarker(mk)
	end

	return ks
end

return table.freeze(R6AnimationLibrary)
