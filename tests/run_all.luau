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

-- 6. Mescla Híbrida de Combate: R6AnimationLibrary (57 clips R6), CombatMechanicsUpgrade e Bridges
local R6AnimationLibrary = require("../src/ReplicatedStorage/Utility/CombatAnim/R6AnimationLibrary")
local allClipNames = R6AnimationLibrary.GetAllClipNames()
assertTrue(#allClipNames == 57, "R6AnimationLibrary deve conter 57 clips R6 (atual: " .. tostring(#allClipNames) .. ")")
local allowedR6Parts = R6AnimationLibrary.PoseMath.ALLOWED_R6_PARTS
for _, clipName in ipairs(allClipNames) do
	local clip = R6AnimationLibrary.GetClip(clipName)
	assertTrue(clip ~= nil and #clip.Keyframes > 0, "Clip R6 inválido: " .. clipName)
	if clip then
		for _, kf in ipairs(clip.Keyframes) do
			for partName in pairs(kf.Joints) do
				assertTrue(
					allowedR6Parts[partName] == true,
					"Clip " .. clipName .. " usou junta fora do R6 permitido: " .. tostring(partName)
				)
			end
		end
	end
end

local CombatMechanicsUpgrade = loadConfigModule("src/ServerScriptService/Services/CombatMechanicsUpgrade.luau")
local Vec3 = (roblox :: any).Vector3
-- Parry: abre janela 0.15s, consome 1x e bloqueia spam por 1.5s
local dummyDefender = {}
assertTrue(CombatMechanicsUpgrade.OnBlockStart(dummyDefender, 10.0) == true, "OnBlockStart deve abrir janela de parry")
assertTrue(CombatMechanicsUpgrade.TryConsumeParry(dummyDefender, 10.10) == true, "Parry dentro de 0.15s deve acertar")
assertTrue(
	CombatMechanicsUpgrade.TryConsumeParry(dummyDefender, 10.12) == false,
	"Parry não deve disparar 2x na mesma janela"
)
assertTrue(
	CombatMechanicsUpgrade.OnBlockStart(dummyDefender, 10.50) == false,
	"Anti-spam de parry deve bloquear antes de 1.5s"
)
assertTrue(CombatMechanicsUpgrade.OnBlockStart(dummyDefender, 11.60) == true, "Parry deve reabrir após cooldown 1.5s")

-- Crit: Backstab e Sweetspot
local isBackCrit, backReason =
	CombatMechanicsUpgrade.EvaluateCrit(Vec3.new(0, 0, 5), Vec3.new(0, 0, 0), Vec3.new(0, 0, -1), 8)
assertTrue(isBackCrit == true and backReason == "Backstab", "Ataque pelas costas deve dar Backstab Crit")
local isSweetCrit, sweetReason =
	CombatMechanicsUpgrade.EvaluateCrit(Vec3.new(0, 0, -7.2), Vec3.new(0, 0, 0), Vec3.new(0, 0, -1), 8)
assertTrue(isSweetCrit == true and sweetReason == "Sweetspot", "Ataque nos 30% externos deve dar Sweetspot Crit")
local isNoCrit = CombatMechanicsUpgrade.EvaluateCrit(Vec3.new(0, 0, -2.5), Vec3.new(0, 0, 0), Vec3.new(0, 0, -1), 8)
assertTrue(isNoCrit == false, "Ataque frontal curto não deve dar crítico")
local isSkipSweet =
	CombatMechanicsUpgrade.EvaluateCrit(Vec3.new(0, 0, -7.2), Vec3.new(0, 0, 0), Vec3.new(0, 0, -1), 8, true)
assertTrue(isSkipSweet == false, "AoE radial / Ranged com skipSweetspot=true não deve dar Sweetspot Crit")

-- Combo Scaling: 1.00 -> 0.85 -> 0.70 -> 0.50
local targetDummy = {}
local _, m1 = CombatMechanicsUpgrade.RegisterComboHit(targetDummy, 20.0)
local _, m5 = 0, 0
for i = 2, 5 do
	_, m5 = CombatMechanicsUpgrade.RegisterComboHit(targetDummy, 20.0 + i * 0.2)
end
assertTrue(
	math.abs(m1 - 1.0) < 1e-6 and math.abs(m5 - 0.85) < 1e-6,
	"Combo scaling deve reduzir de 1.00 para 0.85 no 5º hit"
)

-- Integridade de texturas e SoundIds reais (sem REPLACE_ME)
local voidSrc = fs.readFile("src/ReplicatedStorage/Utility/LihFolk/LihFolkVFX_Void.luau")
local voidTexSection = string.match(voidSrc, "Void%.Textures%s*=%s*%b{}") or ""
assertTrue(
	string.find(voidTexSection, "REPLACE_ME", 1, true) == nil,
	"LihFolkVFX_Void.Textures não pode conter REPLACE_ME"
)

local sfxBridgeSrc = fs.readFile("src/ReplicatedStorage/Utility/CombatFeel/CombatSFXBridge.luau")
assertTrue(string.find(sfxBridgeSrc, "REPLACE_ME", 1, true) == nil, "CombatSFXBridge não pode conter REPLACE_ME")
local sfxIdCount = 0
for _ in string.gmatch(sfxBridgeSrc, "rbxassetid://%d+") do
	sfxIdCount += 1
end
assertTrue(sfxIdCount >= 28, "CombatSFXBridge deve conter >= 28 SoundIds reais (atual: " .. tostring(sfxIdCount) .. ")")

-- 7. Códigos Promocionais (CodesConfig)
local CodesConfig = loadConfigModule("src/ReplicatedStorage/Config/CodesConfig.luau")
assertTrue(CodesConfig.Normalize("  welcome  ") == "WELCOME", "Normalize deve limpar espaços e aplicar uppercase")
assertTrue(CodesConfig.Normalize("studs-2026") == "STUDS-2026", "Normalize deve aceitar hífen e underline")
assertTrue(CodesConfig.Normalize("") == nil and CodesConfig.Normalize("   ") == nil, "Normalize deve rejeitar vazio")
assertTrue(CodesConfig.Normalize(string.rep("A", 33)) == nil, "Normalize deve rejeitar códigos > 32 chars")
assertTrue(CodesConfig.Normalize("BAD!@#") == nil, "Normalize deve rejeitar símbolos inválidos")
assertTrue(CodesConfig.Normalize(12345) == nil, "Normalize deve rejeitar não-strings")
assertTrue(#CodesConfig.List >= 3, "CodesConfig.List deve conter ao menos 3 códigos iniciais")

for _, entry in ipairs(CodesConfig.List) do
	assertTrue(
		type(entry.Code) == "string" and entry.Code == string.upper(entry.Code),
		"Código deve estar em uppercase canônico: " .. tostring(entry.Code)
	)
	assertTrue(
		type(entry.Description) == "string" and #entry.Description > 0,
		"Código sem descrição: " .. entry.Code
	)
	local rewards = entry.Rewards
	local hasPositiveReward = (type(rewards.Coins) == "number" and rewards.Coins > 0)
		or (type(rewards.Diamonds) == "number" and rewards.Diamonds > 0)
	if type(rewards.Potions) == "table" then
		for potionId, amt in pairs(rewards.Potions) do
			assertTrue(
				EconomyConfig.Potions[potionId] ~= nil,
				"Poção inválida no código " .. entry.Code .. ": " .. potionId
			)
			assertTrue(type(amt) == "number" and amt >= 1, "Quantidade inválida de poção no código " .. entry.Code)
			hasPositiveReward = true
		end
	end
	assertTrue(hasPositiveReward, "Código sem recompensa positiva: " .. entry.Code)
	assertTrue(#CodesConfig.FormatRewardSummary(rewards) > 0, "Resumo vazio para código " .. entry.Code)
end

-- 8. Servicos de servidor com mocks: RollService (Pity + Pocoes), CodesService e PvpStateService
local runServiceTests = require("./test_services")
runServiceTests(assertTrue)

print(string.format("[Lune Tests] Passed: %d | Failed: %d", passed, failed))
if failed > 0 then process.exit(1) end
