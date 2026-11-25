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

export type ZoneType = "RollZone" | "BattleZone"
export type ZoneChangeCallback = (player: Player, newZone: ZoneType, oldZone: ZoneType) -> ()

local HEARTBEAT_INTERVAL = 0.5
local PORTAL_EXIT_COOLDOWN = 3.0
local TAG_BATTLE = "BattleZone"
local TAG_BATTLE_SPAWN = "BattleZoneSpawn"
local TAG_ROLL_SPAWN = "RollZoneSpawn"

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

function ZoneService.Init()
	local remotes = RemotesRegistry.Get()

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
