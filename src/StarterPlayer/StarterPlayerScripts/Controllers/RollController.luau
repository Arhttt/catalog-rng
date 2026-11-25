--!strict
-- RollController.luau
-- Solicita giros ao servidor instantaneamente (a animação e ticks são conduzidos pelo RollAnimator)
-- e gerencia compras de poções + anúncios globais de itens lendários+.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))
local EconomyConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EconomyConfig"))
local Utility = ReplicatedStorage:WaitForChild("Utility")
local SoundManager = require(Utility:WaitForChild("SoundManager"))

export type RollAnnouncement = {
	PlayerName: string,
	ItemName: string,
	Rarity: string,
	RarityDisplay: string,
}

local isRequesting = false
local announceListeners: { (announcement: RollAnnouncement) -> () } = {}

local RollController = {}

function RollController.IsRolling(): boolean
	return isRequesting
end

function RollController.RequestRoll(machineId: EconomyConfig.MachineId): any
	if isRequesting then
		return { Success = false, Error = "Giro em andamento..." }
	end
	isRequesting = true

	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.RollRequest:InvokeServer(machineId)
	end)

	isRequesting = false

	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha de comunicação com o servidor." }
	end

	return result
end

function RollController.BuyPotion(potionId: string): any
	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.BuyPotion:InvokeServer(potionId)
	end)
	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha ao comprar poção." }
	end
	if result.Success then
		SoundManager.PlayUISound("LegendaryChime")
	end
	return result
end

function RollController.UsePotion(potionId: string): any
	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.UsePotion:InvokeServer(potionId)
	end)
	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha ao usar poção." }
	end
	if result.Success then
		SoundManager.PlayUISound("LegendaryChime")
	end
	return result
end

function RollController.UpgradeSkill(branchId: string): any
	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.UpgradeSkill:InvokeServer(branchId)
	end)
	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha ao evoluir habilidade." }
	end
	if result.Success then
		SoundManager.PlayUISound("LegendaryChime")
	end
	return result
end

function RollController.CraftImpossible(itemId: string): any
	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.CraftImpossible:InvokeServer(itemId)
	end)
	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha ao forjar item Impossível." }
	end
	if result.Success then
		SoundManager.PlayUISound("LegendaryChime")
	end
	return result
end

function RollController.BuyDiamondItem(shopId: string): any
	local remotes = RemotesRegistry.Get()
	local ok, result = pcall(function()
		return remotes.Roll.BuyDiamondItem:InvokeServer(shopId)
	end)
	if not ok or type(result) ~= "table" then
		return { Success = false, Error = "Falha na Loja de Diamantes." }
	end
	if result.Success then
		SoundManager.PlayUISound("LegendaryChime")
	end
	return result
end

function RollController.OnAnnouncement(callback: (announcement: RollAnnouncement) -> ())
	table.insert(announceListeners, callback)
end

function RollController.Init()
	local remotes = RemotesRegistry.Get()
	remotes.Roll.RollAnnounce.OnClientEvent:Connect(function(payload: unknown)
		if type(payload) ~= "table" then return end
		local data = payload :: RollAnnouncement
		SoundManager.PlayUISound("LegendaryChime")
		for _, cb in ipairs(announceListeners) do
			task.spawn(cb, data)
		end
	end)
end

return RollController
