--!strict
-- GearSFXProfiles.luau
-- Perfis sonoros em camadas sincronizadas para todas as 29 Gears de WeaponsData.
-- Sincroniza Equip, Windup, Swing/Tiro, Impacto, Block/Parry e todas as 16 Skills [E]/[R].

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local SoundManager = require(Utility:WaitForChild("SoundManager"))

local GearSFXProfiles = {}

type GearAudioProfile = {
	EquipPitch: number,
	SwingSound: SoundManager.SoundEffect,
	SwingPitch: number,
	HeavySound: SoundManager.SoundEffect,
	HeavyPitch: number,
	HitSound: SoundManager.SoundEffect,
	HitPitch: number,
	TailSound: SoundManager.SoundEffect?,
	TailPitch: number?,
	HasWindup: boolean?,
}

local PROFILES: { [string]: GearAudioProfile } = {
	classic_sword = {
		EquipPitch = 1.05,
		SwingSound = "SwordSwing",
		SwingPitch = 1.08,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.92,
		HitSound = "HitImpact",
		HitPitch = 1.02,
	},
	firebrand = {
		EquipPitch = 0.92,
		SwingSound = "SwordSwing",
		SwingPitch = 0.94,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.78,
		HitSound = "HitImpact",
		HitPitch = 0.92,
		TailSound = "RocketBoom",
		TailPitch = 1.65,
	},
	ronin_katana = {
		EquipPitch = 1.28,
		SwingSound = "DaggerSlash",
		SwingPitch = 1.28,
		HeavySound = "DaggerSlash",
		HeavyPitch = 1.10,
		HitSound = "HitImpact",
		HitPitch = 1.20,
	},
	venomshank = {
		EquipPitch = 1.00,
		SwingSound = "SwordSwing",
		SwingPitch = 1.02,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.85,
		HitSound = "HitImpact",
		HitPitch = 0.96,
		TailSound = "MagicCast",
		TailPitch = 0.85,
	},
	illumina = {
		EquipPitch = 1.24,
		SwingSound = "SwordSwing",
		SwingPitch = 1.22,
		HeavySound = "MagicCast",
		HeavyPitch = 1.35,
		HitSound = "HitImpact",
		HitPitch = 1.15,
		TailSound = "HealChime",
		TailPitch = 1.45,
	},
	azure_periastron = {
		EquipPitch = 1.18,
		SwingSound = "DaggerSlash",
		SwingPitch = 1.16,
		HeavySound = "CoilZap",
		HeavyPitch = 1.32,
		HitSound = "HitImpact",
		HitPitch = 1.12,
		TailSound = "CoilZap",
		TailPitch = 1.5,
	},
	ice_dagger = {
		EquipPitch = 1.35,
		SwingSound = "DaggerSlash",
		SwingPitch = 1.42,
		HeavySound = "DaggerSlash",
		HeavyPitch = 1.22,
		HitSound = "HitImpact",
		HitPitch = 1.28,
		TailSound = "StunCrack",
		TailPitch = 1.35,
	},
	dual_darkhearts = {
		EquipPitch = 1.15,
		SwingSound = "DaggerSlash",
		SwingPitch = 1.22,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.96,
		HitSound = "HitImpact",
		HitPitch = 1.06,
		TailSound = "MagicCast",
		TailPitch = 0.78,
	},
	sledge_hammer = {
		EquipPitch = 0.74,
		SwingSound = "HeavySwing",
		SwingPitch = 0.70,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.56,
		HitSound = "DownslamImpact",
		HitPitch = 0.86,
		HasWindup = true,
	},
	ban_hammer = {
		EquipPitch = 0.68,
		SwingSound = "HeavySwing",
		SwingPitch = 0.62,
		HeavySound = "DownslamImpact",
		HeavyPitch = 0.75,
		HitSound = "DownslamImpact",
		HitPitch = 0.74,
		TailSound = "ParryClang",
		TailPitch = 0.78,
		HasWindup = true,
	},
	darkheart = {
		EquipPitch = 0.82,
		SwingSound = "HeavySwing",
		SwingPitch = 0.74,
		HeavySound = "HeavySwing",
		HeavyPitch = 0.64,
		HitSound = "FinisherImpact",
		HitPitch = 0.85,
		TailSound = "MagicCast",
		TailPitch = 0.72,
		HasWindup = true,
	},
	rainbow_periastron = {
		EquipPitch = 1.10,
		SwingSound = "HeavySwing",
		SwingPitch = 0.88,
		HeavySound = "MagicCast",
		HeavyPitch = 1.18,
		HitSound = "FinisherImpact",
		HitPitch = 1.05,
		TailSound = "HealChime",
		TailPitch = 1.25,
		HasWindup = true,
	},
	ivory_periastron = {
		EquipPitch = 1.04,
		SwingSound = "HeavySwing",
		SwingPitch = 0.82,
		HeavySound = "SkillCast",
		HeavyPitch = 1.12,
		HitSound = "FinisherImpact",
		HitPitch = 0.98,
		TailSound = "HealChime",
		TailPitch = 1.40,
		HasWindup = true,
	},
	korblox_shield = {
		EquipPitch = 0.95,
		SwingSound = "SwordSwing",
		SwingPitch = 0.96,
		HeavySound = "ShieldBash",
		HeavyPitch = 0.84,
		HitSound = "ParryClang",
		HitPitch = 0.95,
	},
	paintball_gun = {
		EquipPitch = 1.30,
		SwingSound = "PotionDrink",
		SwingPitch = 1.55,
		HeavySound = "LaserShot",
		HeavyPitch = 1.05,
		HitSound = "HitImpact",
		HitPitch = 1.25,
	},
	bamboo_blowgun = {
		EquipPitch = 1.22,
		SwingSound = "DashWhoosh",
		SwingPitch = 1.70,
		HeavySound = "DashWhoosh",
		HeavyPitch = 1.45,
		HitSound = "HitImpact",
		HitPitch = 1.35,
	},
	hyperlaser_gun = {
		EquipPitch = 1.20,
		SwingSound = "LaserShot",
		SwingPitch = 1.38,
		HeavySound = "CoilZap",
		HeavyPitch = 1.30,
		HitSound = "CoilZap",
		HitPitch = 1.45,
	},
	rocket_launcher = {
		EquipPitch = 0.72,
		SwingSound = "RocketBoom",
		SwingPitch = 0.76,
		HeavySound = "RocketBoom",
		HeavyPitch = 0.60,
		HitSound = "DownslamImpact",
		HitPitch = 0.72,
		HasWindup = true,
	},
	red_hyperlaser = {
		EquipPitch = 1.08,
		SwingSound = "LaserShot",
		SwingPitch = 1.15,
		HeavySound = "CoilZap",
		HeavyPitch = 1.05,
		HitSound = "FinisherImpact",
		HitPitch = 1.12,
		TailSound = "StunCrack",
		TailPitch = 1.25,
	},
	subspace_tripmine = {
		EquipPitch = 1.12,
		SwingSound = "MagicCast",
		SwingPitch = 1.28,
		HeavySound = "RocketBoom",
		HeavyPitch = 0.92,
		HitSound = "FinisherImpact",
		HitPitch = 0.90,
		TailSound = "CoilZap",
		TailPitch = 1.40,
	},
	ice_staff = {
		EquipPitch = 1.18,
		SwingSound = "MagicCast",
		SwingPitch = 1.32,
		HeavySound = "SkillCast",
		HeavyPitch = 1.18,
		HitSound = "StunCrack",
		HitPitch = 1.25,
		TailSound = "HealChime",
		TailPitch = 1.45,
	},
	crimson_staff = {
		EquipPitch = 0.96,
		SwingSound = "MagicCast",
		SwingPitch = 0.94,
		HeavySound = "RocketBoom",
		HeavyPitch = 1.22,
		HitSound = "HitImpact",
		HitPitch = 0.92,
		TailSound = "SkillCast",
		TailPitch = 0.86,
	},
	bloxy_cola = {
		EquipPitch = 1.25,
		SwingSound = "PotionDrink",
		SwingPitch = 1.20,
		HeavySound = "HeavySwing",
		HeavyPitch = 1.15,
		HitSound = "HitImpact",
		HitPitch = 1.18,
	},
	healing_potion = {
		EquipPitch = 1.32,
		SwingSound = "HealChime",
		SwingPitch = 1.22,
		HeavySound = "MagicCast",
		HeavyPitch = 1.38,
		HitSound = "StunCrack",
		HitPitch = 1.45,
	},
	ninja_blink_potion = {
		EquipPitch = 1.38,
		SwingSound = "DashWhoosh",
		SwingPitch = 1.45,
		HeavySound = "DaggerSlash",
		HeavyPitch = 1.32,
		HitSound = "HitImpact",
		HitPitch = 1.24,
	},
	epicsauce = {
		EquipPitch = 1.14,
		SwingSound = "PotionDrink",
		SwingPitch = 1.05,
		HeavySound = "RocketBoom",
		HeavyPitch = 1.40,
		HitSound = "HitImpact",
		HitPitch = 1.02,
	},
	speed_coil = {
		EquipPitch = 1.34,
		SwingSound = "CoilZap",
		SwingPitch = 1.40,
		HeavySound = "DashWhoosh",
		HeavyPitch = 1.35,
		HitSound = "HitImpact",
		HitPitch = 1.22,
	},
	gravity_coil = {
		EquipPitch = 1.05,
		SwingSound = "CoilZap",
		SwingPitch = 0.95,
		HeavySound = "MagicCast",
		HeavyPitch = 0.88,
		HitSound = "DownslamImpact",
		HitPitch = 1.08,
	},
	golden_boombox = {
		EquipPitch = 1.00,
		SwingSound = "HealChime",
		SwingPitch = 1.15,
		HeavySound = "FinisherImpact",
		HeavyPitch = 0.90,
		HitSound = "HitImpact",
		HitPitch = 0.98,
	},
}

local DEFAULT_SFX: GearAudioProfile = {
	EquipPitch = 1.0,
	SwingSound = "SwordSwing",
	SwingPitch = 1.0,
	HeavySound = "HeavySwing",
	HeavyPitch = 0.9,
	HitSound = "HitImpact",
	HitPitch = 1.0,
}

local function getProf(weaponId: string?): GearAudioProfile
	return if weaponId and PROFILES[weaponId] then PROFILES[weaponId] else DEFAULT_SFX
end

function GearSFXProfiles.PlayEquip(weaponId: string, pos: Vector3)
	local p = getProf(weaponId)
	SoundManager.PlaySound3D("EquipDraw", pos, 0.06, 0.9, p.EquipPitch)
end

function GearSFXProfiles.PlayAttack(weaponId: string?, kind: string, step: number, variant: string?, pos: Vector3)
	local p = getProf(weaponId)
	local isM2 = (kind == "M2")
	local isShieldBash = (weaponId == "korblox_shield" and step == 3)

	if p.HasWindup or isM2 then SoundManager.PlaySound3D("DashWhoosh", pos, 0.06, 0.45, if isM2 then 0.76 else 0.92) end

	local delayActive = if isM2 or p.HasWindup then 0.11 else 0.04
	local layers: { SoundManager.LayerSpec } = {}

	if isShieldBash then
		table.insert(layers, { Sound = "ShieldBash", Delay = delayActive, Pitch = 0.92, VolumeScale = 1.0 })
	elseif isM2 or step == 4 or variant == "Downslam" then
		table.insert(layers, { Sound = p.HeavySound, Delay = delayActive, Pitch = p.HeavyPitch, VolumeScale = 1.05 })
		if p.TailSound then
			table.insert(
				layers,
				{ Sound = p.TailSound, Delay = delayActive + 0.05, Pitch = p.TailPitch, VolumeScale = 0.65 }
			)
		end
	else
		local stepShift = 1 + ((step - 2) * 0.04)
		table.insert(
			layers,
			{ Sound = p.SwingSound, Delay = delayActive, Pitch = p.SwingPitch * stepShift, VolumeScale = 0.95 }
		)
	end

	SoundManager.PlayLayered3D(layers, pos)
end

function GearSFXProfiles.PlayImpact(weaponId: string?, isFinisher: boolean, variant: string?, pos: Vector3)
	local p = getProf(weaponId)
	local layers: { SoundManager.LayerSpec } = {}

	if variant == "Downslam" then
		table.insert(layers, { Sound = "DownslamImpact", Pitch = 0.95, VolumeScale = 1.1 })
		table.insert(layers, { Sound = "StunCrack", Delay = 0.03, Pitch = 0.92, VolumeScale = 0.75 })
		SoundManager.DuckForImpact(0.42)
	elseif isFinisher then
		table.insert(layers, { Sound = "FinisherImpact", Pitch = p.HitPitch * 0.94, VolumeScale = 1.05 })
		if p.TailSound then
			table.insert(layers, { Sound = p.TailSound, Delay = 0.02, Pitch = p.TailPitch, VolumeScale = 0.65 })
		end
		SoundManager.DuckForImpact(0.32)
	else
		table.insert(layers, { Sound = p.HitSound, Pitch = p.HitPitch, VolumeScale = 0.95 })
	end

	SoundManager.PlayLayered3D(layers, pos)
end

function GearSFXProfiles.PlayBlock(weaponId: string?, isGuardBreak: boolean, pos: Vector3)
	if isGuardBreak then
		SoundManager.PlayLayered3D({
			{ Sound = "StunCrack", Pitch = 0.88, VolumeScale = 1.1 },
			{ Sound = "FinisherImpact", Delay = 0.02, Pitch = 0.78, VolumeScale = 0.85 },
		}, pos)
		SoundManager.DuckForImpact(0.45)
	else
		local pitch = if weaponId == "korblox_shield" then 0.85 else 1.02
		SoundManager.PlaySound3D("ParryClang", pos, 0.08, 0.95, pitch)
	end
end

function GearSFXProfiles.PlaySkill(weaponId: string?, skillKind: string, pos: Vector3, slot: number?)
	local p = getProf(weaponId)
	local layers: { SoundManager.LayerSpec } = {}

	-- Assinaturas sonoras dedicadas para habilidades emblemáticas (RollTick/RollSuccess/LegendaryChime intocados)
	if weaponId == "ban_hammer" and slot == 2 then
		table.insert(layers, { Sound = "DashWhoosh", Pitch = 0.72, VolumeScale = 0.85 })
		table.insert(layers, { Sound = "DownslamImpact", Delay = 0.34, Pitch = 0.72, VolumeScale = 1.25 })
		table.insert(layers, { Sound = "ParryClang", Delay = 0.36, Pitch = 0.76, VolumeScale = 0.90 })
		SoundManager.DuckForImpact(0.55)
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif
		(weaponId == "illumina" or weaponId == "ivory_periastron" or weaponId == "rainbow_periastron") and slot == 2
	then
		table.insert(layers, { Sound = "MagicCast", Pitch = 1.18, VolumeScale = 0.90 })
		table.insert(layers, { Sound = "HealChime", Delay = 0.12, Pitch = 1.38, VolumeScale = 0.95 })
		table.insert(layers, { Sound = "FinisherImpact", Delay = 0.24, Pitch = 0.92, VolumeScale = 1.15 })
		SoundManager.DuckForImpact(0.50)
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif (weaponId == "red_hyperlaser" or weaponId == "crimson_staff") and slot == 2 then
		table.insert(layers, { Sound = "MagicCast", Pitch = 0.85, VolumeScale = 0.85 })
		table.insert(layers, { Sound = "RocketBoom", Delay = 0.22, Pitch = 0.68, VolumeScale = 1.20 })
		table.insert(layers, { Sound = "CoilZap", Delay = 0.24, Pitch = 1.05, VolumeScale = 0.80 })
		SoundManager.DuckForImpact(0.52)
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif weaponId == "ronin_katana" and slot == 1 then
		table.insert(layers, { Sound = "DashWhoosh", Pitch = 1.38, VolumeScale = 0.95 })
		table.insert(layers, { Sound = "DaggerSlash", Delay = 0.12, Pitch = 1.32, VolumeScale = 1.0 })
		table.insert(layers, { Sound = "DaggerSlash", Delay = 0.16, Pitch = 1.45, VolumeScale = 0.85 })
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif weaponId == "azure_periastron" and slot == 2 then
		table.insert(layers, { Sound = "CoilZap", Pitch = 1.25, VolumeScale = 0.95 })
		table.insert(layers, { Sound = "MagicCast", Delay = 0.10, Pitch = 1.15, VolumeScale = 0.95 })
		table.insert(layers, { Sound = "FinisherImpact", Delay = 0.22, Pitch = 1.05, VolumeScale = 1.10 })
		SoundManager.DuckForImpact(0.45)
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif weaponId == "subspace_tripmine" and slot == 2 then
		table.insert(layers, { Sound = "MagicCast", Pitch = 0.72, VolumeScale = 0.90 })
		table.insert(layers, { Sound = "RocketBoom", Delay = 0.15, Pitch = 0.86, VolumeScale = 1.15 })
		table.insert(layers, { Sound = "CoilZap", Delay = 0.17, Pitch = 1.42, VolumeScale = 0.85 })
		SoundManager.DuckForImpact(0.45)
		SoundManager.PlayLayered3D(layers, pos)
		return
	elseif weaponId == "golden_boombox" and slot == 2 then
		table.insert(layers, { Sound = "HealChime", Pitch = 1.10, VolumeScale = 0.85 })
		table.insert(layers, { Sound = "HealChime", Delay = 0.14, Pitch = 1.25, VolumeScale = 0.90 })
		table.insert(layers, { Sound = "DownslamImpact", Delay = 0.28, Pitch = 0.82, VolumeScale = 1.15 })
		SoundManager.DuckForImpact(0.45)
		SoundManager.PlayLayered3D(layers, pos)
		return
	end

	if skillKind == "DrinkBuff" then
		table.insert(layers, { Sound = "PotionDrink", Pitch = p.SwingPitch, VolumeScale = 1.0 })
		table.insert(layers, { Sound = "HealChime", Delay = 0.22, Pitch = 1.25, VolumeScale = 0.85 })
	elseif
		skillKind == "ExplosiveShot"
		or skillKind == "SplashBomb"
		or skillKind == "RocketJump"
		or skillKind == "Tripmine"
	then
		table.insert(layers, { Sound = p.SwingSound, Pitch = p.SwingPitch, VolumeScale = 0.85 })
		table.insert(layers, {
			Sound = "RocketBoom",
			Delay = 0.14,
			Pitch = if skillKind == "SplashBomb" then 1.25 else 0.78,
			VolumeScale = 1.05,
		})
	elseif skillKind == "Beam" or skillKind == "FlameCone" then
		table.insert(layers, { Sound = "MagicCast", Pitch = p.HeavyPitch, VolumeScale = 0.85 })
		table.insert(layers, {
			Sound = if weaponId == "hyperlaser_gun" or weaponId == "red_hyperlaser" then "LaserShot" else "SkillCast",
			Delay = 0.06,
			Pitch = p.SwingPitch,
			VolumeScale = 1.0,
		})
	elseif skillKind == "ShieldBastion" then
		table.insert(layers, { Sound = "ShieldBash", Pitch = 0.82, VolumeScale = 1.1 })
		table.insert(layers, { Sound = "ParryClang", Delay = 0.08, Pitch = 0.92, VolumeScale = 0.85 })
	elseif skillKind == "MeteorSlam" or skillKind == "Slam" or skillKind == "Nova" then
		table.insert(layers, { Sound = "DashWhoosh", Pitch = 0.82, VolumeScale = 0.7 })
		table.insert(layers, {
			Sound = "DownslamImpact",
			Delay = if skillKind == "MeteorSlam" then 0.34 else 0.20,
			Pitch = 0.88,
			VolumeScale = 1.15,
		})
		SoundManager.DuckForImpact(0.48)
	elseif skillKind == "Cyclone" then
		table.insert(layers, { Sound = p.SwingSound, Pitch = p.SwingPitch, VolumeScale = 0.95 })
		table.insert(layers, { Sound = p.HeavySound, Delay = 0.16, Pitch = p.HeavyPitch * 1.06, VolumeScale = 0.95 })
	elseif skillKind == "Uppercut" then
		table.insert(layers, { Sound = "DashWhoosh", Pitch = 1.15, VolumeScale = 0.7 })
		table.insert(layers, { Sound = p.HeavySound, Delay = 0.10, Pitch = p.HeavyPitch * 1.12, VolumeScale = 1.0 })
	elseif skillKind == "BlinkStrike" or skillKind == "Lunge" then
		table.insert(layers, { Sound = "DashWhoosh", Pitch = 1.25, VolumeScale = 0.9 })
		table.insert(layers, { Sound = p.SwingSound, Delay = 0.08, Pitch = p.SwingPitch * 1.1, VolumeScale = 1.0 })
	else
		table.insert(layers, { Sound = "SkillCast", Pitch = p.SwingPitch, VolumeScale = 1.0 })
	end

	SoundManager.PlayLayered3D(layers, pos)
end

return GearSFXProfiles
