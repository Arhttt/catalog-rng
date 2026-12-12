--!strict
-- WaterfallAudioController.luau
-- Som ambiente da cachoeira do MapV2 (só cliente), na API de áudio nova (recomendada pela Roblox
-- no lugar de Sound/SoundGroup):
--   AudioPlayer (loop) ─Wire→ AudioEmitter (Attachment no Terrain, rolloff InverseTapered)
--   AudioListener (câmera) ─Wire→ AudioFader ─Wire→ AudioDeviceOutput
-- • Grupo de interação próprio: o listener padrão do Roblox (voice chat) não ouve estes emitters
--   e este listener não ouve mais nada, então nada toca em dobro.
-- • Ducking: o AudioFader espelha Master.Volume × Ambience.Volume do SoundManager, então o
--   DuckForImpact do combate abaixa a cachoeira junto, sem mexer no SoundManager.
-- • Low-end: só camadas com LowEnd = true. Fora de AudioActiveDistance os loops param.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Config = ReplicatedStorage:WaitForChild("Config")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local WaterfallConfig = require(Config:WaitForChild("WaterfallConfig"))
local SoundManager = require(Utility:WaitForChild("SoundManager"))
local VFXPrimitives = require(Utility:WaitForChild("VFXPrimitives"))

type AudioLayer = WaterfallConfig.AudioLayer
type Voice = { Player: AudioPlayer, Volume: number }

local WaterfallAudioController = {}

local GROUP = "WaterfallAmbience"
local RIGHT = Vector3.new(1, 0, 0)

local started = false

local function wire(source: Instance, target: Instance)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	w.Parent = target
end

local function anchorPosition(layer: AudioLayer): Vector3?
	for _, seg in ipairs(WaterfallConfig.Segments) do
		if seg.Name == layer.Segment then
			local s = seg.Length * layer.Along
			local out = seg.BaseOut + seg.Slope * s + layer.Out
			return seg.Origin + RIGHT * (seg.Cols * 0.5) + seg.V * s + seg.N * out
		end
	end
	return nil
end

-- Listener na câmera → fader (espelho do barramento Ambience) → saída do dispositivo.
local function buildOutput(root: Folder)
	local listener = Instance.new("AudioListener")
	listener.Name = "WF_AudioListener"
	listener.AudioInteractionGroup = GROUP
	local function attach()
		listener.Parent = workspace.CurrentCamera
	end
	attach()
	workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(attach)

	local fader = Instance.new("AudioFader")
	fader.Name = "WF_AmbienceFader"
	fader.Parent = root
	local device = Instance.new("AudioDeviceOutput")
	device.Name = "WF_DeviceOutput"
	device.Parent = root
	wire(listener, fader)
	wire(fader, device)

	local master, ambience = SoundManager.GetGroup("Master"), SoundManager.GetGroup("Ambience")
	local function sync()
		fader.Volume = (if master then master.Volume else 1) * (if ambience then ambience.Volume else 1)
	end
	sync()
	for _, g in ipairs({ master, ambience }) do
		if g then g:GetPropertyChangedSignal("Volume"):Connect(sync) end
	end
end

local function buildVoices(root: Folder, lowEnd: boolean): ({ Voice }, Vector3?)
	local voices: { Voice } = {}
	local sum, count = Vector3.zero, 0
	for _, layer in ipairs(WaterfallConfig.AudioLayers) do
		if lowEnd and not layer.LowEnd then continue end
		if layer.SoundId == "" then continue end
		local pos = anchorPosition(layer)
		if not pos then
			warn(`[WaterfallAudio] segmento "{layer.Segment}" não existe (camada {layer.Name})`)
			continue
		end
		local att = Instance.new("Attachment")
		att.Name = "WF_Audio_" .. layer.Name
		att.WorldPosition = pos
		att.Parent = workspace.Terrain

		local emitter = Instance.new("AudioEmitter")
		emitter.AudioInteractionGroup = GROUP
		emitter.DistanceAttenuationMode = Enum.DistanceAttenuationMode.InverseTapered
		emitter.DistanceAttenuationBounds = NumberRange.new(layer.MinDistance, layer.MaxDistance)
		emitter.Parent = att

		local player = Instance.new("AudioPlayer")
		player.Name = "WF_" .. layer.Name
		player.Asset = layer.SoundId
		player.Looping = true
		player.Volume = 0
		player.Parent = root
		wire(player, emitter)

		table.insert(voices, { Player = player, Volume = layer.Volume })
		sum += pos
		count += 1
	end
	return voices, if count > 0 then sum / count else nil
end

local function setActive(voices: { Voice }, on: boolean)
	local info = TweenInfo.new(WaterfallConfig.AudioFadeSeconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, v in ipairs(voices) do
		local player = v.Player
		if on then
			if not player.IsPlaying then
				-- Fase aleatória: camadas de loops diferentes nunca recomeçam juntas.
				player.TimePosition = math.random() * math.max(player.TimeLength, 0)
				player:Play()
			end
			TweenService:Create(player, info, { Volume = v.Volume }):Play()
		else
			local tween = TweenService:Create(player, info, { Volume = 0 })
			tween.Completed:Connect(function(state: Enum.PlaybackState)
				if state == Enum.PlaybackState.Completed then player:Stop() end
			end)
			tween:Play()
		end
	end
end

local function run()
	local root = Instance.new("Folder")
	root.Name = "WaterfallAudio_Local"
	root.Parent = SoundService

	local voices, center = buildVoices(root, VFXPrimitives.IsLowEndVFXBudget())
	if not center or #voices == 0 then
		root:Destroy()
		return
	end
	buildOutput(root)

	local active = false
	while true do
		local cam = workspace.CurrentCamera
		local near = cam ~= nil and (cam.CFrame.Position - center).Magnitude < WaterfallConfig.AudioActiveDistance
		if near ~= active then
			active = near
			setActive(voices, near)
		end
		task.wait(WaterfallConfig.AudioCheckInterval)
	end
end

function WaterfallAudioController.Init()
	if started then return end
	started = true
	task.spawn(run)
end

return WaterfallAudioController
