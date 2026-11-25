--!strict
-- CosmeticsCrate.luau
-- Caixa de Cosméticos (New-Gen UGC):
-- Estojo de vitrine minimalista de luxo em grafite fosco, molduras finas em aço escovado escuro,
-- filete LED azul-safira ultrafino embutido, fecho geométrico discreto, interior em veludo escuro
-- e itens comuns reais do Catálogo (Pal Hair, Roblox Jacket e Red Roblox Cap).

local WP = require(script.Parent.Parent.WorldPrimitives)
local VFX = require(script.Parent.CrateVFX)

local CosmeticsCrate = {}

function CosmeticsCrate.Build(parent: Instance, cf: CFrame, templateParent: Model?): Part
	local matteDark = Color3.fromRGB(22, 25, 33)
	local brushedSlate = Color3.fromRGB(54, 62, 78)
	local satinSilver = Color3.fromRGB(132, 146, 170)
	local velvet = Color3.fromRGB(15, 18, 26)
	local sapphire = Color3.fromRGB(92, 182, 255)
	local iceWhite = Color3.fromRGB(212, 238, 255)
	local y0 = 2.45

	local body = WP.Part({
		Name = "ChestBodyAnchor",
		Size = Vector3.new(4.4, 2.1, 3.4),
		CFrame = cf * CFrame.new(0, y0, 0),
		Color = matteDark,
		Material = Enum.Material.SmoothPlastic,
		Transparency = 1,
		Parent = parent,
	})

	-- 1. Base monolítica limpa com recuo inferior flutuante (shadow gap minimalista)
	WP.Part({
		Name = "CrateBaseSub",
		Size = Vector3.new(4.06, 0.22, 3.06),
		CFrame = cf * CFrame.new(0, y0 - 0.94, 0),
		Color = velvet,
		Material = Enum.Material.Metal,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateBaseMain",
		Size = Vector3.new(4.44, 0.24, 3.44),
		CFrame = cf * CFrame.new(0, y0 - 0.72, 0),
		Color = brushedSlate,
		Material = Enum.Material.Metal,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateVelvetFloor",
		Size = Vector3.new(3.88, 0.20, 2.88),
		CFrame = cf * CFrame.new(0, y0 - 0.34, 0),
		Color = velvet,
		Material = Enum.Material.Fabric,
		Parent = parent,
	})

	-- 2. Corpo monolítico em grafite fosco com superfícies lisas e limpas
	WP.Part({
		Name = "CrateWallF",
		Size = Vector3.new(4.26, 1.56, 0.28),
		CFrame = cf * CFrame.new(0, y0 + 0.14, 1.52),
		Color = matteDark,
		Material = Enum.Material.SmoothPlastic,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallB",
		Size = Vector3.new(4.26, 1.56, 0.28),
		CFrame = cf * CFrame.new(0, y0 + 0.14, -1.52),
		Color = matteDark,
		Material = Enum.Material.SmoothPlastic,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallL",
		Size = Vector3.new(0.28, 1.56, 3.04),
		CFrame = cf * CFrame.new(-1.99, y0 + 0.14, 0),
		Color = matteDark,
		Material = Enum.Material.SmoothPlastic,
		Parent = parent,
	})
	WP.Part({
		Name = "CrateWallR",
		Size = Vector3.new(0.28, 1.56, 3.04),
		CFrame = cf * CFrame.new(1.99, y0 + 0.14, 0),
		Color = matteDark,
		Material = Enum.Material.SmoothPlastic,
		Parent = parent,
	})

	-- 3. Cantoneiras finas e discretas em aço escovado escuro
	for _, sx in ipairs({ -1, 1 }) do
		for _, sz in ipairs({ -1, 1 }) do
			VFX.DetailPart(
				parent,
				"CrateEdgeBevel",
				Vector3.new(0.22, 1.72, 0.22),
				cf * CFrame.new(sx * 2.09, y0 + 0.08, sz * 1.61),
				brushedSlate,
				Enum.Material.Metal
			)
		end
	end

	-- 4. Friso arquitetônico único e fino + filete LED azul-safira minimalista embutido na parte superior
	VFX.DetailPart(
		parent,
		"CrateFrontGroove",
		Vector3.new(3.96, 0.06, 0.06),
		cf * CFrame.new(0, y0 - 0.28, 1.66),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateFrontHairline",
		Vector3.new(3.72, 0.06, 0.06),
		cf * CFrame.new(0, y0 + 0.62, 1.66),
		sapphire,
		Enum.Material.Neon
	)
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailPart(
			parent,
			"CrateSideGroove",
			Vector3.new(0.06, 0.06, 2.76),
			cf * CFrame.new(sx * 2.13, y0 - 0.28, 0),
			brushedSlate,
			Enum.Material.Metal
		)
		VFX.DetailPart(
			parent,
			"CrateSideHairline",
			Vector3.new(0.06, 0.06, 2.52),
			cf * CFrame.new(sx * 2.13, y0 + 0.62, 0),
			sapphire,
			Enum.Material.Neon
		)
	end

	-- 5. Borda superior fina em metal escovado + LED interno sutil (sem bloco translúcido)
	VFX.DetailPart(
		parent,
		"CrateRimF",
		Vector3.new(4.42, 0.14, 0.26),
		cf * CFrame.new(0, y0 + 0.90, 1.56),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimB",
		Vector3.new(4.42, 0.14, 0.26),
		cf * CFrame.new(0, y0 + 0.90, -1.56),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimL",
		Vector3.new(0.26, 0.14, 3.38),
		cf * CFrame.new(-2.06, y0 + 0.90, 0),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateRimR",
		Vector3.new(0.26, 0.14, 3.38),
		cf * CFrame.new(2.06, y0 + 0.90, 0),
		brushedSlate,
		Enum.Material.Metal
	)

	VFX.DetailPart(
		parent,
		"InteriorRimF",
		Vector3.new(3.66, 0.05, 0.05),
		cf * CFrame.new(0, y0 + 0.72, 1.36),
		sapphire,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimB",
		Vector3.new(3.66, 0.05, 0.05),
		cf * CFrame.new(0, y0 + 0.72, -1.36),
		iceWhite,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimL",
		Vector3.new(0.05, 0.05, 2.74),
		cf * CFrame.new(-1.82, y0 + 0.72, 0),
		sapphire,
		Enum.Material.Neon
	)
	VFX.DetailPart(
		parent,
		"InteriorRimR",
		Vector3.new(0.05, 0.05, 2.74),
		cf * CFrame.new(1.82, y0 + 0.72, 0),
		sapphire,
		Enum.Material.Neon
	)

	-- 6. Bandeja luminosa interna suave em azul-gelo + VFX elegante
	local glowCore = WP.Part({
		Name = "InteriorGlowCore",
		Size = Vector3.new(3.54, 0.12, 2.54),
		CFrame = cf * CFrame.new(0, y0 + 0.10, 0),
		Color = sapphire:Lerp(iceWhite, 0.65),
		Material = Enum.Material.Neon,
		CanCollide = false,
		Parent = parent,
	})
	WP.AddLight(glowCore, sapphire, 22, 1.55)
	VFX.AttachMapVFX(glowCore, { Main = sapphire, Alt = iceWhite, BeamHeight = 4.6, RateScale = 0.9 })

	-- 7. Fecho geométrico minimalista central (losango metálico fino + núcleo safira discreto)
	local claspCF = cf * CFrame.new(0, y0 + 0.10, 1.67)
	VFX.DetailPart(
		parent,
		"UGCBadgeBase",
		Vector3.new(0.86, 0.86, 0.10),
		claspCF * CFrame.Angles(0, 0, math.rad(45)),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"UGCBadgeFace",
		Vector3.new(0.70, 0.70, 0.12),
		claspCF * CFrame.new(0, 0, 0.02) * CFrame.Angles(0, 0, math.rad(45)),
		matteDark,
		Enum.Material.SmoothPlastic
	)
	VFX.DetailPart(
		parent,
		"UGCBadgeCore",
		Vector3.new(0.28, 0.28, 0.15),
		claspCF * CFrame.new(0, 0, 0.04) * CFrame.Angles(0, 0, math.rad(45)),
		sapphire,
		Enum.Material.Neon
	)

	-- 8. Tampa fina minimalista em grafite fosco com forro em veludo escuro e hastes sutis
	local hingeCF = cf * CFrame.new(0, y0 + 0.92, -1.62) * CFrame.Angles(math.rad(-48), 0, 0)
	local lidMid = hingeCF * CFrame.new(0, 0.18, 1.58)
	VFX.DetailPart(
		parent,
		"CrateLidShell",
		Vector3.new(4.36, 0.26, 3.32),
		lidMid,
		matteDark,
		Enum.Material.SmoothPlastic
	)
	VFX.DetailPart(
		parent,
		"CrateLidBorder",
		Vector3.new(4.44, 0.12, 3.40),
		lidMid * CFrame.new(0, -0.09, 0),
		brushedSlate,
		Enum.Material.Metal
	)
	VFX.DetailPart(
		parent,
		"CrateLidVelvet",
		Vector3.new(3.76, 0.08, 2.66),
		lidMid * CFrame.new(0, -0.14, 0),
		velvet,
		Enum.Material.Fabric
	)
	for _, sx in ipairs({ -1, 1 }) do
		VFX.DetailPart(
			parent,
			"CrateLidLine",
			Vector3.new(0.05, 0.06, 3.24),
			lidMid * CFrame.new(sx * 2.22, -0.08, 0),
			sapphire,
			Enum.Material.Neon
		)
		VFX.DetailPart(
			parent,
			"CrateStrut",
			Vector3.new(0.92, 0.07, 0.07),
			cf * CFrame.new(sx * 1.86, y0 + 1.36, -0.68) * CFrame.Angles(math.rad(-32), 0, math.rad(90)),
			satinSilver,
			Enum.Material.Metal,
			Enum.PartType.Cylinder
		)
		VFX.DetailPart(
			parent,
			"CrateHinge",
			Vector3.new(0.42, 0.16, 0.16),
			cf * CFrame.new(sx * 1.38, y0 + 0.92, -1.66),
			brushedSlate,
			Enum.Material.Metal,
			Enum.PartType.Cylinder
		)
	end

	-- 9. Itens comuns reais do Catálogo: Pal Hair, Roblox Jacket e Red Roblox Cap (virados para frente +Z)
	if templateParent then
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(-1.02, 3.68, 0.40) * CFrame.Angles(math.rad(8), math.rad(196), math.rad(8)),
			63690008,
			0.96
		)
		VFX.SpawnShirtPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(0.0, 3.62, 0.34) * CFrame.Angles(math.rad(6), math.rad(180), 0),
			607785314,
			0.52
		)
		VFX.SpawnCatalogPropAsync(
			parent,
			templateParent,
			cf,
			CFrame.new(1.04, 3.62, 0.44) * CFrame.Angles(math.rad(10), math.rad(162), math.rad(-8)),
			48474313,
			0.96
		)
	end

	return body
end

return CosmeticsCrate
