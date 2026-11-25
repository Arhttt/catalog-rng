--!strict
-- CrateVFX.luau
-- Helpers compartilhados para os baús de alta qualidade:
-- • VFX multicamada no mapa (feixes volumétricos cruzados, orbes bokeh, estrelas 4 pontas,
--   filetes de energia e brilhos de poeira mágica — zero quadradinhos simples!)
-- • Carregamento assíncrono de acessórios, gears e camisas reais do Catálogo Roblox.

local InsertService = game:GetService("InsertService")
local WP = require(script.Parent.Parent.WorldPrimitives)

local CrateVFX = {}

export type VFXStyle = {
	Main: Color3,
	Alt: Color3,
	Highlight: Color3?,
	BeamHeight: number?,
	RateScale: number?,
}

-- Cria uma peça decorativa sem colisão com superfícies lisas (atalho limpo para micro-detalhes)
function CrateVFX.DetailPart(
	parent: Instance,
	name: string,
	size: Vector3,
	cf: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	transparency: number?
): Part
	return WP.Part({
		Name = name,
		Size = size,
		CFrame = cf,
		Color = color,
		Material = material or Enum.Material.Metal,
		Shape = shape,
		Transparency = transparency or 0,
		CanCollide = false,
		Parent = parent,
	})
end

-- Cria uma WedgePart decorativa sem colisão
function CrateVFX.DetailWedge(
	parent: Instance,
	name: string,
	size: Vector3,
	cf: CFrame,
	color: Color3,
	material: Enum.Material?,
	transparency: number?
): WedgePart
	return WP.Wedge({
		Name = name,
		Size = size,
		CFrame = cf,
		Color = color,
		Material = material or Enum.Material.Metal,
		Transparency = transparency or 0,
		CanCollide = false,
		Parent = parent,
	})
end

-- Anexa VFX profissional multicamada ao núcleo luminoso do baú (Workspace)
function CrateVFX.AttachMapVFX(glowCore: BasePart, style: VFXStyle)
	for _, c in ipairs(glowCore:GetChildren()) do
		if c:IsA("ParticleEmitter") or c:IsA("Beam") or c:IsA("Attachment") then
			c:Destroy()
		end
	end

	local white = style.Highlight or Color3.fromRGB(255, 255, 255)
	local beamH = style.BeamHeight or 4.8
	local rateMult = style.RateScale or 1

	-- 1. 3 Feixes volumétricos suaves cruzados em 60° subindo do núcleo
	for i, angleDeg in ipairs({ 0, 60, 120 }) do
		local rad = math.rad(angleDeg)
		local ox, oz = math.cos(rad) * 0.22, math.sin(rad) * 0.22

		local a0 = Instance.new("Attachment")
		a0.Name = "VFXBeamBot_" .. tostring(i)
		a0.Position = Vector3.new(ox, 0.05, oz)
		a0.Parent = glowCore

		local a1 = Instance.new("Attachment")
		a1.Name = "VFXBeamTop_" .. tostring(i)
		a1.Position = Vector3.new(ox * 1.6, beamH, oz * 1.6)
		a1.Parent = glowCore

		local beam = Instance.new("Beam")
		beam.Name = "VFXLightShaft_" .. tostring(i)
		beam.Attachment0 = a0
		beam.Attachment1 = a1
		beam.FaceCamera = true
		beam.LightEmission = 1
		beam.LightInfluence = 0
		beam.Width0 = 2.5
		beam.Width1 = 4.2
		beam.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, white),
			ColorSequenceKeypoint.new(0.3, style.Main),
			ColorSequenceKeypoint.new(0.8, style.Alt),
			ColorSequenceKeypoint.new(1, style.Alt),
		})
		beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.94),
			NumberSequenceKeypoint.new(0.18, 0.62),
			NumberSequenceKeypoint.new(0.55, 0.80),
			NumberSequenceKeypoint.new(1, 1),
		})
		beam.Parent = glowCore
	end

	-- 2. Orbes bokeh suaves subindo com leve arrasto
	local orbs = Instance.new("ParticleEmitter")
	orbs.Name = "VFX_GlowOrbs"
	orbs.Texture = "rbxasset://textures/particles/fire_sparks_main.dds"
	orbs.LightEmission = 1
	orbs.LightInfluence = 0
	orbs.Brightness = 2.2
	orbs.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, white),
		ColorSequenceKeypoint.new(0.35, style.Main),
		ColorSequenceKeypoint.new(1, style.Alt),
	})
	orbs.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.25, 0.58),
		NumberSequenceKeypoint.new(0.75, 0.34),
		NumberSequenceKeypoint.new(1, 0),
	})
	orbs.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.12),
		NumberSequenceKeypoint.new(0.75, 0.45),
		NumberSequenceKeypoint.new(1, 1),
	})
	orbs.Lifetime = NumberRange.new(1.7, 2.8)
	orbs.Speed = NumberRange.new(1.1, 2.5)
	orbs.SpreadAngle = Vector2.new(30, 30)
	orbs.Drag = 0.85
	orbs.Rate = math.round(18 * rateMult)
	orbs.Parent = glowCore

	-- 3. Estrelas cintilantes de 4 pontas girando ao redor dos itens
	local stars = Instance.new("ParticleEmitter")
	stars.Name = "VFX_StarGlints"
	stars.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	stars.LightEmission = 1
	stars.LightInfluence = 0
	stars.Brightness = 2.6
	stars.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, white),
		ColorSequenceKeypoint.new(0.45, style.Alt),
		ColorSequenceKeypoint.new(1, style.Main),
	})
	stars.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.42, 0.72),
		NumberSequenceKeypoint.new(1, 0),
	})
	stars.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.22, 0.04),
		NumberSequenceKeypoint.new(0.8, 0.38),
		NumberSequenceKeypoint.new(1, 1),
	})
	stars.Lifetime = NumberRange.new(0.9, 1.7)
	stars.Speed = NumberRange.new(0.8, 2.1)
	stars.SpreadAngle = Vector2.new(46, 46)
	stars.RotSpeed = NumberRange.new(-100, 100)
	stars.Rotation = NumberRange.new(0, 360)
	stars.Rate = math.round(14 * rateMult)
	stars.Parent = glowCore

	-- 4. Filetes verticais de energia (VelocityParallel + Squash)
	local streaks = Instance.new("ParticleEmitter")
	streaks.Name = "VFX_EnergyStreaks"
	streaks.Texture = "rbxasset://textures/particles/fire_sparks_main.dds"
	streaks.Orientation = Enum.ParticleOrientation.VelocityParallel
	streaks.Squash = NumberSequence.new(1.65)
	streaks.LightEmission = 1
	streaks.LightInfluence = 0
	streaks.Brightness = 2.4
	streaks.Color = ColorSequence.new(style.Main, white)
	streaks.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.3, 0.22),
		NumberSequenceKeypoint.new(1, 0),
	})
	streaks.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, 0.18),
		NumberSequenceKeypoint.new(1, 1),
	})
	streaks.Lifetime = NumberRange.new(0.7, 1.2)
	streaks.Speed = NumberRange.new(3.2, 5.2)
	streaks.SpreadAngle = Vector2.new(16, 16)
	streaks.Rate = math.round(10 * rateMult)
	streaks.Parent = glowCore

	-- 5. Névoa luminosa sutil saindo da boca do baú
	local mist = Instance.new("ParticleEmitter")
	mist.Name = "VFX_SoftMist"
	mist.Texture = "rbxasset://textures/particles/smoke_main.dds"
	mist.LightEmission = 0.85
	mist.LightInfluence = 0
	mist.Color = ColorSequence.new(style.Main, style.Alt)
	mist.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.8),
		NumberSequenceKeypoint.new(0.5, 1.9),
		NumberSequenceKeypoint.new(1, 2.6),
	})
	mist.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.3, 0.86),
		NumberSequenceKeypoint.new(1, 1),
	})
	mist.Lifetime = NumberRange.new(1.8, 2.8)
	mist.Speed = NumberRange.new(0.6, 1.3)
	mist.SpreadAngle = Vector2.new(25, 25)
	mist.RotSpeed = NumberRange.new(-25, 25)
	mist.Rate = math.round(6 * rateMult)
	mist.Parent = glowCore
end

-- Carrega um Accessory ou Tool real do Catálogo Roblox como prop estático
function CrateVFX.SpawnCatalogPropAsync(
	parent: Instance,
	templateParent: Model?,
	baseCF: CFrame,
	localCF: CFrame,
	assetId: number,
	targetScale: number
)
	task.spawn(function()
		local ok, container = pcall(function()
			return InsertService:LoadAsset(assetId)
		end)
		if not ok or not container or not parent.Parent then
			if container then container:Destroy() end
			return
		end

		local propModel = Instance.new("Model")
		propModel.Name = "CatalogProp_" .. tostring(assetId)

		for _, desc in ipairs(container:GetDescendants()) do
			if desc:IsA("BasePart") then
				desc.Anchored = true
				desc.CanCollide = false
				desc.CastShadow = false
				desc.Massless = true
				desc.Parent = propModel
			end
		end
		container:Destroy()

		if #propModel:GetChildren() == 0 then
			propModel:Destroy()
			return
		end

		propModel:ScaleTo(targetScale)

		if templateParent and templateParent ~= parent and templateParent.Parent then
			local tplProp = propModel:Clone()
			tplProp:PivotTo(localCF)
			tplProp.Parent = templateParent
		end

		propModel:PivotTo(baseCF * localCF)
		propModel.Parent = parent
	end)
end

-- Carrega uma Camisa real do Catálogo (AssetType 11) em um busto 3D compacto com Humanoid R6
function CrateVFX.SpawnShirtPropAsync(
	parent: Instance,
	templateParent: Model?,
	baseCF: CFrame,
	localCF: CFrame,
	shirtAssetId: number,
	targetScale: number
)
	task.spawn(function()
		local ok, container = pcall(function()
			return InsertService:LoadAsset(shirtAssetId)
		end)
		if not ok or not container or not parent.Parent then
			if container then container:Destroy() end
			return
		end

		local shirtObj = container:FindFirstChildOfClass("Shirt")
		if not shirtObj then
			container:Destroy()
			return
		end

		local bust = Instance.new("Model")
		bust.Name = "CatalogProp_" .. tostring(shirtAssetId)

		local function mkLimb(name: string, size: Vector3, offset: CFrame): Part
			local p = Instance.new("Part")
			p.Name = name
			p.Size = size
			p.CFrame = offset
			p.Color = Color3.fromRGB(235, 235, 240)
			p.Material = Enum.Material.SmoothPlastic
			p.Anchored = true
			p.CanCollide = false
			p.CastShadow = false
			p.Massless = true
			p.TopSurface = Enum.SurfaceType.Smooth
			p.BottomSurface = Enum.SurfaceType.Smooth
			p.Parent = bust
			return p
		end

		local torso = mkLimb("Torso", Vector3.new(2, 2, 1), CFrame.new(0, 0, 0))
		mkLimb("Left Arm", Vector3.new(1, 2, 1), CFrame.new(-1.5, 0, 0) * CFrame.Angles(0, 0, math.rad(8)))
		mkLimb("Right Arm", Vector3.new(1, 2, 1), CFrame.new(1.5, 0, 0) * CFrame.Angles(0, 0, math.rad(-8)))
		bust.PrimaryPart = torso

		local hum = Instance.new("Humanoid")
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.RigType = Enum.HumanoidRigType.R6
		hum.Parent = bust

		shirtObj.Parent = bust
		container:Destroy()

		bust:ScaleTo(targetScale)

		if templateParent and templateParent ~= parent and templateParent.Parent then
			local tplBust = bust:Clone()
			tplBust:PivotTo(localCF)
			tplBust.Parent = templateParent
		end

		bust:PivotTo(baseCF * localCF)
		bust.Parent = parent
	end)
end

return CrateVFX
