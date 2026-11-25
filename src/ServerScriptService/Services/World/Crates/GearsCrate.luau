--!strict
-- GearsCrate.luau
-- Caixa de Gears (Gears OG do Roblox):
-- Cofre Tático Blindado de Arsenal em aço DiamondPlate, nervuras reforçadas com rebites,
-- 2 células cilíndricas de plasma roxo em vidro nas laterais, alças de aço, fechos pesados,
-- pistões hidráulicos, emblema clássico Roblox em moldura octogonal aparafusada e Gears OG reais.

local WP = require(script.Parent.Parent.WorldPrimitives)
local VFX = require(script.Parent.CrateVFX)

local GearsCrate = {}

function GearsCrate.Build(parent: Instance, cf: CFrame, templateParent: Model?): Part
	local gunmetal = Color3.fromRGB(50, 54, 68)
	local darkSteel = Color3.fromRGB(24, 26, 36)
	local ironTrim = Color3.fromRGB(96, 104, 122)
	local silver = Color3.fromRGB(234, 238, 248)
	local purple = Color3.fromRGB(168, 66, 255)
	local magenta = Color3.fromRGB(232, 98, 255)
	local amber = Color3.fromRGB(255, 196, 56)
	local glassTint = Color3.fromRGB(210, 170, 255)
	local y0 = 2.45

	local body = WP.Part({
		Name = "ChestBodyAnchor",
		Size = Vector3.new(4.4, 2.1, 3.4),
		CFrame = cf * CFrame.new(0, y0, 0),
		Color = darkSteel,
		Material = Enum.Material.SmoothPlastic,
		Transparency = 1,
		Parent = parent,
	})

	-- 1. Base blindada pesada em DiamondPlate com chanfros de impacto e sapatas de aço
	WP.Part({
		Name = "CrateSkidBase",
		Size = Vector3.new(4.72, 0.28, 3.70),
		CFrame = cf * CFrame.new(0, y0 - 0.90, 0),
		Color = darkSteel,
		Material = Enum.Material.Metal,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateSkidPlate",
		Size = Vector3.new(4.46, 0.24, 3.44),
		CFrame = cf * CFrame.new(0, y0 - 0.68, 0),
		Color = gunmetal,
		Material = Enum.Material.DiamondPlate,
		Parent = parent,
	})
	VFX.DetailWedge(
		parent,
		"CrateFrontSkidWedge",
		Vector3.new(3.80, 0.26, 0.28),
		cf * CFrame.new(0, y0 - 0.90, 1.98) * CFrame.Angles(0, math.rad(180), 0),
		ironTrim,
		Enum.Material.Metal
	)

	-- 2. Casco blindado em DiamondPlate
	WP.Part({
		Name = "CrateWallF",
		Size = Vector3.new(4.24, 1.62, 0.30),
		CFrame = cf * CFrame.new(0, y0 + 0.10, 1.50),
		Color = gunmetal,
		Material = Enum.Material.DiamondPlate,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallB",
		Size = Vector3.new(4.24, 1.62, 0.30),
		CFrame = cf * CFrame.new(0, y0 + 0.10, -1.50),
		Color = gunmetal,
		Material = Enum.Material.DiamondPlate,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallL",
		Size = Vector3.new(0.30, 1.62, 3.00),
		CFrame = cf * CFrame.new(-1.98, y0 + 0.10, 0),
		Color = gunmetal,
		Material = Enum.Material.DiamondPlate,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallR",
		Size = Vector3.new(0.30, 1.62, 3.00),
		CFrame = cf * CFrame.new(1.98, y0 + 0.10, 0),
		Color = gunmetal,
		Material = Enum.Material.DiamondPlate,
		Parent = parent,
	})

	-- 3. Colunas blindadas nos 4 cantos com parafusos pesados e barras de reforço
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			local cx, cz = sx * 2.12, sz * 1.60
			VFX.DetailPart(
				parent,
				"CrateArmorCorner",
				Vector3.new(0.52, 2.02, 0.52),
				cf * CFrame.new(cx, y0 + 0.02, cz),
				darkSteel,
				Enum.Material.Metal
			)
			VFX.DetailPart(
				parent,
				"CrateArmorGuard",
				Vector3.new(0.58, 0.34, 0.58),
				cf * CFrame.new(cx, y0 - 0.64, cz),
				ironTrim,
				Enum.Material.Metal
			)
			VFX.DetailPart(
				parent,
				"CrateArmorCap",
				Vector3.new(0.58, 0.24, 0.58),
				cf * CFrame.new(cx, y0 + 0.86, cz),
				ironTrim,
				Enum.Material.Metal
			)
			for _, by in ipairs({ -0.30, 0.44 }) do
				VFX.DetailPart(
					parent,
					"CrateBolt",
					Vector3.new(0.14, 0.14, 0.14),
					cf * CFrame.new(cx + sx * 0.24, y0 + by, cz + sz * 0.24),
					silver,
					Enum.Material.Metal,
					Enum.PartType.Ball
				)
			end
		end
	end

	-- 4. Fechos táticos frontais, nervuras de reforço e luzes de status
	for _, sx in ipairs({ -1, 1 }) do
		-- Trava metálica vertical de cofre
		VFX.DetailPart(
			parent,
			"CrateLatchBase",
			Vector3.new(0.34, 1.12, 0.18),
			cf * CFrame.new(sx * 1.24, y0 + 0.14, 1.68),
			darkSteel,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateLatchClasp",
			Vector3.new(0.24, 0.52, 0.24),
			cf * CFrame.new(sx * 1.24, y0 + 0.44, 1.72),
			ironTrim,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateLatchLED",
			Vector3.new(0.18, 0.10, 0.10),
			cf * CFrame.new(sx * 1.24, y0 - 0.24, 1.74),
			amber,
			Enum.Material.Neon
		)
		-- Filete de energia roxo embutido na frente
		VFX.DetailPart(
			parent,
			"CrateFrontConduit",
			Vector3.new(0.56, 0.14, 0.10),
			cf * CFrame.new(sx * 1.68, y0 + 0.54, 1.66),
			purple,
			Enum.Material.Neon
		)

		-- Célula cilíndrica de plasma em vidro na lateral (esquerda e direita)
		local cellCF = cf * CFrame.new(sx * 2.30, y0 + 0.12, 0)
		VFX.DetailPart(parent, "CratePlasmaCore", Vector3.new(0.34, 0.34, 1.48), cellCF, magenta, Enum.Material.Neon)
		VFX.DetailPart(
			parent,
			"CratePlasmaGlass",
			Vector3.new(1.54, 0.54, 0.54),
			cellCF * CFrame.Angles(0, math.rad(90), 0),
			glassTint,
			Enum.Material.Glass,
			Enum.PartType.Cylinder,
			0.45
		)
		for _, cz in ipairs({ -0.82, 0.82 }) do
			VFX.DetailPart(
				parent,
				"CratePlasmaCap",
				Vector3.new(0.26, 0.68, 0.68),
				cellCF * CFrame.new(0, 0, cz) * CFrame.Angles(0, math.rad(90), 0),
				darkSteel,
				Enum.Material.Metal,
				Enum.PartType.Cylinder
			)
		end
		-- Barra protetora de aço sobre a célula de plasma
		VFX.DetailPart(
			parent,
			"CratePlasmaGuard",
			Vector3.new(0.10, 0.10, 1.76),
			cellCF * CFrame.new(sx * 0.30, 0, 0),
			ironTrim,
			Enum.Material.Metal
		)
	end

	-- 5. Moldura superior blindada + LED roxo interno embutido (sem bloco translúcido chapado!)
	VFX.DetailPart(
		parent,
		"CrateRimF",
		Vector3.new(4.62, 0.22, 0.34),
		cf * CFrame.new(0, y0 + 0.90, 1.60),
		darkSteel,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimB",
		Vector3.new(4.62, 0.22, 0.34),
		cf * CFrame.new(0, y0 + 0.90, -1.60),
		darkSteel,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimL",
		Vector3.new(0.34, 0.22, 3.52),
		cf * CFrame.new(-2.12, y0 + 0.90, 0),
		darkSteel,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimR",
		Vector3.new(0.34, 0.22, 3.52),
		cf * CFrame.new(2.12, y0 + 0.90, 0),
		darkSteel,
		Enum.Material.Metal
	)

	VFX.DetailPart(
		parent,
		"InteriorRimF",
		Vector3.new(3.64, 0.08, 0.06),
		cf * CFrame.new(0, y0 + 0.68, 1.34),
		purple,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimB",
		Vector3.new(3.64, 0.08, 0.06),
		cf * CFrame.new(0, y0 + 0.68, -1.34),
		magenta,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimL",
		Vector3.new(0.06, 0.08, 2.72),
		cf * CFrame.new(-1.80, y0 + 0.68, 0),
		purple,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimR",
		Vector3.new(0.06, 0.08, 2.72),
		cf * CFrame.new(1.80, y0 + 0.68, 0),
		purple,
		Enum.Material.Neon
	)

	-- 6. Núcleo de energia interno + VFX profissional
	local glowCore = WP.Part({
		Name = "InteriorGlowCore",
		Size = Vector3.new(3.54, 0.14, 2.54),
		CFrame = cf * CFrame.new(0, y0 + 0.12, 0),
		Color = purple:Lerp(Color3.fromRGB(255, 255, 255), 0.52),
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	WP.AddLight(glowCore, purple, 24, 1.75)
	VFX.AttachMapVFX(glowCore, { Main = purple, Alt = magenta, BeamHeight = 5.0 })

	-- 7. Emblema clássico Roblox 3D em moldura blindada aparafusada na frente
	local logoCF = cf * CFrame.new(0, y0 + 0.08, 1.68)
	VFX.DetailPart(parent, "RobloxPlateBack", Vector3.new(1.52, 1.38, 0.14), logoCF, darkSteel, Enum.Material.Metal)
	VFX.DetailPart(
		parent,
		"RobloxPlateTrim",
		Vector3.new(1.40, 1.26, 0.16),
		logoCF * CFrame.new(0, 0, 0.02),
		ironTrim,
		Enum.Material.DiamondPlate
	)
	VFX.DetailPart(
		parent,
		"RobloxLogoOut",
		Vector3.new(1.06, 1.06, 0.18),
		logoCF * CFrame.new(0, 0, 0.08) * CFrame.Angles(0, 0, math.rad(15)),
		silver,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"RobloxLogoHole",
		Vector3.new(0.36, 0.36, 0.22),
		logoCF * CFrame.new(0, 0, 0.10) * CFrame.Angles(0, 0, math.rad(15)),
		darkSteel,
		Enum.Material.Metal
	)
	for _, bx in ipairs({ -0.60, 0.60 }) do
		for _, by in ipairs({ -0.54, 0.54 }) do
			VFX.DetailPart(
				parent,
				"RobloxCornerLED",
				Vector3.new(0.10, 0.10, 0.10),
				logoCF * CFrame.new(bx, by, 0.10),
				purple,
				Enum.Material.Neon,
				Enum.PartType.Ball
			)
		end
	end

	-- 8. Tampa blindada multi-camadas com nervuras de aço + pistões hidráulicos pesados
	local hingeCF = cf * CFrame.new(0, y0 + 0.94, -1.66) * CFrame.Angles(math.rad(-46), 0, 0)
	local lidMid = hingeCF * CFrame.new(0, 0.30, 1.62)
	VFX.DetailPart(parent, "CrateLidMain", Vector3.new(4.52, 0.42, 3.44), lidMid, gunmetal, Enum.Material.DiamondPlate)
	VFX.DetailPart(
		parent,
		"CrateLidRim",
		Vector3.new(4.68, 0.22, 3.60),
		lidMid * CFrame.new(0, -0.16, 0),
		darkSteel,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateLidTopPlate",
		Vector3.new(3.84, 0.22, 2.58),
		lidMid * CFrame.new(0, 0.28, 0),
		darkSteel,
		Enum.Material.Metal
	)
	for _, rx in ipairs({ -1.35, 0, 1.35 }) do
		VFX.DetailPart(
			parent,
			"CrateLidRib",
			Vector3.new(0.28, 0.30, 3.36),
			lidMid * CFrame.new(rx, 0.28, 0),
			ironTrim,
			Enum.Material.Metal
		)
	end
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailPart(
			parent,
			"CrateLidNeonSide",
			Vector3.new(0.10, 0.12, 3.40),
			lidMid * CFrame.new(sx * 2.34, -0.12, 0),
			purple,
			Enum.Material.Neon
		)
		VFX.DetailPart(
			parent,
			"CrateLidInnerLED",
			Vector3.new(0.08, 0.08, 2.60),
			lidMid * CFrame.new(sx * 1.72, -0.24, 0),
			magenta,
			Enum.Material.Neon
		)
		-- Pistão hidráulico industrial
		VFX.DetailPart(
			parent,
			"CratePistonRod",
			Vector3.new(1.00, 0.12, 0.12),
			cf * CFrame.new(sx * 1.88, y0 + 1.40, -0.68) * CFrame.Angles(math.rad(-32), 0, math.rad(90)),
			silver,
			Enum.Material.Metal,
			Enum.PartType.Cylinder
		)
		VFX.DetailPart(
			parent,
			"CratePistonBody",
			Vector3.new(0.58, 0.20, 0.20),
			cf * CFrame.new(sx * 1.88, y0 + 1.12, -0.50) * CFrame.Angles(math.rad(-32), 0, math.rad(90)),
			darkSteel,
			Enum.Material.Metal,
			Enum.PartType.Cylinder
		)
		VFX.DetailPart(
			parent,
			"CrateHinge",
			Vector3.new(0.62, 0.28, 0.28),
			cf * CFrame.new(sx * 1.40, y0 + 0.94, -1.72),
			ironTrim,
			Enum.Material.Metal,
			Enum.PartType.Cylinder
		)
	end

	-- 9. Gears OG reais do Roblox (em pé, virados para frente +Z e encaixados dentro do baú)
	if templateParent then
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(-1.05, 3.55, 0.42) * CFrame.Angles(math.rad(10), math.rad(25), math.rad(12)),
			16688968,
			0.78
		)
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(-0.36, 3.88, 0.28) * CFrame.Angles(math.rad(-82), 0, math.rad(10)),
			125013769,
			0.66
		)
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(0.32, 3.94, 0.24) * CFrame.Angles(math.rad(-82), 0, math.rad(-10)),
			81154592,
			0.52
		)
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(1.00, 3.85, 0.34) * CFrame.Angles(math.rad(8), math.rad(165), math.rad(-14)),
			10468797,
			0.52
		)
	end

	return body
end

return GearsCrate
