--!strict
-- CustomizerService.luau
-- Provador de Skins (avatar inicia SEM SKIN) + validação de posse no servidor + seleção de Gear.
-- Segue docs/skills/characters/lifecycle-and-animation.md na verificação pós-yield de personagem.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local CatalogItems = require(ReplicatedStorage.Config.CatalogItems)
local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local SkinRating = require(ReplicatedStorage.Config.SkinRating)
local ProfileDataService = require(script.Parent.ProfileDataService)

type SavedSkinData = ProfileDataService.SavedSkinData

local NEUTRAL_SKIN = Color3.fromRGB(230, 230, 230)
local NEUTRAL_TORSO = Color3.fromRGB(165, 165, 175)
local NEUTRAL_LEGS = Color3.fromRGB(120, 120, 135)

local CustomizerService = {}
local gearSelectedListeners: { (player: Player, gearId: string) -> () } = {}
local appearanceAppliedListeners: { (player: Player) -> () } = {}
local lastActionClock: { [Player]: number } = {}
local applyTokens: { [Player]: number } = {}
local COSMETIC_RATE_LIMIT = 0.25

local function allowAction(player: Player): boolean
	local now = os.clock()
	if now - (lastActionClock[player] or 0) < COSMETIC_RATE_LIMIT then return false end
	lastActionClock[player] = now
	return true
end

function CustomizerService.OnGearSelected(callback: (player: Player, gearId: string) -> ())
	table.insert(gearSelectedListeners, callback)
end

function CustomizerService.OnAppearanceApplied(callback: (player: Player) -> ())
	table.insert(appearanceAppliedListeners, callback)
end

function CustomizerService.EmitGearChanged(player: Player, gearId: string)
	for _, cb in ipairs(gearSelectedListeners) do
		task.spawn(cb, player, gearId)
	end
end

local function updateOverheadSkinRating(player: Player, skinData: SavedSkinData?)
	local character = player.Character
	if not character then return end

	task.spawn(function()
		local head = character:FindFirstChild("Head") or character:WaitForChild("Head", 5)
		if not head or not head:IsA("BasePart") or player.Character ~= character then return end

		local existing = head:FindFirstChild("SkinOverallTag")
		if existing then existing:Destroy() end

		local rating = SkinRating.Evaluate(skinData)

		local billboard = Instance.new("BillboardGui")
		billboard.Name = "SkinOverallTag"
		billboard.Adornee = head
		billboard.Size = UDim2.fromOffset(108, 26)
		billboard.StudsOffset = Vector3.new(0, 2.35, 0)
		billboard.MaxDistance = 65
		billboard.AlwaysOnTop = false

		local badge = Instance.new("Frame")
		badge.Size = UDim2.fromScale(1, 1)
		badge.BackgroundColor3 = Color3.fromRGB(16, 19, 27)
		badge.BackgroundTransparency = 0.14
		badge.BorderSizePixel = 0

		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = badge

		local stroke = Instance.new("UIStroke")
		stroke.Color = rating.Color
		stroke.Thickness = 1.6
		stroke.Parent = badge

		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.fromScale(1, 1)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.FredokaOne
		lbl.Text = "SKIN " .. rating.Grade
		lbl.TextColor3 = rating.Color
		lbl.TextSize = 14
		lbl.TextStrokeTransparency = 0.4
		lbl.Parent = badge

		badge.Parent = billboard
		billboard.Parent = head
	end)
end

local function createBlankDescription(): HumanoidDescription
	local d = Instance.new("HumanoidDescription")
	d.HeadColor, d.LeftArmColor, d.RightArmColor = NEUTRAL_SKIN, NEUTRAL_SKIN, NEUTRAL_SKIN
	d.TorsoColor = NEUTRAL_TORSO
	d.LeftLegColor, d.RightLegColor = NEUTRAL_LEGS, NEUTRAL_LEGS
	d.HairAccessory, d.HatAccessory, d.BackAccessory = "", "", ""
	d.FaceAccessory, d.NeckAccessory, d.ShouldersAccessory = "", "", ""
	d.FrontAccessory, d.WaistAccessory = "", ""
	d.Shirt, d.Pants, d.GraphicTShirt = 0, 0, 0
	d.Face = 0
	return d
end

local function joinIds(ids: { number }): string
	local parts: { string } = {}
	for _, id in ipairs(ids) do
		if type(id) == "number" and id > 0 then table.insert(parts, tostring(math.floor(id))) end
	end
	return table.concat(parts, ",")
end

local function filterOwnedIds(
	player: Player,
	list: unknown,
	cap: number,
	expectedCategory: CatalogItems.CosmeticCategory
): { number }
	local out: { number } = {}
	if type(list) ~= "table" then return out end
	for _, id in ipairs(list :: { any }) do
		if #out >= cap then break end
		if type(id) == "number" and ProfileDataService.HasCosmeticAsset(player, id) then
			local item = CatalogItems.GetByAssetId(id)
			if item and item.Category == expectedCategory then table.insert(out, id) end
		end
	end
	return out
end

local function validateSkin(player: Player, raw: any): (SavedSkinData?, string?)
	if type(raw) ~= "table" then return nil, "Dados inválidos." end
	local name = if type(raw.Name) == "string" then string.sub(raw.Name, 1, 24) else "Minha Skin"
	if #name == 0 then name = "Minha Skin" end

	local function checkSlot(
		id: unknown,
		label: string,
		expectedCategory: CatalogItems.CosmeticCategory
	): (number?, string?)
		if id == nil then return nil, nil end
		if type(id) ~= "number" or id <= 0 or not ProfileDataService.HasCosmeticAsset(player, id) then
			return nil, "Você não possui " .. label .. "."
		end
		local item = CatalogItems.GetByAssetId(id)
		if not item or item.Category ~= expectedCategory then return nil, "Item incompatível com " .. label .. "." end
		return id, nil
	end

	local hairId, err1 = checkSlot(raw.HairId, "este cabelo", "Hair")
	if err1 then return nil, err1 end
	local faceId, errFace = checkSlot(raw.FaceId, "este rosto", "Face")
	if errFace then return nil, errFace end
	local shirtId, err2 = checkSlot(raw.ShirtId, "esta camisa", "Shirt")
	if err2 then return nil, err2 end
	local pantsId, err3 = checkSlot(raw.PantsId, "esta calça", "Pants")
	if err3 then return nil, err3 end

	local skinToneId: string? = nil
	if type(raw.SkinToneId) == "string" and CatalogItems.IsValidSkinTone(raw.SkinToneId) then
		skinToneId = raw.SkinToneId
	end

	return {
		Name = name,
		HairId = hairId,
		HatIds = filterOwnedIds(player, raw.HatIds, 3, "Hat"),
		FaceId = faceId,
		SkinToneId = skinToneId,
		ShirtId = shirtId,
		PantsId = pantsId,
		AccessoryIds = filterOwnedIds(player, raw.AccessoryIds, 3, "Accessory"),
	},
		nil
end

local function buildDescriptionFromSkin(skinData: SavedSkinData?): HumanoidDescription
	local desc = createBlankDescription()
	if skinData then
		if skinData.SkinToneId and CatalogItems.IsValidSkinTone(skinData.SkinToneId) then
			local col = CatalogItems.GetSkinToneColor(skinData.SkinToneId)
			desc.HeadColor, desc.LeftArmColor, desc.RightArmColor = col, col, col
			if skinData.SkinToneId ~= "ClassicNeutral" then
				desc.TorsoColor, desc.LeftLegColor, desc.RightLegColor = col, col, col
			end
		end
		if skinData.HairId then desc.HairAccessory = tostring(skinData.HairId) end
		if #skinData.HatIds > 0 then desc.HatAccessory = joinIds(skinData.HatIds) end
		if skinData.FaceId then desc.Face = skinData.FaceId end
		if skinData.ShirtId then desc.Shirt = skinData.ShirtId end
		if skinData.PantsId then desc.Pants = skinData.PantsId end
		if #skinData.AccessoryIds > 0 then desc.BackAccessory = joinIds(skinData.AccessoryIds) end
	end
	return desc
end

local function buildCurrentDescription(player: Player): HumanoidDescription
	local inv = ProfileDataService.GetInventory(player)
	if inv and inv.EquippedSkin and inv.SavedSkins[inv.EquippedSkin] then
		return buildDescriptionFromSkin(inv.SavedSkins[inv.EquippedSkin])
	end
	return buildDescriptionFromSkin(nil)
end

function CustomizerService.ApplyAppearance(player: Player, skinData: SavedSkinData?)
	local character = player.Character
	local humanoid = if character then character:FindFirstChildOfClass("Humanoid") else nil
	if not humanoid or humanoid.Health <= 0 then return end

	local myToken = (applyTokens[player] or 0) + 1
	applyTokens[player] = myToken

	local desc = buildDescriptionFromSkin(skinData)
	local ok, err = pcall(function()
		humanoid:ApplyDescription(desc)
	end)
	if not ok then
		warn("[CustomizerService] ApplyDescription falhou para", player.Name, err)
		if skinData ~= nil and player.Character == character and humanoid.Parent and applyTokens[player] == myToken then
			local safeDesc = buildDescriptionFromSkin({
				Name = skinData.Name,
				HatIds = {},
				AccessoryIds = {},
				SkinToneId = skinData.SkinToneId,
			})
			local okSafe, errSafe = pcall(function()
				humanoid:ApplyDescription(safeDesc)
			end)
			if not okSafe then
				warn("[CustomizerService] Fallback ApplyDescription falhou para", player.Name, errSafe)
			end
		end
	end

	-- Verifica validade pós-yield antes de atualizar tag/listeners (evita corrida em respawn/troca rápida)
	if player.Character ~= character or not humanoid.Parent or applyTokens[player] ~= myToken then return end

	updateOverheadSkinRating(player, skinData)
	for _, cb in ipairs(appearanceAppliedListeners) do
		task.spawn(cb, player)
	end
end

local function applyCurrentSkin(player: Player)
	local inv = ProfileDataService.GetInventory(player)
	if inv and inv.EquippedSkin and inv.SavedSkins[inv.EquippedSkin] then
		CustomizerService.ApplyAppearance(player, inv.SavedSkins[inv.EquippedSkin])
	else
		CustomizerService.ApplyAppearance(player, nil)
	end
end

-- Spawna o jogador JÁ com a skin do jogo (nunca aparece a skin do Roblox antes!)
local function spawnWithInGameSkin(player: Player)
	if player.Parent == nil then return end
	local desc = buildCurrentDescription(player)
	local ok, err = pcall(function()
		player:LoadCharacterWithHumanoidDescription(desc)
	end)
	if not ok then
		warn("[CustomizerService] LoadCharacterWithHumanoidDescription falhou para", player.Name, err)
		if player:IsDescendantOf(game) then
			local okBlank, errBlank = pcall(function()
				player:LoadCharacterWithHumanoidDescription(createBlankDescription())
			end)
			if not okBlank and player:IsDescendantOf(game) then
				warn(
					"[CustomizerService] LoadCharacterWithHumanoidDescription(blank) falhou para",
					player.Name,
					errBlank
				)
				player:LoadCharacter()
			end
		end
	end
end

local function onCharacterAdded(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if not humanoid or player.Character ~= character then return end

	local inv = ProfileDataService.GetInventory(player)
	local skinData = if inv and inv.EquippedSkin then inv.SavedSkins[inv.EquippedSkin] else nil
	updateOverheadSkinRating(player, skinData)

	humanoid.Died:Connect(function()
		task.delay(math.max(1.5, Players.RespawnTime), function()
			if player.Parent ~= nil and player.Character == character then spawnWithInGameSkin(player) end
		end)
	end)
end

local function bindPlayer(player: Player)
	player.CharacterAdded:Connect(function(char: Model)
		task.spawn(onCharacterAdded, player, char)
	end)
	if player.Character then task.spawn(onCharacterAdded, player, player.Character) end
end

function CustomizerService.Init()
	-- Desativa auto-spawn com avatar padrão do Roblox para nascer direto com a skin do jogo
	Players.CharacterAutoLoads = false

	local remotes = RemotesRegistry.Get()

	remotes.Cosmetic.SaveSkin.OnServerInvoke = function(player: Player, rawSkin: unknown)
		if not allowAction(player) then return { Success = false, Error = "Aguarde um instante." } end
		local valid, err = validateSkin(player, rawSkin)
		if not valid then return { Success = false, Error = err } end
		local ok, saveErr = ProfileDataService.SaveSkin(player, valid.Name, valid)
		if not ok then return { Success = false, Error = saveErr } end
		local inv = ProfileDataService.GetInventory(player)
		if inv then
			inv.EquippedSkin = valid.Name
			ProfileDataService.NotifyClient(player)
		end
		CustomizerService.ApplyAppearance(player, valid)
		return { Success = true, SkinName = valid.Name }
	end

	remotes.Cosmetic.DeleteSkin.OnServerInvoke = function(player: Player, skinName: unknown)
		if not allowAction(player) then return { Success = false } end
		if type(skinName) ~= "string" then return { Success = false } end
		local ok = ProfileDataService.DeleteSkin(player, skinName)
		if ok then applyCurrentSkin(player) end
		return { Success = ok }
	end

	remotes.Cosmetic.ApplySkin.OnServerEvent:Connect(function(player: Player, skinName: unknown)
		if not allowAction(player) then return end
		if type(skinName) ~= "string" then return end
		local inv = ProfileDataService.GetInventory(player)
		if not inv or not inv.SavedSkins[skinName] then return end
		inv.EquippedSkin = skinName
		CustomizerService.ApplyAppearance(player, inv.SavedSkins[skinName])
		ProfileDataService.NotifyClient(player)
	end)

	remotes.Cosmetic.ClearSkin.OnServerEvent:Connect(function(player: Player)
		if not allowAction(player) then return end
		local inv = ProfileDataService.GetInventory(player)
		if inv then
			inv.EquippedSkin = nil
			ProfileDataService.NotifyClient(player)
		end
		CustomizerService.ApplyAppearance(player, nil)
	end)

	remotes.Combat.SelectGear.OnServerInvoke = function(player: Player, gearId: unknown)
		if not allowAction(player) then return { Success = false, Error = "Aguarde um instante." } end
		if
			type(gearId) ~= "string"
			or not WeaponsData.GetById(gearId)
			or not ProfileDataService.HasGear(player, gearId)
		then
			return { Success = false, Error = "Gear inválida ou não possuída." }
		end
		local inv = ProfileDataService.GetInventory(player)
		if not inv then return { Success = false } end
		inv.EquippedGearId = gearId
		ProfileDataService.NotifyClient(player)
		for _, cb in ipairs(gearSelectedListeners) do
			task.spawn(cb, player, gearId)
		end
		return { Success = true, GearId = gearId }
	end

	Players.PlayerAdded:Connect(bindPlayer)
	Players.PlayerRemoving:Connect(function(player: Player)
		lastActionClock[player] = nil
		applyTokens[player] = nil
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		bindPlayer(player)
	end
	ProfileDataService.OnProfileLoaded(function(player: Player)
		spawnWithInGameSkin(player)
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		if ProfileDataService.GetInventory(player) ~= nil and player.Character == nil then
			task.spawn(spawnWithInGameSkin, player)
		end
	end
end

return CustomizerService
