--!strict
-- MapV2Lobby.luau
-- Lobby jogável sobre o mapa importado do Blender (workspace.MapV2), substituindo o mundo procedural antigo.
-- Reaproveita só as estruturas de gameplay do lobby procedural (Altar Gacha, Provador, Index) e as
-- reposiciona ao redor da Praça de Spawn do MapV2, mantendo os contratos: SpawnLocation "RollZoneSpawn",
-- PromptActions (OpenRoll_*, OpenCustomizer, OpenIndex, OpenShop, EnterBattleZone) e "BattlePortalVortex".

local CollectionService = game:GetService("CollectionService")

local WP = require(script.Parent.WorldPrimitives)
local TerrainAndMountains = require(script.Parent.TerrainAndMountains)
local HubStructures = require(script.Parent.HubStructures)
local VillageStructures = require(script.Parent.VillageStructures)
local GachaCrateModels = require(script.Parent.GachaCrateModels)

local MapV2Lobby = {}

-- Centro da Praça de Spawn do MapV2 (studs). O layout original (spawn em 0,0) é girado 180° ao redor dele
-- para que as estruturas fiquem viradas para o prado, de costas para a praia.
local SPAWN_XZ = Vector2.new(-1182, 46)
local LAYOUT_YAW = math.rad(180)
local PORTAL_XZ = Vector2.new(-1246, 40)
local GROUND_FOLDERS = { "Terrain", "Spawn", "Mountains" }
-- false: estruturas do mapa antigo (altar, espelho, índice, loja, portal) não são geradas em Play.
local LEGACY_STRUCTURES_ENABLED = false

local function makeFolder(parent: Instance, name: string): Instance
	local existing = parent:FindFirstChild(name)
	if existing then return existing end
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

local function groundParams(mapV2: Instance): RaycastParams
	local include = {}
	for _, name in ipairs(GROUND_FOLDERS) do
		local f = mapV2:FindFirstChild(name)
		if f then table.insert(include, f) end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = include
	return params
end

local function groundY(params: RaycastParams, x: number, z: number): number
	local hit = workspace:Raycast(Vector3.new(x, 400, z), Vector3.new(0, -800, 0), params)
	return if hit then hit.Position.Y else 12
end

-- Constrói uma estrutura do lobby antigo (feita em coordenadas absolutas ao redor da origem)
-- e a transporta para o MapV2 mantendo a disposição relativa ao spawn.
local function relocate(params: RaycastParams, parent: Instance, build: (Instance) -> ())
	local before: { [Instance]: boolean } = {}
	for _, c in ipairs(parent:GetChildren()) do
		before[c] = true
	end
	build(parent)
	local layout = CFrame.new(SPAWN_XZ.X, 0, SPAWN_XZ.Y) * CFrame.Angles(0, LAYOUT_YAW, 0)
	for _, c in ipairs(parent:GetChildren()) do
		if before[c] then continue end
		local pivot: CFrame = if c:IsA("PVInstance") then c:GetPivot() else CFrame.identity
		local target = layout * pivot
		local lift = groundY(params, target.Position.X, target.Position.Z)
		local final = CFrame.new(0, lift, 0) * layout
		if c:IsA("Model") then
			c:PivotTo(final * c:GetPivot())
		elseif c:IsA("BasePart") then
			c.CFrame = final * c.CFrame
		end
	end
end

local function buildSpawn(params: RaycastParams, hub: Instance)
	local top = groundY(params, SPAWN_XZ.X, SPAWN_XZ.Y)
	local spawnLoc = Instance.new("SpawnLocation")
	spawnLoc.Name = "RollZoneSpawnLocation"
	spawnLoc.Size = Vector3.new(10, 0.6, 10)
	spawnLoc.CFrame = CFrame.new(SPAWN_XZ.X, top + 0.35, SPAWN_XZ.Y)
	spawnLoc.Anchored = true
	spawnLoc.Transparency = 1
	spawnLoc.CanCollide = false
	spawnLoc.Neutral = true
	spawnLoc.Duration = 0
	spawnLoc.Parent = hub
	CollectionService:AddTag(spawnLoc, "RollZoneSpawn")
end

-- Loja de Poções: usa a casinha que já existe no MapV2 (Prop_PotionShop) e só adiciona o prompt.
local function bindPotionShop(mapV2: Instance, hub: Instance)
	local props = mapV2:FindFirstChild("Props")
	if not props then return end
	local minV, maxV = Vector3.one * math.huge, -Vector3.one * math.huge
	for _, p in ipairs(props:GetChildren()) do
		if p:IsA("BasePart") and string.find(p.Name, "Prop_PotionShop", 1, true) then
			minV = minV:Min(p.Position - p.Size / 2)
			maxV = maxV:Max(p.Position + p.Size / 2)
		end
	end
	if minV.X == math.huge then return end
	local anchor = WP.Part({
		Name = "PotionShopPromptAnchor",
		Size = Vector3.new(4, 4, 4),
		CFrame = CFrame.new((minV.X + maxV.X) / 2, minV.Y + 3, (minV.Z + maxV.Z) / 2),
		Color = WP.Palette.NeonPurple,
		Transparency = 1,
		CanCollide = false,
		Parent = hub,
	})
	WP.AttachSign(
		anchor,
		"LOJA DE POÇÕES",
		"Sorte extra para seus giros!",
		WP.Palette.NeonPurple,
		maxV.Y - minV.Y + 2
	)
	WP.AddPrompt(anchor, "Abrir Loja", "Poções de Sorte", "OpenShop")
	local prompt = anchor:FindFirstChildOfClass("ProximityPrompt")
	if prompt then prompt.MaxActivationDistance = 20 end
end

local function buildPortal(params: RaycastParams, parent: Instance)
	local P = WP.Palette
	local y = groundY(params, PORTAL_XZ.X, PORTAL_XZ.Y)
	-- Virado para a praça de spawn (+X)
	local cf = CFrame.new(PORTAL_XZ.X, y, PORTAL_XZ.Y) * CFrame.Angles(0, math.rad(-90), 0)
	local portal = Instance.new("Model")
	portal.Name = "ArenaPortal"
	for _, side in ipairs({ -1, 1 }) do
		WP.Part({
			Name = "PortalPillar",
			Size = Vector3.new(3, 20, 3),
			CFrame = cf * CFrame.new(side * 7.5, 10, 0),
			Color = P.Basalt,
			Material = Enum.Material.Slate,
			Parent = portal,
		})
	end
	WP.Part({
		Name = "PortalLintel",
		Size = Vector3.new(18, 3, 3.4),
		CFrame = cf * CFrame.new(0, 21.5, 0),
		Color = P.Basalt,
		Material = Enum.Material.Slate,
		Parent = portal,
	})
	WP.Part({
		Name = "PortalStep",
		Size = Vector3.new(18, 1, 8),
		CFrame = cf * CFrame.new(0, 0.5, 0),
		Color = P.StoneTrim,
		Material = Enum.Material.Slate,
		Parent = portal,
	})
	local vortex = WP.Part({
		Name = "BattlePortalVortex",
		Size = Vector3.new(11.4, 16.8, 1.4),
		CFrame = cf * CFrame.new(0, 9.4, 0),
		Color = P.NeonCrimson,
		Material = Enum.Material.Neon,
		Transparency = 0.24,
		CanCollide = false,
		Parent = portal,
	})
	WP.AddLight(vortex, P.NeonCrimson, 34, 1.5)
	WP.AttachSign(vortex, "PORTAL DA ARENA PvP", "Equipe uma Gear e entre no Combate Tático!", P.NeonCrimson, 13)
	WP.AddPrompt(vortex, "Entrar na Arena", "BattleZone PvP", "EnterBattleZone")
	portal.Parent = parent
end

function MapV2Lobby.Build(mapV2: Instance)
	TerrainAndMountains.SetupLighting()

	local params = groundParams(mapV2)
	local rollZone = makeFolder(workspace, "RollZone")
	local hub = makeFolder(rollZone, "Hub")
	local props = makeFolder(rollZone, "Props")

	local terrain = mapV2:FindFirstChild("Terrain")
	if terrain then
		for _, p in ipairs(terrain:GetChildren()) do
			CollectionService:AddTag(p, "RollZone")
		end
	end

	buildSpawn(params, hub)
	if LEGACY_STRUCTURES_ENABLED then
		relocate(params, hub, HubStructures.BuildGachaAltar)
		relocate(params, hub, HubStructures.BuildMirrorPavilion)
		relocate(params, hub, VillageStructures.BuildIndexPavilion)
		bindPotionShop(mapV2, hub)
		buildPortal(params, props)
	else
		-- Remove a casinha antiga da Loja de Poções que vem no MapV2.Props
		local mapProps = mapV2:FindFirstChild("Props")
		if mapProps then
			for _, p in ipairs(mapProps:GetChildren()) do
				if string.find(p.Name, "Prop_PotionShop", 1, true) then p:Destroy() end
			end
		end
	end
	GachaCrateModels.EnsureTemplates()
end

return MapV2Lobby
