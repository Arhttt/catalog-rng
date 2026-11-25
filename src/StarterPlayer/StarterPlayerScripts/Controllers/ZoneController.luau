--!strict
-- ZoneController.luau
-- Controla o estado local da zona (RollZone vs BattleZone) e solicitações de portal.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))

export type ZoneType = "RollZone" | "BattleZone"
export type ZoneListener = (newZone: ZoneType, notice: string?) -> ()

local currentZone: ZoneType = "RollZone"
local listeners: { ZoneListener } = {}

local ZoneController = {}

function ZoneController.IsInBattleZone(): boolean
	return currentZone == "BattleZone"
end

function ZoneController.GetZone(): ZoneType
	return currentZone
end

function ZoneController.OnZoneChanged(callback: ZoneListener)
	table.insert(listeners, callback)
end

function ZoneController.RequestEnterArena()
	local remotes = RemotesRegistry.Get()
	remotes.Zone.RequestPortal:FireServer("BattleZone")
end

function ZoneController.RequestExitArena()
	local remotes = RemotesRegistry.Get()
	remotes.Zone.RequestPortal:FireServer("RollZone")
end

function ZoneController.Init()
	local remotes = RemotesRegistry.Get()

	remotes.Zone.ZoneChanged.OnClientEvent:Connect(function(zoneName: unknown, notice: unknown)
		if zoneName ~= "RollZone" and zoneName ~= "BattleZone" then return end
		currentZone = zoneName :: ZoneType
		local message = if type(notice) == "string" then notice else nil

		for _, callback in ipairs(listeners) do
			task.spawn(callback, currentZone, message)
		end
	end)
end

return ZoneController
