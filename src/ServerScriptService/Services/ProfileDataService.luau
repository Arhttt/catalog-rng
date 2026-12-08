--!strict
-- ProfileDataService.luau
-- Persistência com ProfileService (Session-Locking), reparo de dados na entrada e inventário dividido.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ProfileService = require(script.Parent.Parent.Libs.ProfileService)
local ProfileSanitizer = require(script.Parent.ProfileSanitizer)
local EconomyConfig = require(ReplicatedStorage.Config.EconomyConfig)
local SkillTreeConfig = require(ReplicatedStorage.Config.SkillTreeConfig)
local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)

export type SavedSkinData = {
	Name: string,
	HairId: number?,
	HatIds: { number },
	FaceId: number?,
	SkinToneId: string?,
	ShirtId: number?,
	PantsId: number?,
	AccessoryIds: { number },
}

export type ActivePotionData = {
	Id: string,
	Multiplier: number,
	ExpiresAt: number,
	RemainingSeconds: number?,
}

export type SkillTreeData = {
	RollSpeed: number,
	Luck: number,
	MultiRoll: number,
}

export type CosmeticEntry = { AssetId: number, ObtainedAt: number, Count: number }
export type GearEntry = { GearId: string, AssetId: number, ObtainedAt: number, Count: number }

export type PlayerInventory = {
	Cosmetics: {
		Hairs: { [string]: CosmeticEntry },
		Hats: { [string]: CosmeticEntry },
		Faces: { [string]: CosmeticEntry },
		Shirts: { [string]: CosmeticEntry },
		Pants: { [string]: CosmeticEntry },
		Accessories: { [string]: CosmeticEntry },
	},
	Gears: { [string]: GearEntry },
	OwnedPotions: { [string]: number },
	Coins: number,
	Diamonds: number,
	SkillTree: SkillTreeData,
	Fragments: { [string]: number },
	ShowGearInLobby: boolean,
	TotalRolls: { [string]: number },
	PityCounters: { [string]: number },
	LuckMultiplier: number,
	ActivePotion: ActivePotionData?,
	SavedSkins: { [string]: SavedSkinData },
	EquippedSkin: string?,
	EquippedGearId: string?,
	RedeemedCodes: { [string]: boolean },
	Kills: number,
	Deaths: number,
}

local CATEGORY_TO_BUCKET: { [string]: string } = {
	Hair = "Hairs",
	Hairs = "Hairs",
	Hat = "Hats",
	Hats = "Hats",
	Face = "Faces",
	Faces = "Faces",
	Shirt = "Shirts",
	Shirts = "Shirts",
	Pants = "Pants",
	Accessory = "Accessories",
	Accessories = "Accessories",
}

local PROFILE_TEMPLATE: PlayerInventory = {
	Cosmetics = { Hairs = {}, Hats = {}, Faces = {}, Shirts = {}, Pants = {}, Accessories = {} },
	Gears = {},
	OwnedPotions = {},
	Coins = EconomyConfig.StartingCoins,
	Diamonds = 0,
	SkillTree = { RollSpeed = 0, Luck = 0, MultiRoll = 0 },
	Fragments = {},
	ShowGearInLobby = true,
	TotalRolls = {},
	PityCounters = {},
	LuckMultiplier = 1,
	ActivePotion = nil,
	SavedSkins = {},
	EquippedSkin = nil,
	EquippedGearId = nil,
	RedeemedCodes = {},
	Kills = 0,
	Deaths = 0,
}

local ProfileStore = ProfileService.GetProfileStore("CatalogRNG_PlayerData_v1", PROFILE_TEMPLATE)
local profiles: { [number]: any } = {}
local readyCallbacks: { (player: Player, inv: PlayerInventory) -> () } = {}

local ProfileDataService = {}

local function sumTotalRolls(inv: PlayerInventory): number
	local total = 0
	if type(inv.TotalRolls) == "table" then
		for _, count in pairs(inv.TotalRolls) do
			if type(count) == "number" then
				total += count
			end
		end
	end
	return total
end

local function syncLeaderstats(player: Player, inv: PlayerInventory)
	local existingLs = player:FindFirstChild("leaderstats")
	local ls: Folder
	if existingLs and existingLs:IsA("Folder") then
		ls = existingLs
	else
		local folder = Instance.new("Folder")
		folder.Name = "leaderstats"
		folder.Parent = player
		ls = folder
	end
	local rollsVal = ls:FindFirstChild("Giros")
	if not rollsVal then
		local v = Instance.new("IntValue")
		v.Name = "Giros"
		v.Value = 0
		v.Parent = ls
		rollsVal = v
	end
	if rollsVal and rollsVal:IsA("IntValue") then rollsVal.Value = sumTotalRolls(inv) end

	local coinsVal = ls:FindFirstChild("Coins")
	if not coinsVal then
		local v = Instance.new("IntValue")
		v.Name = "Coins"
		v.Value = 0
		v.Parent = ls
		coinsVal = v
	end
	if coinsVal and coinsVal:IsA("IntValue") then coinsVal.Value = math.floor(inv.Coins or 0) end

	local diaVal = ls:FindFirstChild("Diamantes")
	if not diaVal then
		local v = Instance.new("IntValue")
		v.Name = "Diamantes"
		v.Value = 0
		v.Parent = ls
		diaVal = v
	end
	if diaVal and diaVal:IsA("IntValue") then diaVal.Value = math.floor(inv.Diamonds or 0) end
end

local function notifyClient(player: Player)
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return end
	syncLeaderstats(player, inv)
	RemotesRegistry.Get().Data.InventoryUpdated:FireClient(player, inv)
end

local function onPlayerAdded(player: Player)
	local profile = ProfileStore:LoadProfileAsync("Player_" .. tostring(player.UserId))
	if profile == nil then
		player:Kick("Falha ao carregar seus dados. Tente entrar novamente.")
		return
	end

	profile:AddUserId(player.UserId)
	profile:Reconcile()
	ProfileSanitizer.Repair(profile.Data, os.time())

	profile:ListenToRelease(function()
		profiles[player.UserId] = nil
		if player.Parent ~= nil then player:Kick("Sua sessão foi carregada em outro servidor.") end
	end)

	if player.Parent == nil then
		profile:Release()
		return
	end

	profiles[player.UserId] = profile
	notifyClient(player)
	for _, cb in ipairs(readyCallbacks) do
		task.spawn(cb, player, profile.Data :: PlayerInventory)
	end
end

function ProfileDataService.OnProfileLoaded(callback: (player: Player, inv: PlayerInventory) -> ())
	table.insert(readyCallbacks, callback)
end

function ProfileDataService.GetInventory(player: Player): PlayerInventory?
	local profile = profiles[player.UserId]
	return if profile then profile.Data :: PlayerInventory else nil
end

local function deepCopyTable<T>(tbl: T): T
	if type(tbl) ~= "table" then return tbl end
	local copy: { [any]: any } = {}
	for k, v in pairs(tbl :: any) do
		copy[k] = deepCopyTable(v)
	end
	return (copy :: any) :: T
end

function ProfileDataService.ResetProfile(player: Player): boolean
	local profile = profiles[player.UserId]
	if not profile then return false end
	local fresh = deepCopyTable(PROFILE_TEMPLATE)
	ProfileSanitizer.Repair(fresh, os.time())
	profile.Data = fresh
	notifyClient(player)
	return true
end

function ProfileDataService.NotifyClient(player: Player)
	notifyClient(player)
end

function ProfileDataService.AddCosmetic(player: Player, category: string, itemId: string, assetId: number): boolean
	local inv = ProfileDataService.GetInventory(player)
	local bucketName = CATEGORY_TO_BUCKET[category]
	if not inv or not bucketName then return false end

	local bucket = (inv.Cosmetics :: any)[bucketName] :: { [string]: CosmeticEntry }
	if bucket[itemId] then
		bucket[itemId].Count += 1
		return false
	end
	bucket[itemId] = { AssetId = assetId, ObtainedAt = os.time(), Count = 1 }
	return true
end

function ProfileDataService.AddGear(player: Player, gearId: string, assetId: number): boolean
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false end
	if inv.Gears[gearId] then
		inv.Gears[gearId].Count += 1
		return false
	end
	inv.Gears[gearId] = { GearId = gearId, AssetId = assetId, ObtainedAt = os.time(), Count = 1 }
	if inv.EquippedGearId == nil then inv.EquippedGearId = gearId end
	return true
end

function ProfileDataService.HasCosmeticAsset(player: Player, assetId: number): boolean
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false end
	for _, bucket in pairs(inv.Cosmetics) do
		for _, entry in pairs(bucket) do
			if entry.AssetId == assetId then return true end
		end
	end
	return false
end

function ProfileDataService.HasCosmeticById(player: Player, itemId: string): boolean
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false end
	for _, bucket in pairs(inv.Cosmetics) do
		if bucket[itemId] ~= nil then return true end
	end
	return false
end

function ProfileDataService.HasGear(player: Player, gearId: string): boolean
	local inv = ProfileDataService.GetInventory(player)
	return inv ~= nil and inv.Gears[gearId] ~= nil
end

local function isFiniteNumber(n: unknown): boolean
	return type(n) == "number" and n == n and math.abs(n) ~= math.huge
end

function ProfileDataService.AddCoins(player: Player, amount: number)
	if not isFiniteNumber(amount) or amount <= 0 then return end
	local inv = ProfileDataService.GetInventory(player)
	if inv then
		inv.Coins += math.floor(amount)
	end
end

function ProfileDataService.DeductCoins(player: Player, amount: number): boolean
	if not isFiniteNumber(amount) or amount < 0 then return false end
	local inv = ProfileDataService.GetInventory(player)
	local amt = math.floor(amount)
	if not inv or inv.Coins < amt then return false end
	inv.Coins -= amt
	return true
end

function ProfileDataService.AddDiamonds(player: Player, amount: number)
	if not isFiniteNumber(amount) or amount <= 0 then return end
	local inv = ProfileDataService.GetInventory(player)
	if inv then inv.Diamonds = (inv.Diamonds or 0) + math.floor(amount) end
end

function ProfileDataService.AddPotion(player: Player, potionId: string, amount: number): boolean
	if EconomyConfig.Potions[potionId] == nil then return false end
	if not isFiniteNumber(amount) or amount < 1 then return false end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false end
	if type(inv.OwnedPotions) ~= "table" then inv.OwnedPotions = {} end
	inv.OwnedPotions[potionId] = (inv.OwnedPotions[potionId] or 0) + math.floor(amount)
	return true
end

function ProfileDataService.DeductDiamonds(player: Player, amount: number): boolean
	if not isFiniteNumber(amount) or amount < 0 then return false end
	local inv = ProfileDataService.GetInventory(player)
	local amt = math.floor(amount)
	if not inv or (inv.Diamonds or 0) < amt then return false end
	inv.Diamonds -= amt
	return true
end

function ProfileDataService.AddFragment(player: Player, itemId: string, amount: number): number
	if not isFiniteNumber(amount) or amount <= 0 then return 0 end
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return 0 end
	if type(inv.Fragments) ~= "table" then inv.Fragments = {} end
	local nextCount = (inv.Fragments[itemId] or 0) + math.floor(amount)
	inv.Fragments[itemId] = nextCount
	return nextCount
end

function ProfileDataService.SaveSkin(player: Player, name: string, skinData: SavedSkinData): (boolean, string?)
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return false, "Perfil não carregado." end
	local count = 0
	for _ in pairs(inv.SavedSkins) do
		count += 1
	end
	if inv.SavedSkins[name] == nil and count >= EconomyConfig.MaxSavedSkins then
		return false, "Limite de " .. tostring(EconomyConfig.MaxSavedSkins) .. " skins atingido."
	end
	inv.SavedSkins[name] = skinData
	notifyClient(player)
	return true, nil
end

function ProfileDataService.DeleteSkin(player: Player, name: string): boolean
	local inv = ProfileDataService.GetInventory(player)
	if not inv or inv.SavedSkins[name] == nil then return false end
	inv.SavedSkins[name] = nil
	if inv.EquippedSkin == name then inv.EquippedSkin = nil end
	notifyClient(player)
	return true
end

function ProfileDataService.GetEffectiveLuck(player: Player): number
	local inv = ProfileDataService.GetInventory(player)
	if not inv then return 1 end
	local baseLuck = if isFiniteNumber(inv.LuckMultiplier) then math.max(1, inv.LuckMultiplier) else 1
	local mult = baseLuck + SkillTreeConfig.GetLuckBonus(inv.SkillTree)
	if inv.ActivePotion then
		if os.time() < inv.ActivePotion.ExpiresAt then
			local potMult = if isFiniteNumber(inv.ActivePotion.Multiplier)
				then math.max(1, inv.ActivePotion.Multiplier)
				else 1
			mult *= potMult
		else
			inv.ActivePotion = nil
		end
	end
	return math.clamp(mult, 1, EconomyConfig.MAX_EFFECTIVE_LUCK)
end

function ProfileDataService.Init()
	RemotesRegistry.Get().Data.GetInventory.OnServerInvoke = function(player: Player)
		return ProfileDataService.GetInventory(player)
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player: Player)
		local profile = profiles[player.UserId]
		if profile then
			-- Pausa e salva o tempo restante da poção ativa para restaurar na próxima entrada
			local inv = profile.Data :: PlayerInventory
			if inv and inv.ActivePotion then
				local rem = inv.ActivePotion.ExpiresAt - os.time()
				if rem > 0 then
					inv.ActivePotion.RemainingSeconds = rem
				else
					inv.ActivePotion = nil
				end
			end
			profile:Release()
		end
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		task.spawn(onPlayerAdded, player)
	end
end

return ProfileDataService
