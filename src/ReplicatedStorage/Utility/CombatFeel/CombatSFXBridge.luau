--!strict
-- CombatSFXBridge.luau
-- Ponte de áudio de combate para o Catalog RNG sobre LihFolkSFX.
-- Registra os 28 SoundIds licenciados (Creator Store / ProSoundEffects) e variantes
-- por arquétipo/skill, com ducking suave (3-6 dB) em SoundService.Master.Music.MusicDuck.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local LihFolkSFX = require(script.Parent.Parent:WaitForChild("LihFolk"):WaitForChild("LihFolkSFX"))
local WeaponsData = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WeaponsData"))

local CombatSFXBridge = {}

local PRO_SFX_SOURCE = "Creator Store, ProSoundEffects (Roblox-licensed)"
local DUCK_GAIN = 0.55 -- ~ -5.2 dB (faixa suave de 3-6 dB)
local DEFAULT_DUCK_DURATION = 0.45
local ONLOOKER_VOLUME = 0.7

local initialized = false
local musicDuckGroup: SoundGroup? = nil
local activeDuckCount = 0
local activeDuckTween: Tween? = nil

local SOUND_DEFS: { [string]: LihFolkSFX.SoundDef } = {
	Combat_Swing = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.04,
		choke = true,
		priority = 2,
		layers = {
			{
				ids = {
					"rbxassetid://9126283592",
					"rbxassetid://9126283272",
					"rbxassetid://9126284094",
				},
				search = "Wood Swish Ruler Whoosh Fast Movement In Air 17 / 13 / 5",
				source = PRO_SFX_SOURCE,
				volume = 0.45,
				pitch = NumberRange.new(1.05, 1.18),
			},
		},
	},
	Combat_HeavySwing = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.05,
		choke = true,
		priority = 3,
		layers = {
			{
				ids = {
					"rbxassetid://9126283906",
					"rbxassetid://9126283053",
					"rbxassetid://9126283881",
				},
				search = "Wood Swish Ruler Whoosh Fast Movement In Air 2 / 5 / 19 (heavy pitch)",
				source = PRO_SFX_SOURCE,
				volume = 0.62,
				pitch = NumberRange.new(0.66, 0.76),
			},
			{
				ids = {
					"rbxassetid://9125671758",
				},
				search = "Metal Impact Sledge Hammer Hits On 5 Ft I-Beam 1 (metallic weight)",
				source = PRO_SFX_SOURCE,
				volume = 0.16,
				delay = 0.04,
				pitch = NumberRange.new(0.78, 0.86),
			},
		},
	},
	Combat_DaggerSwing = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.03,
		choke = true,
		priority = 2,
		layers = {
			{
				ids = {
					"rbxassetid://9126283592",
					"rbxassetid://9126283272",
					"rbxassetid://9126284094",
				},
				search = "Wood Swish Ruler Whoosh Fast Movement In Air 17 / 13 / 5 (fast dagger pitch)",
				source = PRO_SFX_SOURCE,
				volume = 0.42,
				pitch = NumberRange.new(1.32, 1.48),
			},
			{
				ids = {
					"rbxassetid://9116689224",
				},
				search = "Metal Impacts 10 (dagger sheen)",
				source = PRO_SFX_SOURCE,
				volume = 0.16,
				pitch = NumberRange.new(1.48, 1.62),
			},
		},
	},
	Combat_SkillCast = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.05,
		priority = 3,
		layers = {
			{
				ids = {
					"rbxassetid://9125561395",
				},
				search = "Flashback Flashtone Pneumatic Hissing Bursts",
				source = PRO_SFX_SOURCE,
				volume = 0.48,
				pitch = NumberRange.new(1.04, 1.14),
			},
			{
				ids = {
					"rbxassetid://9126283906",
					"rbxassetid://9126283053",
				},
				search = "Wood Swish Ruler Whoosh Fast Movement In Air 2 / 5",
				source = PRO_SFX_SOURCE,
				volume = 0.45,
				delay = 0.03,
				pitch = NumberRange.new(1.08, 1.20),
			},
			{
				ids = {
					"rbxassetid://9116394876",
				},
				search = "Magic Glows Soft Clusters Of Chiming Hits 2",
				source = PRO_SFX_SOURCE,
				volume = 0.24,
				delay = 0.04,
				pitch = NumberRange.new(1.15, 1.25),
			},
		},
	},
	Combat_MagicBurst = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.05,
		priority = 4,
		layers = {
			{
				ids = {
					"rbxassetid://9116394876",
				},
				search = "Magic Glows Soft Clusters Of Chiming Hits 2",
				source = PRO_SFX_SOURCE,
				volume = 0.56,
				pitch = NumberRange.new(0.96, 1.08),
			},
			{
				ids = {
					"rbxassetid://9114360785",
					"rbxassetid://9114360994",
				},
				search = "Explosion Impacts 1 / 2",
				source = PRO_SFX_SOURCE,
				volume = 0.52,
				pitch = NumberRange.new(1.08, 1.18),
			},
			{
				ids = {
					"rbxassetid://9114865628",
				},
				search = "Ice Hammer Hitting Large Chunks 10",
				source = PRO_SFX_SOURCE,
				volume = 0.36,
				delay = 0.04,
				pitch = NumberRange.new(1.16, 1.28),
			},
		},
	},
	Combat_ShieldBash = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.04,
		priority = 3,
		layers = {
			{
				ids = {
					"rbxassetid://9119072660",
					"rbxassetid://9119072674",
				},
				search = "Shield Clang As Hit Metal Sword Hubcap 1 / 2",
				source = PRO_SFX_SOURCE,
				volume = 0.68,
				pitch = NumberRange.new(0.80, 0.90),
				peak = 0.003,
			},
			{
				ids = {
					"rbxassetid://9113524166",
				},
				search = "Body Impact 1",
				source = PRO_SFX_SOURCE,
				volume = 0.52,
				pitch = NumberRange.new(0.78, 0.88),
			},
			{
				ids = {
					"rbxassetid://9125671758",
				},
				search = "Metal Impact Sledge Hammer Hits On 5 Ft I-Beam 1",
				source = PRO_SFX_SOURCE,
				volume = 0.32,
				pitch = NumberRange.new(0.94, 1.04),
			},
		},
	},
	Combat_HitNeutral = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.03,
		priority = 4,
		layers = {
			{
				ids = {
					"rbxassetid://9116484667",
					"rbxassetid://9113524166",
				},
				search = "Meat Chop Big Meaty Impacts 10 / Body Impact 1",
				source = PRO_SFX_SOURCE,
				volume = 0.72,
				pitch = NumberRange.new(0.95, 1.08),
				peak = 0.004,
			},
			{
				ids = {
					"rbxassetid://9116689224",
				},
				search = "Metal Impacts 10",
				source = PRO_SFX_SOURCE,
				volume = 0.26,
				pitch = NumberRange.new(1.22, 1.32),
			},
		},
	},
	Combat_Crit = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.04,
		priority = 4,
		layers = {
			{
				ids = {
					"rbxassetid://9114360785",
					"rbxassetid://9116484667",
				},
				search = "Explosion Impacts 1 / Meat Chop Big Meaty Impacts 10",
				source = PRO_SFX_SOURCE,
				volume = 0.62,
				pitch = NumberRange.new(1.05, 1.12),
			},
			{
				ids = {
					"rbxassetid://9116224192",
				},
				search = "Large Metal Triangle Single Ringing Hits 8",
				source = PRO_SFX_SOURCE,
				volume = 0.50,
				pitch = NumberRange.new(1.35, 1.40),
			},
		},
	},
	Combat_Block = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.03,
		priority = 3,
		layers = {
			{
				ids = {
					"rbxassetid://9119072660",
					"rbxassetid://9119072674",
				},
				search = "Shield Clang As Hit Metal Sword Hubcap 1 / 2",
				source = PRO_SFX_SOURCE,
				volume = 0.55,
				pitch = NumberRange.new(0.92, 1.02),
				peak = 0.003,
			},
		},
	},
	Combat_Parry = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.05,
		priority = 5,
		caption = "Parry!",
		layers = {
			{
				ids = {
					"rbxassetid://9125671758",
					"rbxassetid://9125672741",
					"rbxassetid://9125672536",
				},
				search = "Metal Impact Sledge Hammer Hits On 5 Ft I-Beam 1 / 15 / 10",
				source = PRO_SFX_SOURCE,
				volume = 0.72,
				pitch = NumberRange.new(1.18, 1.26),
				peak = 0.003,
			},
			{
				ids = {
					"rbxassetid://9116224192",
				},
				search = "Large Metal Triangle Single Ringing Hits 8",
				source = PRO_SFX_SOURCE,
				volume = 0.42,
				pitch = NumberRange.new(1.55, 1.62),
			},
		},
	},
	Combat_GuardBreak = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.05,
		priority = 5,
		caption = "Guard Break!",
		layers = {
			{
				ids = {
					"rbxassetid://9114865628",
				},
				search = "Ice Hammer Hitting Large Chunks 10",
				source = PRO_SFX_SOURCE,
				volume = 0.80,
				pitch = NumberRange.new(0.95, 1.05),
			},
			{
				ids = {
					"rbxassetid://9114360994",
				},
				search = "Explosion Impacts 2",
				source = PRO_SFX_SOURCE,
				volume = 0.50,
				pitch = NumberRange.new(0.82, 0.90),
			},
		},
	},
	Combat_Kill = {
		group = "UI",
		cooldown = 0.10,
		priority = 5,
		layers = {
			{
				ids = {
					"rbxassetid://9116394876",
				},
				search = "Magic Glows Soft Clusters Of Chiming Hits 2",
				source = PRO_SFX_SOURCE,
				volume = 0.65,
				pitch = NumberRange.new(1.0, 1.0),
			},
			{
				ids = {
					"rbxassetid://9116224192",
				},
				search = "Large Metal Triangle Single Ringing Hits 8",
				source = PRO_SFX_SOURCE,
				volume = 0.35,
				pitch = NumberRange.new(1.25, 1.25),
			},
		},
	},
	Combat_Hurt = {
		group = "UI",
		cooldown = 0.06,
		priority = 5,
		layers = {
			{
				ids = {
					"rbxassetid://9113524166",
					"rbxassetid://9116484667",
				},
				search = "Body Impact 1 / Meat Chop Big Meaty Impacts 10",
				source = PRO_SFX_SOURCE,
				volume = 0.60,
				pitch = NumberRange.new(0.76, 0.86),
			},
		},
	},
	Combat_Dash = {
		group = "SFX",
		rolloff = "melee",
		cooldown = 0.05,
		priority = 2,
		layers = {
			{
				ids = {
					"rbxassetid://9126283906",
					"rbxassetid://9126283053",
					"rbxassetid://9126283881",
				},
				search = "Wood Swish Ruler Whoosh Fast Movement In Air 2 / 5 / 19",
				source = PRO_SFX_SOURCE,
				volume = 0.50,
				pitch = NumberRange.new(0.74, 0.84),
			},
		},
	},
	Combat_Ultimate = {
		group = "SFX",
		rolloff = "explosion",
		cooldown = 0.10,
		priority = 5,
		caption = "Ultimate!",
		layers = {
			{
				ids = {
					"rbxassetid://9114360785",
					"rbxassetid://9114360994",
				},
				search = "Explosion Impacts 1 / 2",
				source = PRO_SFX_SOURCE,
				volume = 0.88,
				pitch = NumberRange.new(0.78, 0.88),
			},
			{
				ids = {
					"rbxassetid://9125561395",
				},
				search = "Flashback Flashtone Pneumatic Hissing Bursts",
				source = PRO_SFX_SOURCE,
				volume = 0.45,
				delay = 0.06,
				pitch = NumberRange.new(0.85, 0.95),
			},
		},
	},
	Combat_Telegraph = {
		group = "SFX",
		rolloff = "ability",
		cooldown = 0.08,
		priority = 4,
		caption = "Charge Warning",
		layers = {
			{
				ids = {
					"rbxassetid://9125561395",
				},
				search = "Flashback Flashtone Pneumatic Hissing Bursts",
				source = PRO_SFX_SOURCE,
				volume = 0.62,
				pitch = NumberRange.new(1.15, 1.15),
			},
		},
	},
}

local function ensureMusicDuckGroup(): SoundGroup?
	if musicDuckGroup and musicDuckGroup.Parent then return musicDuckGroup end
	local musicBus = LihFolkSFX.getBus("Music")
	if not musicBus then return nil end
	local existing = musicBus:FindFirstChild("MusicDuck")
	if existing and existing:IsA("SoundGroup") then
		musicDuckGroup = existing
		return existing
	end
	local duck = Instance.new("SoundGroup")
	duck.Name = "MusicDuck"
	duck.Volume = 1
	duck.Parent = musicBus
	musicDuckGroup = duck
	return duck
end

local function tweenMusicDuck(targetVolume: number, duration: number)
	local duck = ensureMusicDuckGroup()
	if not duck then return end
	if activeDuckTween then
		activeDuckTween:Cancel()
		activeDuckTween = nil
	end
	local tween = TweenService:Create(
		duck,
		TweenInfo.new(duration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Volume = targetVolume }
	)
	activeDuckTween = tween
	tween:Play()
end

local function lookupWeapon(weaponId: string?): WeaponsData.WeaponEntry?
	if type(weaponId) ~= "string" or weaponId == "" then return nil end
	return WeaponsData.GetById(weaponId)
end

function CombatSFXBridge.Init()
	if initialized then return end
	initialized = true

	pcall(function()
		LihFolkSFX.setupBuses()
		ensureMusicDuckGroup()

		local registeredNames: { string } = {}
		for name, def in pairs(SOUND_DEFS) do
			LihFolkSFX.register(name, def)
			table.insert(registeredNames, name)
		end
		table.sort(registeredNames)
		LihFolkSFX.preload(registeredNames)
	end)
end

function CombatSFXBridge.TriggerDuck(durationSeconds: number?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local dur = math.clamp(
			if type(durationSeconds) == "number" and durationSeconds > 0 then durationSeconds else DEFAULT_DUCK_DURATION,
			0.08,
			3.0
		)
		activeDuckCount += 1
		tweenMusicDuck(DUCK_GAIN, 0.06)

		task.delay(dur, function()
			pcall(function()
				activeDuckCount = math.max(0, activeDuckCount - 1)
				if activeDuckCount == 0 then tweenMusicDuck(1.0, 0.28) end
			end)
		end)
	end)
end

function CombatSFXBridge.PlayAttack(weaponId: string?, kind: string?, step: number?, pos: Vector3?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local weapon = lookupWeapon(weaponId)
		local arch = if weapon then weapon.Archetype else "Sword"

		local soundName = "Combat_Swing"
		if kind == "M2" or arch == "Hammer" or arch == "Greatsword" then
			soundName = "Combat_HeavySwing"
		elseif arch == "Daggers" then
			soundName = "Combat_DaggerSwing"
		elseif arch == "Shield" then
			soundName = "Combat_ShieldBash"
		elseif arch == "Staff" or arch == "Coil" then
			soundName = "Combat_SkillCast"
		end

		local comboStep = if type(step) == "number" then math.clamp(step, 1, 5) - 1 else 0
		local pitchMult = 1 + comboStep * 0.035

		LihFolkSFX.play(soundName, pos, {
			priority = 2,
			pitch = pitchMult,
		})
	end)
end

function CombatSFXBridge.PlaySkill(weaponId: string?, slot: number?, skillKind: string?, pos: Vector3?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local weapon = lookupWeapon(weaponId)
		local arch = if weapon then weapon.Archetype else "Sword"

		local soundName = "Combat_SkillCast"
		if skillKind == "ShieldBastion" or arch == "Shield" then
			soundName = "Combat_ShieldBash"
		elseif
			skillKind == "Nova"
			or skillKind == "Beam"
			or skillKind == "SplashBomb"
			or skillKind == "FlameCone"
			or skillKind == "ExplosiveShot"
			or arch == "Staff"
			or arch == "Coil"
		then
			soundName = "Combat_MagicBurst"
		elseif skillKind == "Slam" or skillKind == "MeteorSlam" or skillKind == "Uppercut" then
			soundName = "Combat_HeavySwing"
		elseif skillKind == "BlinkStrike" or skillKind == "RocketJump" then
			soundName = "Combat_Dash"
		end

		local isHeavySlot = slot == 2
		LihFolkSFX.play(soundName, pos, {
			priority = 4,
			volume = if isHeavySlot then 1.08 else 1.0,
			pitch = if isHeavySlot then 0.94 else 1.0,
		})
	end)
end

function CombatSFXBridge.PlayHit(
	weaponId: string?,
	pos: Vector3?,
	isFinisher: boolean?,
	isCrit: boolean?,
	isLocalAttacker: boolean?,
	isLocalTarget: boolean?
)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local localInvolved = (isLocalAttacker == true) or (isLocalTarget == true)
		local explicitOnlooker = (isLocalAttacker == false) and (isLocalTarget == false)
		local volMult = if explicitOnlooker then ONLOOKER_VOLUME else 1.0

		if isLocalTarget == true then LihFolkSFX.playUI("Combat_Hurt") end

		local weapon = lookupWeapon(weaponId)
		local arch = if weapon then weapon.Archetype else "Sword"

		if isCrit == true then
			LihFolkSFX.play("Combat_Crit", pos, {
				volume = volMult,
				onBeat = true,
			})
		elseif arch == "Staff" or arch == "Coil" then
			LihFolkSFX.play("Combat_MagicBurst", pos, {
				volume = volMult * 0.85,
				pitch = if isFinisher == true then 0.92 else 1.08,
			})
		else
			LihFolkSFX.play("Combat_HitNeutral", pos, {
				volume = if isFinisher == true then volMult * 1.12 else volMult,
				pitch = if isFinisher == true then 0.88 else 1.0,
				onBeat = true,
			})
		end

		if isFinisher == true and (localInvolved or not explicitOnlooker) then CombatSFXBridge.TriggerDuck(0.45) end
	end)
end

function CombatSFXBridge.PlayBlocked(pos: Vector3?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		LihFolkSFX.play("Combat_Block", pos, {
			onBeat = true,
		})
	end)
end

function CombatSFXBridge.PlayParry(pos: Vector3?, isLocalInvolved: boolean?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local volMult = if isLocalInvolved == false then ONLOOKER_VOLUME else 1.0
		LihFolkSFX.play("Combat_Parry", pos, {
			volume = volMult,
			onBeat = true,
		})
		if isLocalInvolved ~= false then CombatSFXBridge.TriggerDuck(0.35) end
	end)
end

function CombatSFXBridge.PlayGuardBreak(pos: Vector3?, isLocalInvolved: boolean?)
	pcall(function()
		if not initialized then CombatSFXBridge.Init() end
		local volMult = if isLocalInvolved == false then ONLOOKER_VOLUME else 1.0
		LihFolkSFX.play("Combat_GuardBreak", pos, {
			volume = volMult,
			onBeat = true,
		})
		if isLocalInvolved == true then CombatSFXBridge.TriggerDuck(0.55) end
	end)
end

return CombatSFXBridge
