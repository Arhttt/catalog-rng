--!strict
-- ProfileSanitizer.luau
-- Repara e sanitiza dados carregados do DataStore na entrada do jogador
-- seguindo docs/skills/economy/server-patterns.md ("Loading: repair first").

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EconomyConfig = require(ReplicatedStorage.Config.EconomyConfig)
local CatalogItems = require(ReplicatedStorage.Config.CatalogItems)
local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local SkillTreeConfig = require(ReplicatedStorage.Config.SkillTreeConfig)

local ProfileSanitizer = {}

local function sanitizeNonNegativeInt(val: unknown, fallback: number): number
	if type(val) ~= "number" or val ~= val or val == math.huge or val == -math.huge then return fallback end
	return math.max(0, math.floor(val))
end

function ProfileSanitizer.Repair(data: any, nowServerTime: number): { string }
	local notes: { string } = {}
	if type(data) ~= "table" then return notes end

	-- Sanitiza moedas e contadores
	local fixedCoins = sanitizeNonNegativeInt(data.Coins, EconomyConfig.StartingCoins)
	if fixedCoins ~= data.Coins then
		table.insert(notes, "repaired Coins")
		data.Coins = fixedCoins
	end

	data.Diamonds = sanitizeNonNegativeInt(data.Diamonds, 0)
	data.Kills = sanitizeNonNegativeInt(data.Kills, 0)
	data.Deaths = sanitizeNonNegativeInt(data.Deaths, 0)

	if type(data.ShowGearInLobby) ~= "boolean" then data.ShowGearInLobby = true end

	if type(data.SkillTree) ~= "table" then
		data.SkillTree = { RollSpeed = 0, Luck = 0, MultiRoll = 0 }
	else
		for _, branch in ipairs(SkillTreeConfig.Branches) do
			local lv = sanitizeNonNegativeInt(data.SkillTree[branch.Id], 0)
			data.SkillTree[branch.Id] = math.min(lv, #branch.Tiers)
		end
	end

	if type(data.Fragments) ~= "table" then
		data.Fragments = {}
	else
		for itemId, count in pairs(data.Fragments) do
			local isValid = CatalogItems.Items[itemId] ~= nil or WeaponsData.Items[itemId] ~= nil
			if not isValid or type(count) ~= "number" or count ~= count or count < 1 then
				data.Fragments[itemId] = nil
			else
				data.Fragments[itemId] = math.floor(count)
			end
		end
	end

	if
		type(data.LuckMultiplier) ~= "number"
		or data.LuckMultiplier < 1
		or data.LuckMultiplier ~= data.LuckMultiplier
	then
		table.insert(notes, "repaired LuckMultiplier")
		data.LuckMultiplier = 1
	end

	-- Garante os 5 compartimentos de Cosméticos e atualiza AssetIds de itens migrados
	if type(data.Cosmetics) ~= "table" then data.Cosmetics = {} end
	for _, bucketName in ipairs({ "Hairs", "Hats", "Faces", "Shirts", "Pants", "Accessories" }) do
		if type(data.Cosmetics[bucketName]) ~= "table" then
			data.Cosmetics[bucketName] = {}
		else
			for itemId, entry in pairs(data.Cosmetics[bucketName]) do
				local def = CatalogItems.Items[itemId]
				if def and type(entry) == "table" then
					entry.AssetId = def.AssetId
				else
					data.Cosmetics[bucketName][itemId] = nil
				end
			end
		end
	end
	if type(data.Gears) ~= "table" then
		data.Gears = {}
	else
		for gearId, entry in pairs(data.Gears) do
			local wDef = WeaponsData.Items[gearId]
			if wDef and type(entry) == "table" then
				entry.AssetId = wDef.AssetModelId
			else
				data.Gears[gearId] = nil
			end
		end
	end
	if type(data.TotalRolls) ~= "table" then data.TotalRolls = {} end
	if type(data.PityCounters) ~= "table" then data.PityCounters = {} end
	if type(data.SavedSkins) ~= "table" then data.SavedSkins = {} end
	if type(data.RedeemedCodes) ~= "table" then
		data.RedeemedCodes = {}
	else
		for codeKey, redeemed in pairs(data.RedeemedCodes) do
			if type(codeKey) ~= "string" or #codeKey < 1 or #codeKey > 32 or redeemed ~= true then
				data.RedeemedCodes[codeKey] = nil
			end
		end
	end
	if type(data.OwnedPotions) ~= "table" then
		data.OwnedPotions = {}
	else
		for potionId, count in pairs(data.OwnedPotions) do
			if EconomyConfig.Potions[potionId] == nil or type(count) ~= "number" or count < 1 then
				data.OwnedPotions[potionId] = nil
			else
				data.OwnedPotions[potionId] = math.floor(count)
			end
		end
	end

	-- Restaura tempo pausado da poção ativa ao entrar novamente e valida usando o relógio do servidor
	if data.ActivePotion ~= nil then
		local p = data.ActivePotion
		if type(p) == "table" and type(p.RemainingSeconds) == "number" and p.RemainingSeconds > 0 then
			p.ExpiresAt = nowServerTime + math.min(math.floor(p.RemainingSeconds), 86400)
			p.RemainingSeconds = nil
		end
		if
			type(p) ~= "table"
			or type(p.ExpiresAt) ~= "number"
			or p.ExpiresAt <= nowServerTime
			or p.ExpiresAt > nowServerTime + 86400
			or type(p.Multiplier) ~= "number"
			or p.Multiplier < 1
		then
			table.insert(notes, "cleared expired/invalid ActivePotion")
			data.ActivePotion = nil
		end
	end

	-- Valida referências de itens equipados
	if data.EquippedGearId ~= nil and data.Gears[data.EquippedGearId] == nil then
		data.EquippedGearId = nil
		table.insert(notes, "cleared invalid EquippedGearId")
	end
	if data.EquippedSkin ~= nil and data.SavedSkins[data.EquippedSkin] == nil then
		data.EquippedSkin = nil
		table.insert(notes, "cleared invalid EquippedSkin")
	end

	return notes
end

return ProfileSanitizer
