--!strict
-- WorldPrimitives.luau
-- Peças arquitetônicas estilizadas multi-parte para o Lobby do Catalog RNG.
-- Zero blocos soltos: todo prop tem base, moldura, detalhe e iluminação controlada.

local WorldPrimitives = {}

WorldPrimitives.Palette = {
	Grass = Color3.fromRGB(96, 174, 66),
	GrassLight = Color3.fromRGB(118, 194, 76),
	GrassDark = Color3.fromRGB(72, 142, 54),
	CliffBrown = Color3.fromRGB(122, 82, 58),
	CliffWarm = Color3.fromRGB(138, 96, 68),
	CliffDark = Color3.fromRGB(88, 62, 48),
	RockGrey = Color3.fromRGB(110, 116, 128),
	Obsidian = Color3.fromRGB(24, 24, 32),
	Cobble = Color3.fromRGB(134, 138, 150),
	StoneTrim = Color3.fromRGB(172, 178, 190),
	WoodDark = Color3.fromRGB(84, 56, 38),
	WoodWarm = Color3.fromRGB(138, 96, 62),
	Water = Color3.fromRGB(46, 174, 248),
	WaterFoam = Color3.fromRGB(220, 246, 255),
	Snow = Color3.fromRGB(240, 246, 254),
	Ice = Color3.fromRGB(148, 218, 255),
	Basalt = Color3.fromRGB(36, 34, 42),
	Lava = Color3.fromRGB(255, 98, 28),
	NeonCyan = Color3.fromRGB(72, 226, 255),
	NeonGold = Color3.fromRGB(255, 206, 68),
	NeonPurple = Color3.fromRGB(182, 92, 255),
	NeonCrimson = Color3.fromRGB(248, 66, 92),
}

export type PartSpec = {
	Name: string,
	Size: Vector3,
	CFrame: CFrame,
	Color: Color3,
	Material: Enum.Material?,
	Transparency: number?,
	CanCollide: boolean?,
	Shape: Enum.PartType?,
	Parent: Instance,
}

function WorldPrimitives.Part(spec: PartSpec): Part
	local p = Instance.new("Part")
	p.Name = spec.Name
	p.Size = spec.Size
	p.CFrame = spec.CFrame
	p.Color = spec.Color
	p.Material = spec.Material or Enum.Material.SmoothPlastic
	p.Transparency = spec.Transparency or 0
	p.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else true
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if spec.Shape then p.Shape = spec.Shape end
	p.Parent = spec.Parent
	return p
end

function WorldPrimitives.Wedge(spec: PartSpec): WedgePart
	local w = Instance.new("WedgePart")
	w.Name = spec.Name
	w.Size = spec.Size
	w.CFrame = spec.CFrame
	w.Color = spec.Color
	w.Material = spec.Material or Enum.Material.SmoothPlastic
	w.Transparency = spec.Transparency or 0
	w.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else true
	w.Anchored = true
	w.TopSurface = Enum.SurfaceType.Smooth
	w.BottomSurface = Enum.SurfaceType.Smooth
	w.Parent = spec.Parent
	return w
end

function WorldPrimitives.CornerWedge(spec: PartSpec): CornerWedgePart
	local cw = Instance.new("CornerWedgePart")
	cw.Name = spec.Name
	cw.Size = spec.Size
	cw.CFrame = spec.CFrame
	cw.Color = spec.Color
	cw.Material = spec.Material or Enum.Material.SmoothPlastic
	cw.Transparency = spec.Transparency or 0
	cw.CanCollide = if spec.CanCollide ~= nil then spec.CanCollide else true
	cw.Anchored = true
	cw.TopSurface = Enum.SurfaceType.Smooth
	cw.BottomSurface = Enum.SurfaceType.Smooth
	cw.Parent = spec.Parent
	return cw
end

function WorldPrimitives.AddLight(parent: Instance, color: Color3, range: number?, brightness: number?)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = range or 22
	light.Brightness = brightness or 1.35
	light.Shadows = false
	light.Parent = parent
end

function WorldPrimitives.AttachSign(
	part: BasePart,
	title: string,
	subtitle: string,
	color: Color3,
	heightOffset: number?
)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(13, 3.3)
	gui.StudsOffset = Vector3.new(0, heightOffset or (part.Size.Y / 2 + 3.4), 0)
	gui.AlwaysOnTop = false
	gui.MaxDistance = 95
	gui.Parent = part

	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 0.56)
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.GothamBold
	t.Text = title
	t.TextColor3 = color
	t.TextScaled = true
	t.TextStrokeTransparency = 0.15
	t.Parent = gui

	local s = Instance.new("TextLabel")
	s.Size = UDim2.fromScale(1, 0.44)
	s.Position = UDim2.fromScale(0, 0.56)
	s.BackgroundTransparency = 1
	s.Font = Enum.Font.GothamMedium
	s.Text = subtitle
	s.TextColor3 = Color3.fromRGB(246, 248, 255)
	s.TextScaled = true
	s.TextStrokeTransparency = 0.25
	s.Parent = gui
end

function WorldPrimitives.AddPrompt(part: BasePart, actionText: string, objectText: string, tag: string)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = actionText
	prompt.ObjectText = objectText
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 14
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("PromptAction", tag)
	prompt.Parent = part
end

-- Caminho orgânico de lajes de pedra irregulares com meio-fio
function WorldPrimitives.CreateCobblePath(parent: Instance, fromPos: Vector3, toPos: Vector3, width: number)
	local m = Instance.new("Model")
	m.Name = "CobblePath"
	m.Parent = parent

	local diff = toPos - fromPos
	local dist = diff.Magnitude
	if dist < 2 then return end

	local cf = CFrame.lookAt(fromPos, toPos)
	local P = WorldPrimitives.Palette
	local steps = math.max(2, math.floor(dist / 4.8))

	for i = 0, steps do
		local z = -i * (dist / steps)
		local jx = math.sin(i * 2.4) * 0.5
		local sw = width * (0.8 + math.abs(math.cos(i * 1.7)) * 0.24)
		local microY = (i % 3) * 0.025 + ((math.abs(math.floor(fromPos.X + toPos.Z)) % 4) * 0.015)
		WorldPrimitives.Part({
			Name = "Slab",
			Size = Vector3.new(sw, 0.36, 4.1),
			CFrame = cf * CFrame.new(jx, 0.14 + microY, z) * CFrame.Angles(0, math.rad(math.sin(i * 1.3) * 6), 0),
			Color = if i % 2 == 0 then P.Cobble else P.StoneTrim,
			Material = Enum.Material.Cobblestone,
			Parent = m,
		})
		if i % 2 == 0 then
			local side = if i % 4 == 0 then 1 else -1
			WorldPrimitives.Part({
				Name = "BorderRock",
				Size = Vector3.new(1.3, 0.65, 1.5),
				CFrame = cf * CFrame.new(side * (width * 0.56), 0.26, z) * CFrame.Angles(0, math.rad(i * 29), 0),
				Color = P.RockGrey,
				Material = Enum.Material.Slate,
				Parent = m,
			})
		end
	end
end

-- Poste de lanterna esculpido com pedestal de pedra, braço curvado e núcleo Neon
function WorldPrimitives.CreateLanternPost(parent: Instance, cf: CFrame, glowColor: Color3?)
	local m = Instance.new("Model")
	m.Name = "LanternPost"
	m.Parent = parent
	local P = WorldPrimitives.Palette
	local col = glowColor or P.NeonGold

	WorldPrimitives.Part({
		Name = "Plinth",
		Size = Vector3.new(2.0, 1.3, 2.0),
		CFrame = cf * CFrame.new(0, 0.65, 0),
		Color = P.RockGrey,
		Material = Enum.Material.Cobblestone,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "PlinthCap",
		Size = Vector3.new(1.4, 0.45, 1.4),
		CFrame = cf * CFrame.new(0, 1.5, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Slate,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Pole",
		Size = Vector3.new(0.65, 7.2, 0.65),
		CFrame = cf * CFrame.new(0, 5.2, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Brace",
		Size = Vector3.new(0.4, 2.0, 0.4),
		CFrame = cf * CFrame.new(0, 7.5, 0.7) * CFrame.Angles(math.rad(-45), 0, 0),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Arm",
		Size = Vector3.new(0.5, 0.5, 2.5),
		CFrame = cf * CFrame.new(0, 8.6, 1.0),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Roof",
		Size = Vector3.new(1.7, 0.45, 1.7),
		CFrame = cf * CFrame.new(0, 7.8, 1.9),
		Color = P.Obsidian,
		Material = Enum.Material.Metal,
		Parent = m,
	})
	local core = WorldPrimitives.Part({
		Name = "Core",
		Size = Vector3.new(1.0, 1.25, 1.0),
		CFrame = cf * CFrame.new(0, 7.0, 1.9),
		Color = col,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = m,
	})
	WorldPrimitives.AddLight(core, col, 22, 1.15)
end

-- Cerca rústica de madeira com postes chanfrados e dupla travessa
function WorldPrimitives.CreateFenceRun(parent: Instance, fromPos: Vector3, toPos: Vector3)
	local m = Instance.new("Model")
	m.Name = "WoodFence"
	m.Parent = parent
	local dist = (toPos - fromPos).Magnitude
	if dist < 2 then return end

	local steps = math.max(1, math.floor(dist / 7.5))
	local cf = CFrame.lookAt(fromPos, toPos)
	local P = WorldPrimitives.Palette

	for i = 0, steps do
		local pos = fromPos:Lerp(toPos, i / steps)
		WorldPrimitives.Part({
			Name = "Post",
			Size = Vector3.new(0.75, 3.2, 0.75),
			CFrame = CFrame.new(pos + Vector3.new(0, 1.6, 0)),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WorldPrimitives.Part({
			Name = "Cap",
			Size = Vector3.new(0.95, 0.3, 0.95),
			CFrame = CFrame.new(pos + Vector3.new(0, 3.3, 0)),
			Color = P.WoodWarm,
			Material = Enum.Material.Wood,
			Parent = m,
		})
	end
	for _, y in ipairs({ 1.2, 2.45 }) do
		WorldPrimitives.Part({
			Name = "Rail",
			Size = Vector3.new(0.32, 0.36, dist),
			CFrame = cf * CFrame.new(0, y, -dist / 2),
			Color = P.WoodWarm,
			Material = Enum.Material.Wood,
			Parent = m,
		})
	end
end

-- Banco trabalhado + Canteiro de flores estilizado
function WorldPrimitives.CreateBench(parent: Instance, cf: CFrame)
	local m = Instance.new("Model")
	m.Name = "ParkBench"
	m.Parent = parent
	local P = WorldPrimitives.Palette
	for _, x in ipairs({ -2.2, 2.2 }) do
		WorldPrimitives.Part({
			Name = "Leg",
			Size = Vector3.new(0.45, 1.35, 1.85),
			CFrame = cf * CFrame.new(x, 0.68, 0),
			Color = P.Obsidian,
			Material = Enum.Material.Metal,
			Parent = m,
		})
	end
	WorldPrimitives.Part({
		Name = "Seat",
		Size = Vector3.new(5.4, 0.36, 1.95),
		CFrame = cf * CFrame.new(0, 1.48, 0),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Back",
		Size = Vector3.new(5.4, 1.45, 0.32),
		CFrame = cf * CFrame.new(0, 2.4, -0.88) * CFrame.Angles(math.rad(-10), 0, 0),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = m,
	})
end

function WorldPrimitives.CreateFlowerBed(parent: Instance, cf: CFrame, flowerColor: Color3)
	local m = Instance.new("Model")
	m.Name = "FlowerBed"
	m.Parent = parent
	local P = WorldPrimitives.Palette
	WorldPrimitives.Part({
		Name = "Curb",
		Size = Vector3.new(6.8, 0.9, 3.6),
		CFrame = cf * CFrame.new(0, 0.45, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Soil",
		Size = Vector3.new(5.8, 0.85, 2.6),
		CFrame = cf * CFrame.new(0, 0.55, 0),
		Color = P.CliffDark,
		Material = Enum.Material.Ground,
		Parent = m,
	})
	for i = -2, 2 do
		local fx = i * 1.1
		local fz = (i % 2) * 0.6 - 0.3
		WorldPrimitives.Part({
			Name = "Bush",
			Size = Vector3.new(1.1, 0.9, 1.1),
			CFrame = cf * CFrame.new(fx, 1.15, fz),
			Color = P.GrassLight,
			Material = Enum.Material.Grass,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
		WorldPrimitives.Part({
			Name = "Bloom",
			Size = Vector3.new(0.45, 0.45, 0.45),
			CFrame = cf * CFrame.new(fx, 1.65, fz),
			Color = flowerColor,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
end

-- Placa de direção de madeira (estilo vila/aventura)
function WorldPrimitives.CreateSignpost(parent: Instance, cf: CFrame, arrows: { { Text: string, AngleY: number } })
	local m = Instance.new("Model")
	m.Name = "Signpost"
	m.Parent = parent
	local P = WorldPrimitives.Palette
	WorldPrimitives.Part({
		Name = "Base",
		Size = Vector3.new(1.4, 0.9, 1.4),
		CFrame = cf * CFrame.new(0, 0.45, 0),
		Color = P.RockGrey,
		Material = Enum.Material.Cobblestone,
		Parent = m,
	})
	WorldPrimitives.Part({
		Name = "Post",
		Size = Vector3.new(0.6, 6.8, 0.6),
		CFrame = cf * CFrame.new(0, 3.6, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	for idx, arr in ipairs(arrows) do
		local board = WorldPrimitives.Part({
			Name = "Arrow_" .. tostring(idx),
			Size = Vector3.new(4.4, 1.0, 0.25),
			CFrame = cf
				* CFrame.new(0, 6.2 - (idx - 1) * 1.3, 0)
				* CFrame.Angles(0, math.rad(arr.AngleY), 0)
				* CFrame.new(1.4, 0, 0),
			Color = P.WoodWarm,
			Material = Enum.Material.WoodPlanks,
			Parent = m,
		})
		local sg = Instance.new("SurfaceGui")
		sg.Face = Enum.NormalId.Front
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 36
		sg.Parent = board
		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.fromScale(1, 1)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.GothamBold
		lbl.Text = arr.Text
		lbl.TextColor3 = Color3.fromRGB(250, 246, 232)
		lbl.TextScaled = true
		lbl.Parent = sg
	end
end

return WorldPrimitives
