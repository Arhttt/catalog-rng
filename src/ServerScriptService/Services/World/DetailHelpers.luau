--!strict
-- DetailHelpers.luau
-- Biblioteca de componentes arquitetônicos de alto detalhe para o Catalog RNG.
-- Cada elemento é um conjunto multi-parte (molduras, ferragens, vigas, profundidade real).

local WP = require(script.Parent.WorldPrimitives)

local DetailHelpers = {}

-- Coluna arquitetônica completa: plinto escalonado + base + fuste com anéis + capitel moldurado
function DetailHelpers.BuildOrnamentalColumn(
	parent: Instance,
	baseCF: CFrame,
	height: number,
	radius: number,
	shaftCol: Color3,
	trimCol: Color3,
	accentCol: Color3?
)
	local d = radius * 2
	-- Plinto em 2 degraus
	WP.Part({
		Name = "PlinthLow",
		Size = Vector3.new(d * 1.45, 0.55, d * 1.45),
		CFrame = baseCF * CFrame.new(0, 0.275, 0),
		Color = trimCol,
		Material = Enum.Material.Slate,
		Parent = parent,
	})
	WP.Part({
		Name = "PlinthHigh",
		Size = Vector3.new(d * 1.22, 0.45, d * 1.22),
		CFrame = baseCF * CFrame.new(0, 0.775, 0),
		Color = shaftCol,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	-- Fuste cilíndrico principal
	local shaftH = math.max(1, height - 2.1)
	WP.Part({
		Name = "Shaft",
		Size = Vector3.new(shaftH, d, d),
		CFrame = baseCF * CFrame.new(0, 1.0 + shaftH * 0.5, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = shaftCol,
		Material = Enum.Material.Marble,
		Shape = Enum.PartType.Cylinder,
		Parent = parent,
	})
	-- Anéis decorativos no fuste
	WP.Part({
		Name = "BaseRing",
		Size = Vector3.new(0.28, d * 1.14, d * 1.14),
		CFrame = baseCF * CFrame.new(0, 1.15, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = trimCol,
		Material = Enum.Material.Slate,
		Shape = Enum.PartType.Cylinder,
		Parent = parent,
	})
	WP.Part({
		Name = "TopRing",
		Size = Vector3.new(0.28, d * 1.14, d * 1.14),
		CFrame = baseCF * CFrame.new(0, height - 1.15, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = trimCol,
		Material = Enum.Material.Slate,
		Shape = Enum.PartType.Cylinder,
		Parent = parent,
	})
	if accentCol then
		WP.Part({
			Name = "AccentBand",
			Size = Vector3.new(0.32, d * 1.08, d * 1.08),
			CFrame = baseCF * CFrame.new(0, height * 0.54, 0) * CFrame.Angles(0, 0, math.rad(90)),
			Color = accentCol,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Cylinder,
			CanCollide = false,
			Parent = parent,
		})
	end
	-- Capitel escalonado
	WP.Part({
		Name = "CapitalNeck",
		Size = Vector3.new(d * 1.25, 0.45, d * 1.25),
		CFrame = baseCF * CFrame.new(0, height - 0.78, 0),
		Color = shaftCol,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	WP.Part({
		Name = "Abacus",
		Size = Vector3.new(d * 1.52, 0.55, d * 1.52),
		CFrame = baseCF * CFrame.new(0, height - 0.275, 0),
		Color = trimCol,
		Material = Enum.Material.Slate,
		Parent = parent,
	})
end

-- Janela recuada com caixilho, cruzeta (mullions), peitoril e venezianas laterais (+ neve opcional)
function DetailHelpers.BuildWindowWithShutters(
	parent: Instance,
	cf: CFrame,
	w: number,
	h: number,
	glowCol: Color3,
	hasSnow: boolean?
)
	local P = WP.Palette
	local frameCol = P.WoodDark
	local shutterCol = Color3.fromRGB(112, 74, 48)
	local t = 0.28

	-- Vidro iluminado recuado
	local glass = WP.Part({
		Name = "WindowGlass",
		Size = Vector3.new(w - t * 1.5, h - t * 1.5, 0.18),
		CFrame = cf * CFrame.new(0, 0, 0.05),
		Color = glowCol,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	WP.AddLight(glass, glowCol, 16, 0.85)
	-- Moldura externa (4 lados)
	WP.Part({
		Name = "FrameTop",
		Size = Vector3.new(w + 0.3, t, 0.42),
		CFrame = cf * CFrame.new(0, h * 0.5, 0.16),
		Color = frameCol,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	WP.Part({
		Name = "FrameBot",
		Size = Vector3.new(w + 0.5, t + 0.12, 0.65),
		CFrame = cf * CFrame.new(0, -h * 0.5, 0.26),
		Color = frameCol,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	WP.Part({
		Name = "FrameL",
		Size = Vector3.new(t, h, 0.42),
		CFrame = cf * CFrame.new(-w * 0.5, 0, 0.16),
		Color = frameCol,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	WP.Part({
		Name = "FrameR",
		Size = Vector3.new(t, h, 0.42),
		CFrame = cf * CFrame.new(w * 0.5, 0, 0.16),
		Color = frameCol,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	-- Cruzeta interna (mullions)
	WP.Part({
		Name = "MullionV",
		Size = Vector3.new(0.16, h - t, 0.24),
		CFrame = cf * CFrame.new(0, 0, 0.18),
		Color = frameCol,
		Material = Enum.Material.Wood,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "MullionH",
		Size = Vector3.new(w - t, 0.16, 0.24),
		CFrame = cf * CFrame.new(0, 0, 0.18),
		Color = frameCol,
		Material = Enum.Material.Wood,
		CanCollide = false,
		Parent = parent,
	})
	-- Venezianas abertas nas laterais com travessas
	local sw = w * 0.34
	for _, side in ipairs({ -1, 1 }) do
		local sx = side * (w * 0.5 + sw * 0.5 + 0.14)
		WP.Part({
			Name = "Shutter",
			Size = Vector3.new(sw, h - 0.1, 0.2),
			CFrame = cf * CFrame.new(sx, 0, 0.22) * CFrame.Angles(0, math.rad(-side * 12), 0),
			Color = shutterCol,
			Material = Enum.Material.WoodPlanks,
			Parent = parent,
		})
		WP.Part({
			Name = "ShutterBarT",
			Size = Vector3.new(sw + 0.06, 0.18, 0.26),
			CFrame = cf * CFrame.new(sx, h * 0.28, 0.25) * CFrame.Angles(0, math.rad(-side * 12), 0),
			Color = frameCol,
			Material = Enum.Material.Wood,
			CanCollide = false,
			Parent = parent,
		})
		WP.Part({
			Name = "ShutterBarB",
			Size = Vector3.new(sw + 0.06, 0.18, 0.26),
			CFrame = cf * CFrame.new(sx, -h * 0.28, 0.25) * CFrame.Angles(0, math.rad(-side * 12), 0),
			Color = frameCol,
			Material = Enum.Material.Wood,
			CanCollide = false,
			Parent = parent,
		})
	end
	if hasSnow then
		WP.Part({
			Name = "SillSnow",
			Size = Vector3.new(w + 0.45, 0.22, 0.55),
			CFrame = cf * CFrame.new(0, -h * 0.5 + 0.26, 0.32),
			Color = P.Snow,
			Material = Enum.Material.Snow,
			CanCollide = false,
			Parent = parent,
		})
	end
end

-- Porta de madeira rústica com tábuas, batente, dobradiças de ferro e maçaneta dourada
function DetailHelpers.BuildTimberDoor(parent: Instance, cf: CFrame, w: number, h: number)
	local P = WP.Palette
	-- Batente + soleira de pedra
	WP.Part({
		Name = "DoorThreshold",
		Size = Vector3.new(w + 0.9, 0.35, 1.0),
		CFrame = cf * CFrame.new(0, 0.175, 0.25),
		Color = P.Cobble,
		Material = Enum.Material.Cobblestone,
		Parent = parent,
	})
	WP.Part({
		Name = "DoorFrameL",
		Size = Vector3.new(0.38, h + 0.2, 0.55),
		CFrame = cf * CFrame.new(-w * 0.5 - 0.14, h * 0.5, 0.18),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	WP.Part({
		Name = "DoorFrameR",
		Size = Vector3.new(0.38, h + 0.2, 0.55),
		CFrame = cf * CFrame.new(w * 0.5 + 0.14, h * 0.5, 0.18),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	WP.Part({
		Name = "DoorLintel",
		Size = Vector3.new(w + 1.0, 0.45, 0.68),
		CFrame = cf * CFrame.new(0, h + 0.2, 0.22),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = parent,
	})
	-- Folha da porta + 2 travessas horizontais de ferro + maçaneta
	WP.Part({
		Name = "DoorLeaf",
		Size = Vector3.new(w, h, 0.26),
		CFrame = cf * CFrame.new(0, h * 0.5, 0.08),
		Color = Color3.fromRGB(108, 70, 44),
		Material = Enum.Material.WoodPlanks,
		Parent = parent,
	})
	for _, yRatio in ipairs({ 0.24, 0.74 }) do
		WP.Part({
			Name = "IronStrap",
			Size = Vector3.new(w * 0.72, 0.24, 0.12),
			CFrame = cf * CFrame.new(-w * 0.12, h * yRatio, 0.24),
			Color = P.Obsidian,
			Material = Enum.Material.Metal,
			CanCollide = false,
			Parent = parent,
		})
	end
	WP.Part({
		Name = "DoorKnob",
		Size = Vector3.new(0.28, 0.28, 0.28),
		CFrame = cf * CFrame.new(w * 0.34, h * 0.46, 0.32),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Ball,
		CanCollide = false,
		Parent = parent,
	})
end

-- Lanterna suspensa de ferro forjado com suporte em L, gaiola e luz quente
function DetailHelpers.BuildHangingLantern(parent: Instance, cf: CFrame, glowCol: Color3)
	local P = WP.Palette
	WP.Part({
		Name = "Bracket",
		Size = Vector3.new(0.22, 0.22, 1.5),
		CFrame = cf * CFrame.new(0, 0, 0.75),
		Color = P.Obsidian,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "Chain",
		Size = Vector3.new(0.14, 0.7, 0.14),
		CFrame = cf * CFrame.new(0, -0.45, 1.35),
		Color = P.Obsidian,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "Cap",
		Size = Vector3.new(1.05, 0.26, 1.05),
		CFrame = cf * CFrame.new(0, -0.9, 1.35),
		Color = P.Obsidian,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = parent,
	})
	local core = WP.Part({
		Name = "Core",
		Size = Vector3.new(0.68, 0.9, 0.68),
		CFrame = cf * CFrame.new(0, -1.45, 1.35),
		Color = glowCol,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "Bottom",
		Size = Vector3.new(0.9, 0.22, 0.9),
		CFrame = cf * CFrame.new(0, -1.96, 1.35),
		Color = P.Obsidian,
		Material = Enum.Material.Metal,
		CanCollide = false,
		Parent = parent,
	})
	WP.AddLight(core, glowCol, 22, 1.1)
end

-- Barril de madeira detalhado com 2 aros de ferro e tampo recuado
function DetailHelpers.BuildBarrel(parent: Instance, cf: CFrame, scale: number?)
	local P = WP.Palette
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "Barrel"
	m.Parent = parent
	WP.Part({
		Name = "Body",
		Size = Vector3.new(2.8, 2.3, 2.3) * s,
		CFrame = cf * CFrame.new(0, 1.4 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	for _, yOff in ipairs({ 0.65, 2.15 }) do
		WP.Part({
			Name = "Hoop",
			Size = Vector3.new(0.24, 2.44, 2.44) * s,
			CFrame = cf * CFrame.new(0, yOff * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
			Color = P.Obsidian,
			Material = Enum.Material.Metal,
			Shape = Enum.PartType.Cylinder,
			Parent = m,
		})
	end
	WP.Part({
		Name = "TopRim",
		Size = Vector3.new(0.18, 2.38, 2.38) * s,
		CFrame = cf * CFrame.new(0, 2.78 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
end

-- Caixote de madeira com molduras de canto e travessas diagonais
function DetailHelpers.BuildCrate(parent: Instance, cf: CFrame, size: number)
	local P = WP.Palette
	local m = Instance.new("Model")
	m.Name = "Crate"
	m.Parent = parent
	WP.Part({
		Name = "Core",
		Size = Vector3.new(size * 0.9, size * 0.9, size * 0.9),
		CFrame = cf * CFrame.new(0, size * 0.5, 0),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = m,
	})
	local r = size * 0.48
	local b = size * 0.14
	for _, sx in ipairs({ -r, r }) do
		for _, sz in ipairs({ -r, r }) do
			WP.Part({
				Name = "CornerPost",
				Size = Vector3.new(b, size, b),
				CFrame = cf * CFrame.new(sx, size * 0.5, sz),
				Color = P.WoodDark,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
	end
	for _, sy in ipairs({ b * 0.5, size - b * 0.5 }) do
		WP.Part({
			Name = "RailF",
			Size = Vector3.new(size, b, b),
			CFrame = cf * CFrame.new(0, sy, r),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WP.Part({
			Name = "RailB",
			Size = Vector3.new(size, b, b),
			CFrame = cf * CFrame.new(0, sy, -r),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WP.Part({
			Name = "RailL",
			Size = Vector3.new(b, b, size),
			CFrame = cf * CFrame.new(-r, sy, 0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WP.Part({
			Name = "RailR",
			Size = Vector3.new(b, b, size),
			CFrame = cf * CFrame.new(r, sy, 0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
	end
	WP.Part({
		Name = "DiagF",
		Size = Vector3.new(size * 1.1, b * 0.85, b * 0.6),
		CFrame = cf * CFrame.new(0, size * 0.5, r) * CFrame.Angles(0, 0, math.rad(45)),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		CanCollide = false,
		Parent = m,
	})
end

-- Frasco de poção detalhado: vidro translúcido + líquido brilhante interno + gargalo + rolha
function DetailHelpers.BuildPotionFlask(parent: Instance, cf: CFrame, liquidCol: Color3, scale: number?)
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "PotionFlask"
	m.Parent = parent
	local liquid = WP.Part({
		Name = "Liquid",
		Size = Vector3.new(1.05, 1.05, 1.05) * s,
		CFrame = cf * CFrame.new(0, 0.62 * s, 0),
		Color = liquidCol,
		Material = Enum.Material.Neon,
		Shape = Enum.PartType.Ball,
		CanCollide = false,
		Parent = m,
	})
	WP.Part({
		Name = "GlassBulb",
		Size = Vector3.new(1.28, 1.28, 1.28) * s,
		CFrame = cf * CFrame.new(0, 0.66 * s, 0),
		Color = Color3.fromRGB(220, 240, 255),
		Material = Enum.Material.Glass,
		Transparency = 0.55,
		Shape = Enum.PartType.Ball,
		CanCollide = false,
		Parent = m,
	})
	WP.Part({
		Name = "Neck",
		Size = Vector3.new(0.55, 0.42, 0.42) * s,
		CFrame = cf * CFrame.new(0, 1.42 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(220, 240, 255),
		Material = Enum.Material.Glass,
		Transparency = 0.45,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = m,
	})
	WP.Part({
		Name = "Lip",
		Size = Vector3.new(0.14, 0.56, 0.56) * s,
		CFrame = cf * CFrame.new(0, 1.66 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(235, 248, 255),
		Material = Enum.Material.Glass,
		Transparency = 0.35,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = m,
	})
	WP.Part({
		Name = "Cork",
		Size = Vector3.new(0.36, 0.34, 0.34) * s,
		CFrame = cf * CFrame.new(0, 1.82 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(168, 122, 74),
		Material = Enum.Material.Wood,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = m,
	})
	WP.AddLight(liquid, liquidCol, 10 * s, 0.75)
end

-- Estante de madeira detalhada repleta de livros coloridos
function DetailHelpers.BuildBookshelf(parent: Instance, cf: CFrame, w: number, h: number)
	local P = WP.Palette
	local m = Instance.new("Model")
	m.Name = "Bookshelf"
	m.Parent = parent
	WP.Part({
		Name = "Back",
		Size = Vector3.new(w, h, 0.25),
		CFrame = cf * CFrame.new(0, h * 0.5, -0.7),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "SideL",
		Size = Vector3.new(0.32, h, 1.6),
		CFrame = cf * CFrame.new(-w * 0.5 + 0.16, h * 0.5, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "SideR",
		Size = Vector3.new(0.32, h, 1.6),
		CFrame = cf * CFrame.new(w * 0.5 - 0.16, h * 0.5, 0),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "Top",
		Size = Vector3.new(w + 0.3, 0.36, 1.85),
		CFrame = cf * CFrame.new(0, h, 0.05),
		Color = P.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})

	local bookCols = {
		Color3.fromRGB(178, 52, 62),
		Color3.fromRGB(48, 108, 178),
		Color3.fromRGB(64, 148, 86),
		Color3.fromRGB(196, 154, 48),
		Color3.fromRGB(128, 66, 172),
	}
	for sIdx = 1, 3 do
		local sy = (sIdx - 1) * (h * 0.3) + 0.55
		WP.Part({
			Name = "Shelf_" .. tostring(sIdx),
			Size = Vector3.new(w - 0.4, 0.24, 1.5),
			CFrame = cf * CFrame.new(0, sy, 0),
			Color = P.WoodWarm,
			Material = Enum.Material.WoodPlanks,
			Parent = m,
		})
		local count = math.floor((w - 0.9) / 0.55)
		for b = 1, count do
			local bx = -w * 0.5 + 0.65 + (b - 1) * 0.52
			local bh = 1.05 + ((b + sIdx) % 3) * 0.22
			local col = bookCols[((b * 2 + sIdx) % #bookCols) + 1]
			WP.Part({
				Name = "Book",
				Size = Vector3.new(0.38, bh, 1.05),
				CFrame = cf
					* CFrame.new(bx, sy + 0.12 + bh * 0.5, 0.05)
					* CFrame.Angles(0, 0, math.rad(if b == count then -12 else 0)),
				Color = col,
				Material = Enum.Material.SmoothPlastic,
				CanCollide = false,
				Parent = m,
			})
		end
	end
end

-- Troféu / Cálice Dourado esculpido em múltiplas partes para Monumento dos Leaderboards
function DetailHelpers.BuildChaliceTrophy(parent: Instance, cf: CFrame, scale: number?)
	local P = WP.Palette
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "GoldenChalice"
	m.Parent = parent
	WP.Part({
		Name = "PedBase",
		Size = Vector3.new(3.6, 0.8, 3.6) * s,
		CFrame = cf * CFrame.new(0, 0.4 * s, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = m,
	})
	WP.Part({
		Name = "PedShaft",
		Size = Vector3.new(2.8, 2.4, 2.8) * s,
		CFrame = cf * CFrame.new(0, 2.0 * s, 0),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Parent = m,
	})
	WP.Part({
		Name = "PedTrim",
		Size = Vector3.new(3.2, 0.35, 3.2) * s,
		CFrame = cf * CFrame.new(0, 3.35 * s, 0),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Parent = m,
	})
	WP.Part({
		Name = "CupFoot",
		Size = Vector3.new(0.45, 2.2, 2.2) * s,
		CFrame = cf * CFrame.new(0, 3.75 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "CupStem",
		Size = Vector3.new(1.5, 0.65, 0.65) * s,
		CFrame = cf * CFrame.new(0, 4.7 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "CupBowl",
		Size = Vector3.new(1.9, 2.4, 2.4) * s,
		CFrame = cf * CFrame.new(0, 6.2 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	WP.Part({
		Name = "CupRim",
		Size = Vector3.new(0.32, 2.75, 2.75) * s,
		CFrame = cf * CFrame.new(0, 7.2 * s, 0) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonGold,
		Material = Enum.Material.Metal,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	for _, side in ipairs({ -1, 1 }) do
		WP.Part({
			Name = "Handle",
			Size = Vector3.new(0.35, 1.4, 0.35) * s,
			CFrame = cf * CFrame.new(side * 1.45 * s, 6.2 * s, 0) * CFrame.Angles(0, 0, math.rad(side * 15)),
			Color = P.NeonGold,
			Material = Enum.Material.Metal,
			CanCollide = false,
			Parent = m,
		})
	end
	local star = WP.Part({
		Name = "StarCrest",
		Size = Vector3.new(1.2, 1.2, 1.2) * s,
		CFrame = cf * CFrame.new(0, 8.6 * s, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		Color = P.NeonGold,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = m,
	})
	WP.AddLight(star, P.NeonGold, 16 * s, 1.0)
end

-- Ponte de tábuas individuais com vigas inferiores, postes e corrimão/cordas
function DetailHelpers.BuildPlankedBridge(parent: Instance, cf: CFrame, length: number, width: number, isRope: boolean)
	local P = WP.Palette
	local m = Instance.new("Model")
	m.Name = "PlankedBridge"
	m.Parent = parent

	-- 2 vigas longitudinais de sustentação por baixo
	for _, xSide in ipairs({ -width * 0.36, width * 0.36 }) do
		WP.Part({
			Name = "Stringer",
			Size = Vector3.new(0.75, 0.75, length),
			CFrame = cf * CFrame.new(xSide, -0.35, 0),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
	end
	-- Tábuas transversais individuais com micro-variação de tom
	local plankSpacing = 2.0
	local count = math.floor(length / plankSpacing)
	for i = 0, count - 1 do
		local z = -length * 0.5 + (i + 0.5) * (length / count)
		local col = if i % 2 == 0 then P.WoodWarm else Color3.fromRGB(124, 86, 56)
		WP.Part({
			Name = "Plank_" .. tostring(i),
			Size = Vector3.new(width, 0.42, 1.65),
			CFrame = cf * CFrame.new(0, 0.15, z),
			Color = col,
			Material = Enum.Material.WoodPlanks,
			Parent = m,
		})
	end
	-- Postes laterais + cordas ou corrimão de madeira
	local postCount = math.max(3, math.floor(length / 9) + 1)
	local railCol = if isRope then Color3.fromRGB(196, 168, 120) else P.WoodDark
	local railMat = if isRope then Enum.Material.Fabric else Enum.Material.Wood
	for _, xSide in ipairs({ -width * 0.48, width * 0.48 }) do
		WP.Part({
			Name = "RailTop",
			Size = Vector3.new(0.28, 0.28, length),
			CFrame = cf * CFrame.new(xSide, 2.8, 0),
			Color = railCol,
			Material = railMat,
			Parent = m,
		})
		WP.Part({
			Name = "RailMid",
			Size = Vector3.new(0.22, 0.22, length),
			CFrame = cf * CFrame.new(xSide, 1.65, 0),
			Color = railCol,
			Material = railMat,
			Parent = m,
		})
		for p = 0, postCount - 1 do
			local pz = -length * 0.46 + (p / (postCount - 1)) * (length * 0.92)
			WP.Part({
				Name = "Post",
				Size = Vector3.new(0.65, 3.2, 0.65),
				CFrame = cf * CFrame.new(xSide, 1.55, pz),
				Color = P.WoodDark,
				Material = Enum.Material.Wood,
				Parent = m,
			})
			WP.Part({
				Name = "PostCap",
				Size = Vector3.new(0.82, 0.24, 0.82),
				CFrame = cf * CFrame.new(xSide, 3.22, pz),
				Color = P.Obsidian,
				Material = Enum.Material.Metal,
				Parent = m,
			})
		end
	end
end

return DetailHelpers
