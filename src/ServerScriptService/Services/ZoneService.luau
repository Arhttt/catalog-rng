--!strict
-- ZoneService.luau
-- Separa fisicamente a Zona de Girar (RollZone) da Arena PvP (BattleZone).
-- Valida entrada via Portal (posse de Gear obrigatória), gerencia cooldown de saída (3s) e notifica outros serviços.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local ProfileDataService = require(script.Parent.ProfileDataService)
local PvpConfig = require(ReplicatedStorage.Config.PvpConfig)

export type ZoneType = "RollZone" | "BattleZone"
export type ZoneChangeCallback = (player: Player, newZone: ZoneType, oldZone: ZoneType) -> ()

local HEARTBEAT_INTERVAL = 0.5
local PORTAL_EXIT_COOLDOWN = 3.0
local TAG_BATTLE = "BattleZone"
local TAG_BATTLE_SPAWN = "BattleZoneSpawn"
local TAG_ROLL_SPAWN = "RollZoneSpawn"
local ENABLE_LEGACY_ARENA_PAD = false
-- false: teleporte para a Arena antiga desligado (o PvP agora é opcional no próprio lobby).
local ARENA_LEGACY_ENABLED = PvpConfig.ARENA_LEGACY_ENABLED

local playerZones: { [Player]: ZoneType } = {}
local portalExitTimestamps: { [Player]: number } = {}
local zoneListeners: { ZoneChangeCallback } = {}

local ZoneService = {}

local function getRootPart(player: Player): BasePart?
	local character = player.Character
	if not character then return nil end
	local root = character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

local function isInsideTaggedParts(position: Vector3, tag: string): boolean
	for _, part in ipairs(CollectionService:GetTagged(tag)) do
		if not part:IsA("BasePart") then continue end
		-- Suporta cilindros rotacionados (ex: BattleArenaFloor cilíndrico no eixo horizontal XZ)
		if part:IsA("Part") and part.Shape == Enum.PartType.Cylinder then
			local dx = position.X - part.Position.X
			local dz = position.Z - part.Position.Z
			local dy = position.Y - part.Position.Y
			local radius = math.max(part.Size.Y, part.Size.Z) * 0.5 + 4
			if (dx * dx + dz * dz) <= (radius * radius) and dy >= -14 and dy <= 110 then return true end
		else
			local localPos = part.CFrame:PointToObjectSpace(position)
			local half = part.Size / 2
			if
				math.abs(localPos.X) <= half.X + 2
				and localPos.Y >= -half.Y - 10
				and localPos.Y <= half.Y + 110
				and math.abs(localPos.Z) <= half.Z + 2
			then
				return true
			end
		end
	end
	return false
end

local function detectZone(player: Player): ZoneType
	local root = getRootPart(player)
	if not root then return "RollZone" end
	if isInsideTaggedParts(root.Position, TAG_BATTLE) then return "BattleZone" end
	return "RollZone"
end

local function setPlayerZone(player: Player, newZone: ZoneType)
	local oldZone: ZoneType = playerZones[player] or "RollZone"
	if newZone == oldZone then return end

	playerZones[player] = newZone
	local remotes = RemotesRegistry.Get()
	remotes.Zone.ZoneChanged:FireClient(player, newZone)

	if oldZone == "BattleZone" and newZone == "RollZone" then
		local character = player.Character
		local humanoid = if character then character:FindFirstChildOfClass("Humanoid") else nil
		if humanoid and humanoid.Health > 0 then humanoid.Health = humanoid.MaxHealth end
	end

	for _, callback in ipairs(zoneListeners) do
		task.spawn(callback, player, newZone, oldZone)
	end
end

local function getSpawnCFrame(tag: string, fallback: CFrame): CFrame
	local tagged = CollectionService:GetTagged(tag)
	if #tagged > 0 then
		local chosen = tagged[math.random(1, #tagged)]
		if chosen:IsA("BasePart") then return chosen.CFrame + Vector3.new(0, 4, 0) end
	end
	return fallback
end

function ZoneService.TeleportToBattleZone(player: Player): (boolean, string?)
	if not ARENA_LEGACY_ENABLED then return false, "A Arena foi substituída pelo PvP no lobby (botão PvP)." end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false, "Dados ainda carregando." end
	if not inv.EquippedGearId or inv.Gears[inv.EquippedGearId] == nil then
		for gId in pairs(inv.Gears) do
			inv.EquippedGearId = gId
			ProfileDataService.NotifyClient(player)
			break
		end
	end
	if not inv.EquippedGearId or inv.Gears[inv.EquippedGearId] == nil then
		return false, "Você precisa obter e equipar uma Gear na Caixa de Gears antes de entrar na Arena!"
	end

	local root = getRootPart(player)
	if not root then return false, "Personagem indisponível." end

	local targetCF = getSpawnCFrame(TAG_BATTLE_SPAWN, CFrame.new(120, 8, 0))
	root.CFrame = targetCF
	setPlayerZone(player, "BattleZone")
	return true, nil
end

function ZoneService.TeleportToRollZone(player: Player): (boolean, string?)
	local now = os.clock()
	local lastExit = portalExitTimestamps[player] or 0
	if now - lastExit < PORTAL_EXIT_COOLDOWN then
		return false, "Aguarde alguns segundos para usar o portal novamente."
	end
	portalExitTimestamps[player] = now

	local root = getRootPart(player)
	if not root then return false, "Personagem indisponível." end

	local targetCF = getSpawnCFrame(TAG_ROLL_SPAWN, CFrame.new(0, 6, 0))
	root.CFrame = targetCF
	setPlayerZone(player, "RollZone")
	return true, nil
end

function ZoneService.RespawnInArenaEdge(player: Player)
	local root = getRootPart(player)
	if not root then return end
	root.CFrame = getSpawnCFrame(TAG_BATTLE_SPAWN, CFrame.new(120, 8, 0))
end

function ZoneService.OnZoneChanged(callback: ZoneChangeCallback)
	table.insert(zoneListeners, callback)
end

function ZoneService.IsInBattleZone(player: Player): boolean
	return playerZones[player] == "BattleZone"
end

function ZoneService.GetPlayerZone(player: Player): ZoneType
	return playerZones[player] or "RollZone"
end

local function setupArenaTeleportAreas(remotes: any)
	local touchCooldowns: { [Player]: number } = {}

	if not ARENA_LEGACY_ENABLED then return end

	local function bindTeleportPart(part: BasePart)
		part.Touched:Connect(function(hit: BasePart)
			local char = hit.Parent
			if not char then return end
			local player = Players:GetPlayerFromCharacter(char)
			if not player then return end
			if ZoneService.IsInBattleZone(player) then return end

			local now = os.clock()
			if touchCooldowns[player] and now - touchCooldowns[player] < 2.0 then return end
			touchCooldowns[player] = now

			local ok, err = ZoneService.TeleportToBattleZone(player)
			if not ok and err then remotes.Zone.ZoneChanged:FireClient(player, "RollZone", err) end
		end)
	end

	Players.PlayerRemoving:Connect(function(player: Player)
		touchCooldowns[player] = nil
	end)

	-- 1. Conecta o portal monumental já existente no mapa (pisar/encostar teleporta direto)
	local existingVortex = workspace:FindFirstChild("BattlePortalVortex", true)
	if existingVortex and existingVortex:IsA("BasePart") then bindTeleportPart(existingVortex) end

	-- 2. Cria uma área luminosa dedicada de teleporte para a Arena próxima ao Spawn do Lobby
	-- Pad vermelho do mapa antigo desativado (portal/pad serão refeitos no mapa novo).
	if not ENABLE_LEGACY_ARENA_PAD then return end
	if workspace:FindFirstChild("CatalogRNG_ArenaTeleportArea") then return end
	local spawnCF = getSpawnCFrame(TAG_ROLL_SPAWN, CFrame.new(0, 6, 0))
	local padBasePos = (spawnCF * CFrame.new(22, 0, -18)).Position
	local ray = workspace:Raycast(padBasePos + Vector3.new(0, 30, 0), Vector3.new(0, -80, 0))
	local groundY = if ray then ray.Position.Y else (spawnCF.Position.Y - 4)

	local folder = Instance.new("Model")
	folder.Name = "CatalogRNG_ArenaTeleportArea"

	local pad = Instance.new("Part")
	pad.Name = "ArenaTeleportPad"
	pad.Shape = Enum.PartType.Cylinder
	pad.Size = Vector3.new(0.6, 11, 11)
	pad.CFrame = CFrame.new(padBasePos.X, groundY + 0.3, padBasePos.Z) * CFrame.Angles(0, 0, math.rad(90))
	pad.Anchored = true
	pad.CanCollide = false
	pad.Material = Enum.Material.Neon
	pad.Color = Color3.fromRGB(255, 42, 68)
	pad.Transparency = 0.25
	pad.Parent = folder

	local inner = Instance.new("Part")
	inner.Name = "ArenaTeleportCore"
	inner.Shape = Enum.PartType.Cylinder
	inner.Size = Vector3.new(0.65, 8.2, 8.2)
	inner.CFrame = pad.CFrame
	inner.Anchored = true
	inner.CanCollide = false
	inner.Material = Enum.Material.SmoothPlastic
	inner.Color = Color3.fromRGB(28, 12, 20)
	inner.Parent = folder

	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(220, 68)
	bb.StudsOffset = Vector3.new(0, 5.2, 0)
	bb.AlwaysOnTop = true
	bb.MaxDistance = 90
	bb.Parent = pad

	local title = Instance.new("TextLabel")
	title.Size = UDim2.fromScale(1, 0.58)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.FredokaOne
	title.Text = "⚔️ ARENA PvP"
	title.TextColor3 = Color3.fromRGB(255, 82, 102)
	title.TextScaled = true
	local st1 = Instance.new("UIStroke")
	st1.Color = Color3.fromRGB(12, 6, 14)
	st1.Thickness = 2.6
	st1.Parent = title
	title.Parent = bb

	local sub = Instance.new("TextLabel")
	sub.Size = UDim2.fromScale(1, 0.42)
	sub.Position = UDim2.fromScale(0, 0.56)
	sub.BackgroundTransparency = 1
	sub.Font = Enum.Font.GothamBold
	sub.Text = "Pise aqui para entrar!"
	sub.TextColor3 = Color3.new(1, 1, 1)
	sub.TextScaled = true
	local st2 = Instance.new("UIStroke")
	st2.Color = Color3.fromRGB(12, 6, 14)
	st2.Thickness = 2.0
	st2.Parent = sub
	sub.Parent = bb

	folder.Parent = workspace
	bindTeleportPart(pad)
end

function ZoneService.Init()
	local remotes = RemotesRegistry.Get()
	task.defer(function()
		setupArenaTeleportAreas(remotes)
	end)

	remotes.Zone.RequestPortal.OnServerEvent:Connect(function(player: Player, destination: unknown)
		if type(destination) ~= "string" then return end
		if destination == "BattleZone" then
			local ok, err = ZoneService.TeleportToBattleZone(player)
			if not ok and err then remotes.Zone.ZoneChanged:FireClient(player, "RollZone", err) end
		elseif destination == "RollZone" then
			local ok, err = ZoneService.TeleportToRollZone(player)
			if not ok and err then remotes.Zone.ZoneChanged:FireClient(player, "BattleZone", err) end
		end
	end)

	Players.PlayerAdded:Connect(function(player: Player)
		playerZones[player] = "RollZone"
	end)

	Players.PlayerRemoving:Connect(function(player: Player)
		playerZones[player] = nil
		portalExitTimestamps[player] = nil
	end)

	for _, player in ipairs(Players:GetPlayers()) do
		playerZones[player] = "RollZone"
	end

	local accumulator = 0
	RunService.Heartbeat:Connect(function(dt: number)
		accumulator += dt
		if accumulator < HEARTBEAT_INTERVAL then return end
		accumulator = 0

		for _, player in ipairs(Players:GetPlayers()) do
			local detected: ZoneType = detectZone(player)
			local currentZone: ZoneType = playerZones[player] or "RollZone"
			if detected ~= currentZone then setPlayerZone(player, detected :: ZoneType) end
		end
	end)
end

return ZoneService
