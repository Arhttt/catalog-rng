--!strict
-- CombatVFXBridge.luau
-- Integra LihFolkVFX + LihFolkVFX_Abilities + LihFolkVFX_Void às 29 Gears do Catalog RNG,
-- com Rolling Hit-Stop Budget (140ms / 0.6s), Camera Shake seguro para 30 FPS mobile e FOV Punch finito.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config")
local WeaponsData = require(Config:WaitForChild("WeaponsData"))

local Utility = ReplicatedStorage:WaitForChild("Utility")
local LihFolkFolder = Utility:WaitForChild("LihFolk")
local LihFolkVFX = require(LihFolkFolder:WaitForChild("LihFolkVFX"))
local LihFolkVFX_Abilities = require(LihFolkFolder:WaitForChild("LihFolkVFX_Abilities"))
local LihFolkVFX_Void = require(LihFolkFolder:WaitForChild("LihFolkVFX_Void"))

local CombatVFXBridge = {}

local HITSTOP_BUDGET = 0.14
local HITSTOP_WINDOW = 0.60
local HITSTOP_RESERVE_FLOOR = 0.06
local HITSTOP_MAX_SINGLE = 0.10
local MAX_TRAUMA_PER_SECOND = 0.60
local MAX_SHAKE_FPS_RATIO = 0.40

local VOID_WEAPONS: { [string]: boolean } = {
	dual_darkhearts = true,
	darkheart = true,
	subspace_tripmine = true,
	ivory_periastron = true,
	azure_periastron = true,
	crimson_staff = true,
}

local ELEMENT_BY_WEAPON: { [string]: string } = {
	classic_sword = "teal",
	firebrand = "fire",
	ronin_katana = "violet",
	venomshank = "teal",
	illumina = "holy",
	ice_dagger = "ice",
	dual_darkhearts = "void",
	sledge_hammer = "fire",
	ban_hammer = "fire",
	darkheart = "void",
	rainbow_periastron = "holy",
	korblox_shield = "ice",
	paintball_gun = "plasma",
	bamboo_blowgun = "teal",
	hyperlaser_gun = "plasma",
	rocket_launcher = "fire",
	red_hyperlaser = "fire",
	subspace_tripmine = "void",
	ice_staff = "ice",
	crimson_staff = "void",
	bloxy_cola = "heal",
	healing_potion = "heal",
	ninja_blink_potion = "violet",
	epicsauce = "fire",
	speed_coil = "lightning",
	gravity_coil = "violet",
	ivory_periastron = "void",
	azure_periastron = "void",
	golden_boombox = "holy",
}

type HitStopRecord = { Time: number, Duration: number }
type TraumaRecord = { Time: number, Amount: number }

local initialized = false
local reducedMotion = false
local shakeScale = 1.0
local smoothedFps = 60.0

local hitStopLog: { HitStopRecord } = {}
local sourceTraumaLog: { [string]: { TraumaRecord } } = {}

local function getLocalRootPos(): Vector3?
	local lp = Players.LocalPlayer
	local char = if lp then lp.Character else nil
	local root = if char then char:FindFirstChild("HumanoidRootPart") else nil
	return if root and root:IsA("BasePart") then root.Position else nil
end

local function pruneHitStop(now: number): number
	local used = 0
	local kept: { HitStopRecord } = {}
	for _, rec in ipairs(hitStopLog) do
		if now - rec.Time <= HITSTOP_WINDOW then
			used += rec.Duration
			table.insert(kept, rec)
		end
	end
	hitStopLog = kept
	return used
end

function CombatVFXBridge.Init()
	if initialized then return end
	initialized = true
	if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
		LihFolkVFX.Config.quality = 0.65
		LihFolkVFX_Abilities.Config.quality = 0.65
		LihFolkVFX_Void.Config.quality = 0.65
	end
end

function CombatVFXBridge.RequestHitStop(duration: number, reserve: boolean?): number
	if reducedMotion or type(duration) ~= "number" or duration <= 0 then return 0 end
	local now = os.clock()
	local used = pruneHitStop(now)
	local available = if reserve == true
		then math.max(0, HITSTOP_BUDGET - used)
		else math.max(0, (HITSTOP_BUDGET - HITSTOP_RESERVE_FLOOR) - used)
	local granted = math.min(duration, available, HITSTOP_MAX_SINGLE)
	if granted <= 0.001 then return 0 end
	table.insert(hitStopLog, { Time = now, Duration = granted })
	return granted
end

function CombatVFXBridge.TriggerShake(sourceKey: string, trauma: number, duration: number, pos: Vector3?)
	if reducedMotion or trauma <= 0 or duration <= 0 then return end
	local now = os.clock()
	local list = sourceTraumaLog[sourceKey]
	local used = 0
	local kept: { TraumaRecord } = {}
	if list then
		for _, rec in ipairs(list) do
			if now - rec.Time <= 1.0 then
				used += rec.Amount
				table.insert(kept, rec)
			end
		end
	end

	local room = math.max(0, MAX_TRAUMA_PER_SECOND - used)
	local effective = math.min(trauma, room) * shakeScale
	if effective > 0.01 then
		table.insert(kept, { Time = now, Amount = effective })
		sourceTraumaLog[sourceKey] = kept
		local safeFreq = math.min(22, math.max(1, smoothedFps * MAX_SHAKE_FPS_RATIO))
		pcall(function()
			LihFolkVFX_Abilities.CameraShake(effective, duration, {
				position = pos,
				frequency = safeFreq,
				far = 110,
			})
		end)
	elseif #kept > 0 then
		sourceTraumaLog[sourceKey] = kept
	else
		sourceTraumaLog[sourceKey] = nil
	end
end

function CombatVFXBridge.Step(dt: number)
	if dt > 0 and dt < 0.25 then
		local instFps = math.clamp(1 / dt, 15, 240)
		smoothedFps = smoothedFps * 0.9 + instFps * 0.1
	end
end

local function resolveElement(weaponId: string?): string
	if weaponId and ELEMENT_BY_WEAPON[weaponId] then return ELEMENT_BY_WEAPON[weaponId] end
	return "teal"
end

function CombatVFXBridge.PlayAttack(
	char: Model,
	weaponId: string?,
	kind: string,
	step: number,
	variant: string?,
	rangeVal: number?
)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end

	local wId = weaponId or ""
	local weapon = WeaponsData.GetById(wId)
	local arch = if weapon then weapon.Archetype else "Sword"
	local elem = resolveElement(wId)

	-- Apenas ataques melee / arcos recebem crescentes frontais LihFolkVFX
	if arch == "Ranged" or arch == "Staff" or arch == "Potion" or arch == "Coil" then return end

	local lpChar = Players.LocalPlayer.Character
	local isLocal = lpChar ~= nil and char == lpChar
	local scale = math.clamp((rangeVal or (if weapon then weapon.Range else 8)) / 8.5, 0.75, 1.55)
	local forwardCF = root.CFrame * CFrame.new(0, 0.2, -2.4)
	local flipRoll = if step % 2 == 1 then math.rad(-22) else math.rad(22)
	if variant == "Uppercut" then
		flipRoll = math.rad(72)
	elseif variant == "Downslam" then
		flipRoll = math.rad(-85)
	end

	pcall(function()
		if kind == "M2" or arch == "Hammer" or arch == "Greatsword" then
			LihFolkVFX.play("OverheadCleave", forwardCF * CFrame.Angles(0, 0, flipRoll * 0.35), {
				element = elem,
				scale = scale,
				important = isLocal,
			})
		elseif arch == "Daggers" then
			LihFolkVFX.play("CrescentDouble", forwardCF * CFrame.Angles(0, 0, flipRoll), {
				element = elem,
				scale = scale * 0.92,
				important = isLocal,
			})
		else
			LihFolkVFX.play("SlashSweep", forwardCF * CFrame.Angles(0, 0, flipRoll), {
				element = elem,
				scale = scale,
				important = isLocal,
			})
		end
	end)
end

function CombatVFXBridge.PlaySkill(
	char: Model,
	weaponId: string?,
	slot: number,
	skillKind: string,
	rangeVal: number?,
	_startPos: Vector3?,
	targetPos: Vector3?
)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end

	local wId = weaponId or ""
	local weapon = WeaponsData.GetById(wId)
	local elem = resolveElement(wId)
	local lpChar = Players.LocalPlayer.Character
	local isLocal = lpChar ~= nil and (char == lpChar)
	local impactPos = targetPos or (root.Position + root.CFrame.LookVector * math.min(rangeVal or 10, 14))

	pcall(function()
		if VOID_WEAPONS[wId] then
			local accent = if weapon then weapon.AccentColor else Color3.fromRGB(160, 100, 255)
			LihFolkVFX_Void.VoidImpact(CFrame.new(impactPos), {
				tint = accent,
				scale = if slot == 2 then 1.05 else 0.78,
			})
		elseif skillKind == "ShieldBastion" or wId == "korblox_shield" then
			local h = LihFolkVFX_Abilities.Shield(char, {
				element = "ice",
				duration = 0.85,
				important = isLocal,
			})
			if h and h.Destroy then
				task.delay(0.9, function()
					pcall(function()
						h:Destroy()
					end)
				end)
			end
		elseif skillKind == "DrinkBuff" then
			LihFolkVFX_Abilities.Heal(char, { element = "heal", important = isLocal })
		elseif wId == "ice_staff" then
			LihFolkVFX.play(
				"IceExplosion",
				CFrame.new(impactPos),
				{ element = "ice", scale = 0.95, important = isLocal }
			)
		elseif skillKind == "Nova" or skillKind == "Slam" or skillKind == "MeteorSlam" then
			LihFolkVFX.play("OverheadCleave", root.CFrame * CFrame.new(0, 0, -3), {
				element = elem,
				scale = 1.25,
				important = isLocal,
			})
		elseif skillKind == "Cyclone" then
			LihFolkVFX.play("SpinFinish", root.CFrame * CFrame.new(0, 0.2, -2.8), {
				element = elem,
				scale = 1.15,
				important = isLocal,
			})
		else
			LihFolkVFX.play("CrescentDouble", root.CFrame * CFrame.new(0, 0.2, -2.5), {
				element = elem,
				scale = 1.10,
				important = isLocal,
			})
		end
	end)

	if isLocal then CombatVFXBridge.TriggerShake("SkillCast", 0.28, 0.18, root.Position) end
end

function CombatVFXBridge.PlayHit(
	target: Model?,
	weaponId: string?,
	pos: Vector3,
	isFinisher: boolean,
	isCrit: boolean,
	_critReason: string?,
	_variant: string?,
	attacker: Model?
)
	local wId = weaponId or ""
	local weapon = WeaponsData.GetById(wId)
	local elem = resolveElement(wId)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and ((attacker == lpChar) or (target == lpChar))

	pcall(function()
		LihFolkVFX.play("HitSpark", CFrame.new(pos), {
			element = if isCrit then "holy" else elem,
			scale = if isCrit then 1.25 elseif isFinisher then 1.15 else 0.85,
			important = isLocalInvolved,
		})
		if VOID_WEAPONS[wId] and (isFinisher or isCrit) then
			LihFolkVFX_Void.VoidImpact(CFrame.new(pos), {
				tint = if weapon then weapon.AccentColor else Color3.fromRGB(165, 95, 255),
				scale = if isCrit then 0.85 else 0.65,
			})
		end
	end)

	if isLocalInvolved then
		local trauma = if isCrit then 0.42 elseif isFinisher then 0.34 else 0.18
		CombatVFXBridge.TriggerShake("CombatHit", trauma, 0.16, pos)
	elseif getLocalRootPos() then
		local dist = ((getLocalRootPos() :: Vector3) - pos).Magnitude
		if dist <= 32 then CombatVFXBridge.TriggerShake("NearHit", 0.12, 0.12, pos) end
	end
end

function CombatVFXBridge.PlayParry(target: Model?, attacker: Model?, pos: Vector3, weaponId: string?)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and ((target == lpChar) or (attacker == lpChar))
	pcall(function()
		LihFolkVFX.play("HitSpark", CFrame.new(pos), {
			element = "holy",
			scale = 1.35,
			important = isLocalInvolved,
		})
		if weaponId and VOID_WEAPONS[weaponId] then LihFolkVFX_Void.VoidImpact(CFrame.new(pos), { scale = 0.6 }) end
	end)
	if isLocalInvolved then
		CombatVFXBridge.TriggerShake("Parry", 0.45, 0.20, pos)
	elseif getLocalRootPos() and ((getLocalRootPos() :: Vector3) - pos).Magnitude <= 32 then
		CombatVFXBridge.TriggerShake("NearParry", 0.15, 0.12, pos)
	end
end

function CombatVFXBridge.PlayGuardBreak(target: Model?, pos: Vector3, _weaponId: string?, attacker: Model?)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and ((target == lpChar) or (attacker == lpChar))
	pcall(function()
		LihFolkVFX.play("OverheadCleave", CFrame.new(pos), {
			element = "fire",
			scale = 1.10,
			important = isLocalInvolved,
		})
	end)
	if isLocalInvolved then
		CombatVFXBridge.TriggerShake("GuardBreak", 0.48, 0.22, pos)
	elseif getLocalRootPos() and ((getLocalRootPos() :: Vector3) - pos).Magnitude <= 32 then
		CombatVFXBridge.TriggerShake("NearGuardBreak", 0.16, 0.12, pos)
	end
end

return CombatVFXBridge
