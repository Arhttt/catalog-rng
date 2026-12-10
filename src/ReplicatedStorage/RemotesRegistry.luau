--!strict
-- RemotesRegistry.luau
-- Centraliza a criação (Servidor) e descoberta tipada (Cliente) de todos os RemoteEvents e RemoteFunctions.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local WAIT_TIMEOUT = 15

export type RemotesMap = {
	Roll: {
		RollRequest: RemoteFunction,
		RollAnnounce: RemoteEvent,
		BuyPotion: RemoteFunction,
		UsePotion: RemoteFunction,
		UpgradeSkill: RemoteFunction,
		CraftImpossible: RemoteFunction,
		BuyDiamondItem: RemoteFunction,
	},
	Combat: {
		CombatAction: RemoteEvent,
		CombatSync: RemoteEvent,
		SelectGear: RemoteFunction,
		ToggleLobbyGear: RemoteFunction,
	},
	Cosmetic: {
		ApplySkin: RemoteEvent,
		SaveSkin: RemoteFunction,
		DeleteSkin: RemoteFunction,
		ClearSkin: RemoteEvent,
	},
	Data: {
		GetInventory: RemoteFunction,
		InventoryUpdated: RemoteEvent,
		RedeemCode: RemoteFunction,
	},
	Zone: {
		ZoneChanged: RemoteEvent,
		RequestPortal: RemoteEvent,
	},
	Pvp: {
		TogglePvp: RemoteFunction,
		PvpChanged: RemoteEvent,
	},
	Admin: {
		CheckAdmin: RemoteFunction,
		ExecuteCommand: RemoteFunction,
		AdminBroadcast: RemoteEvent,
		AdminStatusChanged: RemoteEvent,
	},
}

local SCHEMA: { [string]: { [string]: "RemoteEvent" | "RemoteFunction" } } = {
	Roll = {
		RollRequest = "RemoteFunction",
		RollAnnounce = "RemoteEvent",
		BuyPotion = "RemoteFunction",
		UsePotion = "RemoteFunction",
		UpgradeSkill = "RemoteFunction",
		CraftImpossible = "RemoteFunction",
		BuyDiamondItem = "RemoteFunction",
	},
	Combat = {
		CombatAction = "RemoteEvent",
		CombatSync = "RemoteEvent",
		SelectGear = "RemoteFunction",
		ToggleLobbyGear = "RemoteFunction",
	},
	Cosmetic = {
		ApplySkin = "RemoteEvent",
		SaveSkin = "RemoteFunction",
		DeleteSkin = "RemoteFunction",
		ClearSkin = "RemoteEvent",
	},
	Data = {
		GetInventory = "RemoteFunction",
		InventoryUpdated = "RemoteEvent",
		RedeemCode = "RemoteFunction",
	},
	Zone = {
		ZoneChanged = "RemoteEvent",
		RequestPortal = "RemoteEvent",
	},
	Pvp = {
		TogglePvp = "RemoteFunction",
		PvpChanged = "RemoteEvent",
	},
	Admin = {
		CheckAdmin = "RemoteFunction",
		ExecuteCommand = "RemoteFunction",
		AdminBroadcast = "RemoteEvent",
		AdminStatusChanged = "RemoteEvent",
	},
}

local cachedRemotes: RemotesMap? = nil

local function ensureFolder(parent: Instance, name: string): Folder
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA("Folder") then return existing end
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = parent
	return folder
end

local function ensureRemote(parent: Instance, name: string, className: "RemoteEvent" | "RemoteFunction"): Instance
	local existing = parent:FindFirstChild(name)
	if existing and existing.ClassName == className then return existing end
	local remote = Instance.new(className)
	remote.Name = name
	remote.Parent = parent
	return remote
end

local RemotesRegistry = {}

function RemotesRegistry.Get(): RemotesMap
	if cachedRemotes then return cachedRemotes end

	local built: { [string]: { [string]: Instance } } = {}

	if RunService:IsServer() then
		local root = ensureFolder(ReplicatedStorage, "Remotes")
		for groupName, entries in pairs(SCHEMA) do
			local groupFolder = ensureFolder(root, groupName)
			built[groupName] = {}
			for remoteName, className in pairs(entries) do
				local remoteClass: "RemoteEvent" | "RemoteFunction" = if className == "RemoteFunction"
					then "RemoteFunction"
					else "RemoteEvent"
				built[groupName][remoteName] = ensureRemote(groupFolder, remoteName, remoteClass)
			end
		end
	else
		local root = ReplicatedStorage:WaitForChild("Remotes", WAIT_TIMEOUT)
		assert(root ~= nil, "[RemotesRegistry] ReplicatedStorage.Remotes não replicou a tempo")
		for groupName, entries in pairs(SCHEMA) do
			local groupFolder = root:WaitForChild(groupName, WAIT_TIMEOUT)
			assert(groupFolder ~= nil, "[RemotesRegistry] Pasta de remotes ausente: " .. groupName)
			built[groupName] = {}
			for remoteName in pairs(entries) do
				local remote = groupFolder:WaitForChild(remoteName, WAIT_TIMEOUT)
				assert(remote ~= nil, "[RemotesRegistry] Remote ausente: " .. groupName .. "." .. remoteName)
				built[groupName][remoteName] = remote
			end
		end
	end

	local result = (built :: any) :: RemotesMap
	cachedRemotes = result
	return result
end

return RemotesRegistry
