--!strict
-- PotionModels3D.luau
-- Modelos 3D hiperdetalhados e animados no ViewportFrame para as 3 Poções de Sorte:
-- • SmallLuck (×2): Frasco Alquímico de Cristal com gaiola de prata, rolha de cortiça e bolhas brilhantes
-- • LargeLuck (×5): Frasco Arcano Facetado com nervuras douradas, alças laterais, rolha de cristal e anel rúnico
-- • LegendaryLuck (×10): Relicário Celestial em Ouro 24K com asas esculpidas, coroa e duplo halo orbital.

local RunService = game:GetService("RunService")

local PotionModels3D = {}

export type PotionId = "SmallLuck" | "LargeLuck" | "LegendaryLuck"

type PotionTheme = {
	Main: Color3,
	Alt: Color3,
}

local THEMES: { [string]: PotionTheme } = {
	SmallLuck = { Main = Color3.fromRGB(64, 218, 255), Alt = Color3.fromRGB(185, 244, 255) },
	LargeLuck = { Main = Color3.fromRGB(178, 86, 255), Alt = Color3.fromRGB(255, 118, 226) },
	LegendaryLuck = { Main = Color3.fromRGB(255, 204, 54), Alt = Color3.fromRGB(255, 246, 175) },
	DivineLuck = { Main = Color3.fromRGB(255, 48, 148), Alt = Color3.fromRGB(115, 245, 255) },
}

local ORB_TEX = "rbxasset://textures/particles/fire_sparks_main.dds"
local STAR_TEX = "rbxasset://textures/particles/sparkles_main.dds"

local function mkPart(
	parent: Instance,
	size: Vector3,
	cf: CFrame,
	color: Color3,
	mat: Enum.Material?,
	shape: Enum.PartType?,
	trans: number?
): Part
	local p = Instance.new("Part")
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = mat or Enum.Material.Metal
	p.Transparency = trans or 0
	p.Anchored = true
	p.CanCollide = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = parent
	return p
end

local function mkWedge(parent: Instance, size: Vector3, cf: CFrame, color: Color3, mat: Enum.Material?): WedgePart
	local w = Instance.new("WedgePart")
	w.Size = size
	w.CFrame = cf
	w.Color = color
	w.Material = mat or Enum.Material.Metal
	w.Anchored = true
	w.CanCollide = false
	w.Parent = parent
	return w
end

local function buildOrbitalRing(
	world: WorldModel,
	radius: number,
	thickness: number,
	color: Color3,
	trans: number
): Model
	local ring = Instance.new("Model")
	local piv = mkPart(ring, Vector3.new(0.1, 0.1, 0.1), CFrame.new(), color, Enum.Material.Neon, nil, 1)
	ring.PrimaryPart = piv
	local segs = 24
	local segLen = (2 * math.pi * radius / segs) * 1.06
	for i = 0, segs - 1 do
		local ang = (i / segs) * math.pi * 2
		mkPart(
			ring,
			Vector3.new(thickness, thickness * 0.7, segLen),
			CFrame.Angles(0, ang, 0) * CFrame.new(radius, 0, 0),
			color,
			Enum.Material.Neon,
			nil,
			trans
		)
	end
	ring.Parent = world
	return ring
end

-- ── 1. SMALL LUCK (×2) — Frasco Alquímico de Cristal & Prata ─────────────────
local function buildSmallLuck(world: WorldModel): Model
	local rig = Instance.new("Model")
	local anchor = mkPart(rig, Vector3.new(0.2, 0.2, 0.2), CFrame.new(), Color3.new(), nil, nil, 1)
	rig.PrimaryPart = anchor

	local cyan = Color3.fromRGB(58, 224, 255)
	local coreWhite = Color3.fromRGB(220, 252, 255)
	local glassCol = Color3.fromRGB(190, 240, 255)
	local silver = Color3.fromRGB(210, 222, 238)
	local darkSilver = Color3.fromRGB(96, 112, 134)
	local cork = Color3.fromRGB(178, 128, 82)

	-- Base metálica em prata + aro de apoio
	mkPart(
		rig,
		Vector3.new(0.22, 1.45, 1.45),
		CFrame.new(0, -1.22, 0) * CFrame.Angles(0, 0, math.rad(90)),
		darkSilver,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.14, 1.62, 1.62),
		CFrame.new(0, -1.08, 0) * CFrame.Angles(0, 0, math.rad(90)),
		silver,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)

	-- Núcleo líquido brilhante + bolhas internas + casca de vidro externo
	mkPart(rig, Vector3.new(1.88, 1.88, 1.88), CFrame.new(0, -0.22, 0), cyan, Enum.Material.Neon, Enum.PartType.Ball)
	mkPart(
		rig,
		Vector3.new(2.14, 2.14, 2.14),
		CFrame.new(0, -0.18, 0),
		glassCol,
		Enum.Material.Glass,
		Enum.PartType.Ball,
		0.58
	)
	for _, bOff in ipairs({
		Vector3.new(-0.35, 0.15, 0.48),
		Vector3.new(0.42, -0.25, 0.36),
		Vector3.new(0.12, 0.42, -0.32),
	}) do
		mkPart(rig, Vector3.new(0.24, 0.24, 0.24), CFrame.new(bOff), coreWhite, Enum.Material.Neon, Enum.PartType.Ball)
	end

	-- Cinta metálica equatorial + medalhão frontal com gema
	mkPart(
		rig,
		Vector3.new(0.18, 2.24, 2.24),
		CFrame.new(0, -0.18, 0) * CFrame.Angles(0, 0, math.rad(90)),
		silver,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.56, 0.56, 0.14),
		CFrame.new(0, -0.18, 1.12) * CFrame.Angles(0, 0, math.rad(45)),
		darkSilver,
		Enum.Material.Metal
	)
	mkPart(
		rig,
		Vector3.new(0.32, 0.32, 0.18),
		CFrame.new(0, -0.18, 1.15) * CFrame.Angles(0, 0, math.rad(45)),
		coreWhite,
		Enum.Material.Neon
	)

	-- Gargalo de vidro + colarinho de prata + rolha de cortiça + selo
	mkPart(
		rig,
		Vector3.new(0.86, 0.78, 0.78),
		CFrame.new(0, 1.08, 0) * CFrame.Angles(0, 0, math.rad(90)),
		glassCol,
		Enum.Material.Glass,
		Enum.PartType.Cylinder,
		0.36
	)
	mkPart(
		rig,
		Vector3.new(0.18, 0.96, 0.96),
		CFrame.new(0, 0.80, 0) * CFrame.Angles(0, 0, math.rad(90)),
		silver,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.16, 1.04, 1.04),
		CFrame.new(0, 1.48, 0) * CFrame.Angles(0, 0, math.rad(90)),
		glassCol,
		Enum.Material.Glass,
		Enum.PartType.Cylinder,
		0.28
	)
	mkPart(
		rig,
		Vector3.new(0.56, 0.68, 0.68),
		CFrame.new(0, 1.72, 0) * CFrame.Angles(0, 0, math.rad(90)),
		cork,
		Enum.Material.Wood,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.12, 0.74, 0.74),
		CFrame.new(0, 1.56, 0) * CFrame.Angles(0, 0, math.rad(90)),
		cyan,
		Enum.Material.Neon,
		Enum.PartType.Cylinder
	)

	rig.Parent = world
	return rig
end

-- ── 2. LARGE LUCK (×5) — Elixir Arcano Facetado com Gaiola Dourada ───────────
local function buildLargeLuck(world: WorldModel): (Model, Model)
	local rig = Instance.new("Model")
	local anchor = mkPart(rig, Vector3.new(0.2, 0.2, 0.2), CFrame.new(), Color3.new(), nil, nil, 1)
	rig.PrimaryPart = anchor

	local violet = Color3.fromRGB(168, 66, 255)
	local magenta = Color3.fromRGB(246, 112, 232)
	local gold = Color3.fromRGB(242, 194, 62)
	local obsidian = Color3.fromRGB(28, 22, 42)
	local glassTint = Color3.fromRGB(224, 178, 255)

	-- Pedestal escalonado obsidiana & ouro
	mkPart(
		rig,
		Vector3.new(0.24, 1.70, 1.70),
		CFrame.new(0, -1.36, 0) * CFrame.Angles(0, 0, math.rad(90)),
		obsidian,
		Enum.Material.Marble,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.16, 1.84, 1.84),
		CFrame.new(0, -1.20, 0) * CFrame.Angles(0, 0, math.rad(90)),
		gold,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)

	-- Corpo octogonal facetado (cristal de vidro + líquido arcano interior)
	for i = 0, 3 do
		local ang = math.rad(i * 45)
		mkPart(
			rig,
			Vector3.new(1.76, 1.62, 1.76),
			CFrame.new(0, -0.22, 0) * CFrame.Angles(0, ang, 0),
			violet,
			Enum.Material.Neon
		)
		mkPart(
			rig,
			Vector3.new(2.02, 1.88, 2.02),
			CFrame.new(0, -0.20, 0) * CFrame.Angles(0, ang, 0),
			glassTint,
			Enum.Material.Glass,
			nil,
			0.56
		)
	end

	-- 4 nervuras verticais douradas + anéis estruturais
	for i = 0, 3 do
		local ang = math.rad(i * 90 + 45)
		mkPart(
			rig,
			Vector3.new(0.18, 2.05, 0.18),
			CFrame.new(0, -0.20, 0) * CFrame.Angles(0, ang, 0) * CFrame.new(0, 0, 1.12),
			gold,
			Enum.Material.Metal
		)
	end
	mkPart(
		rig,
		Vector3.new(0.18, 2.28, 2.28),
		CFrame.new(0, 0.62, 0) * CFrame.Angles(0, 0, math.rad(90)),
		gold,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.18, 2.28, 2.28),
		CFrame.new(0, -0.96, 0) * CFrame.Angles(0, 0, math.rad(90)),
		gold,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)

	-- Alças laterais arcanas + gema frontal brilhante
	for _, sx in ipairs({ -1, 1 }) do
		mkPart(rig, Vector3.new(0.16, 0.92, 0.16), CFrame.new(sx * 1.38, -0.18, 0), gold, Enum.Material.Metal)
		mkPart(rig, Vector3.new(0.36, 0.14, 0.16), CFrame.new(sx * 1.22, 0.24, 0), gold, Enum.Material.Metal)
		mkPart(rig, Vector3.new(0.36, 0.14, 0.16), CFrame.new(sx * 1.22, -0.60, 0), gold, Enum.Material.Metal)
	end
	mkPart(
		rig,
		Vector3.new(0.64, 0.64, 0.16),
		CFrame.new(0, -0.18, 1.16) * CFrame.Angles(0, 0, math.rad(45)),
		obsidian,
		Enum.Material.Metal
	)
	mkPart(
		rig,
		Vector3.new(0.40, 0.40, 0.20),
		CFrame.new(0, -0.18, 1.20) * CFrame.Angles(0, 0, math.rad(45)),
		magenta,
		Enum.Material.Neon
	)

	-- Gargalo esculpido + rolha de cristal ametista flutuante
	mkPart(
		rig,
		Vector3.new(0.76, 0.86, 0.86),
		CFrame.new(0, 1.04, 0) * CFrame.Angles(0, 0, math.rad(90)),
		glassTint,
		Enum.Material.Glass,
		Enum.PartType.Cylinder,
		0.35
	)
	mkPart(
		rig,
		Vector3.new(0.20, 1.12, 1.12),
		CFrame.new(0, 1.38, 0) * CFrame.Angles(0, 0, math.rad(90)),
		gold,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.58, 0.58, 0.58),
		CFrame.new(0, 1.94, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		magenta,
		Enum.Material.Neon
	)

	rig.Parent = world
	local ring = buildOrbitalRing(world, 2.05, 0.07, magenta, 0.22)
	return rig, ring
end

-- ── 3. LEGENDARY LUCK (×10) — Relicário Celestial em Ouro 24K & Asas ─────────
local function buildLegendaryLuck(world: WorldModel): (Model, Model, Model)
	local rig = Instance.new("Model")
	local anchor = mkPart(rig, Vector3.new(0.2, 0.2, 0.2), CFrame.new(), Color3.new(), nil, nil, 1)
	rig.PrimaryPart = anchor

	local gold = Color3.fromRGB(246, 196, 54)
	local brightGold = Color3.fromRGB(255, 228, 108)
	local sunCore = Color3.fromRGB(255, 248, 210)
	local pearl = Color3.fromRGB(244, 248, 255)
	local glassGold = Color3.fromRGB(255, 236, 155)

	-- Base imperial escalonada em Ouro 24K + mármore pérola
	mkPart(
		rig,
		Vector3.new(0.24, 1.90, 1.90),
		CFrame.new(0, -1.44, 0) * CFrame.Angles(0, 0, math.rad(90)),
		gold,
		Enum.Material.Metal,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.20, 1.48, 1.48),
		CFrame.new(0, -1.24, 0) * CFrame.Angles(0, 0, math.rad(90)),
		pearl,
		Enum.Material.Marble,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.16, 1.66, 1.66),
		CFrame.new(0, -1.10, 0) * CFrame.Angles(0, 0, math.rad(90)),
		brightGold,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)

	-- Frasco em formato de diamante lapidado (núcleo solar + cristal externo)
	mkPart(
		rig,
		Vector3.new(1.56, 1.56, 1.56),
		CFrame.new(0, -0.14, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		gold,
		Enum.Material.Neon
	)
	mkPart(
		rig,
		Vector3.new(1.12, 1.12, 1.12),
		CFrame.new(0, -0.14, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		sunCore,
		Enum.Material.Neon
	)
	mkPart(
		rig,
		Vector3.new(1.82, 1.82, 1.82),
		CFrame.new(0, -0.14, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		glassGold,
		Enum.Material.Glass,
		nil,
		0.54
	)

	-- Moldura dourada equatorial + brasão estelar frontal
	mkPart(
		rig,
		Vector3.new(0.20, 2.38, 2.38),
		CFrame.new(0, -0.14, 0) * CFrame.Angles(0, 0, math.rad(90)),
		brightGold,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)
	mkPart(
		rig,
		Vector3.new(0.72, 0.72, 0.16),
		CFrame.new(0, -0.14, 1.24) * CFrame.Angles(0, 0, math.rad(45)),
		gold,
		Enum.Material.Metal
	)
	mkPart(
		rig,
		Vector3.new(0.42, 0.42, 0.22),
		CFrame.new(0, -0.14, 1.28) * CFrame.Angles(0, 0, math.rad(45)),
		sunCore,
		Enum.Material.Neon
	)

	-- Asas Celestiais esculpidas em Ouro & Pérola nas laterais
	for _, sx in ipairs({ -1, 1 }) do
		for f = 0, 3 do
			local len = 1.25 - f * 0.18
			local y = 0.26 - f * 0.26
			local angZ = sx * (24 - f * 14)
			local col = if f % 2 == 0 then brightGold else pearl
			local mat = if f % 2 == 0 then Enum.Material.Foil else Enum.Material.SmoothPlastic
			mkWedge(
				rig,
				Vector3.new(0.12, 0.26, len),
				CFrame.new(sx * (1.36 + len * 0.34), y, -0.08) * CFrame.Angles(0, math.rad(sx * 90), math.rad(angZ)),
				col,
				mat
			)
		end
	end

	-- Gargalo coroado + estrela celestial no topo
	mkPart(
		rig,
		Vector3.new(0.68, 0.82, 0.82),
		CFrame.new(0, 1.06, 0) * CFrame.Angles(0, 0, math.rad(90)),
		glassGold,
		Enum.Material.Glass,
		Enum.PartType.Cylinder,
		0.32
	)
	mkPart(
		rig,
		Vector3.new(0.24, 1.18, 1.18),
		CFrame.new(0, 1.38, 0) * CFrame.Angles(0, 0, math.rad(90)),
		brightGold,
		Enum.Material.Foil,
		Enum.PartType.Cylinder
	)
	for i = 0, 3 do
		local a = math.rad(i * 90)
		mkPart(
			rig,
			Vector3.new(0.18, 0.36, 0.18),
			CFrame.new(0, 1.62, 0) * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, 0.50),
			gold,
			Enum.Material.Metal
		)
	end
	mkPart(
		rig,
		Vector3.new(0.56, 0.56, 0.56),
		CFrame.new(0, 2.08, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		sunCore,
		Enum.Material.Neon
	)

	rig.Parent = world
	local ringA = buildOrbitalRing(world, 2.15, 0.07, brightGold, 0.20)
	local ringB = buildOrbitalRing(world, 2.48, 0.05, sunCore, 0.32)
	return rig, ringA, ringB
end

function PotionModels3D.Create(parent: Instance, potionId: string, enableVFX: boolean?): ViewportFrame
	local theme = THEMES[potionId] or THEMES.SmallLuck
	local withVFX = (enableVFX ~= false)

	local outerAura: ImageLabel? = nil
	local stars: { { Img: ImageLabel, Age: number, Life: number, X: number, Y: number, Rise: number, MaxSz: number, RotSpd: number } } =
		{}

	if withVFX then
		local aura = Instance.new("ImageLabel")
		aura.Name = "PotionAura"
		aura.AnchorPoint = Vector2.new(0.5, 0.5)
		aura.Position = UDim2.fromScale(0.5, 0.48)
		aura.Size = UDim2.fromScale(0.95, 0.95)
		aura.BackgroundTransparency = 1
		aura.Image = ORB_TEX
		aura.ImageColor3 = theme.Main
		aura.ImageTransparency = 0.34
		aura.ScaleType = Enum.ScaleType.Fit
		aura.ZIndex = 2
		aura.Parent = parent
		outerAura = aura

		for i = 1, 12 do
			local isStar = (i % 2 == 0)
			local img = Instance.new("ImageLabel")
			img.AnchorPoint = Vector2.new(0.5, 0.5)
			img.BackgroundTransparency = 1
			img.Image = if isStar then STAR_TEX else ORB_TEX
			img.ImageColor3 = if i % 3 == 0
				then Color3.fromRGB(255, 255, 255)
				elseif isStar then theme.Alt
				else theme.Main
			img.ImageTransparency = 1
			img.ScaleType = Enum.ScaleType.Fit
			img.ZIndex = if isStar then 4 else 2
			img.Parent = parent
			local life = 1.5 + math.random() * 1.2
			table.insert(stars, {
				Img = img,
				Age = math.random() * life,
				Life = life,
				X = 0.24 + math.random() * 0.52,
				Y = 0.54 + math.random() * 0.16,
				Rise = 0.30 + math.random() * 0.22,
				MaxSz = if isStar then (26 + math.random() * 24) else (18 + math.random() * 18),
				RotSpd = if isStar then ((math.random() - 0.5) * 110) else 0,
			})
		end
	end

	local vp = Instance.new("ViewportFrame")
	vp.Name = "Potion3D_" .. potionId
	vp.Size = if withVFX then UDim2.fromScale(0.92, 0.92) else UDim2.fromScale(0.78, 0.56)
	vp.Position = if withVFX then UDim2.fromScale(0.5, 0.47) else UDim2.fromScale(0.5, 0.41)
	vp.AnchorPoint = Vector2.new(0.5, 0.5)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(205, 212, 232)
	vp.LightColor = Color3.fromRGB(255, 255, 255)
	vp.LightDirection = Vector3.new(-0.7, -1.0, -0.9)
	vp.ZIndex = 3

	local world = Instance.new("WorldModel")
	world.Parent = vp

	local cam = Instance.new("Camera")
	cam.FieldOfView = 38
	cam.CFrame = CFrame.lookAt(Vector3.new(0, 1.15, 7.6), Vector3.new(0, 0.15, 0))
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Parent = parent

	local rig: Model
	local ringA: Model? = nil
	local ringB: Model? = nil

	if potionId == "LegendaryLuck" or potionId == "DivineLuck" then
		rig, ringA, ringB = buildLegendaryLuck(world)
	elseif potionId == "LargeLuck" then
		rig, ringA = buildLargeLuck(world)
	else
		rig = buildSmallLuck(world)
	end

	local t = math.random() * 6.28
	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function(dt: number)
		if not vp.Parent then
			conn:Disconnect()
			return
		end
		t += dt
		local bobY = math.sin(t * 2.1) * 0.16
		rig:PivotTo(CFrame.new(0, bobY, 0) * CFrame.Angles(math.rad(6), t * 0.65, math.sin(t * 1.4) * 0.06))

		if ringA then ringA:PivotTo(CFrame.new(0, bobY, 0) * CFrame.Angles(math.rad(28), t * 1.15, math.rad(18))) end
		if ringB then ringB:PivotTo(CFrame.new(0, bobY, 0) * CFrame.Angles(math.rad(-32), -t * 0.85, math.rad(-24))) end

		if outerAura then
			local pulse = 0.5 + 0.5 * math.sin(t * 2.2)
			outerAura.ImageTransparency = 0.30 + pulse * 0.16
			local sc = 0.90 + pulse * 0.10
			outerAura.Size = UDim2.fromScale(sc, sc)
		end

		for _, s in ipairs(stars) do
			s.Age += dt
			if s.Age >= s.Life then
				s.Age = 0
				s.X = 0.24 + math.random() * 0.52
				s.Y = 0.54 + math.random() * 0.16
			end
			local u = s.Age / s.Life
			local env = math.sin(u * math.pi)
			s.Img.Position = UDim2.fromScale(s.X + math.sin(t * 2 + s.X * 10) * 0.025, s.Y - u * s.Rise)
			local sz = math.max(2, s.MaxSz * env)
			s.Img.Size = UDim2.fromOffset(sz, sz)
			s.Img.ImageTransparency = math.clamp(1 - 0.92 * env, 0, 1)
			if s.RotSpd ~= 0 then s.Img.Rotation = (s.Img.Rotation + s.RotSpd * dt) % 360 end
		end
	end)

	return vp
end

return PotionModels3D
