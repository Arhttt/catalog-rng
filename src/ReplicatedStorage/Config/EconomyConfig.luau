--!strict
-- EconomyConfig.luau
-- Configuração compartilhada de máquinas de RNG, pity, recompensas, poções e matemática de pesos.
-- Cliente e Servidor usam esta mesma tabela para que as probabilidades exibidas nunca divirjam do sorteio real.

export type MachineId = "Cosmetics" | "Gears" | "Special"

export type MachineConfig = {
	Id: MachineId,
	DisplayName: string,
	Cost: number,
	PoolType: "Cosmetics" | "Gears" | "Both",
	MinimumRarity: string?,
}

export type PotionConfig = {
	Id: string,
	DisplayName: string,
	Multiplier: number,
	DurationSeconds: number,
	Cost: number,
	DiamondCost: number?,
}

export type DiamondShopItem = {
	Id: string,
	DisplayName: string,
	Description: string,
	Kind: "Potion" | "RandomFragment" | "Coins",
	DiamondCost: number,
	Value: any,
}

export type WeightedOutcome = {
	Id: string,
	Rarity: string,
	Weight: number,
}

local EconomyConfig = {}

EconomyConfig.StartingCoins = 50
EconomyConfig.MaxSavedSkins = 5
EconomyConfig.RollCooldownSeconds = 0.4
EconomyConfig.AutoRollUnlockRolls = 50
EconomyConfig.ImpossibleFragmentsRequired = 5
EconomyConfig.MAX_EFFECTIVE_LUCK = 250

EconomyConfig.CoinRewards = {
	PerRoll = 0,
	FirstTimeBonus = 0,
	DuplicateBonus = 1,
	ArenaKill = 0,
}

EconomyConfig.DuplicateCoinByRarity = {
	Common = 1,
	Uncommon = 2,
	Rare = 5,
	Epic = 15,
	Legendary = 50,
	Mythic = 250,
	Godly = 1000,
	Impossible = 5000,
} :: { [string]: number }

function EconomyConfig.GetDuplicateReward(rarity: string): number
	return EconomyConfig.DuplicateCoinByRarity[rarity] or 1
end

EconomyConfig.DuplicateDiamondsByRarity = {
	Epic = 1,
	Legendary = 4,
	Mythic = 15,
	Godly = 50,
	Impossible = 150,
} :: { [string]: number }

function EconomyConfig.GetDuplicateDiamonds(rarity: string): number
	return EconomyConfig.DuplicateDiamondsByRarity[rarity] or 0
end

EconomyConfig.PityThresholds = {
	Legendary = 500,
	Mythic = 5000,
	Godly = 50000,
}

EconomyConfig.RarityOrder = {
	Common = 1,
	Uncommon = 2,
	Rare = 3,
	Epic = 4,
	Legendary = 5,
	Mythic = 6,
	Godly = 7,
	Impossible = 8,
}

EconomyConfig.Machines = {
	Cosmetics = {
		Id = "Cosmetics",
		DisplayName = "Caixa de Cosméticos",
		Cost = 0,
		PoolType = "Cosmetics",
	},
	Gears = {
		Id = "Gears",
		DisplayName = "Caixa de Gears",
		Cost = 3,
		PoolType = "Gears",
	},
	Special = {
		Id = "Special",
		DisplayName = "Caixa Especial",
		Cost = 10,
		PoolType = "Both",
		MinimumRarity = "Rare",
	},
} :: { [MachineId]: MachineConfig }

EconomyConfig.Potions = {
	SmallLuck = {
		Id = "SmallLuck",
		DisplayName = "Poção de Sorte Pequena (×2)",
		Multiplier = 2,
		DurationSeconds = 300,
		Cost = 50,
	},
	LargeLuck = {
		Id = "LargeLuck",
		DisplayName = "Poção de Sorte Grande (×5)",
		Multiplier = 5,
		DurationSeconds = 300,
		Cost = 200,
	},
	LegendaryLuck = {
		Id = "LegendaryLuck",
		DisplayName = "Poção de Sorte Lendária (×10)",
		Multiplier = 10,
		DurationSeconds = 600,
		Cost = 500,
	},
	DivineLuck = {
		Id = "DivineLuck",
		DisplayName = "Poção Divina (×25)",
		Multiplier = 25,
		DurationSeconds = 180,
		Cost = 0,
		DiamondCost = 25,
	},
} :: { [string]: PotionConfig }

EconomyConfig.DiamondShop = {
	{
		Id = "DivineLuckPotion",
		DisplayName = "Poção Divina (×25)",
		Description = "Multiplica sua sorte por 25× durante 3 minutos (vai para a aba Itens).",
		Kind = "Potion",
		DiamondCost = 25,
		Value = "DivineLuck",
	},
	{
		Id = "RandomFragment",
		DisplayName = "Fragmento Impossível",
		Description = "Receba +1 Fragmento aleatório de um item Impossível que você ainda não forjou.",
		Kind = "RandomFragment",
		DiamondCost = 35,
		Value = 1,
	},
	{
		Id = "CoinsPack",
		DisplayName = "Baú de 750 Coins",
		Description = "Converte Diamantes em +750 Coins instantaneamente para girar caixas.",
		Kind = "Coins",
		DiamondCost = 15,
		Value = 750,
	},
} :: { DiamondShopItem }

EconomyConfig.DiamondShopById = {} :: { [string]: DiamondShopItem }
for _, item in ipairs(EconomyConfig.DiamondShop) do
	EconomyConfig.DiamondShopById[item.Id] = item
end

-- Aplica multiplicador de sorte aumentando o peso de itens raros.
-- Em pools normais (Common/Uncommon presentes), multiplica Rare+ pelo multiplicador.
-- Em pools com MinimumRarity >= Rare (ex: Caixa Special ou Pity), escalona geometricamente acima do menor rank do pool para que a sorte nunca se anule.
function EconomyConfig.ApplyLuckToOutcomes(outcomes: { WeightedOutcome }, luckMultiplier: number): { WeightedOutcome }
	local safeLuck = if type(luckMultiplier) == "number"
			and luckMultiplier == luckMultiplier
			and math.abs(luckMultiplier) ~= math.huge
		then luckMultiplier
		else 1
	local mult = math.clamp(safeLuck, 1, EconomyConfig.MAX_EFFECTIVE_LUCK)
	local adjusted: { WeightedOutcome } = table.create(#outcomes)

	local minRank = math.huge
	for _, item in ipairs(outcomes) do
		local rank = EconomyConfig.RarityOrder[item.Rarity] or 1
		if rank < minRank then minRank = rank end
	end

	local highTierPool = minRank >= 3
	local maxDelta = math.max(1, 8 - minRank)
	for i, item in ipairs(outcomes) do
		local rank = EconomyConfig.RarityOrder[item.Rarity] or 1
		local weight = item.Weight
		if highTierPool then
			if rank > minRank then
				local step = math.clamp((rank - minRank) / maxDelta, 0.2, 1)
				weight = item.Weight * math.pow(mult, step)
			end
		elseif rank >= 3 then
			weight = item.Weight * mult
		end
		adjusted[i] = {
			Id = item.Id,
			Rarity = item.Rarity,
			Weight = weight,
		}
	end

	return adjusted
end

-- Seleciona um item ponderado com u em [0, 1] (conforme docs/skills/economy/formulas.md)
function EconomyConfig.PickWeighted(outcomes: { WeightedOutcome }, u: number): WeightedOutcome?
	local totalWeight = 0
	for _, item in ipairs(outcomes) do
		totalWeight += math.max(0, item.Weight)
	end
	if totalWeight <= 0 then return nil end

	local safeU = if type(u) == "number" and u == u then u else 0
	local target = math.clamp(safeU, 0, 1) * totalWeight
	local cumulative = 0
	for _, item in ipairs(outcomes) do
		cumulative += math.max(0, item.Weight)
		if target <= cumulative then return item end
	end

	return outcomes[#outcomes]
end

-- Calcula a porcentagem exata de cada resultado a partir da mesma lista usada no sorteio
function EconomyConfig.OddsPercent(outcomes: { WeightedOutcome }): { [string]: number }
	local totalWeight = 0
	for _, item in ipairs(outcomes) do
		totalWeight += math.max(0, item.Weight)
	end

	local odds: { [string]: number } = {}
	if totalWeight <= 0 then return odds end

	for _, item in ipairs(outcomes) do
		odds[item.Id] = (math.max(0, item.Weight) / totalWeight) * 100
	end
	return odds
end

return EconomyConfig
