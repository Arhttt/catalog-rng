--!strict
-- TerrainAndMountains.luau
-- Arquipélago amplo e limpo inspirado na referência (estilo ilha RNG em platôs escalonados):
-- 1) Iluminação aberta e natural sobre oceano infinito (sem paredes sufocantes!)
-- 2) Grande ilha central (~440x440) com prado verde aberto e terraços escalonados nas bordas
-- 3) Pico Monumental de Pedra Escura ao Sul com escadarias e altar iluminado no topo + ponte de madeira
-- 4) Ilhotas satélites & rochedos marinhos ao redor + Lago Cristalino e Cachoeira no terraço Leste.

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local WP = require(script.Parent.WorldPrimitives)
local DH = require(script.Parent.DetailHelpers)
local Nature = require(script.Parent.NatureProps)

local TerrainAndMountains = {}

-- Helper: cria um platô escalonado com base de terra/rocha mergulhando no oceano e topo de grama limpa
local function createTerraceBlock(
	parent: Instance,
	name: string,
	center: Vector3,
	sx: number,
	sz: number,
	topY: number,
	topColor: Color3?,
	topMat: Enum.Material?
): Part
	local P = WP.Palette
	local depth = topY + 14
	WP.Part({
		Name = name .. "_Cliff",
		Size = Vector3.new(sx - 1.2, depth, sz - 1.2),
		CFrame = CFrame.new(center.X, topY - 0.7 - depth * 0.5, center.Z),
		Color = P.CliffBrown,
		Material = Enum.Material.Slate,
		Parent = parent,
	})
	return WP.Part({
		Name = name .. "_Top",
		Size = Vector3.new(sx, 1.4, sz),
		CFrame = CFrame.new(center.X, topY - 0.7, center.Z),
		Color = topColor or P.Grass,
		Material = topMat or Enum.Material.Grass,
		Parent = parent,
	})
end

-- Helper: escada de pedra conectando 2 alturas em um platô
local function createStoneStairs(
	parent: Instance,
	startPos: Vector3,
	yawDeg: number,
	steps: number,
	width: number,
	stepRise: number,
	stepRun: number
)
	local P = WP.Palette
	local base = CFrame.new(startPos) * CFrame.Angles(0, math.rad(yawDeg), 0)
	for i = 1, steps do
		local topOffset = if i == steps then -0.05 else 0
		WP.Part({
			Name = "TerraceStep_" .. tostring(i),
			Size = Vector3.new(width, stepRise + topOffset, stepRun),
			CFrame = base * CFrame.new(0, (i - 0.5) * stepRise + topOffset * 0.5, -(i - 0.5) * stepRun),
			Color = P.StoneTrim,
			Material = Enum.Material.Cobblestone,
			Parent = parent,
		})
	end
end

function TerrainAndMountains.SetupLighting()
	Lighting.ClockTime = 13.8
	Lighting.Brightness = 2.35
	Lighting.Ambient = Color3.fromRGB(108, 128, 148)
	Lighting.OutdoorAmbient = Color3.fromRGB(132, 156, 178)
	Lighting.GlobalShadows = true

	if not Lighting:FindFirstChildOfClass("Atmosphere") then
		local atmo = Instance.new("Atmosphere")
		atmo.Density = 0.22
		atmo.Offset = 0.16
		atmo.Color = Color3.fromRGB(186, 220, 250)
		atmo.Decay = Color3.fromRGB(128, 178, 236)
		atmo.Glare = 0.14
		atmo.Haze = 1.4
		atmo.Parent = Lighting
	end
	if not Lighting:FindFirstChildOfClass("BloomEffect") then
		local bloom = Instance.new("BloomEffect")
		bloom.Intensity = 0.22
		bloom.Size = 16
		bloom.Threshold = 1.35
		bloom.Parent = Lighting
	end
	if not Lighting:FindFirstChildOfClass("ColorCorrectionEffect") then
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Saturation = 0.12
		cc.Contrast = 0.05
		cc.Parent = Lighting
	end
	if not Lighting:FindFirstChildOfClass("SunRaysEffect") then
		local rays = Instance.new("SunRaysEffect")
		rays.Intensity = 0.06
		rays.Spread = 0.55
		rays.Parent = Lighting
	end
end

function TerrainAndMountains.BuildTerrain(terrainFolder: Instance, waterFolder: Instance)
	local P = WP.Palette

	-- Grande oceano azul calmo com horizonte livre 360°
	WP.Part({
		Name = "OceanWater",
		Size = Vector3.new(3200, 2, 3200),
		CFrame = CFrame.new(200, -12, 0),
		Color = Color3.fromRGB(64, 134, 210),
		Material = Enum.Material.SmoothPlastic,
		Transparency = 0.08,
		CanCollide = false,
		Parent = waterFolder,
	})

	-- ── PRADO CENTRAL AMPLO (Y = 0) — grande área aberta para caminhar e ver longe ──
	local mainMeadow = createTerraceBlock(
		terrainFolder,
		"MainMeadow",
		Vector3.new(0, 0, -10),
		260,
		250,
		0,
		P.Grass,
		Enum.Material.Grass
	)
	CollectionService:AddTag(mainMeadow, "RollZone")

	-- Extensões orgânicas recortadas na linha costeira (micro-degraus Y distintos para ZERO Z-fighting com o prado!)
	local coastalExtensions = {
		{ Name = "NorthBayLawn", Pos = Vector3.new(-35, 0, -162), SX = 148, SZ = 72, Y = -0.08, Col = P.GrassLight },
		{ Name = "NorthEastLawn", Pos = Vector3.new(95, 0, -148), SX = 110, SZ = 76, Y = -0.14, Col = P.Grass },
		{ Name = "WestMeadowExt", Pos = Vector3.new(-152, 0, -10), SX = 86, SZ = 175, Y = -0.10, Col = P.GrassLight },
		{ Name = "EastMeadowExt", Pos = Vector3.new(152, 0, 12), SX = 86, SZ = 188, Y = -0.12, Col = P.Grass },
		{ Name = "SouthWestCoast", Pos = Vector3.new(-108, 0, 136), SX = 104, SZ = 64, Y = -0.16, Col = P.GrassLight },
	}
	for _, e in ipairs(coastalExtensions) do
		local p = createTerraceBlock(terrainFolder, e.Name, e.Pos, e.SX, e.SZ, e.Y, e.Col, Enum.Material.Grass)
		CollectionService:AddTag(p, "RollZone")
	end

	-- ── TERRAÇOS ESCALONADOS (estilo Sol's RNG — degraus limpos exploráveis) ──
	local terraces = {
		-- Terraços Leste (floresta + bosque bioluminescente + topo da cachoeira)
		{ Name = "EastTerrace1", Pos = Vector3.new(178, 0, -35), SX = 82, SZ = 135, Y = 4, Col = P.GrassLight },
		{ Name = "EastTerrace2", Pos = Vector3.new(202, 0, -28), SX = 56, SZ = 96, Y = 8, Col = P.Grass },
		{ Name = "EastTerrace3", Pos = Vector3.new(212, 0, 18), SX = 44, SZ = 68, Y = 13, Col = P.GrassDark },
		-- Terraços Oeste (prado alto + mirante lateral + entrada da mina)
		{ Name = "WestTerrace1", Pos = Vector3.new(-188, 0, 20), SX = 66, SZ = 128, Y = 4, Col = P.Grass },
		{ Name = "WestTerrace2", Pos = Vector3.new(-206, 0, -24), SX = 46, SZ = 78, Y = 8, Col = P.GrassDark },
		-- Terraço Norte (colina da Gruta dos Cristais)
		{ Name = "NorthCliff1", Pos = Vector3.new(20, 0, -192), SX = 96, SZ = 54, Y = 5, Col = P.GrassDark },
		{ Name = "NorthCliff2", Pos = Vector3.new(24, 0, -206), SX = 64, SZ = 36, Y = 11, Col = P.Grass },
	}
	for _, t in ipairs(terraces) do
		createTerraceBlock(terrainFolder, t.Name, t.Pos, t.SX, t.SZ, t.Y, t.Col, Enum.Material.Grass)
	end

	-- Escadas de pedra conectando os terraços principais
	createStoneStairs(terrainFolder, Vector3.new(137, 0, -28), -90, 4, 12, 1.0, 1.8)
	createStoneStairs(terrainFolder, Vector3.new(174, 4, -22), -90, 4, 10, 1.0, 1.8)
	createStoneStairs(terrainFolder, Vector3.new(-155, 0, 8), 90, 4, 12, 1.0, 1.8)
	createStoneStairs(terrainFolder, Vector3.new(-183, 4, -18), 90, 4, 10, 1.0, 1.8)

	-- ── ILHOTAS SATÉLITES & ROCHEDOS NO OCEANO (exatamente como na referência!) ─
	local islets = {
		{ Name = "NorthIslet_1", Pos = Vector3.new(-42, 0, -248), SX = 34, SZ = 32, Y = 2, Col = P.Grass },
		{ Name = "NorthIslet_2", Pos = Vector3.new(8, 0, -264), SX = 38, SZ = 34, Y = 3, Col = P.GrassLight },
		{ Name = "NorthIslet_3", Pos = Vector3.new(56, 0, -244), SX = 30, SZ = 28, Y = 1, Col = P.Grass },
		{
			Name = "SeaStack_E1",
			Pos = Vector3.new(268, 0, -82),
			SX = 32,
			SZ = 28,
			Y = 4,
			Col = P.RockGrey,
			Mat = Enum.Material.Slate,
		},
		{
			Name = "SeaStack_E2",
			Pos = Vector3.new(278, 0, 62),
			SX = 36,
			SZ = 32,
			Y = 2,
			Col = P.RockGrey,
			Mat = Enum.Material.Slate,
		},
		{
			Name = "SeaStack_SW",
			Pos = Vector3.new(-215, 0, 168),
			SX = 38,
			SZ = 34,
			Y = 2,
			Col = P.RockGrey,
			Mat = Enum.Material.Slate,
		},
		{
			Name = "SeaStack_NE",
			Pos = Vector3.new(192, 0, -205),
			SX = 30,
			SZ = 26,
			Y = 6,
			Col = P.RockGrey,
			Mat = Enum.Material.Slate,
		},
	}
	for _, isl in ipairs(islets) do
		createTerraceBlock(
			terrainFolder,
			isl.Name,
			isl.Pos,
			isl.SX,
			isl.SZ,
			isl.Y,
			isl.Col,
			isl.Mat or Enum.Material.Grass
		)
		if isl.Mat == nil then
			Nature.CreateStylizedCanopyTree(terrainFolder, Vector3.new(isl.Pos.X, isl.Y, isl.Pos.Z), 0.95)
		else
			WP.Part({
				Name = isl.Name .. "_Peak",
				Size = Vector3.new(isl.SX * 0.48, 8, isl.SZ * 0.48),
				CFrame = CFrame.new(isl.Pos.X, isl.Y + 4, isl.Pos.Z),
				Color = P.CliffDark,
				Material = Enum.Material.Slate,
				Parent = terrainFolder,
			})
		end
	end
end

-- Pico Monumental de Pedra Escura ao Sul (exatamente como a montanha em degraus da referência!)
function TerrainAndMountains.BuildMountainRing(mountainsFolder: Instance, foliageFolder: Instance)
	local P = WP.Palette
	local peakCenter = Vector3.new(-10, 0, 206)
	local peak = Instance.new("Model")
	peak.Name = "CelestialStonePeak"
	peak.Parent = mountainsFolder

	-- Base verde da ilha sul + degraus de pedra escura empilhados até o topo (Y = 46)
	createTerraceBlock(
		peak,
		"PeakIslandBase",
		peakCenter + Vector3.new(0, 0, 12),
		132,
		118,
		0,
		P.Grass,
		Enum.Material.Grass
	)
	local tiers = {
		{ Off = Vector3.new(0, 0, 0), SX = 86, SZ = 82, Y = 8, Col = Color3.fromRGB(68, 60, 56) },
		{ Off = Vector3.new(-2, 0, 2), SX = 68, SZ = 64, Y = 16, Col = Color3.fromRGB(62, 55, 52) },
		{ Off = Vector3.new(0, 0, 4), SX = 52, SZ = 50, Y = 24, Col = Color3.fromRGB(58, 52, 50) },
		{ Off = Vector3.new(0, 0, 2), SX = 40, SZ = 38, Y = 32, Col = Color3.fromRGB(54, 48, 48) },
		{ Off = Vector3.new(0, 0, 0), SX = 30, SZ = 30, Y = 40, Col = Color3.fromRGB(50, 45, 46) },
	}
	for i, t in ipairs(tiers) do
		local h = if i == 1 then 8 else 8.2
		WP.Part({
			Name = "PeakTier_" .. tostring(i),
			Size = Vector3.new(t.SX, h, t.SZ),
			CFrame = CFrame.new(peakCenter.X + t.Off.X, t.Y - h * 0.5, peakCenter.Z + t.Off.Z),
			Color = t.Col,
			Material = Enum.Material.Slate,
			Parent = peak,
		})
	end

	-- Escadas largas subindo pela face norte do Pico até o Santuário do Topo
	createStoneStairs(peak, Vector3.new(-10, 0, 152), 180, 8, 12, 1.0, 1.7)
	createStoneStairs(peak, Vector3.new(-10, 8, 165), 180, 8, 10, 1.0, 1.5)
	createStoneStairs(peak, Vector3.new(-10, 16, 177), 180, 8, 9, 1.0, 1.3)
	createStoneStairs(peak, Vector3.new(-10, 24, 187), 180, 8, 8, 1.0, 1.2)
	createStoneStairs(peak, Vector3.new(-10, 32, 196), 180, 8, 8, 1.0, 1.1)

	-- Santuário / Altar Iluminado no Topo (Y = 40) com 4 colunas ornamentadas, arcos e cristal central
	local topCF = CFrame.new(peakCenter.X, 40, peakCenter.Z)
	WP.Part({
		Name = "SummitPad",
		Size = Vector3.new(20, 0.8, 20),
		CFrame = topCF * CFrame.new(0, 0.4, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = peak,
	})
	WP.Part({
		Name = "SummitInner",
		Size = Vector3.new(14, 0.9, 14),
		CFrame = topCF * CFrame.new(0, 0.6, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = peak,
	})
	for _, corner in ipairs({
		Vector3.new(-9.5, 0.8, -9.5),
		Vector3.new(9.5, 0.8, -9.5),
		Vector3.new(-9.5, 0.8, 9.5),
		Vector3.new(9.5, 0.8, 9.5),
	}) do
		DH.BuildOrnamentalColumn(peak, topCF * CFrame.new(corner), 8.2, 0.85, P.StoneTrim, P.Obsidian, P.NeonCyan)
	end
	WP.Part({
		Name = "BeaconPed",
		Size = Vector3.new(5.6, 2.0, 5.6),
		CFrame = topCF * CFrame.new(0, 1.8, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = peak,
	})
	local beacon = WP.Part({
		Name = "SummitBeacon",
		Size = Vector3.new(3.6, 3.6, 3.6),
		CFrame = topCF * CFrame.new(0, 5.2, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		Color = P.NeonCyan,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = peak,
	})
	WP.Part({
		Name = "BeaconHalo",
		Size = Vector3.new(0.28, 7.6, 7.6),
		CFrame = topCF * CFrame.new(0, 5.2, 0) * CFrame.Angles(math.rad(25), 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Transparency = 0.25,
		CanCollide = false,
		Parent = peak,
	})
	WP.AddLight(beacon, P.NeonCyan, 42, 1.6)
	WP.AttachSign(beacon, "PICO CELESTIAL", "Mirante panorâmico da Ilha", P.NeonCyan, 7.5)

	-- Ponte de tábuas individuais ligando a Ilha Principal ao Pico Sul sobre o canal
	DH.BuildPlankedBridge(peak, CFrame.new(-10, 0.35, 134), 38, 11.0, false)

	-- Árvores limpas na base verde da ilha sul
	for _, tPos in ipairs({
		Vector3.new(-58, 0, 210),
		Vector3.new(-64, 0, 178),
		Vector3.new(42, 0, 208),
		Vector3.new(48, 0, 178),
	}) do
		Nature.CreateStylizedCanopyTree(foliageFolder, tPos, 1.1)
	end
end

-- Lago Cristalino, Cachoeira no Terraço Leste, Riacho & Ponte Arqueada
function TerrainAndMountains.BuildWaterAndBridge(waterFolder: Instance, propsFolder: Instance)
	local P = WP.Palette

	-- Lago cristalino amplo no prado Leste (X = 112, Z = 18)
	local lakePos = Vector3.new(112, 0.16, 18)
	WP.Part({
		Name = "LakeRim",
		Size = Vector3.new(0.6, 56, 56),
		CFrame = CFrame.new(112, -0.05, 18) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Shape = Enum.PartType.Cylinder,
		Parent = waterFolder,
	})
	WP.Part({
		Name = "CrystalLake",
		Size = Vector3.new(0.55, 50, 50),
		CFrame = CFrame.new(lakePos) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.22,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = waterFolder,
	})

	-- Cachoeira descendo do Terraço Leste 3 (Y = 13) para o Lago
	local streamFall = WP.Part({
		Name = "WaterfallColumn",
		Size = Vector3.new(10, 15, 2.2),
		CFrame = CFrame.new(184, 6.8, 18) * CFrame.Angles(0, math.rad(90), math.rad(-14)),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.24,
		CanCollide = false,
		Parent = waterFolder,
	})
	WP.Part({
		Name = "WaterfallStream",
		Size = Vector3.new(48, 0.5, 9),
		CFrame = CFrame.new(158, 0.14, 18),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.22,
		CanCollide = false,
		Parent = waterFolder,
	})
	local foam = WP.Part({
		Name = "WaterfallFoam",
		Size = Vector3.new(0.8, 12, 12),
		CFrame = CFrame.new(182, 0.3, 18) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.WaterFoam,
		Material = Enum.Material.Neon,
		Transparency = 0.35,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = waterFolder,
	})
	local mist = Instance.new("ParticleEmitter")
	mist.Color = ColorSequence.new(P.WaterFoam)
	mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.8), NumberSequenceKeypoint.new(1, 0) })
	mist.Speed, mist.Lifetime, mist.Rate = NumberRange.new(3, 8), NumberRange.new(0.6, 1.2), 18
	mist.Parent = foam
	WP.AddLight(streamFall, P.Water, 22, 0.7)

	-- Píer de madeira calmo na margem oeste do lago + vitórias-régias
	local pierCF = CFrame.new(86, 0.25, 18) * CFrame.Angles(0, math.rad(-90), 0)
	WP.Part({
		Name = "PierDeck",
		Size = Vector3.new(7.4, 0.55, 12),
		CFrame = pierCF,
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = propsFolder,
	})
	WP.CreateBench(propsFolder, pierCF * CFrame.new(0, 0.3, 2.6))
	for _, padPos in ipairs({ Vector3.new(104, 0.48, 8), Vector3.new(118, 0.48, 28), Vector3.new(124, 0.48, 12) }) do
		WP.Part({
			Name = "LilyPad",
			Size = Vector3.new(0.22, 2.8, 2.8),
			CFrame = CFrame.new(padPos) * CFrame.Angles(0, 0, math.rad(90)),
			Color = P.GrassLight,
			Material = Enum.Material.Grass,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = waterFolder,
		})
	end
end

return TerrainAndMountains
