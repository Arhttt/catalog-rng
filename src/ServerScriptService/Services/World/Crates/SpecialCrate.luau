--!strict
-- SpecialCrate.luau
-- Caixa Especial (Limiteds & Itens Caros R$):
-- Relicário Real Imperial em mármore obsidiana, veludo esmeralda profundo, filigrana em Ouro 24K,
-- 4 colunas ornamentadas nos cantos com cristais de esmeralda, tampa arqueada abobadada com cintas
-- douradas, brasão alado de Limiteds na frente, Coroa Domino Verde + Dominus reais.

local WP = require(script.Parent.Parent.WorldPrimitives)
local VFX = require(script.Parent.CrateVFX)

local SpecialCrate = {}

-- Coroa Domino Verde 3D detalhada com aro metálico dourado sutil
local function buildDominoCrown(parent: Instance, cf: CFrame, s: number)
	local domGreen = Color3.fromRGB(18, 152, 42)
	local pipBlack = Color3.fromRGB(14, 16, 20)
	local ringR = 1.2 * s
	for i = 0, 7 do
		local a = math.rad(i * 45)
		VFX.DetailPart(
			parent,
			"DominoRingSeg",
			Vector3.new(1.04 * s, 0.46 * s, 0.36 * s),
			cf * CFrame.Angles(0, a, 0) * CFrame.new(0, 0, ringR),
			domGreen,
			Enum.Material.SmoothPlastic
		)
	end
	for idx, deg in ipairs({ 0, 125, -125 }) do
		local dCF = cf * CFrame.Angles(0, math.rad(deg), 0) * CFrame.new(0, 1.15 * s, ringR)
		VFX.DetailPart(
			parent,
			"DominoTablet_" .. tostring(idx),
			Vector3.new(1.16 * s, 2.3 * s, 0.3 * s),
			dCF,
			domGreen,
			Enum.Material.SmoothPlastic
		)
		VFX.DetailPart(
			parent,
			"DominoBar",
			Vector3.new(0.9 * s, 0.1 * s, 0.08 * s),
			dCF * CFrame.new(0, 0.04 * s, 0.16 * s),
			pipBlack,
			Enum.Material.SmoothPlastic
		)
		for _, pOff in ipairs({ Vector2.new(-0.26, 0.28), Vector2.new(0, 0.56), Vector2.new(0.26, 0.84) }) do
			VFX.DetailPart(
				parent,
				"PipTop",
				Vector3.new(0.2 * s, 0.2 * s, 0.08 * s),
				dCF * CFrame.new(pOff.X * s, pOff.Y * s, 0.16 * s),
				pipBlack,
				Enum.Material.SmoothPlastic,
				Enum.PartType.Ball
			)
		end
		for _, px in ipairs({ -0.25, 0.25 }) do
			for _, py in ipairs({ -0.26, -0.56, -0.86 }) do
				VFX.DetailPart(
					parent,
					"PipBot",
					Vector3.new(0.2 * s, 0.2 * s, 0.08 * s),
					dCF * CFrame.new(px * s, py * s, 0.16 * s),
					pipBlack,
					Enum.Material.SmoothPlastic,
					Enum.PartType.Ball
				)
			end
		end
	end
end

function SpecialCrate.Build(parent: Instance, cf: CFrame, templateParent: Model?): Part
	local obsidian = Color3.fromRGB(18, 24, 24)
	local royalVelvet = Color3.fromRGB(14, 54, 34)
	local gold = Color3.fromRGB(242, 194, 58)
	local brightGold = Color3.fromRGB(255, 226, 112)
	local emerald = Color3.fromRGB(32, 234, 112)
	local darkGem = Color3.fromRGB(14, 148, 72)
	local y0 = 2.45

	local body = WP.Part({
		Name = "ChestBodyAnchor",
		Size = Vector3.new(4.4, 2.1, 3.4),
		CFrame = cf * CFrame.new(0, y0, 0),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Transparency = 1,
		Parent = parent,
	})

	-- 1. Plinto real escalonado em mármore obsidiana + friso dourado 24K
	WP.Part({
		Name = "CratePlinthBot",
		Size = Vector3.new(4.80, 0.26, 3.76),
		CFrame = cf * CFrame.new(0, y0 - 0.92, 0),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	VFX.DetailPart(
		parent,
		"CratePlinthGold",
		Vector3.new(4.64, 0.16, 3.60),
		cf * CFrame.new(0, y0 - 0.72, 0),
		gold,
		Enum.Material.Metal
	)
	WP.Part({
		Name = "CrateVelvetBed",
		Size = Vector3.new(3.86, 0.22, 2.86),
		CFrame = cf * CFrame.new(0, y0 - 0.34, 0),
		Color = royalVelvet,
		Material = Enum.Material.Fabric,
		Parent = parent,
	})

	-- 2. Corpo em mármore obsidiana com painéis embutidos de veludo esmeralda real
	WP.Part({
		Name = "CrateWallF",
		Size = Vector3.new(4.16, 1.54, 0.28),
		CFrame = cf * CFrame.new(0, y0 + 0.12, 1.48),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallB",
		Size = Vector3.new(4.16, 1.54, 0.28),
		CFrame = cf * CFrame.new(0, y0 + 0.12, -1.48),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallL",
		Size = Vector3.new(0.28, 1.54, 2.96),
		CFrame = cf * CFrame.new(-1.94, y0 + 0.12, 0),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallR",
		Size = Vector3.new(0.28, 1.54, 2.96),
		CFrame = cf * CFrame.new(1.94, y0 + 0.12, 0),
		Color = obsidian,
		Material = Enum.Material.Marble,
		Parent = parent,
	})

	-- Painéis de veludo esmeralda + molduras douradas nas laterais e na frente
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailPart(
			parent,
			"CrateSideVelvet",
			Vector3.new(0.08, 1.06, 2.18),
			cf * CFrame.new(sx * 2.09, y0 + 0.12, 0),
			royalVelvet,
			Enum.Material.Fabric
		)
		VFX.DetailPart(
			parent,
			"CrateSideGoldTop",
			Vector3.new(0.14, 0.12, 2.34),
			cf * CFrame.new(sx * 2.11, y0 + 0.66, 0),
			gold,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateSideGoldBot",
			Vector3.new(0.14, 0.12, 2.34),
			cf * CFrame.new(sx * 2.11, y0 - 0.42, 0),
			gold,
			Enum.Material.Metal
		)
		-- Gema de esmeralda lapidada com moldura dourada na lateral
		VFX.DetailPart(
			parent,
			"CrateSideGemFrame",
			Vector3.new(0.12, 0.56, 0.56),
			cf * CFrame.new(sx * 2.13, y0 + 0.12, 0) * CFrame.Angles(math.rad(45), 0, 0),
			brightGold,
			Enum.Material.Foil
		)
		VFX.DetailPart(
			parent,
			"CrateSideGem",
			Vector3.new(0.16, 0.34, 0.34),
			cf * CFrame.new(sx * 2.16, y0 + 0.12, 0) * CFrame.Angles(math.rad(45), 0, 0),
			emerald,
			Enum.Material.Neon
		)

		-- Filigranas douradas frontais + gemas menores
		VFX.DetailPart(
			parent,
			"CrateFrontVelvet",
			Vector3.new(0.96, 0.96, 0.08),
			cf * CFrame.new(sx * 1.28, y0 + 0.12, 1.62),
			royalVelvet,
			Enum.Material.Fabric
		)
		VFX.DetailPart(
			parent,
			"CrateFrontFiligreeTop",
			Vector3.new(1.06, 0.12, 0.12),
			cf * CFrame.new(sx * 1.28, y0 + 0.62, 1.63),
			gold,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateFrontFiligreeBot",
			Vector3.new(1.06, 0.12, 0.12),
			cf * CFrame.new(sx * 1.28, y0 - 0.38, 1.63),
			gold,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateFrontGem",
			Vector3.new(0.28, 0.28, 0.14),
			cf * CFrame.new(sx * 1.28, y0 + 0.12, 1.65) * CFrame.Angles(0, 0, math.rad(45)),
			emerald,
			Enum.Material.Neon
		)
	end

	-- 3. 4 Colunas ornamentadas douradas nos cantos com cristais de esmeralda nos capitéis
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			local cx, cz = sx * 2.12, sz * 1.60
			VFX.DetailPart(
				parent,
				"CrateGoldColBase",
				Vector3.new(0.56, 0.28, 0.56),
				cf * CFrame.new(cx, y0 - 0.64, cz),
				gold,
				Enum.Material.Metal
			)
			VFX.DetailPart(
				parent,
				"CrateGoldColShaft",
				Vector3.new(1.42, 0.38, 0.38),
				cf * CFrame.new(cx, y0 + 0.12, cz) * CFrame.Angles(0, 0, math.rad(90)),
				brightGold,
				Enum.Material.Foil,
				Enum.PartType.Cylinder
			)
			VFX.DetailPart(
				parent,
				"CrateGoldColCap",
				Vector3.new(0.56, 0.24, 0.56),
				cf * CFrame.new(cx, y0 + 0.86, cz),
				gold,
				Enum.Material.Metal
			)
			-- Cristal de esmeralda brilhando no canto inferior
			VFX.DetailPart(
				parent,
				"CrateCornerCrystal",
				Vector3.new(0.24, 0.42, 0.24),
				cf
					* CFrame.new(cx + sx * 0.22, y0 - 0.54, cz + sz * 0.22)
					* CFrame.Angles(math.rad(15 * sz), 0, math.rad(-15 * sx)),
				emerald,
				Enum.Material.Neon
			)
		end
	end

	-- 4. Borda superior dourada + LED esmeralda interno fino (sem bloco translúcido chapado!)
	VFX.DetailPart(
		parent,
		"CrateRimF",
		Vector3.new(4.56, 0.20, 0.32),
		cf * CFrame.new(0, y0 + 0.90, 1.58),
		gold,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimB",
		Vector3.new(4.56, 0.20, 0.32),
		cf * CFrame.new(0, y0 + 0.90, -1.58),
		gold,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimL",
		Vector3.new(0.32, 0.20, 3.48),
		cf * CFrame.new(-2.10, y0 + 0.90, 0),
		gold,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimR",
		Vector3.new(0.32, 0.20, 3.48),
		cf * CFrame.new(2.10, y0 + 0.90, 0),
		gold,
		Enum.Material.Metal
	)

	VFX.DetailPart(
		parent,
		"InteriorRimF",
		Vector3.new(3.62, 0.08, 0.06),
		cf * CFrame.new(0, y0 + 0.68, 1.33),
		emerald,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimB",
		Vector3.new(3.62, 0.08, 0.06),
		cf * CFrame.new(0, y0 + 0.68, -1.33),
		brightGold,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimL",
		Vector3.new(0.06, 0.08, 2.70),
		cf * CFrame.new(-1.79, y0 + 0.68, 0),
		emerald,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimR",
		Vector3.new(0.06, 0.08, 2.70),
		cf * CFrame.new(1.79, y0 + 0.68, 0),
		emerald,
		Enum.Material.Neon
	)

	-- 5. Núcleo esmeralda/ouro interno + VFX imperial reforçado
	local glowCore = WP.Part({
		Name = "InteriorGlowCore",
		Size = Vector3.new(3.52, 0.14, 2.52),
		CFrame = cf * CFrame.new(0, y0 + 0.12, 0),
		Color = emerald:Lerp(Color3.fromRGB(255, 255, 240), 0.52),
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	WP.AddLight(glowCore, emerald, 26, 1.85)
	VFX.AttachMapVFX(glowCore, { Main = emerald, Alt = brightGold, BeamHeight = 5.4, RateScale = 1.25 })

	-- 6. Brasão Imperial Alado de Limiteds na frente
	local crestCF = cf * CFrame.new(0, y0 + 0.12, 1.68)
	VFX.DetailPart(
		parent,
		"LimitedCrestBack",
		Vector3.new(1.24, 1.24, 0.14),
		crestCF * CFrame.Angles(0, 0, math.rad(45)),
		obsidian,
		Enum.Material.Marble
	)
	VFX.DetailPart(
		parent,
		"LimitedCrestGold",
		Vector3.new(1.06, 1.06, 0.18),
		crestCF * CFrame.new(0, 0, 0.03) * CFrame.Angles(0, 0, math.rad(45)),
		brightGold,
		Enum.Material.Foil
	)
	VFX.DetailPart(
		parent,
		"LimitedCrestGem",
		Vector3.new(0.68, 0.68, 0.22),
		crestCF * CFrame.new(0, 0, 0.06) * CFrame.Angles(0, 0, math.rad(45)),
		emerald,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"LimitedCrestCore",
		Vector3.new(0.30, 0.30, 0.26),
		crestCF * CFrame.new(0, 0, 0.08),
		darkGem,
		Enum.Material.Glass,
		nil,
		0.15
	)
	-- Asas douradas esculpidas flanqueando o brasão
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailWedge(
			parent,
			"LimitedWingUp",
			Vector3.new(0.10, 0.34, 0.66),
			crestCF * CFrame.new(sx * 0.88, 0.18, 0.02) * CFrame.Angles(0, math.rad(sx * 90), math.rad(sx * -12)),
			gold,
			Enum.Material.Metal
		)
		VFX.DetailWedge(
			parent,
			"LimitedWingLow",
			Vector3.new(0.10, 0.22, 0.48),
			crestCF * CFrame.new(sx * 0.78, -0.14, 0.02) * CFrame.Angles(0, math.rad(sx * 90), math.rad(sx * -168)),
			brightGold,
			Enum.Material.Foil
		)
	end

	-- 7. Tampa arqueada abobadada (baú real de tesouro em 5 facetas curvas + cintas douradas + esmeraldas)
	local hingeCF = cf * CFrame.new(0, y0 + 0.94, -1.66) * CFrame.Angles(math.rad(-48), 0, 0)
	local lidBase = hingeCF * CFrame.new(0, 0.14, 1.62)
	VFX.DetailPart(parent, "CrateLidRim", Vector3.new(4.62, 0.20, 3.54), lidBase, gold, Enum.Material.Metal)
	VFX.DetailPart(
		parent,
		"CrateLidVelvet",
		Vector3.new(3.84, 0.10, 2.74),
		lidBase * CFrame.new(0, -0.06, 0),
		royalVelvet,
		Enum.Material.Fabric
	)

	-- 5 facetas curvadas formando o teto abobadado do baú real
	local archSteps = {
		{ Z = -1.24, Y = 0.32, Pitch = -42 },
		{ Z = -0.66, Y = 0.68, Pitch = -20 },
		{ Z = 0.0, Y = 0.82, Pitch = 0 },
		{ Z = 0.66, Y = 0.68, Pitch = 20 },
		{ Z = 1.24, Y = 0.32, Pitch = 42 },
	}
	for idx, st in ipairs(archSteps) do
		local slatCF = lidBase * CFrame.new(0, st.Y, st.Z) * CFrame.Angles(math.rad(st.Pitch), 0, 0)
		VFX.DetailPart(
			parent,
			"CrateVaultSlat_" .. tostring(idx),
			Vector3.new(4.42, 0.20, 0.82),
			slatCF,
			obsidian,
			Enum.Material.Marble
		)
		-- 3 cintas de Ouro 24K acompanhando a curvatura da abóbada!
		for _, gx in ipairs({ -1.78, 0, 1.78 }) do
			VFX.DetailPart(
				parent,
				"CrateVaultBand",
				Vector3.new(0.28, 0.24, 0.86),
				slatCF * CFrame.new(gx, 0.03, 0),
				gold,
				Enum.Material.Metal
			)
		end
	end
	-- Fechamentos laterais da abóbada + gemas na crista
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailPart(
			parent,
			"CrateVaultCap",
			Vector3.new(0.22, 0.66, 2.72),
			lidBase * CFrame.new(sx * 2.16, 0.36, 0),
			obsidian,
			Enum.Material.Marble
		)
		VFX.DetailPart(
			parent,
			"CrateVaultNeonTrim",
			Vector3.new(0.08, 0.10, 3.36),
			lidBase * CFrame.new(sx * 2.32, 0.02, 0),
			emerald,
			Enum.Material.Neon
		)
		VFX.DetailPart(
			parent,
			"CrateGoldHinge",
			Vector3.new(0.58, 0.26, 0.26),
			cf * CFrame.new(sx * 1.42, y0 + 0.94, -1.70),
			brightGold,
			Enum.Material.Foil,
			Enum.PartType.Cylinder
		)
	end
	VFX.DetailPart(
		parent,
		"CrateVaultCrownGem",
		Vector3.new(0.36, 0.36, 0.36),
		lidBase * CFrame.new(0, 1.02, 0) * CFrame.Angles(math.rad(45), math.rad(45), 0),
		emerald,
		Enum.Material.Neon
	)

	-- 8. Coroa Domino Verde + Dominus Empyreus & Aureus reais virados para frente (+Z)
	buildDominoCrown(parent, cf * CFrame.new(0, 3.92, 0.30) * CFrame.Angles(math.rad(8), 0, 0), 0.52)
	if templateParent then
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(-1.02, 3.60, 0.45) * CFrame.Angles(math.rad(6), math.rad(198), math.rad(6)),
			21070012,
			0.64
		)
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(1.02, 3.60, 0.45) * CFrame.Angles(math.rad(6), math.rad(162), math.rad(-6)),
			138932314,
			0.64
		)
	end

	return body
end

return SpecialCrate
