--!strict
-- ArenaBuilder.luau
-- Constrói a ilha separada da BattleZone (Arena PvP) conectada apenas pelo Portal Monumental.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WP = require(script.Parent.WorldPrimitives)
local PvpConfig = require(ReplicatedStorage.Config.PvpConfig)

-- false: Arena antiga desligada (PvP opcional no lobby a substitui). Geometria antiga em
-- ServerStorage._Legacy_Backup/Arena_Antiga.
local ARENA_LEGACY_ENABLED = PvpConfig.ARENA_LEGACY_ENABLED

local ArenaBuilder = {}

function ArenaBuilder.Build(parent: Instance)
	if not ARENA_LEGACY_ENABLED then return end
	local P = WP.Palette
	local center = Vector3.new(900, 0, 0)
	local arena = Instance.new("Folder")
	arena.Name = "BattleZone_Arena"
	arena.Parent = parent

	-- Ilha circular elevada de pedra/obsidiana
	WP.Part({
		Name = "ArenaCliff",
		Size = Vector3.new(22, 120, 120),
		CFrame = CFrame.new(center + Vector3.new(0, -11, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.CliffDark,
		Material = Enum.Material.Rock,
		Shape = Enum.PartType.Cylinder,
		Parent = arena,
	})
	local floor = WP.Part({
		Name = "BattleArenaFloor",
		Size = Vector3.new(2.6, 124, 124),
		CFrame = CFrame.new(center) * CFrame.Angles(0, 0, math.rad(90)),
		Color = Color3.fromRGB(64, 60, 72),
		Material = Enum.Material.Cobblestone,
		Shape = Enum.PartType.Cylinder,
		Parent = arena,
	})
	CollectionService:AddTag(floor, "BattleZone")

	-- Anel central decorativo
	WP.Part({
		Name = "ArenaCenterRing",
		Size = Vector3.new(0.4, 38, 38),
		CFrame = CFrame.new(center + Vector3.new(0, 1.25, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Neon,
		Shape = Enum.PartType.Cylinder,
		CanCollide = false,
		Parent = arena,
	})
	WP.Part({
		Name = "ArenaInnerPlate",
		Size = Vector3.new(0.5, 35, 35),
		CFrame = CFrame.new(center + Vector3.new(0, 1.3, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		Color = P.Obsidian,
		Material = Enum.Material.Slate,
		Shape = Enum.PartType.Cylinder,
		Parent = arena,
	})

	local spawnPad = WP.Part({
		Name = "BattleArenaSpawn",
		Size = Vector3.new(10, 0.8, 10),
		CFrame = CFrame.new(center + Vector3.new(-40, 1.4, 0)),
		Color = P.NeonCrimson,
		Material = Enum.Material.Neon,
		Transparency = 0.45,
		CanCollide = false,
		Parent = arena,
	})
	CollectionService:AddTag(spawnPad, "BattleZoneSpawn")

	-- Pilares de cobertura tática com detalhe Neon
	for _, off in ipairs({
		Vector3.new(0, 6.5, -26),
		Vector3.new(0, 6.5, 26),
		Vector3.new(28, 6.5, 0),
		Vector3.new(-18, 6.5, -20),
		Vector3.new(-18, 6.5, 20),
	}) do
		WP.Part({
			Name = "ArenaPillar",
			Size = Vector3.new(5.5, 11.5, 5.5),
			CFrame = CFrame.new(center + off),
			Color = P.Obsidian,
			Material = Enum.Material.Slate,
			Parent = arena,
		})
		WP.Part({
			Name = "PillarTrim",
			Size = Vector3.new(5.8, 0.8, 5.8),
			CFrame = CFrame.new(center + off + Vector3.new(0, 3.5, 0)),
			Color = P.NeonCrimson,
			Material = Enum.Material.Neon,
			Parent = arena,
		})
	end

	-- Portal de saída de volta ao Lobby (RollZone)
	local exitCF = CFrame.new(center + Vector3.new(-52, 1.3, 0)) * CFrame.Angles(0, math.rad(90), 0)
	WP.Part({
		Name = "ExitPillarL",
		Size = Vector3.new(2.2, 13, 2.4),
		CFrame = exitCF * CFrame.new(-5, 6.5, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = arena,
	})
	WP.Part({
		Name = "ExitPillarR",
		Size = Vector3.new(2.2, 13, 2.4),
		CFrame = exitCF * CFrame.new(5, 6.5, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = arena,
	})
	WP.Part({
		Name = "ExitTop",
		Size = Vector3.new(13, 2.2, 2.8),
		CFrame = exitCF * CFrame.new(0, 13.5, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Cobblestone,
		Parent = arena,
	})
	local exitCore = WP.Part({
		Name = "ExitPortalCore",
		Size = Vector3.new(8.2, 12, 1.4),
		CFrame = exitCF * CFrame.new(0, 6.2, 0),
		Color = P.NeonCyan,
		Material = Enum.Material.Neon,
		Transparency = 0.22,
		CanCollide = false,
		Parent = arena,
	})
	WP.AddLight(exitCore, P.NeonCyan, 28, 1.4)
	WP.AttachSign(exitCore, "VOLTAR AO LOBBY", "Sair da Arena PvP", P.NeonCyan, 10)
	WP.AddPrompt(exitCore, "Sair da Arena", "RollZone Lobby", "ExitBattleZone")
end

return ArenaBuilder
