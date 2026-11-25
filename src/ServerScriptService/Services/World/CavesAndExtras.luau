--!strict
-- CavesAndExtras.luau
-- 1) Gruta dos Cristais (entrada rochosa facetada, estalactites, cristais brilhantes e baú ornamental)
-- 2) Túnel da Mina (arco rochoso, escoras de madeira com mão-francesa, trilhos de vagoneta, lanternas, barris e minério)
-- 3) Ruínas Antigas esculpidas espalhadas para exploração.

local WP = require(script.Parent.WorldPrimitives)
local DH = require(script.Parent.DetailHelpers)
local Nature = require(script.Parent.NatureProps)

local CavesAndExtras = {}

function CavesAndExtras.BuildCaves(cavesFolder: Instance)
	local P = WP.Palette

	-- ── CAVERNA 1: Gruta dos Cristais (Norte em 20, 0, -168) ────────────────
	local c1CF = CFrame.new(20, 0, -168)
	local cave1 = Instance.new("Model")
	cave1.Name = "GrutaDosCristais"
	cave1.Parent = cavesFolder

	WP.Part({
		Name = "Roof",
		Size = Vector3.new(24, 5.5, 28),
		CFrame = c1CF * CFrame.new(0, 12.2, -12),
		Color = P.CliffBrown,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	WP.Part({
		Name = "WallL",
		Size = Vector3.new(5.5, 13, 28),
		CFrame = c1CF * CFrame.new(-9.5, 6.2, -12),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	WP.Part({
		Name = "WallR",
		Size = Vector3.new(5.5, 13, 28),
		CFrame = c1CF * CFrame.new(9.5, 6.2, -12),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	WP.Part({
		Name = "Back",
		Size = Vector3.new(24, 15, 4.5),
		CFrame = c1CF * CFrame.new(0, 7.2, -26),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	-- Arco de entrada rochoso natural + estalactites
	Nature.CreateRockCluster(cave1, (c1CF * CFrame.new(-10.5, 0, 2)).Position, 1.35)
	Nature.CreateRockCluster(cave1, (c1CF * CFrame.new(10.5, 0, 2)).Position, 1.35)
	WP.Wedge({
		Name = "ArchL",
		Size = Vector3.new(5.2, 4.8, 6.5),
		CFrame = c1CF * CFrame.new(-6.2, 9.2, 1.5) * CFrame.Angles(0, math.rad(90), math.rad(180)),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	WP.Wedge({
		Name = "ArchR",
		Size = Vector3.new(5.2, 4.8, 6.5),
		CFrame = c1CF * CFrame.new(6.2, 9.2, 1.5) * CFrame.Angles(0, math.rad(-90), math.rad(180)),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave1,
	})
	for _, st in ipairs({ Vector3.new(-3.2, 9.0, -7), Vector3.new(2.8, 8.8, -13), Vector3.new(-1.0, 9.1, -18) }) do
		WP.Wedge({
			Name = "Stalactite",
			Size = Vector3.new(1.4, 3.4, 1.4),
			CFrame = c1CF * CFrame.new(st) * CFrame.Angles(math.rad(180), 0, 0),
			Color = P.RockGrey,
			Material = Enum.Material.Slate,
			CanCollide = false,
			Parent = cave1,
		})
	end
	Nature.CreateCrystalCluster(cave1, (c1CF * CFrame.new(-5.5, 0, -14)).Position, P.NeonPurple, 1.05)
	Nature.CreateCrystalCluster(cave1, (c1CF * CFrame.new(5.5, 0, -18)).Position, P.NeonCyan, 1.15)
	-- Baú de tesouro ornamentado com faixas douradas e fechadura brilhante
	WP.Part({
		Name = "ChestBody",
		Size = Vector3.new(4.2, 2.2, 2.8),
		CFrame = c1CF * CFrame.new(0, 1.1, -22),
		Color = P.WoodDark,
		Material = Enum.Material.WoodPlanks,
		Parent = cave1,
	})
	WP.Part({
		Name = "ChestLid",
		Size = Vector3.new(4.4, 0.8, 3.0),
		CFrame = c1CF * CFrame.new(0, 2.5, -22),
		Color = P.WoodWarm,
		Material = Enum.Material.WoodPlanks,
		Parent = cave1,
	})
	for _, bx in ipairs({ -1.3, 1.3 }) do
		WP.Part({
			Name = "ChestBand",
			Size = Vector3.new(0.35, 3.0, 3.1),
			CFrame = c1CF * CFrame.new(bx, 1.5, -22),
			Color = P.NeonGold,
			Material = Enum.Material.Metal,
			Parent = cave1,
		})
	end
	WP.Part({
		Name = "ChestLock",
		Size = Vector3.new(0.75, 0.75, 0.35),
		CFrame = c1CF * CFrame.new(0, 2.1, -20.5),
		Color = P.NeonGold,
		Material = Enum.Material.Neon,
		Parent = cave1,
	})

	-- ── CAVERNA 2: Túnel da Mina (Oeste em -164, 0, 54) ─────────────────────
	local c2CF = CFrame.new(-164, 0, 54) * CFrame.Angles(0, math.rad(90), 0)
	local cave2 = Instance.new("Model")
	cave2.Name = "TunelDaMina"
	cave2.Parent = cavesFolder
	WP.Part({
		Name = "Roof",
		Size = Vector3.new(22, 5.5, 26),
		CFrame = c2CF * CFrame.new(0, 11.2, -12),
		Color = P.Basalt,
		Material = Enum.Material.Rock,
		Parent = cave2,
	})
	WP.Part({
		Name = "WallL",
		Size = Vector3.new(4.5, 11.5, 26),
		CFrame = c2CF * CFrame.new(-8.5, 5.6, -12),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave2,
	})
	WP.Part({
		Name = "WallR",
		Size = Vector3.new(4.5, 11.5, 26),
		CFrame = c2CF * CFrame.new(8.5, 5.6, -12),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Parent = cave2,
	})
	WP.Part({
		Name = "Back",
		Size = Vector3.new(22, 13, 4.5),
		CFrame = c2CF * CFrame.new(0, 6.2, -25),
		Color = P.Basalt,
		Material = Enum.Material.Rock,
		Parent = cave2,
	})
	Nature.CreateRockCluster(cave2, (c2CF * CFrame.new(-9.5, 0, 2)).Position, 1.25)
	Nature.CreateRockCluster(cave2, (c2CF * CFrame.new(9.5, 0, 2)).Position, 1.25)

	-- Escoramento de madeira com mãos-francesas + trilhos de ferro e dormentes
	for _, zOff in ipairs({ 1, -8, -17 }) do
		WP.Part({
			Name = "BeamTop",
			Size = Vector3.new(13.8, 1.0, 1.15),
			CFrame = c2CF * CFrame.new(0, 8.6, zOff),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = cave2,
		})
		WP.Part({
			Name = "BeamL",
			Size = Vector3.new(1.05, 8.6, 1.15),
			CFrame = c2CF * CFrame.new(-6.2, 4.3, zOff),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = cave2,
		})
		WP.Part({
			Name = "BeamR",
			Size = Vector3.new(1.05, 8.6, 1.15),
			CFrame = c2CF * CFrame.new(6.2, 4.3, zOff),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			Parent = cave2,
		})
		WP.Part({
			Name = "BraceL",
			Size = Vector3.new(0.6, 2.8, 0.7),
			CFrame = c2CF * CFrame.new(-5.0, 7.4, zOff) * CFrame.Angles(0, 0, math.rad(-42)),
			Color = P.WoodWarm,
			Material = Enum.Material.Wood,
			Parent = cave2,
		})
		WP.Part({
			Name = "BraceR",
			Size = Vector3.new(0.6, 2.8, 0.7),
			CFrame = c2CF * CFrame.new(5.0, 7.4, zOff) * CFrame.Angles(0, 0, math.rad(42)),
			Color = P.WoodWarm,
			Material = Enum.Material.Wood,
			Parent = cave2,
		})
	end
	-- Trilhos de vagoneta entrando na mina
	for _, rx in ipairs({ -1.6, 1.6 }) do
		WP.Part({
			Name = "Rail",
			Size = Vector3.new(0.28, 0.22, 28),
			CFrame = c2CF * CFrame.new(rx, 0.25, -8),
			Color = Color3.fromRGB(130, 136, 148),
			Material = Enum.Material.Metal,
			CanCollide = false,
			Parent = cave2,
		})
	end
	for t = 0, 11 do
		WP.Part({
			Name = "Sleeper",
			Size = Vector3.new(4.4, 0.18, 0.55),
			CFrame = c2CF * CFrame.new(0, 0.1, 4 - t * 2.2),
			Color = P.WoodDark,
			Material = Enum.Material.Wood,
			CanCollide = false,
			Parent = cave2,
		})
	end
	DH.BuildHangingLantern(cave2, c2CF * CFrame.new(-5.6, 7.2, -8) * CFrame.Angles(0, math.rad(90), 0), P.NeonGold)
	DH.BuildBarrel(cave2, c2CF * CFrame.new(7.4, 0, 4.2), 0.95)
	DH.BuildCrate(cave2, c2CF * CFrame.new(-7.4, 0, 4.6) * CFrame.Angles(0, math.rad(22), 0), 2.4)
	Nature.CreateCrystalCluster(cave2, (c2CF * CFrame.new(3.5, 0, -20)).Position, P.Lava, 1.05)
end

function CavesAndExtras.BuildTowerAndRuins(propsFolder: Instance)
	local P = WP.Palette
	for idx, rCF in ipairs({
		CFrame.new(-138, 0, -98) * CFrame.Angles(0, math.rad(32), 0),
		CFrame.new(124, 0, -126) * CFrame.Angles(0, math.rad(-28), 0),
		CFrame.new(-118, 0, 134) * CFrame.Angles(0, math.rad(64), 0),
	}) do
		local ruin = Instance.new("Model")
		ruin.Name = "AncientRuin_" .. tostring(idx)
		ruin.Parent = propsFolder
		WP.Part({
			Name = "FloorSlab",
			Size = Vector3.new(13, 0.5, 7),
			CFrame = rCF * CFrame.new(0, 0.25, 0),
			Color = P.Cobble,
			Material = Enum.Material.Cobblestone,
			Parent = ruin,
		})
		WP.Part({
			Name = "Plinth",
			Size = Vector3.new(4.2, 1.6, 4.2),
			CFrame = rCF * CFrame.new(-4.5, 1.0, 0),
			Color = P.RockGrey,
			Material = Enum.Material.Cobblestone,
			Parent = ruin,
		})
		for seg = 1, 4 do
			WP.Part({
				Name = "Block",
				Size = Vector3.new(3.0, 2.4, 3.0),
				CFrame = rCF
					* CFrame.new(-4.5 + math.sin(seg) * 0.14, 1.8 + seg * 2.2, 0)
					* CFrame.Angles(0, math.rad(seg * 6), 0),
				Color = if seg % 2 == 0 then P.StoneTrim else P.RockGrey,
				Material = Enum.Material.Cobblestone,
				Parent = ruin,
			})
		end
		WP.Part({
			Name = "TopCornice",
			Size = Vector3.new(4.0, 1.2, 4.0),
			CFrame = rCF * CFrame.new(-4.5, 11.4, 0),
			Color = P.StoneTrim,
			Material = Enum.Material.Slate,
			Parent = ruin,
		})
		WP.Part({
			Name = "ShortPillar",
			Size = Vector3.new(2.8, 6.4, 2.8),
			CFrame = rCF * CFrame.new(4.2, 3.4, 0),
			Color = P.RockGrey,
			Material = Enum.Material.Cobblestone,
			Parent = ruin,
		})
		WP.Part({
			Name = "FallenLintel",
			Size = Vector3.new(10.8, 1.5, 2.6),
			CFrame = rCF * CFrame.new(-0.2, 9.2, 0) * CFrame.Angles(0, 0, math.rad(-14)),
			Color = P.Cobble,
			Material = Enum.Material.Slate,
			Parent = ruin,
		})
	end
end

return CavesAndExtras
