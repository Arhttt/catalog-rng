--!strict
-- tests/run_all.luau
-- Testes unitários headless via Lune para matemática pura, economia e configurações do Catalog RNG.

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local function loadConfigModule(path: string): any
	local src = fs.readFile(path)
	local fn = luau.load(src, {
		debugName = path,
		environment = setmetatable({
			Color3 = (roblox :: any).Color3,
			CFrame = (roblox :: any).CFrame,
			Vector3 = (roblox :: any).Vector3,
			Enum = (roblox :: any).Enum,
			NumberSequence = (roblox :: any).NumberSequence,
			NumberSequenceKeypoint = (roblox :: any).NumberSequenceKeypoint,
			ColorSequence = (roblox :: any).ColorSequence,
			ColorSequenceKeypoint = (roblox :: any).ColorSequenceKeypoint,
		}, { __index = _G }),
	})
	return fn()
end

local passed = 0
local failed = 0

local function assertTrue(cond: boolean, msg: string)
	if cond then
		passed += 1
	else
		failed += 1
		print("[FAIL] " .. msg)
	end
end

local EconomyConfig = loadConfigModule("src/ReplicatedStorage/Config/EconomyConfig.luau")
local SkillTreeConfig = loadConfigModule("src/ReplicatedStorage/Config/SkillTreeConfig.luau")
local Rarities = loadConfigModule("src/ReplicatedStorage/Config/Rarities.luau")

-- 1. Rarities: 8 raridades presentes
local rarityCount = 0
for _ in pairs(Rarities) do
	rarityCount += 1
end
assertTrue(rarityCount == 8, "Rarities deve conter 8 raridades (atual: " .. tostring(rarityCount) .. ")")

-- 2. EconomyConfig: Caixa Special não pode anular sorte (bug corrigido)
local specialPool = {
	{ Id = "rare_item", Rarity = "Rare", Weight = 50000 },
	{ Id = "epic_item", Rarity = "Epic", Weight = 10000 },
	{ Id = "mythic_item", Rarity = "Mythic", Weight = 40 },
	{ Id = "impossible_item", Rarity = "Impossible", Weight = 2 },
}

local baseOdds = EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(specialPool, 1))
local luck10Odds = EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(specialPool, 10))
local luckMaxOdds = EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(specialPool, 999999))
local luckCapOdds =
	EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(specialPool, EconomyConfig.MAX_EFFECTIVE_LUCK))

assertTrue(
	luck10Odds.mythic_item > baseOdds.mythic_item,
	string.format(
		"Special Mythic odds devem subir com 10x luck (base=%.6f, 10x=%.6f)",
		baseOdds.mythic_item,
		luck10Odds.mythic_item
	)
)
assertTrue(
	luck10Odds.impossible_item > baseOdds.impossible_item,
	string.format(
		"Special Impossible odds devem subir com 10x luck (base=%.6f, 10x=%.6f)",
		baseOdds.impossible_item,
		luck10Odds.impossible_item
	)
)
assertTrue(
	math.abs(luckMaxOdds.impossible_item - luckCapOdds.impossible_item) < 1e-9,
	"ApplyLuckToOutcomes deve respeitar MAX_EFFECTIVE_LUCK"
)

-- 3. EconomyConfig: Pool normal (com Common) ainda escala Rare+ sem quebrar PickWeighted
local normalPool = {
	{ Id = "common_item", Rarity = "Common", Weight = 500000 },
	{ Id = "rare_item", Rarity = "Rare", Weight = 50000 },
	{ Id = "legendary_item", Rarity = "Legendary", Weight = 1000 },
}
local normalBase = EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(normalPool, 1))
local normalLuck = EconomyConfig.OddsPercent(EconomyConfig.ApplyLuckToOutcomes(normalPool, 5))
assertTrue(
	normalLuck.legendary_item > normalBase.legendary_item,
	"Pool normal deve aumentar chance de Legendary com luck 5x"
)
assertTrue(EconomyConfig.PickWeighted(normalPool, 0.5) ~= nil, "PickWeighted deve retornar item válido para u=0.5")

-- 4. SkillTreeConfig: RollSpeed e MultiRoll não podem ficar bloqueados com GamePassId == 0
for _, branch in ipairs(SkillTreeConfig.Branches) do
	local blocked = branch.GamePassOnly == true and (branch.GamePassId or 0) <= 0
	assertTrue(not blocked, "Branch " .. branch.Id .. " não pode ter GamePassOnly=true com GamePassId=0")
end

-- 5. Integridade do Catálogo (CatalogItems + WeaponsData + GearGripProfiles + GearSFXProfiles + GearVFX)
local CatalogItems = loadConfigModule("src/ReplicatedStorage/Config/CatalogItems.luau")
local WeaponsData = loadConfigModule("src/ReplicatedStorage/Config/WeaponsData.luau")
local GearGripProfiles = loadConfigModule("src/ReplicatedStorage/Config/GearGripProfiles.luau")

local validCategories = { Hair = true, Hat = true, Face = true, Shirt = true, Pants = true, Accessory = true }
local seenCosIds: { [string]: boolean } = {}
local cosItems = CatalogItems.GetAllItems()
assertTrue(
	#cosItems == 136,
	"CatalogItems deve conter exatamente 136 cosméticos (atual: " .. tostring(#cosItems) .. ")"
)
for _, item in ipairs(cosItems) do
	assertTrue(not seenCosIds[item.Id], "Cosmético duplicado: " .. tostring(item.Id))
	seenCosIds[item.Id] = true
	assertTrue(validCategories[item.Category] == true, "Categoria inválida em " .. item.Id)
	assertTrue(Rarities[item.Rarity] ~= nil, "Raridade inválida em " .. item.Id)
	assertTrue(item.AssetId > 0, "AssetId inválido em " .. item.Id)
	assertTrue(item.RollWeight > 0, "RollWeight inválido em " .. item.Id)
end

local seenGearIds: { [string]: boolean } = {}
local weapons = WeaponsData.GetAll()
assertTrue(#weapons == 29, "WeaponsData deve conter exatamente 29 Gears (atual: " .. tostring(#weapons) .. ")")

local sfxSrc = fs.readFile("src/ReplicatedStorage/Utility/GearSFXProfiles.luau")
local vfxFiles = {
	fs.readFile("src/ReplicatedStorage/Utility/GearVFX/SwordsVFX.luau"),
	fs.readFile("src/ReplicatedStorage/Utility/GearVFX/HeavyAndShieldVFX.luau"),
	fs.readFile("src/ReplicatedStorage/Utility/GearVFX/DaggersAndCoilsVFX.luau"),
	fs.readFile("src/ReplicatedStorage/Utility/GearVFX/RangedAndStaffsVFX.luau"),
	fs.readFile("src/ReplicatedStorage/Utility/GearVFX/PotionsVFX.luau"),
}
local combinedVfxSrc = table.concat(vfxFiles, "\n")

for _, w in ipairs(weapons) do
	assertTrue(not seenGearIds[w.Id], "Gear duplicada: " .. tostring(w.Id))
	seenGearIds[w.Id] = true
	assertTrue(Rarities[w.Rarity] ~= nil, "Raridade inválida em Gear " .. w.Id)
	assertTrue(w.AssetModelId > 0, "AssetModelId inválido em Gear " .. w.Id)
	assertTrue(w.RollWeight > 0, "RollWeight inválido em Gear " .. w.Id)
	assertTrue(w.Skill1 ~= nil and w.Skill2 ~= nil, "Skills ausentes em Gear " .. w.Id)
	local grip = GearGripProfiles.Get(w.Id)
	assertTrue(grip ~= nil and type(grip.AnimFamily) == "string", "GearGripProfile ausente para " .. w.Id)
	assertTrue(string.find(sfxSrc, w.Id, 1, true) ~= nil, "GearSFXProfile ausente para " .. w.Id)
	assertTrue(string.find(combinedVfxSrc, "." .. w.Id, 1, true) ~= nil, "GearVFX handler ausente para " .. w.Id)
end

print(string.format("[Lune Tests] Passed: %d | Failed: %d", passed, failed))
if failed > 0 then process.exit(1) end
