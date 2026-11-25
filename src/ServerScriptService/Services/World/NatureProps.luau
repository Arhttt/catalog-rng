--!strict
-- NatureProps.luau
-- Vegetação e formações naturais de acabamento front-page:
-- • Pinheiros estilizados com 6 pétalas cônicas por camada (fiel à imagem de referência!)
-- • Árvores de tronco curvado em 3 segmentos + copa arredondada multicamada
-- • Penhascos/rochas facetadas usando WedgePart + CornerWedgePart (zero cubos!)
-- • Cogumelos gigantes bioluminescentes, cristais, tufos de grama e cogumelos pequenos.

local WP = require(script.Parent.WorldPrimitives)

local NatureProps = {}

-- Pinheiro estilizado com tronco levemente inclinado + 4 camadas cônicas de 6 faces cada (fiel à foto!)
function NatureProps.CreateLayeredPine(parent: Instance, pos: Vector3, scale: number?, snowy: boolean?)
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = if snowy then "SnowyPine" else "LayeredPine"
	m.Parent = parent

	local P = WP.Palette
	-- Raízes abertas + tronco segmentado
	WP.Part({
		Name = "Roots",
		Size = Vector3.new(2.8 * s, 1.3 * s, 2.8 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 0.65 * s, 0)) * CFrame.Angles(0, math.rad(28), 0),
		Color = Color3.fromRGB(92, 60, 44),
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "Trunk",
		Size = Vector3.new(1.5 * s, 8.8 * s, 1.5 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 4.4 * s, 0)),
		Color = Color3.fromRGB(108, 70, 50),
		Material = Enum.Material.Wood,
		Shape = Enum.PartType.Cylinder,
		Parent = m,
	})
	-- Corrige orientação do cilindro vertical
	local trunk = m:FindFirstChild("Trunk") :: BasePart
	trunk.Size = Vector3.new(8.8 * s, 1.7 * s, 1.7 * s)
	trunk.CFrame = CFrame.new(pos + Vector3.new(0, 4.4 * s, 0)) * CFrame.Angles(0, 0, math.rad(90))

	local colA = if snowy then Color3.fromRGB(58, 114, 90) else Color3.fromRGB(60, 134, 62)
	local colB = if snowy then Color3.fromRGB(76, 132, 108) else Color3.fromRGB(80, 158, 74)
	local tiers = {
		{ Y = 5.4, R = 5.2, H = 3.8, Spin = 0 },
		{ Y = 8.4, R = 4.2, H = 3.5, Spin = 30 },
		{ Y = 11.2, R = 3.1, H = 3.2, Spin = 15 },
		{ Y = 13.7, R = 2.0, H = 2.8, Spin = 45 },
	}
	for idx, tier in ipairs(tiers) do
		local c = if idx % 2 == 0 then colB else colA
		local y = pos.Y + tier.Y * s
		for k = 0, 5 do
			local ang = math.rad(tier.Spin + k * 60)
			local bladeCF = CFrame.new(pos.X, y, pos.Z)
				* CFrame.Angles(0, ang, 0)
				* CFrame.new(0, 0, -tier.R * 0.42 * s)
			WP.Wedge({
				Name = "Bough",
				Size = Vector3.new(tier.R * 0.88 * s, tier.H * s, tier.R * 0.88 * s),
				CFrame = bladeCF,
				Color = c,
				Material = Enum.Material.Grass,
				CanCollide = false,
				Parent = m,
			})
		end
		if snowy then
			WP.Part({
				Name = "SnowDust",
				Size = Vector3.new(0.45 * s, tier.R * 1.15 * s, tier.R * 1.15 * s),
				CFrame = CFrame.new(pos.X, y + tier.H * 0.25 * s, pos.Z) * CFrame.Angles(0, 0, math.rad(90)),
				Color = P.Snow,
				Material = Enum.Material.Snow,
				Shape = Enum.PartType.Cylinder,
				CanCollide = false,
				Parent = m,
			})
		end
	end
end

-- Árvore frondosa de tronco curvado em 3 segmentos (igual à árvore alta central da foto!)
function NatureProps.CreateCurvedTree(parent: Instance, pos: Vector3, scale: number?)
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "CurvedTree"
	m.Parent = parent

	local wood = Color3.fromRGB(108, 68, 52)
	WP.Part({
		Name = "Base",
		Size = Vector3.new(3.0 * s, 1.4 * s, 3.0 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 0.7 * s, 0)) * CFrame.Angles(0, math.rad(20), 0),
		Color = WP.Palette.WoodDark,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "Seg1",
		Size = Vector3.new(1.9 * s, 5.2 * s, 1.9 * s),
		CFrame = CFrame.new(pos + Vector3.new(0.3 * s, 3.0 * s, 0)) * CFrame.Angles(0, 0, math.rad(-8)),
		Color = wood,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "Seg2",
		Size = Vector3.new(1.6 * s, 5.2 * s, 1.6 * s),
		CFrame = CFrame.new(pos + Vector3.new(1.2 * s, 7.6 * s, 0.2 * s))
			* CFrame.Angles(math.rad(6), 0, math.rad(-14)),
		Color = wood,
		Material = Enum.Material.Wood,
		Parent = m,
	})
	WP.Part({
		Name = "Seg3",
		Size = Vector3.new(1.3 * s, 4.6 * s, 1.3 * s),
		CFrame = CFrame.new(pos + Vector3.new(1.6 * s, 11.8 * s, 0.4 * s)) * CFrame.Angles(0, 0, math.rad(8)),
		Color = wood,
		Material = Enum.Material.Wood,
		Parent = m,
	})

	local top = pos + Vector3.new(1.4 * s, 14.5 * s, 0.4 * s)
	local domes = {
		{ Off = Vector3.new(0, 0.5, 0), Size = Vector3.new(9.2, 6.2, 9.2), Col = Color3.fromRGB(72, 152, 64) },
		{ Off = Vector3.new(3.6, -1.0, 1.6), Size = Vector3.new(6.8, 5.0, 6.8), Col = Color3.fromRGB(94, 174, 72) },
		{ Off = Vector3.new(-3.4, -0.8, -1.8), Size = Vector3.new(6.6, 4.8, 6.6), Col = Color3.fromRGB(62, 138, 56) },
		{ Off = Vector3.new(0.4, 2.8, -0.6), Size = Vector3.new(5.8, 4.4, 5.8), Col = Color3.fromRGB(112, 190, 82) },
	}
	for _, d in ipairs(domes) do
		WP.Part({
			Name = "Foliage",
			Size = d.Size * s,
			CFrame = CFrame.new(top + d.Off * s),
			Color = d.Col,
			Material = Enum.Material.Grass,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
end

-- Penhasco / Rocha facetada com WedgeParts e CornerWedgeParts (sem parecer cubo!)
function NatureProps.CreateFacetedCrag(
	parent: Instance,
	cf: CFrame,
	width: number,
	height: number,
	depth: number,
	baseCol: Color3,
	capCol: Color3,
	capMat: Enum.Material?
)
	local m = Instance.new("Model")
	m.Name = "FacetedCrag"
	m.Parent = parent

	-- Núcleo sólido inclinado + 4 faces chanfradas em cunha
	WP.Part({
		Name = "Core",
		Size = Vector3.new(width * 0.72, height * 0.78, depth * 0.72),
		CFrame = cf * CFrame.new(0, height * 0.39, 0),
		Color = baseCol,
		Material = Enum.Material.Rock,
		Parent = m,
	})
	WP.Wedge({
		Name = "FaceF",
		Size = Vector3.new(width * 0.88, height * 0.95, depth * 0.52),
		CFrame = cf * CFrame.new(0, height * 0.47, depth * 0.28) * CFrame.Angles(0, math.rad(180), 0),
		Color = baseCol,
		Material = Enum.Material.Rock,
		Parent = m,
	})
	WP.Wedge({
		Name = "FaceB",
		Size = Vector3.new(width * 0.85, height * 0.90, depth * 0.50),
		CFrame = cf * CFrame.new(0, height * 0.45, -depth * 0.28),
		Color = baseCol:Lerp(Color3.new(0, 0, 0), 0.14),
		Material = Enum.Material.Rock,
		Parent = m,
	})
	WP.CornerWedge({
		Name = "CornerL",
		Size = Vector3.new(width * 0.48, height * 0.72, depth * 0.52),
		CFrame = cf * CFrame.new(-width * 0.38, height * 0.36, 0),
		Color = baseCol:Lerp(Color3.new(1, 1, 1), 0.06),
		Material = Enum.Material.Rock,
		Parent = m,
	})
	WP.CornerWedge({
		Name = "CornerR",
		Size = Vector3.new(width * 0.48, height * 0.68, depth * 0.52),
		CFrame = cf * CFrame.new(width * 0.38, height * 0.34, 0) * CFrame.Angles(0, math.rad(90), 0),
		Color = baseCol:Lerp(Color3.new(0, 0, 0), 0.1),
		Material = Enum.Material.Rock,
		Parent = m,
	})
	-- Pico angular no topo
	WP.Wedge({
		Name = "Summit",
		Size = Vector3.new(width * 0.56, height * 0.34, depth * 0.48),
		CFrame = cf * CFrame.new(0, height * 0.92, 0) * CFrame.Angles(0, math.rad(35), 0),
		Color = capCol,
		Material = capMat or Enum.Material.Slate,
		Parent = m,
	})
end

-- Aglomerado de rochas polidas/facetadas
function NatureProps.CreateRockCluster(parent: Instance, pos: Vector3, scale: number?, color: Color3?)
	local s = scale or 1.0
	local col = color or WP.Palette.RockGrey
	local m = Instance.new("Model")
	m.Name = "RockCluster"
	m.Parent = parent
	WP.Wedge({
		Name = "R1",
		Size = Vector3.new(4.2 * s, 2.8 * s, 3.8 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 1.3 * s, 0)) * CFrame.Angles(0, math.rad(22), 0),
		Color = col,
		Material = Enum.Material.Slate,
		Parent = m,
	})
	WP.CornerWedge({
		Name = "R2",
		Size = Vector3.new(3.0 * s, 2.2 * s, 3.0 * s),
		CFrame = CFrame.new(pos + Vector3.new(2.2 * s, 1.0 * s, 1.0 * s)) * CFrame.Angles(0, math.rad(-35), 0),
		Color = col:Lerp(Color3.new(0, 0, 0), 0.12),
		Material = Enum.Material.Rock,
		Parent = m,
	})
	WP.Part({
		Name = "R3",
		Size = Vector3.new(2.4 * s, 1.5 * s, 2.2 * s),
		CFrame = CFrame.new(pos + Vector3.new(-2.0 * s, 0.7 * s, 0.9 * s))
			* CFrame.Angles(math.rad(10), math.rad(40), 0),
		Color = col,
		Material = Enum.Material.Slate,
		Parent = m,
	})
end

-- Cogumelo gigante multi-parte com caule curvado, lamelas luminosas e pintas Neon
function NatureProps.CreateGiantMushroom(parent: Instance, pos: Vector3, capColor: Color3, scale: number?)
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "GiantMushroom"
	m.Parent = parent

	local stemCol = Color3.fromRGB(228, 222, 238)
	WP.Part({
		Name = "Stem1",
		Size = Vector3.new(2.3 * s, 3.6 * s, 2.3 * s),
		CFrame = CFrame.new(pos + Vector3.new(0, 1.8 * s, 0)) * CFrame.Angles(math.rad(7), 0, math.rad(-6)),
		Color = stemCol,
		Material = Enum.Material.SmoothPlastic,
		Parent = m,
	})
	WP.Part({
		Name = "Stem2",
		Size = Vector3.new(1.7 * s, 4.4 * s, 1.7 * s),
		CFrame = CFrame.new(pos + Vector3.new(-0.35 * s, 5.2 * s, 0.35 * s))
			* CFrame.Angles(math.rad(-8), 0, math.rad(7)),
		Color = stemCol,
		Material = Enum.Material.SmoothPlastic,
		Parent = m,
	})

	local capPos = pos + Vector3.new(-0.45 * s, 7.6 * s, 0.45 * s)
	local cap = WP.Part({
		Name = "Cap",
		Size = Vector3.new(8.2 * s, 3.6 * s, 8.2 * s),
		CFrame = CFrame.new(capPos),
		Color = capColor,
		Material = Enum.Material.SmoothPlastic,
		Shape = Enum.PartType.Ball,
		Parent = m,
	})
	WP.Part({
		Name = "Gills",
		Size = Vector3.new(0.5 * s, 6.8 * s, 6.8 * s),
		CFrame = CFrame.new(capPos + Vector3.new(0, -1.1 * s, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = capColor:Lerp(Color3.new(1, 1, 1), 0.45),
		Material = Enum.Material.Neon,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = m,
	})
	for i = 1, 6 do
		local a = math.rad(i * 60)
		WP.Part({
			Name = "Spot",
			Size = Vector3.new(1.15 * s, 0.55 * s, 1.15 * s),
			CFrame = CFrame.new(capPos + Vector3.new(math.cos(a) * 2.5 * s, 1.0 * s, math.sin(a) * 2.5 * s)),
			Color = Color3.fromRGB(228, 250, 255),
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
	WP.AddLight(cap, capColor, 26 * s, 1.25)
end

-- Aglomerado de Cristais Neon (gelo, caverna ou bosque)
function NatureProps.CreateCrystalCluster(parent: Instance, pos: Vector3, color: Color3, scale: number?)
	local s = scale or 1.0
	local m = Instance.new("Model")
	m.Name = "CrystalCluster"
	m.Parent = parent
	local shards = {
		{ Off = Vector3.new(0, 2.8, 0), Size = Vector3.new(1.4, 5.8, 1.4), Rot = Vector3.new(8, 15, -6) },
		{ Off = Vector3.new(1.3, 1.9, 0.6), Size = Vector3.new(1.0, 4.0, 1.0), Rot = Vector3.new(-16, 45, -20) },
		{ Off = Vector3.new(-1.1, 1.5, -0.5), Size = Vector3.new(0.9, 3.2, 0.9), Rot = Vector3.new(18, -30, 22) },
	}
	for idx, sh in ipairs(shards) do
		local p = WP.Part({
			Name = "Shard",
			Size = sh.Size * s,
			CFrame = CFrame.new(pos + sh.Off * s)
				* CFrame.Angles(math.rad(sh.Rot.X), math.rad(sh.Rot.Y), math.rad(sh.Rot.Z)),
			Color = color,
			Material = Enum.Material.Neon,
			Transparency = 0.14,
			Parent = m,
		})
		if idx == 1 then WP.AddLight(p, color, 22 * s, 1.2) end
	end
end

function NatureProps.CreateGrassTuft(parent: Instance, pos: Vector3)
	local m = Instance.new("Model")
	m.Name = "GrassTuft"
	m.Parent = parent
	for i = 1, 4 do
		local ang = math.rad(i * 90 + pos.X * 11)
		WP.Wedge({
			Name = "Blade",
			Size = Vector3.new(0.24, 1.7, 0.65),
			CFrame = CFrame.new(pos + Vector3.new(math.cos(ang) * 0.4, 0.85, math.sin(ang) * 0.4))
				* CFrame.Angles(math.rad(16), ang, 0),
			Color = WP.Palette.GrassLight,
			Material = Enum.Material.Grass,
			CanCollide = false,
			Parent = m,
		})
	end
end

function NatureProps.CreateSmallMushroomCluster(parent: Instance, pos: Vector3, capColor: Color3)
	local m = Instance.new("Model")
	m.Name = "SmallMushrooms"
	m.Parent = parent
	for i, off in ipairs({ Vector3.new(0, 0, 0), Vector3.new(1.1, 0, 0.6), Vector3.new(-0.9, 0, 0.7) }) do
		local s = if i == 1 then 1.0 elseif i == 2 then 0.72 else 0.56
		WP.Part({
			Name = "Stem",
			Size = Vector3.new(0.4 * s, 1.15 * s, 0.4 * s),
			CFrame = CFrame.new(pos + off + Vector3.new(0, 0.55 * s, 0)),
			Color = Color3.fromRGB(238, 234, 224),
			Material = Enum.Material.SmoothPlastic,
			CanCollide = false,
			Parent = m,
		})
		WP.Part({
			Name = "Cap",
			Size = Vector3.new(1.45 * s, 0.85 * s, 1.45 * s),
			CFrame = CFrame.new(pos + off + Vector3.new(0, 1.3 * s, 0)),
			Color = capColor,
			Material = Enum.Material.Neon,
			Shape = Enum.PartType.Ball,
			CanCollide = false,
			Parent = m,
		})
	end
end

-- Helper interno: gera nuvem de folhas voxel volumosa com micro-jitter anti-Z-fighting!
local function buildVoxelFoliageCloud(
	parent: Instance,
	originCF: CFrame,
	rx: number,
	ry: number,
	rz: number,
	shades: { Color3 },
	s: number,
	addVines: boolean,
	seed: number
)
	local v = 2.05 * s
	local j = ((seed % 7) - 3) * 0.025
	-- Camadas volumosas sobrepostas com micro-offset único por nuvem (ZERO Z-fighting entre copas!)
	WP.Part({
		Name = "LeafCore",
		Size = Vector3.new(rx * 1.65 + j, ry * 1.22 + j, rz * 1.65 - j) * s,
		CFrame = originCF * CFrame.new(j, j, -j),
		Color = shades[2],
		Material = Enum.Material.Grass,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "LeafUnder",
		Size = Vector3.new(rx * 1.38 - j, ry * 0.78 + j, rz * 1.38 + j) * s,
		CFrame = originCF * CFrame.new(-j, -ry * 0.46 * s + j, j),
		Color = shades[1],
		Material = Enum.Material.Grass,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "LeafCrown",
		Size = Vector3.new(rx * 1.25 + j, ry * 0.85 - j, rz * 1.25 + j) * s,
		CFrame = originCF * CFrame.new(j, ry * 0.62 * s - j, j),
		Color = shades[3],
		Material = Enum.Material.Grass,
		CanCollide = false,
		Parent = parent,
	})
	WP.Part({
		Name = "LeafTopTuft",
		Size = Vector3.new(rx * 0.75 - j, ry * 0.58 + j, rz * 0.75 - j) * s,
		CFrame = originCF * CFrame.new(0.2 * s, ry * 1.05 * s + j, -0.15 * s),
		Color = shades[4],
		Material = Enum.Material.Grass,
		CanCollide = false,
		Parent = parent,
	})

	-- 8 sub-blocos voxel periféricos para dar máximo volume e silhueta irregular
	local offsets = {
		{ rx * 0.82, 0.1, 0.22, shades[3] },
		{ -rx * 0.82, -0.1, -0.22, shades[2] },
		{ 0.22, 0.15, rz * 0.82, shades[3] },
		{ -0.22, -0.1, -rz * 0.82, shades[1] },
		{ rx * 0.54, ry * 0.58, -rz * 0.54, shades[4] },
		{ -rx * 0.54, ry * 0.64, rz * 0.50, shades[4] },
		{ rx * 0.58, -ry * 0.22, rz * 0.55, shades[1] },
		{ -rx * 0.58, -ry * 0.2, -rz * 0.55, shades[2] },
	}
	for idx, o in ipairs(offsets) do
		local bw = v * (1.35 + ((seed + idx) % 3) * 0.28)
		local bh = v * (1.05 + ((seed + idx * 2) % 2) * 0.32)
		WP.Part({
			Name = "LeafVoxel",
			Size = Vector3.new(bw, bh, bw),
			CFrame = originCF * CFrame.new((o[1] :: number) * s, (o[2] :: number) * s, (o[3] :: number) * s),
			Color = o[4] :: Color3,
			Material = Enum.Material.Grass,
			CanCollide = false,
			Parent = parent,
		})
	end

	-- Vinhas / folhas penduradas caindo abaixo das bordas
	if addVines then
		for k = 1, 4 do
			local ang = math.rad(seed * 47 + k * 88)
			local dist = (rx * 0.78) * s
			local vineH = (2.4 + ((seed + k) % 3) * 1.5) * s
			local vx = math.cos(ang) * dist
			local vz = math.sin(ang) * dist
			WP.Part({
				Name = "LeafVine",
				Size = Vector3.new(0.76 * s, vineH, 0.76 * s),
				CFrame = originCF * CFrame.new(vx, -ry * 0.52 * s - vineH * 0.5, vz),
				Color = if k % 2 == 0 then shades[1] else shades[2],
				Material = Enum.Material.Grass,
				CanCollide = false,
				Parent = parent,
			})
			WP.Part({
				Name = "VineTip",
				Size = Vector3.new(0.56 * s, 0.95 * s, 0.56 * s),
				CFrame = originCF * CFrame.new(vx + 0.18 * s, -ry * 0.52 * s - vineH - 0.32 * s, vz),
				Color = shades[3],
				Material = Enum.Material.Grass,
				CanCollide = false,
				Parent = parent,
			})
		end
	end
end

-- Árvore Voxel Escultural MONUMENTAL (2.35x, alta e super volumosa!)
function NatureProps.CreateStylizedCanopyTree(parent: Instance, pos: Vector3, scale: number?, style: ("Lush" | "Pale")?)
	local s = (scale or 1.0) * 2.35
	local m = Instance.new("Model")
	m.Name = if style == "Pale" then "PaleVoxelTree" else "VoxelTree"
	m.Parent = parent

	local seed = math.abs(math.floor(pos.X * 13 + pos.Z * 29))
	local archetype = (seed % 3) + 1 -- 1 = Carvalho Frondoso (Foto 2), 2 = Bonsai Inclinado (Foto 1), 3 = Tronco Bifurcado (Foto 1)
	local yaw = math.rad((seed * 53) % 360)
	local base = CFrame.new(pos) * CFrame.Angles(0, yaw, 0)

	local barkDark = if style == "Pale" then Color3.fromRGB(58, 52, 54) else Color3.fromRGB(68, 46, 32)
	local barkMid = if style == "Pale" then Color3.fromRGB(82, 72, 70) else Color3.fromRGB(92, 62, 42)
	local shades = if style == "Pale"
		then {
			Color3.fromRGB(98, 108, 120),
			Color3.fromRGB(134, 146, 158),
			Color3.fromRGB(168, 180, 192),
			Color3.fromRGB(206, 216, 226),
		}
		else {
			Color3.fromRGB(48, 102, 42),
			Color3.fromRGB(68, 134, 52),
			Color3.fromRGB(92, 162, 64),
			Color3.fromRGB(122, 188, 76),
		}

	-- 1. Raízes escalonadas espalhadas no chão (micro-offset rIdx para ZERO Z-fighting entre raízes!)
	for rIdx = 0, 3 do
		local rAng = math.rad(rIdx * 90 + (seed % 35))
		local dx, dz = math.cos(rAng), math.sin(rAng)
		local rMicro = rIdx * 0.04
		WP.Part({
			Name = "RootIn",
			Size = Vector3.new(2.0, 2.2 + rMicro, 2.0) * s,
			CFrame = base * CFrame.new(dx * 1.4 * s, (1.1 + rMicro * 0.5) * s, dz * 1.4 * s),
			Color = barkDark,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WP.Part({
			Name = "RootOut",
			Size = Vector3.new(1.5, 1.1 + rMicro, 1.5) * s,
			CFrame = base * CFrame.new(dx * 2.8 * s, (0.55 + rMicro * 0.5) * s, dz * 2.8 * s),
			Color = barkMid,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		if rIdx % 2 == 0 then
			WP.Part({
				Name = "RootTip",
				Size = Vector3.new(1.1, 0.55 + rMicro, 1.1) * s,
				CFrame = base * CFrame.new(dx * 3.9 * s, (0.275 + rMicro * 0.5) * s, dz * 3.9 * s),
				Color = barkDark,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
	end

	-- 2. Tronco voxel escalonado + galhos + nuvens de folhas por arquétipo
	if archetype == 2 then
		-- ARQUÉTIPO 2: Bonsai Inclinado com galhos em cascata e vinhas penduradas (Foto 1)
		local leanDir = 1.0
		for seg = 0, 6 do
			local y = (1.1 + seg * 1.75) * s
			local xOff = (seg * seg * 0.16) * leanDir * s
			local zOff = math.sin(seg * 0.6) * 0.45 * s
			local thick = math.max(1.3, 2.8 - seg * 0.22) * s
			WP.Part({
				Name = "TrunkSeg",
				Size = Vector3.new(thick, 2.0 * s, thick),
				CFrame = base * CFrame.new(xOff, y, zOff),
				Color = if seg % 2 == 0 then barkDark else barkMid,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
		-- Galhos principais saindo do tronco curvado
		WP.Part({
			Name = "BranchL",
			Size = Vector3.new(4.2, 1.2, 1.2) * s,
			CFrame = base * CFrame.new(0.2 * s, 9.2 * s, -0.4 * s),
			Color = barkMid,
			Material = Enum.Material.Wood,
			Parent = m,
		})
		WP.Part({
			Name = "BranchR",
			Size = Vector3.new(4.8, 1.2, 1.2) * s,
			CFrame = base * CFrame.new(6.8 * s, 10.6 * s, 0.8 * s),
			Color = barkMid,
			Material = Enum.Material.Wood,
			Parent = m,
		})

		local pads = {
			{ Vector3.new(5.2, 13.8, 0.2), 5.2, 2.6, 4.8 },
			{ Vector3.new(-2.4, 10.6, -1.2), 4.0, 2.0, 3.8 },
			{ Vector3.new(9.2, 11.4, 1.6), 4.4, 2.2, 4.2 },
			{ Vector3.new(3.8, 16.0, -1.4), 4.2, 2.2, 3.8 },
			{ Vector3.new(1.2, 12.2, 3.8), 3.6, 1.9, 3.4 },
		}
		for i, p in ipairs(pads) do
			buildVoxelFoliageCloud(
				m,
				base * CFrame.new((p[1] :: Vector3) * s),
				p[2] :: number,
				p[3] :: number,
				p[4] :: number,
				shades,
				s,
				true,
				seed + i * 7
			)
		end
	elseif archetype == 3 then
		-- ARQUÉTIPO 3: Tronco Bifurcado com 2 grandes copas assimétricas e vinhas (Foto 1)
		for seg = 0, 4 do
			local y = (1.1 + seg * 1.8) * s
			local thick = math.max(1.7, 2.9 - seg * 0.22) * s
			WP.Part({
				Name = "TrunkSeg",
				Size = Vector3.new(thick, 2.0 * s, thick),
				CFrame = base * CFrame.new(seg * 0.2 * s, y, 0),
				Color = if seg % 2 == 0 then barkDark else barkMid,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
		-- Bifurcação em Y com 2 galhos robustos
		for _, arm in ipairs({ { -2.4, 10.4, -1.2 }, { -4.4, 12.2, -2.0 }, { 2.8, 10.6, 1.4 }, { 4.8, 12.6, 2.2 } }) do
			WP.Part({
				Name = "ForkArm",
				Size = Vector3.new(1.6, 2.2, 1.6) * s,
				CFrame = base * CFrame.new((arm[1] :: number) * s, (arm[2] :: number) * s, (arm[3] :: number) * s),
				Color = barkMid,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
		local pads = {
			{ Vector3.new(-4.8, 14.0, -2.2), 5.0, 2.6, 4.8 },
			{ Vector3.new(5.0, 14.4, 2.2), 5.2, 2.8, 4.8 },
			{ Vector3.new(0.4, 16.4, -0.4), 5.4, 2.8, 5.0 },
			{ Vector3.new(-3.2, 10.8, 3.4), 3.8, 2.0, 3.6 },
			{ Vector3.new(3.6, 11.2, -3.4), 4.0, 2.0, 3.8 },
		}
		for i, p in ipairs(pads) do
			buildVoxelFoliageCloud(
				m,
				base * CFrame.new((p[1] :: Vector3) * s),
				p[2] :: number,
				p[3] :: number,
				p[4] :: number,
				shades,
				s,
				true,
				seed + i * 11
			)
		end
	else
		-- ARQUÉTIPO 1: Grande Carvalho Frondoso em Multi-Camadas Voxel (Foto 2!)
		for seg = 0, 5 do
			local y = (1.1 + seg * 1.85) * s
			local thick = math.max(1.7, 3.1 - seg * 0.24) * s
			WP.Part({
				Name = "TrunkSeg",
				Size = Vector3.new(thick, 2.1 * s, thick),
				CFrame = base * CFrame.new(math.sin(seg) * 0.25 * s, y, math.cos(seg) * 0.2 * s),
				Color = if seg % 2 == 0 then barkDark else barkMid,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
		-- 4 galhos curtos sustentando a copa densa
		for b = 0, 3 do
			local a = math.rad(b * 90 + 35)
			WP.Part({
				Name = "OakBranch",
				Size = Vector3.new(1.5, 1.5, 4.2) * s,
				CFrame = base
					* CFrame.new(math.cos(a) * 2.4 * s, 10.2 * s, math.sin(a) * 2.4 * s)
					* CFrame.Angles(0, -a + math.rad(90), 0),
				Color = barkMid,
				Material = Enum.Material.Wood,
				Parent = m,
			})
		end
		local pads = {
			{ Vector3.new(0, 15.8, 0), 6.2, 3.2, 6.2 },
			{ Vector3.new(-4.8, 12.2, 1.8), 5.0, 2.8, 4.8 },
			{ Vector3.new(5.0, 12.6, -1.6), 5.2, 2.8, 5.0 },
			{ Vector3.new(1.4, 12.4, 5.0), 4.8, 2.6, 4.6 },
			{ Vector3.new(-1.6, 12.8, -5.0), 4.8, 2.6, 4.6 },
			{ Vector3.new(-5.8, 8.8, -2.4), 4.0, 2.2, 3.8 },
			{ Vector3.new(0.6, 18.6, 0.4), 4.4, 2.4, 4.4 },
		}
		for i, p in ipairs(pads) do
			buildVoxelFoliageCloud(
				m,
				base * CFrame.new((p[1] :: Vector3) * s),
				p[2] :: number,
				p[3] :: number,
				p[4] :: number,
				shades,
				s,
				i >= 5,
				seed + i * 13
			)
		end
	end
end

return NatureProps
