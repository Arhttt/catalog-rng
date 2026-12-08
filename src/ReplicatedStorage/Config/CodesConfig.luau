--!strict
-- CodesConfig.luau
-- Configuração compartilhada de códigos promocionais do Catalog RNG.
-- Módulo puro (sem dependências de serviços Roblox) para rodar também nos testes headless via Lune.

export type CodeReward = {
	Coins: number?,
	Diamonds: number?,
	Potions: { [string]: number }?,
}

export type CodeEntry = {
	Code: string,
	Description: string,
	Active: boolean,
	ExpiresAt: number?,
	Rewards: CodeReward,
}

local DEFAULT_POTION_NAMES: { [string]: string } = {
	SmallLuck = "Poção de Sorte Pequena (×2)",
	LargeLuck = "Poção de Sorte Grande (×5)",
	LegendaryLuck = "Poção de Sorte Lendária (×10)",
	DivineLuck = "Poção Divina (×25)",
}

local CodesConfig = {}

CodesConfig.List = {
	{
		Code = "WELCOME",
		Description = "Bônus de boas-vindas!",
		Active = true,
		Rewards = {
			Coins = 100,
		},
	},
	{
		Code = "CATALOGRNG",
		Description = "Presente de lançamento do Catalog RNG!",
		Active = true,
		Rewards = {
			Coins = 150,
			Potions = {
				SmallLuck = 1,
			},
		},
	},
	{
		Code = "STUDS",
		Description = "Código especial do novo Mapa em Studs!",
		Active = true,
		Rewards = {
			Coins = 75,
			Diamonds = 5,
		},
	},
	{
		Code = "SORTE",
		Description = "Poção de Sorte Grande (×5) grátis!",
		Active = true,
		Rewards = {
			Potions = {
				LargeLuck = 1,
			},
		},
	},
} :: { CodeEntry }

CodesConfig.ByCode = {} :: { [string]: CodeEntry }
for _, entry in ipairs(CodesConfig.List) do
	CodesConfig.ByCode[entry.Code] = entry
end

function CodesConfig.Normalize(raw: unknown): string?
	if type(raw) ~= "string" then return nil end
	local trimmed = string.match(raw, "^%s*(.-)%s*$")
	if not trimmed or #trimmed < 1 or #trimmed > 32 then return nil end
	if string.find(trimmed, "[^%w_%-]") ~= nil then return nil end
	return string.upper(trimmed)
end

function CodesConfig.Get(rawCode: unknown): CodeEntry?
	local norm = CodesConfig.Normalize(rawCode)
	if not norm then return nil end
	return CodesConfig.ByCode[norm]
end

function CodesConfig.FormatRewardSummary(rewards: CodeReward, potionNames: { [string]: string }?): string
	local parts: { string } = {}
	if type(rewards.Coins) == "number" and rewards.Coins > 0 then
		table.insert(parts, string.format("+%d Coins", math.floor(rewards.Coins)))
	end
	if type(rewards.Diamonds) == "number" and rewards.Diamonds > 0 then
		table.insert(parts, string.format("+%d Diamantes", math.floor(rewards.Diamonds)))
	end
	if type(rewards.Potions) == "table" then
		local potionIds: { string } = {}
		for potionId in pairs(rewards.Potions) do
			table.insert(potionIds, potionId)
		end
		table.sort(potionIds)
		for _, potionId in ipairs(potionIds) do
			local amount = rewards.Potions[potionId]
			if type(amount) == "number" and amount > 0 then
				local label = (if potionNames then potionNames[potionId] else nil)
					or DEFAULT_POTION_NAMES[potionId]
					or potionId
				table.insert(parts, string.format("+%dx %s", math.floor(amount), label))
			end
		end
	end
	return table.concat(parts, ", ")
end

return CodesConfig
