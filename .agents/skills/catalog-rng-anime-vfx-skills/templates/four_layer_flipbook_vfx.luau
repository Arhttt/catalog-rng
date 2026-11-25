--!strict
-- four_layer_flipbook_vfx.luau
-- Template de referência para empilhar 4 camadas brancas de Flipbook 4x4 (Glow, Rim, Body, Hot Core)
-- no runtime do Catalog RNG com colorização dinâmica por Gear/Raridade e LOD automático para mobile low-end.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local Trove = require(Packages:WaitForChild("Trove"))

export type FourLayerTextures = {
	Glow: string,
	Rim: string,
	Body: string,
	HotCore: string,
}

export type FourLayerFlipbookConfig = {
	OriginCF: CFrame,
	Textures: FourLayerTextures,
	AccentColor: Color3,
	SecondaryColor: Color3,
	Size: number,
	Duration: number,
	FlipbookFramerate: number?,
}

local MAX_EFFECT_LIFETIME = 3.5

local function isLowEndBudget(): boolean
	if UserInputService.TouchEnabled then
		return true
	end
	local ok, qualityVal = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	if ok and type(qualityVal) == "number" and qualityVal > 0 and qualityVal <= 3 then
		return true
	end
	return false
end

local function createFlipbookEmitter(
	parentAtt: Attachment,
	textureId: string,
	color: ColorSequence,
	sizeScale: number,
	lightEmission: number,
	brightness: number,
	zOffset: number,
	duration: number,
	fps: number
): ParticleEmitter
	local pe = Instance.new("ParticleEmitter")
	pe.Texture = textureId
	pe.Color = color
	pe.Size = NumberSequence.new(sizeScale)
	pe.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.05),
		NumberSequenceKeypoint.new(0.8, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	pe.Lifetime = NumberRange.new(duration)
	pe.Speed = NumberRange.new(0.01)
	pe.Rate = 0
	pe.LockedToPart = true
	pe.LightEmission = lightEmission
	pe.Brightness = brightness
	pe.ZOffset = zOffset
	pe.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	pe.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	pe.FlipbookFramerate = NumberRange.new(fps)
	pe.Parent = parentAtt
	return pe
end

local FourLayerFlipbookVFX = {}

function FourLayerFlipbookVFX.Play(container: Folder, cfg: FourLayerFlipbookConfig)
	local safeDur = math.clamp(cfg.Duration, 0.15, MAX_EFFECT_LIFETIME - 0.25)
	local fps = cfg.FlipbookFramerate or math.floor(16 / safeDur)
	local lowEnd = isLowEndBudget()

	local anchor = Instance.new("Part")
	anchor.Name = "CatalogRNG_4LayerFlipbook"
	anchor.Size = Vector3.new(0.2, 0.2, 0.2)
	anchor.CFrame = cfg.OriginCF
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide = false
	anchor.CanQuery = false
	anchor.CanTouch = false
	anchor.CastShadow = false

	local att = Instance.new("Attachment")
	att.Parent = anchor

	local clean = Trove.new()
	clean:Add(anchor)

	local bodyColor = ColorSequence.new(cfg.AccentColor, cfg.SecondaryColor)
	local coreColor = ColorSequence.new(Color3.new(1, 1, 1), cfg.SecondaryColor)

	if not lowEnd then
		local glowEm = createFlipbookEmitter(
			att,
			cfg.Textures.Glow,
			ColorSequence.new(cfg.AccentColor),
			cfg.Size * 1.18,
			0.85,
			2.2,
			-0.12,
			safeDur,
			fps
		)
		glowEm:Emit(1)

		local rimEm = createFlipbookEmitter(
			att,
			cfg.Textures.Rim,
			ColorSequence.new(cfg.AccentColor),
			cfg.Size * 1.04,
			0.45,
			1.6,
			-0.04,
			safeDur,
			fps
		)
		rimEm:Emit(1)
	end

	local bodyEm = createFlipbookEmitter(att, cfg.Textures.Body, bodyColor, cfg.Size, 0.85, 2.8, 0, safeDur, fps)
	bodyEm:Emit(1)

	local coreEm =
		createFlipbookEmitter(att, cfg.Textures.HotCore, coreColor, cfg.Size * 0.88, 1.0, 4.0, 0.08, safeDur, fps)
	coreEm:Emit(1)

	-- .Parent definido por ultimo apos configuracao completa
	anchor.Parent = container

	clean:Add(task.delay(safeDur + 0.15, function()
		clean:Destroy()
	end))
end

return FourLayerFlipbookVFX
