--!strict
-- BiomesBuilder.luau
-- Biomas de altíssimo detalhe no arquipélago amplo:
-- 1) Ilha Glacial / Neve: Cabana Alpina de toras empilhadas (varanda, janelas com venezianas, porta, chaminé, lenha, pingentes de gelo),
--    Boneco de Neve 3 camadas completo (cartola 2 partes, cachecol, cenoura, braços de galho) e Lago Congelado natural em camadas com píer e rochas.
-- 2) Bosque Bioluminescente: cogumelos gigantes com pontos luminosos, santuário de cristais e esporos.
-- 3) Fenda de Lava com Ponte Suspensa de Tábuas + Península Vulcânica & Portal Monumental da Arena PvP.

local WP = require(script.Parent.WorldPrimitives)
local DH = require(script.Parent.DetailHelpers)
local Nature = require(script.Parent.NatureProps)
local VoxelVolcano = require(script.Parent.VoxelVolcano)

local BiomesBuilder = {}

-- ── CABANA ALPINA DE TORAS EMPILHADAS (100% detalhada: toras salientes, varanda, janelas, porta, chaminé, lenha) ──
local function buildAlpineLogCabin(parent: Instance, cf: CFrame)
	local P = WP.Palette
	local cab = Instance.new("Model")
	cab.Name = "AlpineLogCabin"
	cab.Parent = parent

	-- Fundação em pedra + varanda coberta com escada e guarda-corpo de madeira
	WP.Part({
		Name = "StoneFoundation",
		Size = Vector3.new(18.5, 1.6, 15.0),
		CFrame = cf * CFrame.new(0, 0.8, -1.0),
		Color = P.RockGrey,
		Material = Enum.Material.Cobblestone,
		Parent = cab,
	})
	WP.Part({
		Name = "PorchFloor",
		Size = Vector3.new(18.0, 0.55, 5.2),
		CFrame = cf * CFrame.new(0, 1.4, 8.8),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	WP.Part({
		Name = "PorchStep1",
		Size = Vector3.new(6.8, 0.55, 1.5),
		CFrame = cf * CFrame.new(-3.2, 0.3, 12.4),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	WP.Part({
		Name = "PorchStep2",
		Size = Vector3.new(6.8, 0.55, 1.4),
		CFrame = cf * CFrame.new(-3.2, 0.85, 11.2),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	-- Pilares + guarda-corpo da varanda
	for _, px in ipairs({ -8.4, 0.6, 8.4 }) do
		WP.Part({
			Name = "PorchPost",
			Size = Vector3.new(0.75, 7.6, 0.75),
			CFrame = cf * CFrame.new(px, 5.4, 10.9),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = cab,
		})
	end
	WP.Part({
		Name = "PorchRailR",
		Size = Vector3.new(7.8, 0.35, 0.35),
		CFrame = cf * CFrame.new(4.5, 3.8, 10.9),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = cab,
	})
	WP.Part({
		Name = "PorchRailSideL",
		Size = Vector3.new(0.35, 0.35, 4.8),
		CFrame = cf * CFrame.new(-8.4, 3.8, 8.6),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = cab,
	})
	WP.Part({
		Name = "PorchRailSideR",
		Size = Vector3.new(0.35, 0.35, 4.8),
		CFrame = cf * CFrame.new(8.4, 3.8, 8.6),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = cab,
	})

	-- Paredes de toras cilíndricas empilhadas cruzando nos cantos (visual autêntico de cabana alpina!)
	WP.Part({
		Name = "InnerCore",
		Size = Vector3.new(16.2, 7.8, 12.6),
		CFrame = cf * CFrame.new(0, 5.5, -0.8),
		Color = Color3.fromRGB(72, 46, 30),
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	for row = 0, 5 do
		local y = 2.15 + row * 1.28
		local logCol = if row % 2 == 0 then P.WoodWarm else Color3.fromRGB(116, 78, 50)
		-- Toras frontais e traseiras salientes nos cantos
		WP.Part({
			Name = "LogF_" .. tostring(row),
			Size = Vector3.new(18.8, 1.22, 1.22),
			CFrame = cf * CFrame.new(0, y, 5.6),
			Color = logCol,
			Material = Enum.Material.Wood,
			Shape = Enum.PartType.Cylinder,
			Parent = cab,
		})
		WP.Part({
			Name = "LogB_" .. tostring(row),
			Size = Vector3.new(18.8, 1.22, 1.22),
			CFrame = cf * CFrame.new(0, y, -7.2),
			Color = logCol,
			Material = Enum.Material.Wood,
			Shape = Enum.PartType.Cylinder,
			Parent = cab,
		})
		-- Toras laterais intercaladas
		WP.Part({
			Name = "LogL_" .. tostring(row),
			Size = Vector3.new(15.2, 1.22, 1.22),
			CFrame = cf * CFrame.new(-8.2, y + 0.55, -0.8) * CFrame.Angles(0, math.rad(90), 0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Shape = Enum.PartType.Cylinder,
			Parent = cab,
		})
		WP.Part({
			Name = "LogR_" .. tostring(row),
			Size = Vector3.new(15.2, 1.22, 1.22),
			CFrame = cf * CFrame.new(8.2, y + 0.55, -0.8) * CFrame.Angles(0, math.rad(90), 0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Shape = Enum.PartType.Cylinder,
			Parent = cab,
		})
	end

	-- Empenas de madeira (levemente recuadas) + Telhado nevado com micro-offset na cumeeira para ZERO Z-fighting!
	WP.Wedge({
		Name = "GableB",
		Size = Vector3.new(16.6, 4.75, 6.7),
		CFrame = cf * CFrame.new(0, 11.9, -4.15),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	WP.Wedge({
		Name = "GableF",
		Size = Vector3.new(16.6, 4.75, 6.7),
		CFrame = cf * CFrame.new(0, 11.9, 2.55) * CFrame.Angles(0, math.rad(180), 0),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = cab,
	})
	WP.Part({
		Name = "RoofWoodB",
		Size = Vector3.new(21.3, 0.65, 11.7),
		CFrame = cf * CFrame.new(0, 11.5, -5.2) * CFrame.Angles(math.rad(-32), 0, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = cab,
	})
	WP.Part({
		Name = "RoofSnowB",
		Size = Vector3.new(21.7, 0.7, 11.9),
		CFrame = cf * CFrame.new(0, 12.14, -5.2) * CFrame.Angles(math.rad(-32), 0, 0),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Parent = cab,
	})
	WP.Part({
		Name = "RoofWoodF",
		Size = Vector3.new(21.45, 0.65, 14.8),
		CFrame = cf * CFrame.new(0, 10.94, 4.8) * CFrame.Angles(math.rad(32), 0, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = cab,
	})
	WP.Part({
		Name = "RoofSnowF",
		Size = Vector3.new(21.85, 0.7, 15.0),
		CFrame = cf * CFrame.new(0, 11.58, 4.8) * CFrame.Angles(math.rad(32), 0, 0),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Parent = cab,
	})
	WP.Part({
		Name = "RidgeLog",
		Size = Vector3.new(22.6, 1.1, 1.1),
		CFrame = cf * CFrame.new(0, 14.7, -0.8),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Shape = Enum.PartType.Cylinder,
		Parent = cab,
	})
	-- Pingentes de gelo (icicles) pendurados no beiral frontal
	for i = -4, 4 do
		WP.Wedge({
			Name = "Icicle",
			Size = Vector3.new(0.24, 1.0 + (math.abs(i) % 2) * 0.45, 0.24),
			CFrame = cf * CFrame.new(i * 2.2, 6.8, 11.1) * CFrame.Angles(math.rad(180), 0, 0),
			Color = P.Ice,
			Material = Enum.Material.Ice,
			Transparency = 0.22,
			CanCollide = false,
			Parent = cab,
		})
	end

	-- Porta rústica, janelas com venezianas e neve no peitoril + lanterna quente na varanda
	DH.BuildTimberDoor(cab, cf * CFrame.new(-3.2, 1.6, 6.0), 3.4, 6.2)
	DH.BuildWindowWithShutters(cab, cf * CFrame.new(4.2, 5.4, 6.05), 3.2, 3.0, P.NeonGold, true)
	DH.BuildWindowWithShutters(
		cab,
		cf * CFrame.new(-8.65, 5.4, -0.8) * CFrame.Angles(0, math.rad(-90), 0),
		3.4,
		3.0,
		P.NeonGold,
		true
	)
	DH.BuildHangingLantern(cab, cf * CFrame.new(-7.4, 8.2, 10.9), P.NeonGold)

	-- Chaminé externa completa em pedra com topo nevado e fumaça quente
	WP.Part({
		Name = "ChimneyHearth",
		Size = Vector3.new(3.6, 7.2, 4.4),
		CFrame = cf * CFrame.new(9.6, 3.6, -2.4),
		Color = P.RockGrey,
		Material = Enum.Material.Cobblestone,
		Parent = cab,
	})
	WP.Part({
		Name = "ChimneyStack",
		Size = Vector3.new(2.6, 11.5, 2.8),
		CFrame = cf * CFrame.new(9.4, 12.2, -2.4),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = cab,
	})
	local chimTop = WP.Part({
		Name = "ChimneyCap",
		Size = Vector3.new(3.2, 0.7, 3.4),
		CFrame = cf * CFrame.new(9.4, 18.1, -2.4),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Parent = cab,
	})
	local smoke = Instance.new("ParticleEmitter")
	smoke.Color = ColorSequence.new(Color3.fromRGB(232, 236, 244))
	smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 3.2) })
	smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.38), NumberSequenceKeypoint.new(1, 1) })
	smoke.Speed, smoke.Lifetime, smoke.Rate = NumberRange.new(3, 5.5), NumberRange.new(1.5, 2.6), 7
	smoke.Parent = chimTop

	-- Pilha de lenha cortada e barril na varanda
	for r = 0, 2 do
		for l = 0, 3 - r do
			WP.Part({
				Name = "Firewood",
				Size = Vector3.new(1.8, 0.55, 0.55),
				CFrame = cf
					* CFrame.new(4.2 + (l + r * 0.5) * 0.62, 1.95 + r * 0.48, 8.2)
					* CFrame.Angles(0, math.rad(90), 0),
				Color = P.WoodWarm,
				Material = Enum.Material.Wood,
				Shape = Enum.PartType.Cylinder,
				CanCollide = false,
				Parent = cab,
			})
		end
	end
	DH.BuildBarrel(cab, cf * CFrame.new(-10.4, 0, 7.4), 0.95)
end

-- ── BONECO DE NEVE 3 CAMADAS SUPER DETALHADO (cartola 2 partes, cachecol, cenoura, carvões, galhos) ──
local function buildDetailedSnowman(parent: Instance, cf: CFrame)
	local P = WP.Palette
	local m = Instance.new("Model")
	m.Name = "DetailedSnowman"
	m.Parent = parent

	WP.Part({
		Name = "BodyLow",
		Size = Vector3.new(3.6, 3.3, 3.6),
		CFrame = cf * CFrame.new(0, 1.55, 0),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Shape = Enum.PartType.Ball,
		Parent = m,
	})
	WP.Part({
		Name = "BodyMid",
		Size = Vector3.new(2.7, 2.5, 2.7),
		CFrame = cf * CFrame.new(0, 3.85, 0),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Shape = Enum.PartType.Ball,
		Parent = m,
	})
	WP.Part({
		Name = "Head",
		Size = Vector3.new(2.0, 2.0, 2.0),
		CFrame = cf * CFrame.new(0, 5.65, 0),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Shape = Enum.PartType.Ball,
		Parent = m,
	})
	-- Cachecol vermelho enrolado + ponta pendurada
	WP.Part({
		Name = "ScarfNeck",
		Size = Vector3.new(0.55, 2.25, 2.25),
		CFrame = cf * CFrame.new(0, 4.78, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Fabric,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "ScarfTail",
		Size = Vector3.new(0.52, 1.55, 0.22),
		CFrame = cf * CFrame.new(0.65, 3.95, 1.15) * CFrame.Angles(math.rad(-14), 0, math.rad(12)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Fabric,
		CanCollide = false,
		Parent = m,
	})
	-- 3 botões de carvão + 2 olhos + sorriso + nariz de cenoura afilado
	for _, yBtn in ipairs({ 3.25, 3.85, 4.35 }) do
		WP.Part({
			Name = "CoalBtn",
			Size = Vector3.new(0.28, 0.28, 0.28),
			CFrame = cf * CFrame.new(0, yBtn, 1.3),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
	for _, ex in ipairs({ -0.34, 0.34 }) do
		WP.Part({
			Name = "Eye",
			Size = Vector3.new(0.24, 0.24, 0.24),
			CFrame = cf * CFrame.new(ex, 5.9, 0.92),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
	WP.Wedge({
		Name = "CarrotNose",
		Size = Vector3.new(0.26, 0.26, 1.15),
		CFrame = cf * CFrame.new(0, 5.62, 1.38) * CFrame.Angles(math.rad(180), 0, 0),
		Color = Color3.fromRGB(255, 128, 32),
		Material = Enum.Material.SmoothPlastic,
		CanCollide = false,
		Parent = m,
	})
	-- Cartola clássica em 3 partes (aba larga + cilindro + faixa vermelha)
	WP.Part({
		Name = "HatBrim",
		Size = Vector3.new(0.2, 2.6, 2.6),
		CFrame = cf * CFrame.new(0, 6.58, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Obsidian,
		Material = Enum.Material.Fabric,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "HatBand",
		Size = Vector3.new(0.32, 1.78, 1.78),
		CFrame = cf * CFrame.new(0, 6.84, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Fabric,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "HatCrown",
		Size = Vector3.new(1.55, 1.72, 1.72),
		CFrame = cf * CFrame.new(0, 7.45, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Obsidian,
		Material = Enum.Material.Fabric,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	-- Braços de galho com dedinhos
	for _, side in ipairs({ -1, 1 }) do
		WP.Part({
			Name = "StickArm",
			Size = Vector3.new(0.2, 2.6, 0.2),
			CFrame = cf * CFrame.new(side * 1.95, 4.2, 0) * CFrame.Angles(0, 0, math.rad(side * -58)),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			CanCollide = false,
			Parent = m,
		})
		WP.Part({
			Name = "StickTwig",
			Size = Vector3.new(0.14, 0.85, 0.14),
			CFrame = cf * CFrame.new(side * 2.75, 4.75, 0) * CFrame.Angles(0, 0, math.rad(side * -22)),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			CanCollide = false,
			Parent = m,
		})
	end
end

-- 1. Ilha Glacial / Neve (Noroeste em -182, 0, -162)
function BiomesBuilder.BuildSnowBiome(biomesFolder: Instance)
	local P = WP.Palette
	local center = Vector3.new(-182, 0, -162)
	local snow = Instance.new("Model")
	snow.Name = "SnowPeakBiome"
	snow.Parent = biomesFolder

	WP.Part({
		Name = "SnowCliff",
		Size = Vector3.new(112, 14, 100),
		CFrame = CFrame.new(center + Vector3.new(0, -7.7, 0)),
		Color = Color3.fromRGB(110, 124, 142),
		Material = Enum.Material.Slate,
		Parent = snow,
	})
	WP.Part({
		Name = "SnowGround",
		Size = Vector3.new(114, 1.4, 102),
		CFrame = CFrame.new(center + Vector3.new(0, -0.7, 0)),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Parent = snow,
	})
	-- Platô nevado escalonado com escadinha de pedra até a cabana
	WP.Part({
		Name = "SnowUpper",
		Size = Vector3.new(54, 4.0, 50),
		CFrame = CFrame.new(center + Vector3.new(-24, 2.0, -20)),
		Color = P.Snow,
		Material = Enum.Material.Snow,
		Parent = snow,
	})
	for st = 1, 4 do
		WP.Part({
			Name = "SnowStep_" .. tostring(st),
			Size = Vector3.new(9, 1.0, 2.0),
			CFrame = CFrame.new(center + Vector3.new(-10, st * 0.95 - 0.45, 7.5 - st * 1.8)),
			Color = P.Cobble,
			Material = Enum.Material.Cobblestone,
			Parent = snow,
		})
	end

	-- Ponte de tábuas individuais ligando a Ilha Principal à Ilha Glacial
	DH.BuildPlankedBridge(snow, CFrame.new(-118, 0.25, -142) * CFrame.Angles(0, math.rad(68), 0), 38, 9.4, false)

	-- Lago congelado natural em camadas com separação vertical limpa (ZERO Z-fighting!)
	local pondCenter = center + Vector3.new(22, 0, 16)
	WP.Part({
		Name = "PondDeep",
		Size = Vector3.new(0.28, 34, 34),
		CFrame = CFrame.new(pondCenter + Vector3.new(0, 0.04, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(48, 98, 148),
		Material = Enum.Material.Slate,
		Shape = Enum.PartType.Cylinder,
		Parent = snow,
	})
	WP.Part({
		Name = "PondIceMain",
		Size = Vector3.new(0.26, 32, 32),
		CFrame = CFrame.new(pondCenter + Vector3.new(0, 0.28, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Ice,
		Material = Enum.Material.Ice,
		Transparency = 0.26,
		Shape = Enum.PartType.Cylinder,
		Parent = snow,
	})
	WP.Part({
		Name = "PondIceLobe",
		Size = Vector3.new(0.24, 20, 20),
		CFrame = CFrame.new(pondCenter + Vector3.new(11, 0.16, -8)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(168, 228, 255),
		Material = Enum.Material.Ice,
		Transparency = 0.22,
		Shape = Enum.PartType.Cylinder,
		Parent = snow,
	})
	-- Bancos de neve e pedras ao redor da margem do lago congelado
	for _, bOff in ipairs({
		Vector3.new(-16, 0.3, -9),
		Vector3.new(18, 0.3, -15),
		Vector3.new(16, 0.3, 14),
		Vector3.new(-13, 0.3, 15),
	}) do
		Nature.CreateRockCluster(snow, pondCenter + bOff, 0.85)
		WP.Part({
			Name = "SnowDrift",
			Size = Vector3.new(6.8, 2.0, 5.4),
			CFrame = CFrame.new(pondCenter + bOff + Vector3.new(0, 0.6, 0)),
			Color = P.Snow,
			Material = Enum.Material.Snow,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = snow,
		})
	end
	-- Mini píer rústico no lago congelado
	local dCF = CFrame.new(pondCenter + Vector3.new(-16, 0.45, 2)) * CFrame.Angles(0, math.rad(-90), 0)
	WP.Part({
		Name = "IceDock",
		Size = Vector3.new(5.2, 0.4, 8.2),
		CFrame = dCF,
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = snow,
	})
	WP.CreateLanternPost(snow, dCF * CFrame.new(2.2, 0.2, 3.2), P.NeonCyan)

	-- Cabana Alpina completa + Boneco de Neve detalhado + Cristais + Pinheiros nevados
	buildAlpineLogCabin(snow, CFrame.new(center + Vector3.new(-24, 4.0, -22)) * CFrame.Angles(0, math.rad(28), 0))
	buildDetailedSnowman(snow, CFrame.new(center + Vector3.new(-4, 0, 22)) * CFrame.Angles(0, math.rad(35), 0))

	Nature.CreateCrystalCluster(snow, center + Vector3.new(34, 0, -26), Color3.fromRGB(115, 232, 255), 1.15)
	-- Árvores voxel pálidas/nevadas (estilo Foto 1!) na ilha glacial
	for _, pPos in ipairs({
		center + Vector3.new(-40, 0, 24),
		center + Vector3.new(14, 0, -34),
		center + Vector3.new(42, 0, -4),
		center + Vector3.new(-44, 4, -36),
	}) do
		Nature.CreateStylizedCanopyTree(snow, pPos, 1.05, "Pale")
	end

	-- Neve caindo suavemente sobre a ilha glacial
	local vol = WP.Part({
		Name = "SnowfallVol",
		Size = Vector3.new(90, 1, 80),
		CFrame = CFrame.new(center + Vector3.new(0, 34, 0)),
		Color = P.Snow,
		Transparency = 1,
		CanCollide = false,
		Parent = snow,
	})
	local flakes = Instance.new("ParticleEmitter")
	flakes.Color, flakes.Size, flakes.Speed, flakes.Acceleration, flakes.Lifetime, flakes.Rate =
		ColorSequence.new(Color3.new(1, 1, 1)),
		NumberSequence.new(0.32),
		NumberRange.new(3, 6),
		Vector3.new(0, -5, 0),
		NumberRange.new(3.5, 5.5),
		24
	flakes.EmissionDirection = Enum.NormalId.Bottom
	flakes.Parent = vol
end

-- 2. Bosque Bioluminescente no Terraço Leste (178, 4, -56)
function BiomesBuilder.BuildMushroomBiome(biomesFolder: Instance)
	local P = WP.Palette
	local center = Vector3.new(178, 4, -56)
	local grove = Instance.new("Model")
	grove.Name = "BioluminescentGrove"
	grove.Parent = biomesFolder

	WP.Part({
		Name = "MossGlade",
		Size = Vector3.new(0.4, 62, 62),
		CFrame = CFrame.new(center + Vector3.new(0, 0.12, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(54, 118, 82),
		Material = Enum.Material.Grass,
		Shape = Enum.PartType.Cylinder,
		Parent = grove,
	})
	Nature.CreateGiantMushroom(grove, center + Vector3.new(-14, 0, -14), P.NeonPurple, 1.48)
	Nature.CreateGiantMushroom(grove, center + Vector3.new(14, 0, 6), Color3.fromRGB(238, 76, 198), 1.22)
	Nature.CreateGiantMushroom(grove, center + Vector3.new(-8, 0, 18), P.NeonCyan, 1.12)
	Nature.CreateCrystalCluster(grove, center + Vector3.new(4, 0, -8), P.NeonCyan, 1.0)
	Nature.CreateCrystalCluster(grove, center + Vector3.new(-18, 0, 6), P.NeonPurple, 0.85)
	WP.CreateLanternPost(grove, CFrame.new(center + Vector3.new(-22, 0, 14)), P.NeonCyan)

	local sporeVol = WP.Part({
		Name = "SporeEmitter",
		Size = Vector3.new(48, 2, 48),
		CFrame = CFrame.new(center + Vector3.new(0, 4, 0)),
		Color = P.NeonPurple,
		Transparency = 1,
		CanCollide = false,
		Parent = grove,
	})
	local spores = Instance.new("ParticleEmitter")
	spores.Color, spores.Size, spores.Speed, spores.Lifetime, spores.Rate =
		ColorSequence.new(P.NeonCyan, P.NeonPurple),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.34), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(1, 2.5),
		NumberRange.new(2, 4),
		18
	spores.Parent = sporeVol
end

-- 3. Fenda de Lava com Ponte Suspensa de Tábuas + Península Vulcânica & Portal Monumental da Arena PvP
function BiomesBuilder.BuildVolcanoAndArenaPortal(biomesFolder: Instance)
	local P = WP.Palette
	local volc = Instance.new("Model")
	volc.Name = "VolcanicBiomeAndPortal"
	volc.Parent = biomesFolder

	-- Fenda de Lava com bordas rochosas irregulares + Ponte Suspensa de tábuas individuais e cordas
	local riftCenter = Vector3.new(52, 0, 86)
	WP.Part({
		Name = "RiftRim",
		Size = Vector3.new(46, 0.55, 34),
		CFrame = CFrame.new(riftCenter + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, math.rad(-22), 0),
		Color = P.Basalt,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	local riftGlow = WP.Part({
		Name = "RiftMagma",
		Size = Vector3.new(36, 0.55, 24),
		CFrame = CFrame.new(riftCenter + Vector3.new(0, 0.16, 0)) * CFrame.Angles(0, math.rad(-22), 0),
		Color = P.Lava,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = volc,
	})
	WP.AddLight(riftGlow, P.Lava, 42, 1.6)
	for _, rOff in ipairs({
		Vector3.new(-19, 0, -10),
		Vector3.new(19, 0, 10),
		Vector3.new(-16, 0, 12),
		Vector3.new(18, 0, -12),
	}) do
		Nature.CreateRockCluster(volc, riftCenter + rOff, 1.05)
	end
	DH.BuildPlankedBridge(
		volc,
		CFrame.new(riftCenter + Vector3.new(0, 1.35, 0)) * CFrame.Angles(0, math.rad(-22), 0),
		36,
		9.2,
		true
	)

	-- Ponte de basalto detalhada conectando à Península Vulcânica
	local center = Vector3.new(146, 0, 146)
	local vBrCF = CFrame.new(102, 0.2, 118) * CFrame.Angles(0, math.rad(-58), 0)
	WP.Part({
		Name = "VolcBridge",
		Size = Vector3.new(10.5, 0.85, 36),
		CFrame = vBrCF,
		Color = P.Obsidian,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	for _, xSide in ipairs({ -4.8, 4.8 }) do
		WP.Part({
			Name = "VolcParapet",
			Size = Vector3.new(0.75, 1.5, 36),
			CFrame = vBrCF * CFrame.new(xSide, 1.0, 0),
			Color = P.Basalt,
			Material = Enum.Material.Slate,
			Parent = volc,
		})
		for _, zBraz in ipairs({ -12, 12 }) do
			WP.Part({
				Name = "BrazierPost",
				Size = Vector3.new(1.3, 2.8, 1.3),
				CFrame = vBrCF * CFrame.new(xSide, 1.6, zBraz),
				Color = P.Obsidian,
				Material = Enum.Material.Basalt,
				Parent = volc,
			})
			WP.Part({
				Name = "BrazierFlame",
				Size = Vector3.new(0.85, 0.85, 0.85),
				CFrame = vBrCF * CFrame.new(xSide, 3.25, zBraz),
				Color = P.Lava,
				Material = Enum.Material.Neon,
				Shape = Enum.PartType.Ball,
				CanCollide = false,
				Parent = volc,
			})
		end
	end

	-- Península Vulcânica monumental ampliada (+0.12 acima do prado para ZERO Z-fighting!)
	WP.Part({
		Name = "VolcCliff",
		Size = Vector3.new(196, 14, 192),
		CFrame = CFrame.new(center + Vector3.new(44, -7.58, 44)),
		Color = P.Obsidian,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	WP.Part({
		Name = "BasaltGround",
		Size = Vector3.new(198, 1.4, 194),
		CFrame = CFrame.new(center + Vector3.new(44, -0.58, 44)),
		Color = P.Basalt,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	-- Vulcão Voxel Gigante com rio de lava frontal voltado para o Portal e para a ilha (-135 graus)
	VoxelVolcano.Build(volc, center + Vector3.new(72, 0, 72), math.rad(-135))

	-- Portal Monumental da BattleZone posicionado à frente-esquerda do Vulcão (livre do rio de lava!)
	local pCF = CFrame.new(center + Vector3.new(-30, 0, -14)) * CFrame.Angles(0, math.rad(-42), 0)
	WP.Part({
		Name = "Step1",
		Size = Vector3.new(26, 1.0, 13),
		CFrame = pCF * CFrame.new(0, 0.5, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	WP.Part({
		Name = "Step2",
		Size = Vector3.new(20, 1.0, 9.0),
		CFrame = pCF * CFrame.new(0, 1.5, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = volc,
	})
	for _, x in ipairs({ -7.2, 7.2 }) do
		DH.BuildOrnamentalColumn(volc, pCF * CFrame.new(x, 2.0, 0), 17.5, 1.35, P.Obsidian, P.Basalt, P.NeonCrimson)
		-- Braseiro flamejante diante de cada coluna do portal
		WP.Part({
			Name = "PortalBrazier",
			Size = Vector3.new(2.2, 3.2, 2.2),
			CFrame = pCF * CFrame.new(x * 1.42, 2.1, 4.0),
			Color = P.Obsidian,
			Material = Enum.Material.Basalt,
			Parent = volc,
		})
		WP.Part({
			Name = "PortalFlame",
			Size = Vector3.new(1.5, 1.5, 1.5),
			CFrame = pCF * CFrame.new(x * 1.42, 4.1, 4.0),
			Color = P.Lava,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = volc,
		})
	end
	WP.Part({
		Name = "Lintel",
		Size = Vector3.new(21, 3.2, 4.4),
		CFrame = pCF * CFrame.new(0, 20.6, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Basalt,
		Parent = volc,
	})
	WP.Part({
		Name = "LintelTrim",
		Size = Vector3.new(21.4, 0.45, 4.7),
		CFrame = pCF * CFrame.new(0, 22.3, 0),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Parent = volc,
	})
	for _, side in ipairs({ -1, 1 }) do
		local bCF = pCF * CFrame.new(0, 25.0, 0) * CFrame.Angles(0, 0, math.rad(side * 38))
		WP.Part({
			Name = "PortalBlade",
			Size = Vector3.new(1.1, 12.2, 0.55),
			CFrame = bCF,
			Color = P.NeonCrimson,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Parent = volc,
		})
		WP.Part({
			Name = "PortalGuard",
			Size = Vector3.new(3.2, 0.65, 0.8),
			CFrame = bCF * CFrame.new(0, -3.2, 0),
			Color = P.NeonGold,
			Material = Enum.Material.Metal,
			CanCollide = false,
			Parent = volc,
		})
	end
	WP.Part({
		Name = "PortalShield",
		Size = Vector3.new(4.0, 4.8, 0.9),
		CFrame = pCF * CFrame.new(0, 24.4, 0.65),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = volc,
	})
	WP.Part({
		Name = "ShieldEmblem",
		Size = Vector3.new(1.6, 1.6, 0.35),
		CFrame = pCF * CFrame.new(0, 24.4, 1.15) * CFrame.Angles(0, 0, math.rad(45)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = volc,
	})

	local vortex = WP.Part({
		Name = "BattlePortalVortex",
		Size = Vector3.new(11.4, 16.8, 1.4),
		CFrame = pCF * CFrame.new(0, 10.6, 0),
		Color = P.NeonCrimson,
		Material = Enum.Material.Neon,
		Transparency = 0.24,
		CanCollide = false,
		Parent = volc,
	})
	WP.AddLight(vortex, P.NeonCrimson, 34, 1.5)
	WP.AttachSign(vortex, "PORTAL DA ARENA PvP", "Equipe uma Gear e entre no Combate Tático!", P.NeonCrimson, 15.5)
	WP.AddPrompt(vortex, "Entrar na Arena", "BattleZone PvP", "EnterBattleZone")
end

return BiomesBuilder
