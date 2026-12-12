--!strict
-- SoundManager.luau
-- Gerenciador de SFX em camadas com hierarquia SoundGroup, ducking dinâmico,
-- anti-spam/limite de polifonia (<= 8 vozes por categoria) e ObjectCache para âncoras 3D.
-- ATENÇÃO: RollTick (12221976), RollSuccess e LegendaryChime são mantidos intactos.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local ObjectCache = require(Packages:WaitForChild("ObjectCache"))

local SoundManager = {}

export type SoundEffect =
	| "SwordSwing"
	| "HeavySwing"
	| "DaggerSlash"
	| "HitImpact"
	| "FinisherImpact"
	| "DownslamImpact"
	| "ParryClang"
	| "DashWhoosh"
	| "LaserShot"
	| "RocketBoom"
	| "MagicCast"
	| "PotionDrink"
	| "HealChime"
	| "StunCrack"
	| "SkillCast"
	| "ShieldBash"
	| "CoilZap"
	| "EquipDraw"
	| "RollTick"
	| "RollSuccess"
	| "LegendaryChime"

export type LayerSpec = {
	Sound: SoundEffect,
	Delay: number?,
	Pitch: number?,
	PitchVar: number?,
	VolumeScale: number?,
}

local SOUND_LIBRARY: { [SoundEffect]: { SoundId: string, Volume: number, BasePitch: number, SoftEQ: boolean?, Category: string? } } =
	{
		SwordSwing = { SoundId = "rbxassetid://12222216", Volume = 0.50, BasePitch = 1.05, Category = "Combat" },
		HeavySwing = { SoundId = "rbxassetid://102467795158298", Volume = 0.68, BasePitch = 0.78, Category = "Combat" },
		DaggerSlash = { SoundId = "rbxassetid://102467795158298", Volume = 0.55, BasePitch = 1.02, Category = "Combat" },
		HitImpact = { SoundId = "rbxassetid://6361963422", Volume = 0.75, BasePitch = 1.0, Category = "Combat" },
		FinisherImpact = { SoundId = "rbxassetid://17873732848", Volume = 0.85, BasePitch = 1.0, Category = "Combat" },
		DownslamImpact = { SoundId = "rbxassetid://9118613208", Volume = 0.88, BasePitch = 1.0, Category = "Combat" },
		ParryClang = { SoundId = "rbxassetid://4306994267", Volume = 0.80, BasePitch = 1.0, Category = "Combat" },
		DashWhoosh = { SoundId = "rbxassetid://5989939664", Volume = 0.72, BasePitch = 1.0, Category = "Combat" },
		LaserShot = { SoundId = "rbxassetid://12221990", Volume = 0.65, BasePitch = 1.4, Category = "Combat" },
		RocketBoom = { SoundId = "rbxassetid://12222084", Volume = 0.95, BasePitch = 0.68, Category = "Combat" },
		MagicCast = { SoundId = "rbxassetid://12222065", Volume = 0.75, BasePitch = 1.25, Category = "Combat" },
		PotionDrink = { SoundId = "rbxassetid://12221976", Volume = 0.65, BasePitch = 0.85, Category = "Combat" },
		HealChime = {
			SoundId = "rbxassetid://12221990",
			Volume = 0.45,
			BasePitch = 1.35,
			SoftEQ = true,
			Category = "Combat",
		},
		StunCrack = { SoundId = "rbxassetid://7140152893", Volume = 0.88, BasePitch = 1.0, Category = "Combat" },
		SkillCast = { SoundId = "rbxassetid://12222065", Volume = 0.82, BasePitch = 1.02, Category = "Combat" },
		ShieldBash = { SoundId = "rbxassetid://12221984", Volume = 0.92, BasePitch = 0.72, Category = "Combat" },
		CoilZap = { SoundId = "rbxassetid://12222124", Volume = 0.68, BasePitch = 1.25, Category = "Combat" },
		EquipDraw = { SoundId = "rbxassetid://12222225", Volume = 0.55, BasePitch = 1.0, Category = "Combat" },
		RollTick = { SoundId = "rbxassetid://12221976", Volume = 0.16, BasePitch = 1.2, SoftEQ = true, Category = "UI" },
		RollSuccess = { SoundId = "rbxassetid://117904822279498", Volume = 0.36, BasePitch = 1.0, Category = "UI" },
		LegendaryChime = {
			SoundId = "rbxassetid://120005759558278",
			Volume = 0.45,
			BasePitch = 1.0,
			Category = "Cutscene",
		},
	}

local MAX_VOICES_PER_CATEGORY = 8
local MIN_SOUND_COOLDOWN = 0.035
local DEFAULT_COMBAT_SFX_VOLUME = 0.25

local lastPlayedAt: { [string]: number } = {}
local activeCounts: { [string]: number } = {}
local anchorCache: any = nil
local soundGroups: { [string]: SoundGroup }? = nil

local function ensureGroups(): { [string]: SoundGroup }
	if soundGroups then return soundGroups end
	local function getOrMake(parent: Instance, name: string): SoundGroup
		local ex = parent:FindFirstChild(name)
		if ex and ex:IsA("SoundGroup") then return ex end
		local sg = Instance.new("SoundGroup")
		sg.Name = name
		sg.Volume = 1
		sg.Parent = parent
		return sg
	end
	local master = getOrMake(SoundService, "Master")
	local combat = getOrMake(master, "Combat")
	combat.Volume = DEFAULT_COMBAT_SFX_VOLUME
	local created: { [string]: SoundGroup } = {
		Master = master,
		Combat = combat,
		UI = getOrMake(master, "UI"),
		Cutscene = getOrMake(master, "Cutscene"),
		Ambience = getOrMake(master, "Ambience"),
	}
	soundGroups = created
	return created
end

-- Expõe um SoundGroup do mixer (Master/Combat/UI/Cutscene/Ambience) para loops de ambiente
-- herdarem o mesmo barramento (e o ducking de DuckForImpact).
function SoundManager.GetGroup(name: string): SoundGroup?
	return ensureGroups()[name]
end

function SoundManager.SetCombatVolume(volume: number)
	local groups = ensureGroups()
	groups.Combat.Volume = math.clamp(volume, 0, 1)
end

local function getAnchorCache(): any
	if anchorCache then return anchorCache end
	local template = Instance.new("Part")
	template.Name = "PooledSoundAnchor"
	template.Size = Vector3.new(0.2, 0.2, 0.2)
	template.Anchored = true
	template.CanCollide = false
	template.CanQuery = false
	template.CanTouch = false
	template.CastShadow = false
	template.Transparency = 1

	local folder = Instance.new("Folder")
	folder.Name = "SoundAnchorPool"
	folder.Parent = workspace

	anchorCache = ObjectCache.new(template, 24, folder)
	template:Destroy()
	return anchorCache
end

local function canPlayVoice(tag: string, category: string): boolean
	local now = os.clock()
	local prev = lastPlayedAt[tag]
	if prev and (now - prev) < MIN_SOUND_COOLDOWN then return false end
	if (activeCounts[category] or 0) >= MAX_VOICES_PER_CATEGORY then return false end
	lastPlayedAt[tag] = now
	activeCounts[category] = (activeCounts[category] or 0) + 1
	return true
end

local function releaseVoice(category: string)
	local cur = activeCounts[category] or 0
	activeCounts[category] = math.max(0, cur - 1)
end

-- Toca um som posicionado no espaço 3D usando âncoras cacheadas (ObjectCache) e polifonia controlada
function SoundManager.PlaySound3D(
	soundName: SoundEffect,
	position: Vector3,
	pitchVariation: number?,
	volumeScale: number?,
	pitchOverride: number?
)
	local config = SOUND_LIBRARY[soundName]
	if not config then return end

	local cat = config.Category or "Combat"
	if not canPlayVoice(soundName, cat) then return end

	local groups = ensureGroups()
	local cache = getAnchorCache()
	local part = cache:GetPart(CFrame.new(position)) :: BasePart

	local sound = Instance.new("Sound")
	sound.SoundId = config.SoundId
	sound.Volume = config.Volume * (volumeScale or 1)
	sound.SoundGroup = groups[cat] or groups.Combat

	local basePitch = pitchOverride or config.BasePitch
	local variation = pitchVariation or 0.1
	local randomPitch = basePitch + (math.random() * (variation * 2) - variation)
	sound.PlaybackSpeed = math.clamp(randomPitch, 0.45, 2.2)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMaxDistance = 90
	sound.Parent = part

	sound:Play()
	local dur = if sound.TimeLength > 0 then (sound.TimeLength + 0.18) else 1.6
	local cleaned = false
	local function cleanup()
		if cleaned then return end
		cleaned = true
		releaseVoice(cat)
		if sound.Parent then sound:Destroy() end
		if part.Parent then cache:ReturnPart(part) end
	end
	sound.Ended:Connect(cleanup)
	task.delay(dur, cleanup)
end

-- Dispara múltiplas camadas sonoras (whoosh + transiente + sub + cauda) em uma única chamada
function SoundManager.PlayLayered3D(layers: { LayerSpec }, position: Vector3)
	for _, layer in ipairs(layers) do
		local d = layer.Delay or 0
		if d > 0 then
			task.delay(d, function()
				SoundManager.PlaySound3D(layer.Sound, position, layer.PitchVar or 0.08, layer.VolumeScale, layer.Pitch)
			end)
		else
			SoundManager.PlaySound3D(layer.Sound, position, layer.PitchVar or 0.08, layer.VolumeScale, layer.Pitch)
		end
	end
end

-- Ducking dinâmico de ambiente ao acertar Finishers pesados / Guard Breaks / Cutscenes
function SoundManager.DuckForImpact(holdSeconds: number)
	local groups = ensureGroups()
	local amb = groups.Ambience
	TweenService:Create(amb, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 0.25 })
		:Play()
	task.delay(math.clamp(holdSeconds, 0.15, 2.0), function()
		TweenService:Create(amb, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = 1.0 })
			:Play()
	end)
end

-- Toca um som de interface (UI) 2D local com suporte a pitch suave, volume escalável e filtro SoftEQ
function SoundManager.PlayUISound(soundName: SoundEffect, pitchOverride: number?, volumeScale: number?)
	local config = SOUND_LIBRARY[soundName]
	if not config then return end

	local groups = ensureGroups()
	local sound = Instance.new("Sound")
	sound.SoundId = config.SoundId
	sound.Volume = config.Volume * (volumeScale or 1)
	sound.PlaybackSpeed = math.clamp(pitchOverride or config.BasePitch, 0.4, 2.2)
	sound.SoundGroup = groups[config.Category or "UI"] or groups.UI

	if config.SoftEQ then
		local eq = Instance.new("EqualizerSoundEffect")
		eq.HighGain = -10
		eq.MidGain = -2
		eq.LowGain = 1
		eq.Parent = sound
	end

	sound.Parent = SoundService

	sound:Play()
	Debris:AddItem(sound, if sound.TimeLength > 0 then (sound.TimeLength + 0.25) else 2.0)
end

return SoundManager
