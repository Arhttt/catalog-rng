--!strict
-- RollService.luau
-- Serviço server-authoritative de RNG com Multi-Roll (Skill Tree), Velocidade de Giro,
-- Diamantes por repetido Épico+, Fragmentos Impossíveis + Forja e Loja de Diamantes.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Rarities = require(ReplicatedStorage.Config.Rarities)
local CatalogItems = require(ReplicatedStorage.Config.CatalogItems)
local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local EconomyConfig = require(ReplicatedStorage.Config.EconomyConfig)
local SkillTreeConfig = require(ReplicatedStorage.Config.SkillTreeConfig)
local LootPoolBuilder = require(ReplicatedStorage.Config.LootPoolBuilder)
local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local ProfileDataService = require(script.Parent.ProfileDataService)
local CustomizerService = require(script.Parent.CustomizerService)

export type BatchPickSummary = {
	ItemId: string,
	DisplayName: string,
	AssetId: number,
	Rarity: string,
	IsNew: boolean,
	IsFragment: boolean,
	FragmentCount: number?,
	CoinsAwarded: number,
	DiamondsAwarded: number,
}

export type RollOutcomePayload = {
	Success: boolean,
	Error: string?,
	MachineId: string?,
	ItemType: ("Cosmetic" | "Gear")?,
	ItemId: string?,
	DisplayName: string?,
	Category: string?,
	AssetId: number?,
	Rarity: string?,
	IsNew: boolean?,
	IsFragment: boolean?,
	FragmentCount: number?,
	FragmentsRequired: number?,
	CoinsAwarded: number?,
	DiamondsAwarded: number?,
	NewBalance: number?,
	NewDiamonds: number?,
	PityCount: number?,
	WasPity: boolean?,
	SpinDuration: number?,
	RollCount: number?,
	BatchResults: { BatchPickSummary }?,
}

local rng = Random.new()
local lastRollClock: { [Player]: number } = {}
local inFlightRoll: { [Player]: boolean } = {}
local inFlightAction: { [Player]: boolean } = {}
local diamondRng = Random.new()

local MAX_POTION_STACK_SECONDS = 86400

local RollService = {}

local function determinePityRarity(pityCount: number): string?
	if pityCount <= 0 then return nil end
	if pityCount >= EconomyConfig.PityThresholds.Godly then
		return "Godly"
	elseif pityCount % EconomyConfig.PityThresholds.Mythic == 0 then
		return "Mythic"
	elseif pityCount % EconomyConfig.PityThresholds.Legendary == 0 then
		return "Legendary"
	end
	return nil
end

local function isBetterPick(
	candRank: number,
	candFrag: boolean,
	candNew: boolean,
	bestRank: number,
	bestFrag: boolean,
	bestNew: boolean
): boolean
	if candRank ~= bestRank then return candRank > bestRank end
	if candFrag ~= bestFrag then return candFrag end
	return candNew and not bestNew
end

local function executeRollInternal(player: Player, machineIdRaw: unknown): RollOutcomePayload
	if type(machineIdRaw) ~= "string" then return { Success = false, Error = "Máquina inválida." } end

	local machine = EconomyConfig.Machines[machineIdRaw :: EconomyConfig.MachineId]
	if not machine then return { Success = false, Error = "Máquina desconhecida." } end

	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil ainda não carregado." } end

	local cooldown = SkillTreeConfig.GetRollCooldown(inv.SkillTree)
	local now = os.clock()
	if now - (lastRollClock[player] or 0) < cooldown then
		return { Success = false, Error = "Aguarde um instante antes de girar novamente." }
	end
	lastRollClock[player] = now

	local pool = LootPoolBuilder.BuildPool(machine.Id)
	if #pool == 0 then return { Success = false, Error = "Pool de itens vazio." } end

	local desiredCount = SkillTreeConfig.GetRollCount(inv.SkillTree)
	local actualCount = desiredCount
	if machine.Cost > 0 then
		local affordable = math.floor((inv.Coins or 0) / machine.Cost)
		if affordable < 1 then
			return { Success = false, Error = "Coins insuficientes (" .. tostring(machine.Cost) .. " necessário)." }
		end
		actualCount = math.min(desiredCount, affordable)
		local totalCost = machine.Cost * actualCount
		if not ProfileDataService.DeductCoins(player, totalCost) then
			return { Success = false, Error = "Coins insuficientes." }
		end
	end

	local luck = ProfileDataService.GetEffectiveLuck(player)
	local totalCoins = 0
	local totalDiamonds = 0
	local batchResults: { BatchPickSummary } = {}
	local pendingAnnounces: { { ItemName: string, Rarity: string, Display: string } } = {}
	local autoEquippedNewGear: string? = nil

	local bestCandidate: LootPoolBuilder.PoolCandidate? = nil
	local bestRank = -1
	local bestIsNew = false
	local bestIsFragment = false
	local bestFragmentCount: number? = nil
	local bestWasPity = false

	for _ = 1, actualCount do
		local nextPity = (inv.PityCounters[machine.Id] or 0) + 1
		inv.PityCounters[machine.Id] = nextPity
		local pityRarity = determinePityRarity(nextPity)
		local activePool = if pityRarity then LootPoolBuilder.FilterByMinRarity(pool, pityRarity) else pool

		local lookup: { [string]: LootPoolBuilder.PoolCandidate } = {}
		for _, c in ipairs(activePool) do
			lookup[c.Id] = c
		end

		local weighted = LootPoolBuilder.ToWeightedOutcomes(activePool, luck)
		local picked = EconomyConfig.PickWeighted(weighted, rng:NextNumber())
		if not picked then continue end

		local winner = lookup[picked.Id]
		if not winner then continue end

		inv.TotalRolls[machine.Id] = (inv.TotalRolls[machine.Id] or 0) + 1
		local rank = EconomyConfig.RarityOrder[winner.Rarity] or 1
		if rank >= EconomyConfig.RarityOrder.Godly or nextPity >= EconomyConfig.PityThresholds.Godly then
			inv.PityCounters[machine.Id] = 0
		end

		local isNew = false
		local isFragment = false
		local fragCount: number? = nil
		local coinsEarned = 0
		local diamondsEarned = 0

		if winner.Rarity == "Impossible" then
			local alreadyOwned = if winner.ItemType == "Cosmetic"
				then ProfileDataService.HasCosmeticById(player, winner.Id)
				else ProfileDataService.HasGear(player, winner.Id)

			if alreadyOwned then
				coinsEarned = EconomyConfig.GetDuplicateReward(winner.Rarity)
				diamondsEarned = EconomyConfig.GetDuplicateDiamonds(winner.Rarity)
			else
				isFragment = true
				local nextFrags = ProfileDataService.AddFragment(player, winner.Id, 1)
				fragCount = nextFrags
				isNew = (nextFrags == 1)
			end
		else
			local prevEquipped = inv.EquippedGearId
			isNew = if winner.ItemType == "Cosmetic"
				then ProfileDataService.AddCosmetic(player, winner.Category, winner.Id, winner.AssetId)
				else ProfileDataService.AddGear(player, winner.Id, winner.AssetId)

			if winner.ItemType == "Gear" and prevEquipped == nil and inv.EquippedGearId == winner.Id then
				autoEquippedNewGear = winner.Id
			end

			if not isNew then
				coinsEarned = EconomyConfig.GetDuplicateReward(winner.Rarity)
				diamondsEarned = EconomyConfig.GetDuplicateDiamonds(winner.Rarity)
			end
		end

		if coinsEarned > 0 then
			ProfileDataService.AddCoins(player, coinsEarned)
			totalCoins += coinsEarned
		end
		if diamondsEarned > 0 then
			ProfileDataService.AddDiamonds(player, diamondsEarned)
			totalDiamonds += diamondsEarned
		end

		table.insert(batchResults, {
			ItemId = winner.Id,
			DisplayName = winner.DisplayName,
			AssetId = winner.AssetId,
			Rarity = winner.Rarity,
			IsNew = isNew,
			IsFragment = isFragment,
			FragmentCount = fragCount,
			CoinsAwarded = coinsEarned,
			DiamondsAwarded = diamondsEarned,
		})

		local rarityInfo = Rarities[winner.Rarity]
		if rarityInfo and rarityInfo.AnnouncementRequired then
			local label = if isFragment then ("Fragmento de " .. winner.DisplayName) else winner.DisplayName
			table.insert(pendingAnnounces, {
				ItemName = label,
				Rarity = winner.Rarity,
				Display = rarityInfo.DisplayName,
			})
		end

		if bestCandidate == nil or isBetterPick(rank, isFragment, isNew, bestRank, bestIsFragment, bestIsNew) then
			bestCandidate = winner
			bestRank = rank
			bestIsNew = isNew
			bestIsFragment = isFragment
			bestFragmentCount = fragCount
			bestWasPity = (pityRarity ~= nil)
		end
	end

	if not bestCandidate then
		if machine.Cost > 0 then ProfileDataService.AddCoins(player, machine.Cost * actualCount) end
		return { Success = false, Error = "Erro interno no sorteio." }
	end

	ProfileDataService.NotifyClient(player)
	if autoEquippedNewGear then CustomizerService.EmitGearChanged(player, autoEquippedNewGear) end

	for _, ann in ipairs(pendingAnnounces) do
		RemotesRegistry.Get().Roll.RollAnnounce:FireAllClients({
			PlayerName = player.DisplayName,
			ItemName = ann.ItemName,
			Rarity = ann.Rarity,
			RarityDisplay = ann.Display,
		})
	end

	return {
		Success = true,
		MachineId = machine.Id,
		ItemType = bestCandidate.ItemType,
		ItemId = bestCandidate.Id,
		DisplayName = bestCandidate.DisplayName,
		Category = bestCandidate.Category,
		AssetId = bestCandidate.AssetId,
		Rarity = bestCandidate.Rarity,
		IsNew = bestIsNew,
		IsFragment = bestIsFragment,
		FragmentCount = bestFragmentCount,
		FragmentsRequired = EconomyConfig.ImpossibleFragmentsRequired,
		CoinsAwarded = totalCoins,
		DiamondsAwarded = totalDiamonds,
		NewBalance = inv.Coins,
		NewDiamonds = inv.Diamonds or 0,
		PityCount = inv.PityCounters[machine.Id] or 0,
		WasPity = bestWasPity,
		SpinDuration = SkillTreeConfig.GetSpinDuration(inv.SkillTree),
		RollCount = #batchResults,
		BatchResults = batchResults,
	}
end

local function handleBuyPotion(player: Player, potionIdRaw: unknown): { Success: boolean, Error: string? }
	if type(potionIdRaw) ~= "string" then return { Success = false, Error = "Poção inválida." } end
	local potion = EconomyConfig.Potions[potionIdRaw]
	if not potion or potion.DiamondCost ~= nil or potion.Cost <= 0 then
		return { Success = false, Error = "Esta poção só pode ser obtida na Loja de Diamantes." }
	end
	if not ProfileDataService.DeductCoins(player, potion.Cost) then
		return { Success = false, Error = "Coins insuficientes!" }
	end
	local inv = ProfileDataService.GetInventory(player)
	if inv then
		inv.OwnedPotions[potion.Id] = (inv.OwnedPotions[potion.Id] or 0) + 1
		ProfileDataService.NotifyClient(player)
	end
	return { Success = true }
end

local function handleUsePotion(player: Player, potionIdRaw: unknown): { Success: boolean, Error: string? }
	if type(potionIdRaw) ~= "string" then return { Success = false, Error = "Poção inválida." } end
	local potion = EconomyConfig.Potions[potionIdRaw]
	if not potion then return { Success = false, Error = "Poção não encontrada." } end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil não carregado." } end
	local owned = inv.OwnedPotions[potion.Id] or 0
	if owned < 1 then return { Success = false, Error = "Você não possui esta poção no inventário." } end

	if owned == 1 then
		inv.OwnedPotions[potion.Id] = nil
	else
		inv.OwnedPotions[potion.Id] = owned - 1
	end

	local now = os.time()
	if inv.ActivePotion and inv.ActivePotion.Id == potion.Id and inv.ActivePotion.ExpiresAt > now then
		inv.ActivePotion.ExpiresAt =
			math.min(now + MAX_POTION_STACK_SECONDS, inv.ActivePotion.ExpiresAt + potion.DurationSeconds)
	else
		inv.ActivePotion = {
			Id = potion.Id,
			Multiplier = potion.Multiplier,
			ExpiresAt = math.min(now + MAX_POTION_STACK_SECONDS, now + potion.DurationSeconds),
		}
	end
	ProfileDataService.NotifyClient(player)
	return { Success = true }
end

local function handleUpgradeSkill(
	player: Player,
	branchIdRaw: unknown
): { Success: boolean, Error: string?, Branch: string?, NewLevel: number? }
	if type(branchIdRaw) ~= "string" or SkillTreeConfig.ById[branchIdRaw] == nil then
		return { Success = false, Error = "Habilidade inválida." }
	end
	local branchId = branchIdRaw :: SkillTreeConfig.SkillBranchId
	local branch = SkillTreeConfig.ById[branchId]
	if branch.Locked == true then
		return { Success = false, Error = branch.LockedReason or "Esta habilidade está bloqueada no momento!" }
	end
	local needsPass, passId = SkillTreeConfig.RequiresGamePass(branchId)
	if needsPass then
		local ok, has = pcall(function()
			return MarketplaceService:UserOwnsGamePassAsync(player.UserId, passId)
		end)
		if not (ok and has == true) then
			local passLabel = branch.GamePassName or branch.DisplayName
			return { Success = false, Error = "Exclusivo da Gamepass (" .. passLabel .. ")!" }
		end
	end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil não carregado." } end
	if type(inv.SkillTree) ~= "table" then inv.SkillTree = { RollSpeed = 0, Luck = 0, MultiRoll = 0 } end

	local nextTier = SkillTreeConfig.GetNextTier(inv.SkillTree, branchId :: any)
	if not nextTier then return { Success = false, Error = "Esta habilidade já está no nível máximo!" } end

	if not ProfileDataService.DeductDiamonds(player, nextTier.Cost) then
		return { Success = false, Error = "Diamantes insuficientes (" .. tostring(nextTier.Cost) .. " necessários)." }
	end

	(inv.SkillTree :: any)[branchId] = nextTier.Level
	ProfileDataService.NotifyClient(player)
	return { Success = true, Branch = branchId, NewLevel = nextTier.Level }
end

local function handleCraftImpossible(
	player: Player,
	itemIdRaw: unknown
): { Success: boolean, Error: string?, DisplayName: string? }
	if type(itemIdRaw) ~= "string" then return { Success = false, Error = "Item inválido." } end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil não carregado." } end

	local cosItem = CatalogItems.Items[itemIdRaw]
	local gearItem = WeaponsData.Items[itemIdRaw]
	local displayName: string
	local rarity: string
	local isCosmetic = false

	if cosItem then
		displayName = cosItem.DisplayName
		rarity = cosItem.Rarity
		isCosmetic = true
	elseif gearItem then
		displayName = gearItem.DisplayName
		rarity = gearItem.Rarity
	else
		return { Success = false, Error = "Item Impossível não encontrado." }
	end

	if rarity ~= "Impossible" then
		return { Success = false, Error = "Apenas itens Impossíveis podem ser forjados." }
	end

	local owned = if isCosmetic
		then ProfileDataService.HasCosmeticById(player, itemIdRaw)
		else ProfileDataService.HasGear(player, itemIdRaw)
	if owned then return { Success = false, Error = "Você já forjou este item!" } end

	local req = EconomyConfig.ImpossibleFragmentsRequired
	local curFrags = if type(inv.Fragments) == "table" then (inv.Fragments[itemIdRaw] or 0) else 0
	if curFrags < req then
		return { Success = false, Error = string.format("Faltam %d fragmentos (%d/%d).", req - curFrags, curFrags, req) }
	end

	local rem = curFrags - req
	inv.Fragments[itemIdRaw] = (if rem > 0 then rem else nil) :: any

	local prevGear = inv.EquippedGearId
	if isCosmetic and cosItem then
		ProfileDataService.AddCosmetic(player, cosItem.Category, cosItem.Id, cosItem.AssetId)
	elseif gearItem then
		ProfileDataService.AddGear(player, gearItem.Id, gearItem.AssetModelId)
		if prevGear == nil and inv.EquippedGearId == gearItem.Id then
			CustomizerService.EmitGearChanged(player, gearItem.Id)
		end
	end

	ProfileDataService.NotifyClient(player)
	local rInfo = Rarities.Impossible
	RemotesRegistry.Get().Roll.RollAnnounce:FireAllClients({
		PlayerName = player.DisplayName,
		ItemName = "FORJOU " .. displayName,
		Rarity = "Impossible",
		RarityDisplay = if rInfo then rInfo.DisplayName else "Impossível",
	})
	return { Success = true, DisplayName = displayName }
end

local function handleBuyDiamondItem(
	player: Player,
	shopIdRaw: unknown
): { Success: boolean, Error: string?, Message: string? }
	if type(shopIdRaw) ~= "string" then return { Success = false, Error = "Oferta inválida." } end
	local shopItem = EconomyConfig.DiamondShopById[shopIdRaw]
	if not shopItem then return { Success = false, Error = "Oferta não encontrada." } end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return { Success = false, Error = "Perfil não carregado." } end

	if shopItem.Kind == "RandomFragment" then
		local unownedIds: { { Id: string, Name: string } } = {}
		for _, item in ipairs(CatalogItems.GetAllItems()) do
			if item.Rarity == "Impossible" and not ProfileDataService.HasCosmeticById(player, item.Id) then
				table.insert(unownedIds, { Id = item.Id, Name = item.DisplayName })
			end
		end
		for _, w in ipairs(WeaponsData.GetAll()) do
			if w.Rarity == "Impossible" and not ProfileDataService.HasGear(player, w.Id) then
				table.insert(unownedIds, { Id = w.Id, Name = w.DisplayName })
			end
		end
		if #unownedIds == 0 then return { Success = false, Error = "Você já forjou todos os itens Impossíveis!" } end
		if not ProfileDataService.DeductDiamonds(player, shopItem.DiamondCost) then
			return { Success = false, Error = "Diamantes insuficientes!" }
		end
		local chosen = unownedIds[diamondRng:NextInteger(1, #unownedIds)]
		local totalFrags = ProfileDataService.AddFragment(player, chosen.Id, 1)
		ProfileDataService.NotifyClient(player)
		return {
			Success = true,
			Message = string.format(
				"+1 Fragmento de %s (%d/%d)!",
				chosen.Name,
				totalFrags,
				EconomyConfig.ImpossibleFragmentsRequired
			),
		}
	elseif shopItem.Kind == "Potion" then
		local potionId = tostring(shopItem.Value)
		if not EconomyConfig.Potions[potionId] then return { Success = false, Error = "Poção inválida." } end
		if not ProfileDataService.DeductDiamonds(player, shopItem.DiamondCost) then
			return { Success = false, Error = "Diamantes insuficientes!" }
		end
		inv.OwnedPotions[potionId] = (inv.OwnedPotions[potionId] or 0) + 1
		ProfileDataService.NotifyClient(player)
		return { Success = true, Message = "Poção guardada na aba Itens: " .. shopItem.DisplayName }
	elseif shopItem.Kind == "Coins" then
		local coins = tonumber(shopItem.Value) or 0
		if coins <= 0 then return { Success = false, Error = "Valor inválido." } end
		if not ProfileDataService.DeductDiamonds(player, shopItem.DiamondCost) then
			return { Success = false, Error = "Diamantes insuficientes!" }
		end
		ProfileDataService.AddCoins(player, coins)
		ProfileDataService.NotifyClient(player)
		return { Success = true, Message = string.format("+%d Coins adicionados!", coins) }
	end

	return { Success = false, Error = "Tipo de oferta desconhecido." }
end

local function executeRoll(player: Player, machineIdRaw: unknown): RollOutcomePayload
	if inFlightRoll[player] then return { Success = false, Error = "Giro já em andamento." } end
	inFlightRoll[player] = true
	local ok, result = pcall(executeRollInternal, player, machineIdRaw)
	inFlightRoll[player] = nil
	if not ok then
		warn("[RollService] Erro em executeRoll para", player.Name, result)
		return { Success = false, Error = "Erro interno no sorteio." }
	end
	return result
end

local function withActionLock<T>(_player: Player, actionName: string, fn: (Player, unknown) -> T): (Player, unknown) -> any
	return function(p: Player, arg: unknown): any
		if inFlightAction[p] then return { Success = false, Error = "Ação já em andamento." } end
		inFlightAction[p] = true
		local ok, result = pcall(fn, p, arg)
		inFlightAction[p] = nil
		if not ok then
			warn("[RollService] Erro em " .. actionName .. " para", p.Name, result)
			return { Success = false, Error = "Erro interno na operação." }
		end
		return result
	end
end

function RollService.Init()
	local remotes = RemotesRegistry.Get()
	remotes.Roll.RollRequest.OnServerInvoke = executeRoll
	remotes.Roll.BuyPotion.OnServerInvoke = function(player: Player, arg: unknown)
		return withActionLock(player, "BuyPotion", handleBuyPotion)(player, arg)
	end
	remotes.Roll.UsePotion.OnServerInvoke = function(player: Player, arg: unknown)
		return withActionLock(player, "UsePotion", handleUsePotion)(player, arg)
	end
	remotes.Roll.UpgradeSkill.OnServerInvoke = function(player: Player, arg: unknown)
		return withActionLock(player, "UpgradeSkill", handleUpgradeSkill)(player, arg)
	end
	remotes.Roll.CraftImpossible.OnServerInvoke = function(player: Player, arg: unknown)
		return withActionLock(player, "CraftImpossible", handleCraftImpossible)(player, arg)
	end
	remotes.Roll.BuyDiamondItem.OnServerInvoke = function(player: Player, arg: unknown)
		return withActionLock(player, "BuyDiamondItem", handleBuyDiamondItem)(player, arg)
	end

	Players.PlayerRemoving:Connect(function(player: Player)
		lastRollClock[player] = nil
		inFlightRoll[player] = nil
		inFlightAction[player] = nil
	end)
end

return RollService
