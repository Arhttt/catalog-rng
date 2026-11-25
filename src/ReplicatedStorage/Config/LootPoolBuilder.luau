--!strict
-- LootPoolBuilder.luau
-- Constrói a lista unificada de resultados por máquina de RNG.
-- Usado tanto pelo Servidor (RollService) quanto pelo Cliente (RollView / RollAnimator)
-- para garantir que as chances exibidas e o sorteio real nunca divirjam (docs/skills/economy/formulas.md).

local Config = script.Parent
local CatalogItems = require(Config:WaitForChild("CatalogItems"))
local WeaponsData = require(Config:WaitForChild("WeaponsData"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))

export type PoolCandidate = {
	ItemType: "Cosmetic" | "Gear",
	Id: string,
	DisplayName: string,
	Category: string,
	AssetId: number,
	Rarity: string,
	Weight: number,
}

local LootPoolBuilder = {}

function LootPoolBuilder.BuildPool(machineId: EconomyConfig.MachineId): { PoolCandidate }
	local machine = EconomyConfig.Machines[machineId]
	local pool: { PoolCandidate } = {}
	if not machine then return pool end

	local minRank = if machine.MinimumRarity then (EconomyConfig.RarityOrder[machine.MinimumRarity] or 1) else 1

	if machine.PoolType == "Cosmetics" or machine.PoolType == "Both" then
		for _, item in ipairs(CatalogItems.GetAllItems()) do
			if (EconomyConfig.RarityOrder[item.Rarity] or 1) >= minRank then
				table.insert(
					pool,
					{
						ItemType = "Cosmetic",
						Id = item.Id,
						DisplayName = item.DisplayName,
						Category = item.Category,
						AssetId = item.AssetId,
						Rarity = item.Rarity,
						Weight = item.RollWeight,
					} :: PoolCandidate
				)
			end
		end
	end

	if machine.PoolType == "Gears" or machine.PoolType == "Both" then
		for _, weapon in ipairs(WeaponsData.GetAll()) do
			if (EconomyConfig.RarityOrder[weapon.Rarity] or 1) >= minRank then
				table.insert(
					pool,
					{
						ItemType = "Gear",
						Id = weapon.Id,
						DisplayName = weapon.DisplayName,
						Category = weapon.Archetype,
						AssetId = weapon.AssetModelId,
						Rarity = weapon.Rarity,
						Weight = weapon.RollWeight,
					} :: PoolCandidate
				)
			end
		end
	end

	table.sort(pool, function(a: PoolCandidate, b: PoolCandidate)
		local ra = EconomyConfig.RarityOrder[a.Rarity] or 1
		local rb = EconomyConfig.RarityOrder[b.Rarity] or 1
		if ra ~= rb then return ra > rb end
		return a.DisplayName < b.DisplayName
	end)

	return pool
end

function LootPoolBuilder.FilterByMinRarity(pool: { PoolCandidate }, minRarity: string): { PoolCandidate }
	local minRank = EconomyConfig.RarityOrder[minRarity] or 1
	local filtered: { PoolCandidate } = {}
	for _, entry in ipairs(pool) do
		if (EconomyConfig.RarityOrder[entry.Rarity] or 1) >= minRank then table.insert(filtered, entry) end
	end
	return if #filtered > 0 then filtered else pool
end

function LootPoolBuilder.ToWeightedOutcomes(
	pool: { PoolCandidate },
	luckMultiplier: number
): { EconomyConfig.WeightedOutcome }
	local raw: { EconomyConfig.WeightedOutcome } = table.create(#pool)
	for i, c in ipairs(pool) do
		raw[i] = { Id = c.Id, Rarity = c.Rarity, Weight = c.Weight }
	end
	return EconomyConfig.ApplyLuckToOutcomes(raw, luckMultiplier)
end

return LootPoolBuilder
