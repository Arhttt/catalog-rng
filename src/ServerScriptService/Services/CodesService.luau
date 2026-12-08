--!strict
-- CodesService.luau
-- Serviço server-authoritative para resgate de códigos promocionais (Zero Trust + Anti-Spam + Anti-Race).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage.Config
local CodesConfig = require(Config.CodesConfig)
local EconomyConfig = require(Config.EconomyConfig)
local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local ProfileDataService = require(script.Parent.ProfileDataService)

export type RedeemResult = {
	Success: boolean,
	Code: string?,
	Message: string?,
	Error: string?,
}

local COOLDOWN_SECONDS = 1.0
local inFlightRedeem: { [Player]: boolean } = {}
local lastAttemptClock: { [Player]: number } = {}

local potionNamesMap: { [string]: string } = {}
for potionId, potionDef in pairs(EconomyConfig.Potions) do
	potionNamesMap[potionId] = potionDef.DisplayName
end

local CodesService = {}

local function handleRedeem(player: Player, rawCode: unknown): RedeemResult
	local nowClock = os.clock()
	local lastClock = lastAttemptClock[player] or 0
	if nowClock - lastClock < COOLDOWN_SECONDS then
		return { Success = false, Error = "Aguarde um instante antes de tentar outro código." }
	end
	lastAttemptClock[player] = nowClock

	local codeKey = CodesConfig.Normalize(rawCode)
	if not codeKey then return { Success = false, Error = "Digite um código válido." } end

	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil ainda não carregado." } end

	local entry = CodesConfig.ByCode[codeKey]
	if not entry or not entry.Active then return { Success = false, Error = "Código inválido ou expirado." } end

	if entry.ExpiresAt ~= nil and os.time() > entry.ExpiresAt then
		return { Success = false, Error = "Este código já expirou." }
	end

	if type(inv.RedeemedCodes) ~= "table" then inv.RedeemedCodes = {} end
	if inv.RedeemedCodes[entry.Code] == true then
		return { Success = false, Error = "Você já resgatou este código!" }
	end

	-- Marca o resgate antes de creditar recompensas para evitar corrida
	inv.RedeemedCodes[entry.Code] = true

	local rewards = entry.Rewards
	if type(rewards.Coins) == "number" and rewards.Coins > 0 then ProfileDataService.AddCoins(player, rewards.Coins) end
	if type(rewards.Diamonds) == "number" and rewards.Diamonds > 0 then
		ProfileDataService.AddDiamonds(player, rewards.Diamonds)
	end
	if type(rewards.Potions) == "table" then
		for potionId, amount in pairs(rewards.Potions) do
			if type(amount) == "number" and amount >= 1 then ProfileDataService.AddPotion(player, potionId, amount) end
		end
	end

	ProfileDataService.NotifyClient(player)
	local summary = CodesConfig.FormatRewardSummary(rewards, potionNamesMap)
	local msg = if #summary > 0 then ("Resgatado: " .. summary .. "!") else "Código resgatado com sucesso!"
	return {
		Success = true,
		Code = entry.Code,
		Message = msg,
	}
end

local function invokeRedeem(player: Player, rawCode: unknown): RedeemResult
	if inFlightRedeem[player] then return { Success = false, Error = "Resgate já em andamento." } end
	inFlightRedeem[player] = true
	local ok, result = pcall(handleRedeem, player, rawCode)
	inFlightRedeem[player] = nil
	if not ok then
		warn("[CodesService] Erro em invokeRedeem para", player.Name, result)
		return { Success = false, Error = "Erro interno ao resgatar código." }
	end
	return result
end

function CodesService.Init()
	local remotes = RemotesRegistry.Get()
	remotes.Data.RedeemCode.OnServerInvoke = invokeRedeem

	Players.PlayerRemoving:Connect(function(player: Player)
		inFlightRedeem[player] = nil
		lastAttemptClock[player] = nil
	end)
end

return CodesService
