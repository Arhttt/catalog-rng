--!strict
-- VillageStructures.luau
-- Estruturas de vila e monumentos com acabamento de máximo detalhe:
-- 1) Casa da Loja de Poções (estilo enxaimel medieval completo: janelas com venezianas, porta, chaminé, frascos, barris)
-- 2) Pavilhão do Index (telhado com treliças, lanternas suspensas, estantes de livros, púlpito e 3 painéis SurfaceGui reais)
-- 3) Monumento dos Leaderboards (colunata em mármore/obsidiana com 2 cálices dourados esculpidos e 3 SurfaceGuis).

local WP = require(script.Parent.WorldPrimitives)
local DH = require(script.Parent.DetailHelpers)

local VillageStructures = {}

-- Helper: SurfaceGui rico e legível para os quadros do Pavilhão do Index
local function attachIndexBoardGui(board: Part, title: string, accent: Color3, lines: { string })
	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Back
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = 38
	sg.Parent = board

	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BackgroundColor3 = Color3.fromRGB(18, 20, 28)
	bg.BorderSizePixel = 0
	bg.Parent = sg

	local topBar = Instance.new("Frame")
	topBar.Size = UDim2.new(1, 0, 0.06, 0)
	topBar.BackgroundColor3 = accent
	topBar.BorderSizePixel = 0
	topBar.Parent = bg

	local hdr = Instance.new("TextLabel")
	hdr.Size = UDim2.new(0.92, 0, 0.2, 0)
	hdr.Position = UDim2.fromScale(0.04, 0.08)
	hdr.BackgroundTransparency = 1
	hdr.Font = Enum.Font.GothamBold
	hdr.Text = title
	hdr.TextColor3 = accent
	hdr.TextScaled = true
	hdr.Parent = bg

	local body = Instance.new("TextLabel")
	body.Size = UDim2.new(0.9, 0, 0.66, 0)
	body.Position = UDim2.fromScale(0.05, 0.3)
	body.BackgroundTransparency = 1
	body.Font = Enum.Font.GothamMedium
	body.Text = table.concat(lines, "\n")
	body.TextColor3 = Color3.fromRGB(228, 232, 242)
	body.TextScaled = true
	body.TextYAlignment = Enum.TextYAlignment.Top
	body.Parent = bg
end

-- 1. Casa da Loja de Poções (Enxaimel medieval detalhado com telhado vermelho, chaminé e balcão alquímico)
function VillageStructures.BuildPotionShopCottage(hubFolder: Instance)
	local P = WP.Palette
	local cf = CFrame.new(-98, 0, 38) * CFrame.Angles(0, math.rad(55), 0)
	local shop = Instance.new("Model")
	shop.Name = "PotionShopCottage"
	shop.Parent = hubFolder

	local plasterCol = Color3.fromRGB(224, 212, 188)
	local roofRed = Color3.fromRGB(174, 58, 66)
	local roofTrim = Color3.fromRGB(122, 38, 46)

	-- Base em pedra rústica + degraus frontais + varanda de madeira
	WP.Part({
		Name = "StoneBase",
		Size = Vector3.new(23, 1.5, 17),
		CFrame = cf * CFrame.new(0, 0.75, -1.0),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = shop,
	})
	WP.Part({
		Name = "PorchDeck",
		Size = Vector3.new(21, 0.6, 6.2),
		CFrame = cf * CFrame.new(0, 1.2, 8.2),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = shop,
	})
	WP.Part({
		Name = "PorchStep1",
		Size = Vector3.new(10, 0.6, 1.8),
		CFrame = cf * CFrame.new(0, 0.3, 12.0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = shop,
	})
	WP.Part({
		Name = "PorchStep2",
		Size = Vector3.new(10, 0.6, 1.6),
		CFrame = cf * CFrame.new(0, 0.85, 10.6),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = shop,
	})

	-- Corpo da cabana (reboco claro + estrutura enxaimel de madeira escura nas quinas e vigas)
	WP.Part({
		Name = "WallMain",
		Size = Vector3.new(20.4, 9.6, 14.4),
		CFrame = cf * CFrame.new(0, 6.3, -1.0),
		Color = plasterCol,
		Material = Enum.Material.SmoothPlastic,
		Parent = shop,
	})
	for _, sx in ipairs({ -10.2, 0, 10.2 }) do
		for _, sz in ipairs({ -8.2, 6.2 }) do
			if not (sx == 0 and sz > 0) then
				WP.Part({
					Name = "TimberPost",
					Size = Vector3.new(0.85, 9.8, 0.85),
					CFrame = cf * CFrame.new(sx, 6.3, sz),
					Color = P.WoodDark,
					Material = Enum.Material.Wood,
					Parent = shop,
				})
			end
		end
	end
	WP.Part({
		Name = "TimberBeltF",
		Size = Vector3.new(21.2, 0.7, 0.6),
		CFrame = cf * CFrame.new(0, 10.9, 6.3),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = shop,
	})
	WP.Part({
		Name = "TimberBeltB",
		Size = Vector3.new(21.2, 0.7, 0.6),
		CFrame = cf * CFrame.new(0, 10.9, -8.3),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = shop,
	})
	for _, side in ipairs({ -1, 1 }) do
		WP.Part({
			Name = "TimberBeltS",
			Size = Vector3.new(0.6, 0.7, 15.2),
			CFrame = cf * CFrame.new(side * 10.3, 10.9, -1.0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = shop,
		})
		WP.Part({
			Name = "DiagBrace",
			Size = Vector3.new(0.4, 3.8, 0.4),
			CFrame = cf * CFrame.new(side * 9.1, 9.2, 6.32) * CFrame.Angles(0, 0, math.rad(side * 34)),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = shop,
		})
	end

	-- Telhado em duas águas saliente com micro-offset para ZERO Z-fighting nas emendas
	WP.Wedge({
		Name = "GableL",
		Size = Vector3.new(20.2, 5.35, 7.15),
		CFrame = cf * CFrame.new(0, 13.8, -4.55),
		Color = plasterCol,
		Material = Enum.Material.SmoothPlastic,
		Parent = shop,
	})
	WP.Wedge({
		Name = "GableR",
		Size = Vector3.new(20.2, 5.35, 7.15),
		CFrame = cf * CFrame.new(0, 13.8, 2.55) * CFrame.Angles(0, math.rad(180), 0),
		Color = plasterCol,
		Material = Enum.Material.SmoothPlastic,
		Parent = shop,
	})
	WP.Part({
		Name = "RoofSlopeB",
		Size = Vector3.new(24.3, 0.85, 11.4),
		CFrame = cf * CFrame.new(0, 13.8, -5.4) * CFrame.Angles(math.rad(-35), 0, 0),
		Color = roofRed,
		Material = Enum.Material.Slate,
		Parent = shop,
	})
	WP.Part({
		Name = "RoofSlopeF",
		Size = Vector3.new(24.45, 0.85, 11.4),
		CFrame = cf * CFrame.new(0, 13.84, 3.4) * CFrame.Angles(math.rad(35), 0, 0),
		Color = roofRed,
		Material = Enum.Material.Slate,
		Parent = shop,
	})
	WP.Part({
		Name = "RidgeBeam",
		Size = Vector3.new(25.2, 1.0, 1.2),
		CFrame = cf * CFrame.new(0, 17.0, -1.0),
		Color = roofTrim,
		Material = Enum.Material.Wood,
		Parent = shop,
	})

	-- Chaminé lateral em pedra com fumaça mágica roxa
	WP.Part({
		Name = "ChimneyBase",
		Size = Vector3.new(3.4, 18.2, 3.4),
		CFrame = cf * CFrame.new(11.2, 9.1, -3.2),
		Color = P.RockGrey,
		Material = Enum.Material.Cobblestone,
		Parent = shop,
	})
	local chimTop = WP.Part({
		Name = "ChimneyCap",
		Size = Vector3.new(4.1, 0.8, 4.1),
		CFrame = cf * CFrame.new(11.2, 18.4, -3.2),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = shop,
	})
	local smoke = Instance.new("ParticleEmitter")
	smoke.Color = ColorSequence.new(P.NeonPurple, Color3.fromRGB(220, 200, 255))
	smoke.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 3.0) })
	smoke.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
	smoke.Speed, smoke.Lifetime, smoke.Rate = NumberRange.new(3, 6), NumberRange.new(1.5, 2.6), 7
	smoke.Parent = chimTop

	-- Porta rústica, janelas com venezianas e lanternas suspensas
	DH.BuildTimberDoor(shop, cf * CFrame.new(-4.8, 1.5, 6.25), 3.6, 6.6)
	DH.BuildWindowWithShutters(shop, cf * CFrame.new(4.8, 6.2, 6.25), 3.4, 3.4, P.NeonGold, false)
	DH.BuildWindowWithShutters(
		shop,
		cf * CFrame.new(-10.25, 6.2, -1.0) * CFrame.Angles(0, math.rad(-90), 0),
		3.6,
		3.4,
		P.NeonPurple,
		false
	)
	DH.BuildHangingLantern(shop, cf * CFrame.new(-8.6, 9.6, 6.3), P.NeonGold)
	DH.BuildHangingLantern(shop, cf * CFrame.new(8.6, 9.6, 6.3), P.NeonPurple)

	-- Toldo listrado sobre o balcão frontal + 5 frascos detalhados + barris e caixotes
	for _, xPost in ipairs({ 0.2, 9.2 }) do
		WP.Part({
			Name = "AwningPost",
			Size = Vector3.new(0.65, 8.0, 0.65),
			CFrame = cf * CFrame.new(xPost, 5.4, 10.6),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = shop,
		})
	end
	for i = 0, 4 do
		local c = if i % 2 == 0 then Color3.fromRGB(132, 64, 214) else Color3.fromRGB(242, 238, 246)
		WP.Part({
			Name = "AwningStripe",
			Size = Vector3.new(1.95, 0.3, 5.4),
			CFrame = cf * CFrame.new(0.8 + i * 1.95, 9.5, 8.6) * CFrame.Angles(math.rad(18), 0, 0),
			Color = c,
			Material = Enum.Material.Fabric,
			Parent = shop,
		})
	end
	local counter = WP.Part({
		Name = "ShopCounter",
		Size = Vector3.new(9.2, 3.1, 2.4),
		CFrame = cf * CFrame.new(4.7, 3.0, 9.6),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = shop,
	})
	WP.Part({
		Name = "CounterTop",
		Size = Vector3.new(9.8, 0.35, 2.8),
		CFrame = cf * CFrame.new(4.7, 4.65, 9.6),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = shop,
	})

	local flaskCols = { P.NeonCyan, P.NeonPurple, P.NeonGold, Color3.fromRGB(82, 235, 134), P.NeonCrimson }
	for idx, col in ipairs(flaskCols) do
		DH.BuildPotionFlask(shop, cf * CFrame.new(1.3 + (idx - 1) * 1.7, 4.82, 9.6), col, 0.88)
	end
	DH.BuildBarrel(shop, cf * CFrame.new(-11.8, 0, 7.2), 1.05)
	DH.BuildBarrel(shop, cf * CFrame.new(-12.2, 0, 4.2), 0.92)
	DH.BuildCrate(shop, cf * CFrame.new(11.6, 0, 6.2) * CFrame.Angles(0, math.rad(18), 0), 2.8)
	DH.BuildCrate(shop, cf * CFrame.new(11.4, 2.8, 6.0) * CFrame.Angles(0, math.rad(-12), 0), 2.1)

	WP.AttachSign(counter, "LOJA DE POÇÕES", "Boosts de Sorte (×2, ×5, ×10)", P.NeonPurple, 8.8)
	WP.AddPrompt(counter, "Abrir Loja", "Poções de Sorte", "OpenShop")
end

-- 2. Pavilhão Arquitetônico do Index (telhado com treliças, estantes de livros, púlpito e 3 quadros SurfaceGui)
function VillageStructures.BuildIndexPavilion(hubFolder: Instance)
	local P = WP.Palette
	local cf = CFrame.new(64, 0, -130) * CFrame.Angles(0, math.rad(-25), 0)
	local mural = Instance.new("Model")
	mural.Name = "IndexPavilion"
	mural.Parent = hubFolder

	local roofTile = Color3.fromRGB(168, 56, 66)

	-- Base em pedra trabalhada com degraus frontais
	WP.Part({
		Name = "StoneFloor",
		Size = Vector3.new(28, 1.3, 14),
		CFrame = cf * CFrame.new(0, 0.65, 1.2),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = mural,
	})
	WP.Part({
		Name = "WoodInset",
		Size = Vector3.new(25.4, 0.35, 11.6),
		CFrame = cf * CFrame.new(0, 1.35, 1.2),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = mural,
	})
	WP.Part({
		Name = "FrontStep",
		Size = Vector3.new(16, 0.65, 2.4),
		CFrame = cf * CFrame.new(0, 0.325, 9.0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = mural,
	})

	-- 4 Colunas ornamentadas + vigas do telhado + lanternas suspensas
	for _, x in ipairs({ -12.2, 12.2 }) do
		for _, z in ipairs({ -4.2, 6.4 }) do
			DH.BuildOrnamentalColumn(mural, cf * CFrame.new(x, 1.3, z), 10.6, 0.68, P.StoneTrim, P.WoodDark, nil)
		end
	end
	DH.BuildHangingLantern(mural, cf * CFrame.new(-11.4, 10.6, 6.4) * CFrame.Angles(0, math.rad(90), 0), P.NeonGold)
	DH.BuildHangingLantern(mural, cf * CFrame.new(11.4, 10.6, 6.4) * CFrame.Angles(0, math.rad(-90), 0), P.NeonGold)

	-- Telhado inclinado detalhado com empena de madeira e cumeeira
	WP.Part({
		Name = "BeamFront",
		Size = Vector3.new(27, 0.9, 1.1),
		CFrame = cf * CFrame.new(0, 12.1, 6.4),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = mural,
	})
	WP.Part({
		Name = "BeamBack",
		Size = Vector3.new(27, 0.9, 1.1),
		CFrame = cf * CFrame.new(0, 12.1, -4.2),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = mural,
	})
	WP.Part({
		Name = "RoofFront",
		Size = Vector3.new(29.5, 0.75, 9.2),
		CFrame = cf * CFrame.new(0, 14.3, 4.6) * CFrame.Angles(math.rad(28), 0, 0),
		Color = roofTile,
		Material = Enum.Material.Slate,
		Parent = mural,
	})
	WP.Part({
		Name = "RoofBack",
		Size = Vector3.new(29.5, 0.75, 9.2),
		CFrame = cf * CFrame.new(0, 14.3, -2.4) * CFrame.Angles(math.rad(-28), 0, 0),
		Color = roofTile,
		Material = Enum.Material.Slate,
		Parent = mural,
	})
	WP.Part({
		Name = "RoofRidge",
		Size = Vector3.new(30.4, 0.95, 1.1),
		CFrame = cf * CFrame.new(0, 16.5, 1.1),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = mural,
	})

	-- Parede arquitetônica traseira + 3 quadros com molduras douradas e SurfaceGuis legíveis
	WP.Part({
		Name = "BackWall",
		Size = Vector3.new(23.2, 10.6, 1.4),
		CFrame = cf * CFrame.new(0, 6.6, -4.2),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = mural,
	})
	local panels = {
		{
			X = -7.2,
			Title = "RARIDADES",
			Accent = P.NeonGold,
			Lines = { "Comum • Incomum", "Raro • Épico", "Lendário • Mítico", "DIVINO (Pity 500)" },
		},
		{
			X = 0,
			Title = "INDEX DO CATÁLOGO",
			Accent = P.NeonCyan,
			Lines = { "27 Cosméticos Reais", "7 Gears Táticas R15", "Salve até 5 Skins", "Pressione [E] aqui!" },
		},
		{
			X = 7.2,
			Title = "CAIXAS RNG",
			Accent = P.NeonPurple,
			Lines = {
				"Cosméticos • 1 Coin",
				"Gears PvP • 3 Coins",
				"Especial • 10 Coins",
				"Poções ×2 / ×5 / ×10",
			},
		},
	}
	local centerBoard: Part? = nil
	for idx, p in ipairs(panels) do
		WP.Part({
			Name = "BoardFrame_" .. tostring(idx),
			Size = Vector3.new(6.6, 7.6, 0.55),
			CFrame = cf * CFrame.new(p.X, 6.4, -3.35),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = mural,
		})
		local board = WP.Part({
			Name = "BoardFace_" .. tostring(idx),
			Size = Vector3.new(6.0, 7.0, 0.35),
			CFrame = cf * CFrame.new(p.X, 6.4, -3.12),
			Color = Color3.fromRGB(18, 20, 28),
			Material = Enum.Material.SmoothPlastic,
			Parent = mural,
		})
		attachIndexBoardGui(board, p.Title, p.Accent, p.Lines)
		if idx == 2 then centerBoard = board end
	end

	-- 2 estantes repletas de livros nas laterais + púlpito com livro aberto à frente
	DH.BuildBookshelf(mural, cf * CFrame.new(-10.6, 1.5, 1.0) * CFrame.Angles(0, math.rad(90), 0), 6.4, 7.2)
	DH.BuildBookshelf(mural, cf * CFrame.new(10.6, 1.5, 1.0) * CFrame.Angles(0, math.rad(-90), 0), 6.4, 7.2)
	WP.Part({
		Name = "LecternStand",
		Size = Vector3.new(1.2, 3.2, 1.2),
		CFrame = cf * CFrame.new(0, 3.1, 3.4),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = mural,
	})
	WP.Part({
		Name = "LecternTop",
		Size = Vector3.new(2.8, 0.28, 2.0),
		CFrame = cf * CFrame.new(0, 4.75, 3.4) * CFrame.Angles(math.rad(22), 0, 0),
		Color = P.WoodWarm,
		Material = Enum.Material.Wood,
		Parent = mural,
	})
	WP.Part({
		Name = "OpenBook",
		Size = Vector3.new(2.1, 0.22, 1.4),
		CFrame = cf * CFrame.new(0, 4.98, 3.4) * CFrame.Angles(math.rad(22), 0, 0),
		Color = Color3.fromRGB(246, 240, 224),
		Material = Enum.Material.SmoothPlastic,
		CanCollide = false,
		Parent = mural,
	})

	if centerBoard then
		WP.AddLight(centerBoard, P.NeonCyan, 20, 0.9)
		WP.AttachSign(centerBoard, "INDEX DO CATÁLOGO", "Enciclopédia de Itens & Raridades", P.NeonGold, 8.8)
		WP.AddPrompt(centerBoard, "Abrir Index", "Index do Catálogo", "OpenIndex")
	end
end

-- 3. Monumento dos Leaderboards (Colunata em Mármore/Obsidiana + 2 Cálices Dourados Esculpidos)
function VillageStructures.BuildLeaderboardMonument(hubFolder: Instance)
	local P = WP.Palette
	local cf = CFrame.new(-56, 0, -148) * CFrame.Angles(0, math.rad(18), 0)
	local mon = Instance.new("Model")
	mon.Name = "LeaderboardMonument"
	mon.Parent = hubFolder

	-- Base em 2 degraus + escadaria larga + moldura dourada
	WP.Part({
		Name = "DaisLow",
		Size = Vector3.new(38, 1.1, 15),
		CFrame = cf * CFrame.new(0, 0.55, 0.5),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = mon,
	})
	WP.Part({
		Name = "DaisHigh",
		Size = Vector3.new(34, 1.2, 12.2),
		CFrame = cf * CFrame.new(0, 1.7, -0.2),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = mon,
	})
	WP.Part({
		Name = "GoldTrim",
		Size = Vector3.new(34.4, 0.26, 12.6),
		CFrame = cf * CFrame.new(0, 2.34, -0.2),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = mon,
	})

	-- 4 Colunas ornamentadas emoldurando os 3 quadros + frontão superior esculpido
	for _, x in ipairs({ -13.6, -4.6, 4.6, 13.6 }) do
		DH.BuildOrnamentalColumn(mon, cf * CFrame.new(x, 2.3, -1.2), 13.2, 0.72, P.StoneTrim, P.Obsidian, P.NeonGold)
	end
	WP.Part({
		Name = "Entablature",
		Size = Vector3.new(31, 1.6, 3.6),
		CFrame = cf * CFrame.new(0, 16.3, -1.2),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = mon,
	})
	WP.Wedge({
		Name = "PedimentL",
		Size = Vector3.new(3.2, 3.4, 15.8),
		CFrame = cf * CFrame.new(-7.9, 18.8, -1.2) * CFrame.Angles(0, math.rad(90), 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Parent = mon,
	})
	WP.Wedge({
		Name = "PedimentR",
		Size = Vector3.new(3.2, 3.4, 15.8),
		CFrame = cf * CFrame.new(7.9, 18.8, -1.2) * CFrame.Angles(0, math.rad(-90), 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Parent = mon,
	})
	WP.Part({
		Name = "CrestGem",
		Size = Vector3.new(2.0, 2.0, 0.6),
		CFrame = cf * CFrame.new(0, 18.4, 0.6) * CFrame.Angles(0, 0, math.rad(45)),
		Color = P.NeonGold,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = mon,
	})

	-- 2 Cálices Dourados Esculpidos nas extremidades
	DH.BuildChaliceTrophy(mon, cf * CFrame.new(-16.8, 1.1, 3.8), 1.05)
	DH.BuildChaliceTrophy(mon, cf * CFrame.new(16.8, 1.1, 3.8), 1.05)

	local titles = { "TOP ROLLS", "TOP COINS", "TOP ARENA PvP" }
	local cols = { P.NeonCyan, P.NeonGold, P.NeonCrimson }
	for i = 1, 3 do
		local x = (i - 2) * 9.1
		local board = WP.Part({
			Name = "LB_" .. tostring(i),
			Size = Vector3.new(7.4, 11.4, 1.0),
			CFrame = cf * CFrame.new(x, 8.8, -1.4),
			Color = P.Obsidian,
			Material = Enum.Material.SmoothPlastic,
			Parent = mon,
		})
		WP.Part({
			Name = "AccentTop",
			Size = Vector3.new(7.6, 0.5, 1.25),
			CFrame = cf * CFrame.new(x, 14.7, -1.4),
			Color = cols[i],
			Material = Enum.Material.Neon,
			Parent = mon,
		})

		local sg = Instance.new("SurfaceGui")
		sg.Face, sg.SizingMode, sg.PixelsPerStud = Enum.NormalId.Back, Enum.SurfaceGuiSizingMode.PixelsPerStud, 38
		sg.Parent = board
		local bg = Instance.new("Frame")
		bg.Size, bg.BackgroundColor3, bg.BorderSizePixel = UDim2.fromScale(1, 1), Color3.fromRGB(14, 15, 22), 0
		bg.Parent = sg
		local hdr = Instance.new("TextLabel")
		hdr.Size, hdr.BackgroundTransparency, hdr.Font, hdr.Text, hdr.TextColor3, hdr.TextScaled =
			UDim2.new(1, 0, 0.22, 0), 1, Enum.Font.GothamBold, titles[i], cols[i], true
		hdr.Parent = bg
		local body = Instance.new("TextLabel")
		body.Size, body.Position, body.BackgroundTransparency, body.Font, body.Text, body.TextColor3, body.TextScaled =
			UDim2.new(0.9, 0, 0.72, 0),
			UDim2.fromScale(0.05, 0.25),
			1,
			Enum.Font.GothamMedium,
			"#1  Em breve\n#2  Em breve\n#3  Em breve",
			Color3.fromRGB(224, 228, 238),
			true
		body.Parent = bg
	end
end

return VillageStructures
