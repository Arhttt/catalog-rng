--!strict
-- LobbyBuilder.luau
-- Orquestrador do arquipélago amplo e limpo do Catalog RNG (estilo ilha aberta com terraços):
-- Prado central espaçoso, pontos de interesse bem espalhados, zero poluição visual e BattleZone isolada.

local CollectionService = game:GetService("CollectionService")

local WP = require(script.Parent.WorldPrimitives)
local Nature = require(script.Parent.NatureProps)
local TerrainAndMountains = require(script.Parent.TerrainAndMountains)
local HubStructures = require(script.Parent.HubStructures)
local VillageStructures = require(script.Parent.VillageStructures)
local BiomesBuilder = require(script.Parent.BiomesBuilder)
local CavesAndExtras = require(script.Parent.CavesAndExtras)
local ArenaBuilder = require(script.Parent.ArenaBuilder)
local GachaCrateModels = require(script.Parent.GachaCrateModels)
local MapV2Lobby = require(script.Parent.MapV2Lobby)

local LobbyBuilder = {}

local function makeFolder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

function LobbyBuilder.Build()
	if #CollectionService:GetTagged("BattleZone") > 0 then
		GachaCrateModels.EnsureTemplates()
		return
	end

	-- Mapa oficial importado do Blender: o lobby procedural antigo não é mais gerado,
	-- só as estruturas de gameplay são posicionadas sobre o MapV2 (+ Arena PvP isolada).
	local mapV2 = workspace:FindFirstChild("MapV2")
	if mapV2 then
		MapV2Lobby.Build(mapV2)
		ArenaBuilder.Build(workspace)
		return
	end

	TerrainAndMountains.SetupLighting()

	local rollZone = makeFolder(workspace, "RollZone")
	local terrainFolder = makeFolder(rollZone, "Terrain")
	local mountainsFolder = makeFolder(rollZone, "Mountains")
	local waterFolder = makeFolder(rollZone, "Water")
	local hubFolder = makeFolder(rollZone, "Hub")
	local biomesFolder = makeFolder(rollZone, "Biomes")
	local cavesFolder = makeFolder(rollZone, "Caves")
	local propsFolder = makeFolder(rollZone, "Props")

	-- 1. Arquipélago amplo escalonado + Pico Sul + Lago & Cachoeira Leste
	TerrainAndMountains.BuildTerrain(terrainFolder, waterFolder)
	TerrainAndMountains.BuildMountainRing(mountainsFolder, propsFolder)
	TerrainAndMountains.BuildWaterAndBridge(waterFolder, propsFolder)

	-- 2. Hub espalhado com máximo detalhe arquitetônico no prado central
	HubStructures.BuildSpawnPlaza(hubFolder)
	HubStructures.BuildGachaAltar(hubFolder)
	HubStructures.BuildMirrorPavilion(hubFolder)
	VillageStructures.BuildPotionShopCottage(hubFolder)
	VillageStructures.BuildIndexPavilion(hubFolder)
	VillageStructures.BuildLeaderboardMonument(hubFolder)

	-- 3. Biomas periféricos + 2 Cavernas + Ruínas Antigas
	BiomesBuilder.BuildSnowBiome(biomesFolder)
	BiomesBuilder.BuildMushroomBiome(biomesFolder)
	BiomesBuilder.BuildVolcanoAndArenaPortal(biomesFolder)
	CavesAndExtras.BuildCaves(cavesFolder)
	CavesAndExtras.BuildTowerAndRuins(propsFolder)

	-- 4. Trilhas sutis de pedra conectando as 4 escadarias do Santuário de Spawn aos marcos (sem sobrepor degraus!)
	for _, p in ipairs({
		{ Vector3.new(0, 0, -21), Vector3.new(0, 0, -48), 8.5 },
		{ Vector3.new(-36, 0, 18), Vector3.new(-82, 0, 34), 6.5 },
		{ Vector3.new(-36, 0, 12), Vector3.new(-90, 0, -30), 6.5 },
		{ Vector3.new(35, 0, 26), Vector3.new(44, 0, 68), 6.5 },
		{ Vector3.new(66, 0, 102), Vector3.new(118, 0, 128), 7.0 },
		{ Vector3.new(-28, 0, -88), Vector3.new(-52, 0, -134), 6.5 },
		{ Vector3.new(28, 0, -88), Vector3.new(58, 0, -118), 6.5 },
		{ Vector3.new(0, 0, 82), Vector3.new(-10, 0, 114), 7.0 },
	}) do
		WP.CreateCobblePath(propsFolder, p[1] :: Vector3, p[2] :: Vector3, p[3] :: number)
	end

	-- Apenas 2 placas direcionais limpas e 6 lanternas pontuais
	WP.CreateSignpost(propsFolder, CFrame.new(36, 0, 12), {
		{ Text = "ARENA PvP →", AngleY = -38 },
		{ Text = "LAGO & BOSQUE →", AngleY = 12 },
	})
	WP.CreateSignpost(propsFolder, CFrame.new(-38, 0, 12), {
		{ Text = "← PROVADOR & POÇÕES", AngleY = 20 },
		{ Text = "← ILHA GLACIAL", AngleY = 48 },
	})
	for _, lPos in ipairs({
		Vector3.new(-18, 0, -44),
		Vector3.new(18, 0, -44),
		Vector3.new(-18, 0, 112),
		Vector3.new(-2, 0, 112),
		Vector3.new(-86, 0, 60),
		Vector3.new(112, 0, 124),
	}) do
		WP.CreateLanternPost(propsFolder, CFrame.new(lPos), WP.Palette.NeonGold)
	end

	-- 5. Moldura florestal sutil e natural nas bordas e terraços (prado central 100% livre + aberturas panorâmicas!)
	local canopyTrees = {
		-- Borda Oeste & terraços Oeste (emoldurando a costa sem bloquear o Provador ou a Loja de Poções)
		{ Vector3.new(-156, 0, -96), 1.12 },
		{ Vector3.new(-174, 0, -56), 1.02 },
		{ Vector3.new(-206, 8, -50), 1.18 },
		{ Vector3.new(-210, 8, -8), 1.05 },
		{ Vector3.new(-194, 4, 16), 0.96 },
		{ Vector3.new(-202, 4, 72), 1.15 },
		{ Vector3.new(-158, 0, 88), 1.04 },
		{ Vector3.new(-148, 0, 142), 1.18 },
		{ Vector3.new(-92, 0, 148), 1.02 },
		{ Vector3.new(-62, 0, 128), 0.92 },
		-- Borda Norte (emoldurando suavemente atrás dos Leaderboards, Gruta e Index com respiro para as ilhotas)
		{ Vector3.new(-102, 0, -172), 1.14 },
		{ Vector3.new(-74, 0, -182), 0.96 },
		{ Vector3.new(-22, 0, -186), 1.05 },
		{ Vector3.new(10, 5, -204), 1.12 },
		{ Vector3.new(48, 5, -196), 1.04 },
		{ Vector3.new(98, 0, -172), 1.16 },
		{ Vector3.new(134, 0, -148), 1.08 },
		{ Vector3.new(146, 0, -108), 0.96 },
		-- Terraços Leste & borda Sudeste (bosque volumoso em degraus mantendo vista aberta para o Lago e Vulcão)
		{ Vector3.new(186, 4, -92), 1.12 },
		{ Vector3.new(212, 8, -62), 1.18 },
		{ Vector3.new(216, 8, -16), 1.08 },
		{ Vector3.new(222, 13, 10), 1.15 },
		{ Vector3.new(218, 13, 44), 1.10 },
		{ Vector3.new(184, 0, 74), 1.04 },
		{ Vector3.new(146, 0, 86), 0.94 },
		{ Vector3.new(172, 0, -10), 0.92 },
	}
	for _, t in ipairs(canopyTrees) do
		Nature.CreateStylizedCanopyTree(propsFolder, t[1] :: Vector3, t[2] :: number)
	end

	-- 6. Ilha separada da Arena PvP (BattleZone) bem isolada em X = 900
	ArenaBuilder.Build(workspace)
end

return LobbyBuilder
