--!strict
-- HubStructures.luau
-- Estruturas centrais de altíssimo acabamento arquitetônico no grande prado (Y = 0):
-- 1) SpawnPlaza com mosaico de pedra + Fonte da Sorte esculpida (bacia oca 12 lados, 2 tigelas, 4 jatos de água, moedas no fundo)
-- 2) Altar das 3 Caixas de Gacha (4 colunas ornamentadas, telhado templo com cumeeira/beirais e 3 caixas 3D exclusivas hiperdetalhadas)
-- 3) Pavilhão do Espelho (8 colunas clássicas, tapete vermelho, espelho dourado em arco e manequins R15).

local Players = game:GetService("Players")

local WP = require(script.Parent.WorldPrimitives)
local DH = require(script.Parent.DetailHelpers)
local SpawnSanctuary = require(script.Parent.SpawnSanctuary)
local GachaCrateModels = require(script.Parent.GachaCrateModels)

local HubStructures = {}

-- ── FONTE DA SORTE ESCULPIDA (multi-camadas, bacia oca de 12 lados, 4 jatos de água, moedas no fundo) ──
local function buildSculptedFountain(parent: Instance, pos: Vector3)
	local P = WP.Palette
	local f = Instance.new("Model")
	f.Name = "FonteDaSorte"
	f.Parent = parent

	-- 2 degraus octogonais/circulares em pedra trabalhada
	WP.Part({
		Name = "StepLow",
		Size = Vector3.new(0.55, 22.5, 22.5),
		CFrame = CFrame.new(pos + Vector3.new(0, 0.275, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	WP.Part({
		Name = "StepHigh",
		Size = Vector3.new(0.55, 19.2, 19.2),
		CFrame = CFrame.new(pos + Vector3.new(0, 0.82, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	-- Fundo interno escuro da bacia + moedas douradas submersas
	WP.Part({
		Name = "BasinFloor",
		Size = Vector3.new(0.45, 15.8, 15.8),
		CFrame = CFrame.new(pos + Vector3.new(0, 1.15, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(48, 72, 92),
		Material = Enum.Material.Slate,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	for c = 1, 10 do
		local a = c * 0.68
		local r = 3.2 + (c % 3) * 1.4
		WP.Part({
			Name = "WishCoin",
			Size = Vector3.new(0.14, 0.72, 0.72),
			CFrame = CFrame.new(pos + Vector3.new(math.cos(a) * r, 1.44, math.sin(a) * r))
				* CFrame.Angles(0, 0, math.rad(90)),
			Color = P.NeonGold,
			Material = Enum.Material.Metal,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = f,
		})
	end

	-- Mureta oca de 12 segmentos esculpidos com micro-alternância para ZERO Z-fighting nas emendas!
	local segs = 12
	local radius = 7.8
	for i = 1, segs do
		local ang = (i / segs) * math.pi * 2
		local alt = if i % 2 == 0 then 0.03 else -0.03
		local segCF = CFrame.new(
			pos + Vector3.new(math.cos(ang) * (radius + alt), 2.0 + alt, math.sin(ang) * (radius + alt))
		) * CFrame.Angles(0, -ang, 0)
		WP.Part({
			Name = "BasinWall_" .. tostring(i),
			Size = Vector3.new(1.15, 2.1 + alt, 4.35),
			CFrame = segCF,
			Color = P.StoneTrim,
			Material = Enum.Material.Marble,
			Parent = f,
		})
		WP.Part({
			Name = "BasinLip_" .. tostring(i),
			Size = Vector3.new(1.55, 0.42 + alt * 0.5, 4.5),
			CFrame = segCF * CFrame.new(0, 1.18 + alt, 0),
			Color = P.Cobble,
			Material = Enum.Material.Marble,
			Parent = f,
		})
		if i % 3 == 0 then
			WP.Part({
				Name = "CornerPost",
				Size = Vector3.new(1.5, 2.95, 1.5),
				CFrame = segCF * CFrame.new(0.22, 0.38, 0),
				Color = P.StoneTrim,
				Material = Enum.Material.Marble,
				Parent = f,
			})
			WP.Part({
				Name = "CornerFinial",
				Size = Vector3.new(1.0, 1.0, 1.0),
				CFrame = segCF * CFrame.new(0.22, 2.15, 0),
				Color = P.NeonGold,
				Material = Enum.Material.Metal,
				Shape = Enum.PartType.Ball,
				Parent = f,
			})
		end
	end

	-- Água translúcida em Glass (sem brilho cegante!) + espuma sutil
	local mainWater = WP.Part({
		Name = "MainWater",
		Size = Vector3.new(0.35, 14.8, 14.8),
		CFrame = CFrame.new(pos + Vector3.new(0, 2.55, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.28,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = f,
	})
	WP.AddLight(mainWater, P.Water, 26, 0.85)

	-- Pedestal central esculpido com 2 tigelas (bacia média + cálice superior)
	WP.Part({
		Name = "CenterBase",
		Size = Vector3.new(4.2, 1.4, 4.2),
		CFrame = CFrame.new(pos + Vector3.new(0, 1.9, 0)),
		Color = P.Cobble,
		Material = Enum.Material.Marble,
		Parent = f,
	})
	WP.Part({
		Name = "LowerCol",
		Size = Vector3.new(3.6, 2.4, 2.4),
		CFrame = CFrame.new(pos + Vector3.new(0, 4.3, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	-- Tigela intermediária esculpida com água interna
	WP.Part({
		Name = "MidBowlBase",
		Size = Vector3.new(0.7, 5.2, 5.2),
		CFrame = CFrame.new(pos + Vector3.new(0, 5.9, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Cobble,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	WP.Part({
		Name = "MidBowlRim",
		Size = Vector3.new(0.85, 7.6, 7.6),
		CFrame = CFrame.new(pos + Vector3.new(0, 6.5, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	WP.Part({
		Name = "MidBowlWater",
		Size = Vector3.new(0.26, 6.8, 6.8),
		CFrame = CFrame.new(pos + Vector3.new(0, 6.95, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.26,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = f,
	})
	-- Coluna superior + cálice do topo
	WP.Part({
		Name = "UpperCol",
		Size = Vector3.new(2.8, 1.5, 1.5),
		CFrame = CFrame.new(pos + Vector3.new(0, 8.2, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	WP.Part({
		Name = "TopBowl",
		Size = Vector3.new(0.75, 4.0, 4.0),
		CFrame = CFrame.new(pos + Vector3.new(0, 9.7, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = f,
	})
	WP.Part({
		Name = "TopWater",
		Size = Vector3.new(0.22, 3.4, 3.4),
		CFrame = CFrame.new(pos + Vector3.new(0, 10.1, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Water,
		Material = Enum.Material.Glass,
		Transparency = 0.25,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = f,
	})

	-- 4 Jatos de água arqueados caindo do cálice superior → tigela média → bacia principal
	for j = 1, 4 do
		local ang = math.rad(j * 90 + 45)
		local dirCF = CFrame.new(pos) * CFrame.Angles(0, ang, 0)
		-- Jato superior → tigela média (saindo de dentro da borda do cálice)
		WP.Part({
			Name = "JetUpper_" .. tostring(j),
			Size = Vector3.new(0.38, 2.8, 0.38),
			CFrame = dirCF * CFrame.new(0, 8.2, 2.1) * CFrame.Angles(math.rad(-22), 0, 0),
			Color = P.WaterFoam,
			Material = Enum.Material.Glass,
			Transparency = 0.25,
			CanCollide = false,
			Parent = f,
		})
		-- Jato tigela média → bacia principal (saindo de dentro da tigela média)
		WP.Part({
			Name = "JetLower_" .. tostring(j),
			Size = Vector3.new(0.48, 4.1, 0.48),
			CFrame = dirCF * CFrame.new(0, 4.6, 4.25) * CFrame.Angles(math.rad(-20), 0, 0),
			Color = P.WaterFoam,
			Material = Enum.Material.Glass,
			Transparency = 0.25,
			CanCollide = false,
			Parent = f,
		})
		-- Anel de espuma onde o jato cai na bacia
		WP.Part({
			Name = "SplashRing_" .. tostring(j),
			Size = Vector3.new(0.16, 1.9, 1.9),
			CFrame = dirCF * CFrame.new(0, 2.75, 5.15) * CFrame.Angles(0, 0, math.rad(90)),
			Color = P.WaterFoam,
			Material = Enum.Material.Neon,
			Transparency = 0.42,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = f,
		})
	end

	-- Prisma cristalino flutuante + anel dourado no topo + partículas sutis de névoa
	local prism = WP.Part({
		Name = "LuckyCrystal",
		Size = Vector3.new(1.5, 1.5, 1.5),
		CFrame = CFrame.new(pos + Vector3.new(0, 12.2, 0)) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		Color = P.NeonCyan,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = f,
	})
	WP.Part({
		Name = "GoldRing1",
		Size = Vector3.new(0.18, 3.2, 3.2),
		CFrame = CFrame.new(pos + Vector3.new(0, 12.2, 0)) * CFrame.Angles(math.rad(28), 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Transparency = 0.35,
		CanCollide = false,
		Parent = f,
	})
	WP.AddLight(prism, P.NeonCyan, 24, 1.1)

	local mist = Instance.new("ParticleEmitter")
	mist.Color = ColorSequence.new(P.WaterFoam, P.NeonCyan)
	mist.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(1, 0) })
	mist.Speed, mist.Lifetime, mist.Rate = NumberRange.new(2, 5), NumberRange.new(0.8, 1.5), 14
	mist.Parent = prism
end

-- 1. Praça Central: Santuário de Spawn em Ruínas Voxel com Pilares Levitando + Fonte da Sorte ao Sul
function HubStructures.BuildSpawnPlaza(hubFolder: Instance)
	SpawnSanctuary.Build(hubFolder, Vector3.new(0, 0, 15))
	buildSculptedFountain(hubFolder, Vector3.new(0, 0, 68))
end

-- 2. Altar das 3 Caixas de Gacha (New-Gen UGC • OG Roblox Gears • Expensive Limiteds!)
function HubStructures.BuildGachaAltar(hubFolder: Instance)
	local P = WP.Palette
	local altar = Instance.new("Model")
	altar.Name = "GachaAltar"
	altar.Parent = hubFolder

	-- Terraço elevado de pedra e madeira nobre com parapeitos laterais e escadaria larga
	WP.Part({
		Name = "TerraceStone",
		Size = Vector3.new(86, 2.6, 32),
		CFrame = CFrame.new(0, 1.3, -68),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = altar,
	})
	WP.Part({
		Name = "TerraceBorder",
		Size = Vector3.new(87.2, 0.5, 33.2),
		CFrame = CFrame.new(0, 2.55, -68),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Parent = altar,
	})
	WP.Part({
		Name = "TerraceWood",
		Size = Vector3.new(82, 0.45, 28),
		CFrame = CFrame.new(0, 2.85, -68),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = altar,
	})
	for step = 1, 3 do
		WP.Part({
			Name = "Stair_" .. tostring(step),
			Size = Vector3.new(28, 0.85, 2.8),
			CFrame = CFrame.new(0, step * 0.85 - 0.3, -48.5 - step * 2.1),
			Color = P.StoneTrim,
			Material = Enum.Material.Marble,
			Parent = altar,
		})
	end
	for _, xCheek in ipairs({ -15.0, 15.0 }) do
		WP.Part({
			Name = "StairCheek",
			Size = Vector3.new(2.0, 3.0, 7.6),
			CFrame = CFrame.new(xCheek, 1.5, -52.5),
			Color = P.Cobble,
			Material = Enum.Material.Cobblestone,
			Parent = altar,
		})
		WP.Part({
			Name = "StairCap",
			Size = Vector3.new(2.4, 0.5, 2.4),
			CFrame = CFrame.new(xCheek, 3.2, -49.5),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = altar,
		})
		WP.Part({
			Name = "StairOrb",
			Size = Vector3.new(1.1, 1.1, 1.1),
			CFrame = CFrame.new(xCheek, 4.0, -49.5),
			Color = P.NeonGold,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = altar,
		})
	end

	local shrines = {
		{
			Kind = "Cosmetics" :: "Cosmetics",
			Pos = Vector3.new(-28, 3.05, -66),
			Yaw = 14,
			Color = Color3.fromRGB(75, 226, 255),
			Roof = Color3.fromRGB(118, 62, 204),
			Trim = Color3.fromRGB(48, 28, 92),
			Title = "COSMÉTICOS NEW-GEN",
			Sub = "GRÁTIS • Acessórios & Roupas UGC",
			Tag = "OpenRoll_Cosmetics",
		},
		{
			Kind = "Gears" :: "Gears",
			Pos = Vector3.new(0, 3.05, -72),
			Yaw = 0,
			Color = Color3.fromRGB(245, 205, 48),
			Roof = Color3.fromRGB(204, 38, 38),
			Trim = Color3.fromRGB(118, 22, 22),
			Title = "GEARS OG ROBLOX",
			Sub = "3 Coins • Relíquias Clássicas PvP",
			Tag = "OpenRoll_Gears",
		},
		{
			Kind = "Special" :: "Special",
			Pos = Vector3.new(28, 3.05, -66),
			Yaw = -14,
			Color = Color3.fromRGB(36, 212, 92),
			Roof = Color3.fromRGB(18, 132, 42),
			Trim = Color3.fromRGB(228, 182, 48),
			Title = "CAIXA LIMITEDS",
			Sub = "10 Coins • Itens Limiteds & Raros+",
			Tag = "OpenRoll_Special",
		},
	}

	for _, s in ipairs(shrines) do
		local cf = CFrame.new(s.Pos) * CFrame.Angles(0, math.rad(s.Yaw), 0)
		local m = Instance.new("Model")
		m.Name = s.Kind .. "Shrine"
		m.Parent = altar

		-- Pódio em 2 degraus + anel rúnico fino (sem panqueca neon gigante!)
		WP.Part({
			Name = "PodiumLow",
			Size = Vector3.new(13.6, 0.7, 11.8),
			CFrame = cf * CFrame.new(0, 0.35, 0),
			Color = P.Cobble,
			Material = Enum.Material.Cobblestone,
			Parent = m,
		})
		WP.Part({
			Name = "PodiumHigh",
			Size = Vector3.new(11.8, 0.7, 10.0),
			CFrame = cf * CFrame.new(0, 1.05, 0),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "RuneRingOut",
			Size = Vector3.new(0.14, 7.6, 7.6),
			CFrame = cf * CFrame.new(0, 1.44, 0) * CFrame.Angles(0, 0, math.rad(90)),
			Color = s.Color,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = m,
		})
		WP.Part({
			Name = "RuneRingIn",
			Size = Vector3.new(0.16, 6.7, 6.7),
			CFrame = cf * CFrame.new(0, 1.45, 0) * CFrame.Angles(0, 0, math.rad(90)),
			Color = P.Obsidian,
			Material = Enum.Material.Marble,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = m,
		})

		-- 4 Colunas ornamentadas nos cantos + vigas de entablamento + mãos-francesas
		for _, cx in ipairs({ -5.1, 5.1 }) do
			for _, cz in ipairs({ -4.1, 4.1 }) do
				DH.BuildOrnamentalColumn(m, cf * CFrame.new(cx, 1.4, cz), 9.6, 0.56, P.StoneTrim, P.Obsidian, s.Color)
			end
		end
		WP.Part({
			Name = "BeamF",
			Size = Vector3.new(12.0, 0.85, 1.0),
			CFrame = cf * CFrame.new(0, 11.4, 4.1),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "BeamB",
			Size = Vector3.new(12.0, 0.85, 1.0),
			CFrame = cf * CFrame.new(0, 11.4, -4.1),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "BeamL",
			Size = Vector3.new(1.0, 0.85, 9.6),
			CFrame = cf * CFrame.new(-5.1, 11.4, 0),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "BeamR",
			Size = Vector3.new(1.0, 0.85, 9.6),
			CFrame = cf * CFrame.new(5.1, 11.4, 0),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = m,
		})

		-- Telhado templo inclinado com beirais salientes, empenas decoradas, cumeeira e pináculos
		WP.Part({
			Name = "RoofSlopeL",
			Size = Vector3.new(8.2, 0.65, 11.6),
			CFrame = cf * CFrame.new(-3.4, 13.6, 0) * CFrame.Angles(0, 0, math.rad(30)),
			Color = s.Roof,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "RoofSlopeR",
			Size = Vector3.new(8.2, 0.65, 11.6),
			CFrame = cf * CFrame.new(3.4, 13.6, 0) * CFrame.Angles(0, 0, math.rad(-30)),
			Color = s.Roof,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "RoofRidge",
			Size = Vector3.new(1.0, 1.0, 12.6),
			CFrame = cf * CFrame.new(0, 15.8, 0),
			Color = s.Trim,
			Material = Enum.Material.Metal,
			Parent = m,
		})
		for _, gz in ipairs({ -5.9, 5.9 }) do
			WP.Part({
				Name = "FinialGem",
				Size = Vector3.new(0.85, 1.5, 0.85),
				CFrame = cf * CFrame.new(0, 16.8, gz),
				Color = s.Color,
				Material = Enum.Material.Neon,
				CanCollide = false,
				Parent = m,
			})
		end
		-- Empena frontal fechada com emblema iluminado
		WP.Wedge({
			Name = "GableFL",
			Size = Vector3.new(0.5, 3.5, 5.6),
			CFrame = cf * CFrame.new(-2.8, 13.4, 4.1) * CFrame.Angles(0, math.rad(90), 0),
			Color = s.Trim,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Wedge({
			Name = "GableFR",
			Size = Vector3.new(0.5, 3.5, 5.6),
			CFrame = cf * CFrame.new(2.8, 13.4, 4.1) * CFrame.Angles(0, math.rad(-90), 0),
			Color = s.Trim,
			Material = Enum.Material.Slate,
			Parent = m,
		})
		WP.Part({
			Name = "GableEmblem",
			Size = Vector3.new(1.1, 1.1, 0.4),
			CFrame = cf * CFrame.new(0, 13.2, 4.4) * CFrame.Angles(0, 0, math.rad(45)),
			Color = s.Color,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Parent = m,
		})

		local prop = GachaCrateModels.Build(m, cf, s.Kind)
		WP.AddLight(prop, s.Color, 24, 1.15)
		WP.AttachSign(prop, s.Title, s.Sub, s.Color, 13.8)
		WP.AddPrompt(prop, "Girar", s.Title, s.Tag)
	end
end

-- 3. Pavilhão do Espelho (Templo Clássico com 8 Colunas, Tapete Vermelho, Espelho Dourado e Manequins R15)
function HubStructures.BuildMirrorPavilion(hubFolder: Instance)
	local P = WP.Palette
	local cf = CFrame.new(-108, 0, -34) * CFrame.Angles(0, math.rad(76), 0)
	local pav = Instance.new("Model")
	pav.Name = "MirrorPavilion"
	pav.Parent = hubFolder

	-- Estilóbata em 2 degraus + tapete vermelho real + borda dourada
	WP.Part({
		Name = "StepLow",
		Size = Vector3.new(28, 0.8, 20),
		CFrame = cf * CFrame.new(0, 0.4, 0),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = pav,
	})
	WP.Part({
		Name = "MarbleDeck",
		Size = Vector3.new(25.2, 0.85, 17.4),
		CFrame = cf * CFrame.new(0, 1.2, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Parent = pav,
	})
	WP.Part({
		Name = "VelvetCarpet",
		Size = Vector3.new(7.4, 0.14, 16.0),
		CFrame = cf * CFrame.new(0, 1.66, 0.5),
		Color = Color3.fromRGB(168, 36, 48),
		Material = Enum.Material.Fabric,
		CanCollide = false,
		Parent = pav,
	})
	WP.Part({
		Name = "CarpetTrimL",
		Size = Vector3.new(0.28, 0.16, 16.0),
		CFrame = cf * CFrame.new(-3.5, 1.67, 0.5),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = pav,
	})
	WP.Part({
		Name = "CarpetTrimR",
		Size = Vector3.new(0.28, 0.16, 16.0),
		CFrame = cf * CFrame.new(3.5, 1.67, 0.5),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = pav,
	})

	-- 8 Colunas clássicas ornamentadas (3 atrás, 2 laterais, 2 frente)
	for _, pos in ipairs({
		Vector3.new(-10.8, 1.6, -7.2),
		Vector3.new(-3.8, 1.6, -7.2),
		Vector3.new(3.8, 1.6, -7.2),
		Vector3.new(10.8, 1.6, -7.2),
		Vector3.new(-10.8, 1.6, 0),
		Vector3.new(10.8, 1.6, 0),
		Vector3.new(-10.8, 1.6, 7.2),
		Vector3.new(10.8, 1.6, 7.2),
	}) do
		DH.BuildOrnamentalColumn(pav, cf * CFrame.new(pos), 11.2, 0.7, P.StoneTrim, P.Obsidian, nil)
	end

	-- Entablamento com friso dourado + telhado inclinado em 2 camadas + lanternas suspensas
	WP.Part({
		Name = "Entablature",
		Size = Vector3.new(27.5, 1.4, 19.6),
		CFrame = cf * CFrame.new(0, 13.5, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = pav,
	})
	WP.Part({
		Name = "GoldFrieze",
		Size = Vector3.new(27.8, 0.35, 19.9),
		CFrame = cf * CFrame.new(0, 13.5, 0),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = pav,
	})
	WP.Part({
		Name = "RoofLower",
		Size = Vector3.new(24.5, 1.3, 16.5),
		CFrame = cf * CFrame.new(0, 14.8, 0),
		Color = Color3.fromRGB(46, 68, 108),
		Material = Enum.Material.Slate,
		Parent = pav,
	})
	WP.Part({
		Name = "RoofUpper",
		Size = Vector3.new(17.5, 1.5, 10.5),
		CFrame = cf * CFrame.new(0, 16.1, 0),
		Color = Color3.fromRGB(60, 88, 138),
		Material = Enum.Material.Slate,
		Parent = pav,
	})
	DH.BuildHangingLantern(pav, cf * CFrame.new(-9.6, 11.6, 7.2) * CFrame.Angles(0, math.rad(90), 0), P.NeonGold)
	DH.BuildHangingLantern(pav, cf * CFrame.new(9.6, 11.6, 7.2) * CFrame.Angles(0, math.rad(-90), 0), P.NeonGold)

	-- Grande Espelho Dourado Ornamentado com colunas laterais e coroa superior
	WP.Part({
		Name = "MirrorBack",
		Size = Vector3.new(10.2, 10.6, 1.0),
		CFrame = cf * CFrame.new(0, 7.2, -4.6),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = pav,
	})
	WP.Part({
		Name = "MirrorGoldL",
		Size = Vector3.new(0.75, 10.8, 1.35),
		CFrame = cf * CFrame.new(-4.8, 7.2, -4.5),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Parent = pav,
	})
	WP.Part({
		Name = "MirrorGoldR",
		Size = Vector3.new(0.75, 10.8, 1.35),
		CFrame = cf * CFrame.new(4.8, 7.2, -4.5),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Parent = pav,
	})
	WP.Part({
		Name = "MirrorGoldTop",
		Size = Vector3.new(10.6, 0.85, 1.45),
		CFrame = cf * CFrame.new(0, 12.4, -4.5),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Parent = pav,
	})
	local glass = WP.Part({
		Name = "MirrorGlass",
		Size = Vector3.new(8.8, 9.6, 0.4),
		CFrame = cf * CFrame.new(0, 7.2, -4.0),
		Color = Color3.fromRGB(145, 228, 255),
		Material = Enum.Material.Glass,
		Transparency = 0.14,
		Parent = pav,
	})
	WP.AddLight(glass, P.NeonCyan, 24, 1.0)
	WP.AttachSign(glass, "PROVADOR DE SKINS", "Monte & salve seu Avatar R15", P.NeonCyan, 9.0)
	WP.AddPrompt(glass, "Customizar", "Provador de Skins", "OpenCustomizer")

	task.spawn(function()
		for idx, o in ipairs({
			{ X = -7.2, Hair = 63690008, Hat = 1365767, Shirt = 607785314, Pants = 382537569 },
			{ X = 7.2, Hair = 16630147, Hat = 1235488, Shirt = 398633584, Pants = 398635338 },
		}) do
			local pedCF = cf * CFrame.new(o.X, 1.6, 1.2)
			WP.Part({
				Name = "PedBase_" .. tostring(idx),
				Size = Vector3.new(3.4, 0.5, 3.4),
				CFrame = pedCF * CFrame.new(0, 0.25, 0),
				Color = P.Cobble,
				Material = Enum.Material.Marble,
				Parent = pav,
			})
			WP.Part({
				Name = "PedTop_" .. tostring(idx),
				Size = Vector3.new(2.8, 0.7, 2.8),
				CFrame = pedCF * CFrame.new(0, 0.85, 0),
				Color = P.Obsidian,
				Material = Enum.Material.Slate,
				Parent = pav,
			})
			WP.Part({
				Name = "PedTrim_" .. tostring(idx),
				Size = Vector3.new(2.9, 0.14, 2.9),
				CFrame = pedCF * CFrame.new(0, 1.24, 0),
				Color = P.NeonGold,
				Material = Enum.Material.Metal,
				CanCollide = false,
				Parent = pav,
			})
			local d = Instance.new("HumanoidDescription")
			d.HeadColor, d.LeftArmColor, d.RightArmColor, d.TorsoColor, d.LeftLegColor, d.RightLegColor =
				Color3.fromRGB(230, 230, 230),
				Color3.fromRGB(230, 230, 230),
				Color3.fromRGB(230, 230, 230),
				Color3.fromRGB(160, 165, 178),
				Color3.fromRGB(110, 115, 128),
				Color3.fromRGB(110, 115, 128)
			d.HairAccessory, d.HatAccessory, d.Shirt, d.Pants = tostring(o.Hair), tostring(o.Hat), o.Shirt, o.Pants
			local ok, rig = pcall(function()
				return Players:CreateHumanoidModelFromDescription(d, Enum.HumanoidRigType.R15)
			end)
			if ok and rig and pav.Parent then
				rig.Name = "DisplayMannequin_" .. tostring(idx)
				for _, p in ipairs(rig:GetDescendants()) do
					if p:IsA("BasePart") then p.Anchored = true end
				end
				rig:PivotTo(pedCF * CFrame.new(0, 4.1, 0))
				rig.Parent = pav
			end
		end
	end)
end

return HubStructures
