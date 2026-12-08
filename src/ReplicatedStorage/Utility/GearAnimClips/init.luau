--!strict
-- GearAnimClips/init.luau
-- Catálogo R6 data-driven compartilhado entre cliente (poses/cues) e servidor (HitTimeFrac / Duration).

local ClipTypes = require(script:WaitForChild("ClipTypes"))
local ClipPlayer = require(script:WaitForChild("ClipPlayer"))

export type CueKind = ClipTypes.CueKind
export type AnimCue = ClipTypes.AnimCue
export type ClipSpec = ClipTypes.ClipSpec
export type BakedClip = ClipTypes.BakedClip
export type RigPose = ClipTypes.RigPose

local GearAnimClips = {}

local bakedById: { [string]: BakedClip } = {}

local function registerSpecs(modName: string)
	local mod = script:FindFirstChild(modName)
	if not mod or not mod:IsA("ModuleScript") then return end
	local raw = require(mod) :: { [string]: ClipSpec }
	for id, spec in pairs(raw) do
		bakedById[id] = ClipPlayer.Bake(spec)
	end
end

registerSpecs("SwordClips")
registerSpecs("HeavyClips")
registerSpecs("DaggersAndShieldClips")

local function resolveAttackKey(
	family: string,
	_weaponId: string?,
	kind: string,
	step: number?,
	variant: string?
): string?
	if variant == "Uppercut" or variant == "Downslam" then return nil end

	local hitIdx = math.clamp(step or 1, 1, 4)
	if family == "Sword" then
		return if kind == "M2" then "Sword_M2" else ("Sword_M1_" .. tostring(hitIdx))
	elseif family == "Katana" then
		return if kind == "M2" then "Katana_M2" else ("Katana_M1_" .. tostring(hitIdx))
	elseif family == "Greatsword" or family == "Hammer" then
		return if kind == "M2" then "Heavy_M2" else ("Heavy_M1_" .. tostring(hitIdx))
	elseif family == "Daggers" then
		return if kind == "M2" then "Daggers_M2" else ("Daggers_M1_" .. tostring(hitIdx))
	elseif family == "Shield" then
		return if kind == "M2" then "Shield_M2" else ("Shield_M1_" .. tostring(hitIdx))
	end
	return nil
end

function GearAnimClips.GetAttackClip(
	family: string,
	weaponId: string?,
	kind: string,
	step: number?,
	variant: string?
): BakedClip?
	local key = resolveAttackKey(family, weaponId, kind, step, variant)
	return if key then bakedById[key] else nil
end

function GearAnimClips.Sample(clip: BakedClip, prog: number, basePose: RigPose): RigPose
	return ClipPlayer.Sample(clip, prog, basePose)
end

function GearAnimClips.GetActionDuration(
	family: string,
	weaponId: string?,
	kind: string,
	step: number?,
	variant: string?,
	swingSpeed: number
): number?
	local clip = GearAnimClips.GetAttackClip(family, weaponId, kind, step, variant)
	if not clip then return nil end
	local spd = math.clamp(swingSpeed or 1.0, 0.72, 1.40)
	return clip.Duration / spd
end

function GearAnimClips.GetHitDelay(
	family: string,
	weaponId: string?,
	kind: string,
	step: number?,
	variant: string?,
	swingSpeed: number
): number?
	local clip = GearAnimClips.GetAttackClip(family, weaponId, kind, step, variant)
	if not clip then return nil end
	local spd = math.clamp(swingSpeed or 1.0, 0.72, 1.40)
	return (clip.Duration / spd) * clip.HitTimeFrac
end

return GearAnimClips
