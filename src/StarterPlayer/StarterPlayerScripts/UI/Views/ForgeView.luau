--!strict
-- ForgeView.luau
-- Forja Impossível (5 Fragmentos -> cria o item Impossível completo) + Loja de Diamantes.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local CatalogItems = require(Config:WaitForChild("CatalogItems"))
local WeaponsData = require(Config:WaitForChild("WeaponsData"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local ViewportPreview = require(UIFolder:WaitForChild("ViewportPreview"))
local PotionModels3D = require(UIFolder:WaitForChild("PotionModels3D"))
local HUDIcons = require(UIFolder:WaitForChild("HUDIcons"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local RollController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("RollController"))

local ForgeView = {}

type ImpossibleEntry = {
	Id: string,
	DisplayName: string,
	Subtitle: string,
	AssetId: number,
	IsGear: boolean,
	Owned: boolean,
	Fragments: number,
}

local function hasCosmetic(inv: any, id: string): boolean
	if not inv or type(inv.Cosmetics) ~= "table" then return false end
	for _, bucket in pairs(inv.Cosmetics) do
		if bucket[id] ~= nil then return true end
	end
	return false
end

function ForgeView.Render(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	local inv = ctx.GetInventory()
	if not inv then return end

	local reqFrags = EconomyConfig.ImpossibleFragmentsRequired
	local diamonds = math.floor(inv.Diamonds or 0)
	local compact = ctx.IsCompactLayout()
	local impColor = if Rarities.Impossible then Rarities.Impossible.Color else Color3.fromRGB(255, 32, 128)

	ctx.SetHeaderTitle(
		if compact then "Forja Impossível" else ("Forja Impossível  •  ◆ " .. tostring(diamonds) .. " Diamantes")
	)
	ctx.SetFooterActions({
		{
			Key = "E",
			Label = "Ir para Caixas",
			Callback = function()
				if ctx.OpenTab then ctx.OpenTab("Roll") end
			end,
		},
	})

	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "ForgeScroll"
	scroll.Size = UDim2.fromScale(1, 1)
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.ScrollBarThickness = 5
	scroll.ScrollBarImageColor3 = UITheme.Colors.BorderActive
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	scroll.Parent = container

	local sPad = Instance.new("UIPadding")
	sPad.PaddingTop, sPad.PaddingBottom = UDim.new(0, 4), UDim.new(0, 14)
	sPad.PaddingLeft, sPad.PaddingRight = UDim.new(0, 4), UDim.new(0, 12)
	sPad.Parent = scroll

	local vLayout = Instance.new("UIListLayout")
	vLayout.SortOrder = Enum.SortOrder.LayoutOrder
	vLayout.Padding = UDim.new(0, 14)
	vLayout.Parent = scroll

	-- ── 1. BANNER EXPLICATIVO ────────────────────────────────────────────────
	local banner = Instance.new("Frame")
	banner.LayoutOrder = 1
	banner.Size = UDim2.fromScale(1, 0)
	banner.AutomaticSize = Enum.AutomaticSize.Y
	banner.BackgroundColor3 = Color3.fromRGB(28, 16, 26)
	banner.BorderSizePixel = 0
	UITheme.Corner(banner, 11)
	UITheme.Stroke(banner, impColor, 1.4, 0.25)
	local bPad = Instance.new("UIPadding")
	bPad.PaddingTop, bPad.PaddingBottom = UDim.new(0, 8), UDim.new(0, 8)
	bPad.PaddingLeft, bPad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
	bPad.Parent = banner
	banner.Parent = scroll

	local bText = Instance.new("TextLabel")
	bText.Size = UDim2.fromScale(1, 0)
	bText.AutomaticSize = Enum.AutomaticSize.Y
	bText.BackgroundTransparency = 1
	bText.Font = Enum.Font.GothamMedium
	bText.Text = string.format(
		"RARIDADE IMPOSSÍVEL (1/1.000.000): Ao cair um item Impossível nas Caixas, você ganha Fragmentos dele. Colete %d/%d Fragmentos para Forjar o item completo!",
		reqFrags,
		reqFrags
	)
	bText.TextColor3 = Color3.fromRGB(255, 200, 228)
	bText.TextSize = if compact then 11 else 12
	bText.TextWrapped = true
	bText.TextXAlignment = Enum.TextXAlignment.Left
	bText.Parent = banner

	-- ── 2. RECEITAS DE FORJA IMPOSSÍVEL ──────────────────────────────────────
	local forgeEntries: { ImpossibleEntry } = {}
	local fragsTable = inv.Fragments or {}

	for _, w in ipairs(WeaponsData.GetAll()) do
		if w.Rarity == "Impossible" then
			table.insert(forgeEntries, {
				Id = w.Id,
				DisplayName = w.DisplayName,
				Subtitle = "GEAR • " .. w.RoleTag,
				AssetId = w.AssetModelId,
				IsGear = true,
				Owned = inv.Gears[w.Id] ~= nil,
				Fragments = math.floor(fragsTable[w.Id] or 0),
			})
		end
	end
	for _, item in ipairs(CatalogItems.GetAllItems()) do
		if item.Rarity == "Impossible" then
			table.insert(forgeEntries, {
				Id = item.Id,
				DisplayName = item.DisplayName,
				Subtitle = CatalogItems.GetCategoryLabel(item.Category),
				AssetId = item.AssetId,
				IsGear = false,
				Owned = hasCosmetic(inv, item.Id),
				Fragments = math.floor(fragsTable[item.Id] or 0),
			})
		end
	end

	table.sort(forgeEntries, function(a, b)
		if a.Owned ~= b.Owned then return not a.Owned end
		if a.Fragments ~= b.Fragments then return a.Fragments > b.Fragments end
		return a.DisplayName < b.DisplayName
	end)

	local gridWrap = Instance.new("Frame")
	gridWrap.Name = "ImpossibleRecipesGrid"
	gridWrap.LayoutOrder = 2
	gridWrap.Size = UDim2.fromScale(1, 0)
	gridWrap.AutomaticSize = Enum.AutomaticSize.Y
	gridWrap.BackgroundTransparency = 1
	gridWrap.Parent = scroll

	local grid = Instance.new("UIGridLayout")
	grid.CellSize = if compact then UDim2.fromOffset(150, 182) else UDim2.fromOffset(204, 210)
	grid.CellPadding = UDim2.fromOffset(if compact then 10 else 12, if compact then 10 else 12)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = gridWrap

	for idx, entry in ipairs(forgeEntries) do
		local ready = (not entry.Owned) and (entry.Fragments >= reqFrags)
		local card = Instance.new("Frame")
		card.Name = "Forge_" .. entry.Id
		card.LayoutOrder = idx
		card.BackgroundColor3 = UITheme.Colors.CardBg
		card.BorderSizePixel = 0
		card.ClipsDescendants = true
		UITheme.Corner(card, 11)
		local borderCol = if entry.Owned
			then UITheme.Colors.EquippedGreen
			elseif ready then Color3.fromRGB(255, 215, 95)
			else impColor
		UITheme.Stroke(
			card,
			borderCol,
			if ready or entry.Owned then 1.8 else 1.2,
			if entry.Owned or ready then 0 else 0.4
		)
		UITheme.ApplySoftGlow(card, if entry.Owned then UITheme.Colors.EquippedGreen else impColor, 0.86)
		card.Parent = gridWrap

		local badge = Instance.new("TextLabel")
		badge.Size = UDim2.new(1, -16, 0, 16)
		badge.Position = UDim2.fromOffset(8, 7)
		badge.BackgroundTransparency = 1
		badge.Font = Enum.Font.GothamBold
		badge.Text = entry.Subtitle .. " • IMPOSSÍVEL"
		badge.TextColor3 = impColor
		badge.TextSize = 10
		badge.TextXAlignment = Enum.TextXAlignment.Left
		badge.TextTruncate = Enum.TextTruncate.AtEnd
		badge.ZIndex = 5
		badge.Parent = card

		local thumb =
			ViewportPreview.CreateAssetThumbnail(card, entry.AssetId, not entry.Owned and entry.Fragments == 0)
		thumb.Size = UDim2.fromScale(0.7, 0.42)
		thumb.Position = UDim2.fromScale(0.5, 0.34)
		thumb.ZIndex = 4

		local nameLbl = Instance.new("TextLabel")
		nameLbl.Size = UDim2.new(1, -16, 0, 20)
		nameLbl.Position = UDim2.new(0, 8, 1, -86)
		nameLbl.BackgroundTransparency = 1
		nameLbl.Font = Enum.Font.GothamBold
		nameLbl.Text = entry.DisplayName
		nameLbl.TextColor3 = UITheme.Colors.TextPrimary
		nameLbl.TextSize = 13
		nameLbl.TextTruncate = Enum.TextTruncate.AtEnd
		nameLbl.ZIndex = 5
		nameLbl.Parent = card

		-- Barra de progresso X/5 Fragmentos
		local barBg = Instance.new("Frame")
		barBg.Size = UDim2.new(1, -18, 0, 14)
		barBg.Position = UDim2.new(0, 9, 1, -60)
		barBg.BackgroundColor3 = Color3.fromRGB(24, 27, 38)
		barBg.BorderSizePixel = 0
		barBg.ZIndex = 5
		UITheme.Corner(barBg, 7)
		barBg.Parent = card

		local ratio = if entry.Owned then 1 else math.clamp(entry.Fragments / reqFrags, 0, 1)
		local barFill = Instance.new("Frame")
		barFill.Size = UDim2.fromScale(ratio, 1)
		barFill.BackgroundColor3 = if entry.Owned
			then UITheme.Colors.EquippedGreen
			elseif ready then Color3.fromRGB(255, 204, 64)
			else impColor
		barFill.BorderSizePixel = 0
		barFill.ZIndex = 6
		UITheme.Corner(barFill, 7)
		barFill.Parent = barBg

		local fragLbl = Instance.new("TextLabel")
		fragLbl.Size = UDim2.fromScale(1, 1)
		fragLbl.BackgroundTransparency = 1
		fragLbl.Font = Enum.Font.GothamBold
		fragLbl.Text = if entry.Owned
			then "COMPLETO ✓"
			else string.format("%d / %d Fragmentos", math.min(entry.Fragments, reqFrags), reqFrags)
		fragLbl.TextColor3 = Color3.fromRGB(245, 248, 255)
		fragLbl.TextSize = 10
		fragLbl.ZIndex = 7
		fragLbl.Parent = barBg

		local craftBtn = Instance.new("TextButton")
		craftBtn.Name = "CraftBtn_" .. entry.Id
		craftBtn.Size = UDim2.new(1, -18, 0, 32)
		craftBtn.Position = UDim2.new(0, 9, 1, -40)
		craftBtn.AutoButtonColor = false
		craftBtn.BorderSizePixel = 0
		craftBtn.Font = Enum.Font.FredokaOne
		craftBtn.TextSize = 13
		craftBtn.ZIndex = 6
		UITheme.Corner(craftBtn, 8)
		craftBtn.Parent = card

		if entry.Owned then
			craftBtn.BackgroundColor3 = Color3.fromRGB(26, 48, 36)
			craftBtn.Text = "FORJADO ✓"
			craftBtn.TextColor3 = UITheme.Colors.EquippedGreen
		elseif ready then
			craftBtn.BackgroundColor3 = impColor
			craftBtn.Text = "FORJAR AGORA!"
			craftBtn.TextColor3 = Color3.fromRGB(255, 255, 255)
			local st = UITheme.Stroke(craftBtn, Color3.fromRGB(255, 210, 235), 1.4)
			UITheme.HoverScale(craftBtn, st, Color3.fromRGB(255, 210, 235), UITheme.Colors.BorderActive)
			craftBtn.MouseButton1Click:Connect(function()
				local res = RollController.CraftImpossible(entry.Id)
				if res.Success then
					ctx.ShowToast(
						"FORJADO! " .. tostring(res.DisplayName) .. " adicionado ao inventário!",
						UITheme.Colors.Gold
					)
				else
					ctx.ShowToast(res.Error or "Não foi possível forjar.", UITheme.Colors.DangerRed)
				end
			end)
		else
			craftBtn.BackgroundColor3 = Color3.fromRGB(28, 31, 42)
			craftBtn.Text = "Faltam " .. tostring(reqFrags - entry.Fragments) .. " frag."
			craftBtn.TextColor3 = UITheme.Colors.TextMuted
		end
	end

	-- ── 3. LOJA DE DIAMANTES ("Skill Tree e entre outros") ───────────────────
	local shopTitle = Instance.new("TextLabel")
	shopTitle.LayoutOrder = 3
	shopTitle.Size = UDim2.new(1, 0, 0, 22)
	shopTitle.BackgroundTransparency = 1
	shopTitle.Font = Enum.Font.GothamBold
	shopTitle.Text = "LOJA DE DIAMANTES  •  ◆ " .. tostring(diamonds) .. " disponíveis"
	shopTitle.TextColor3 = Color3.fromRGB(115, 232, 255)
	shopTitle.TextSize = if compact then 12 else 14
	shopTitle.TextTruncate = Enum.TextTruncate.AtEnd
	shopTitle.TextXAlignment = Enum.TextXAlignment.Left
	shopTitle.Parent = scroll

	local shopRow = Instance.new("Frame")
	shopRow.Name = "DiamondShopRow"
	shopRow.LayoutOrder = 4
	shopRow.Size = UDim2.new(1, 0, 0, if compact then 0 else 132)
	shopRow.AutomaticSize = if compact then Enum.AutomaticSize.Y else Enum.AutomaticSize.None
	shopRow.BackgroundTransparency = 1
	shopRow.Parent = scroll

	local sLayout = Instance.new("UIListLayout")
	sLayout.FillDirection = if compact then Enum.FillDirection.Vertical else Enum.FillDirection.Horizontal
	if not compact then sLayout.HorizontalFlex = Enum.UIFlexAlignment.Fill end
	sLayout.SortOrder = Enum.SortOrder.LayoutOrder
	sLayout.Padding = UDim.new(0, 12)
	sLayout.Parent = shopRow

	for sIdx, offer in ipairs(EconomyConfig.DiamondShop) do
		local afford = diamonds >= offer.DiamondCost
		local offerCard = Instance.new("Frame")
		offerCard.Name = "Offer_" .. offer.Id
		offerCard.LayoutOrder = sIdx
		offerCard.Size = if compact then UDim2.new(1, 0, 0, 118) else UDim2.fromScale(0, 1)
		offerCard.BackgroundColor3 = Color3.fromRGB(18, 24, 34)
		offerCard.BorderSizePixel = 0
		UITheme.Corner(offerCard, 11)
		UITheme.Stroke(offerCard, Color3.fromRGB(58, 165, 225), 1.3, 0.35)
		offerCard.Parent = shopRow

		local iconBox = Instance.new("Frame")
		iconBox.Size = UDim2.fromOffset(74, 74)
		iconBox.Position = UDim2.fromOffset(10, 12)
		iconBox.BackgroundTransparency = 1
		iconBox.Parent = offerCard

		if offer.Kind == "Potion" then
			PotionModels3D.Create(iconBox, tostring(offer.Value), true)
		elseif offer.Kind == "RandomFragment" then
			HUDIcons.Forge(iconBox)
		else
			HUDIcons.Coin(iconBox)
		end

		local oTitle = Instance.new("TextLabel")
		oTitle.Size = UDim2.new(1, -100, 0, 20)
		oTitle.Position = UDim2.fromOffset(90, 10)
		oTitle.BackgroundTransparency = 1
		oTitle.Font = Enum.Font.GothamBold
		oTitle.Text = offer.DisplayName
		oTitle.TextColor3 = UITheme.Colors.TextPrimary
		oTitle.TextSize = if compact then 13 else 14
		oTitle.TextTruncate = Enum.TextTruncate.AtEnd
		oTitle.TextXAlignment = Enum.TextXAlignment.Left
		oTitle.Parent = offerCard

		local oDesc = Instance.new("TextLabel")
		oDesc.Size = UDim2.new(1, -100, 0, 42)
		oDesc.Position = UDim2.fromOffset(90, 32)
		oDesc.BackgroundTransparency = 1
		oDesc.Font = Enum.Font.Gotham
		oDesc.Text = offer.Description
		oDesc.TextColor3 = UITheme.Colors.TextSecondary
		oDesc.TextSize = if compact then 10 else 11
		oDesc.TextWrapped = true
		oDesc.TextTruncate = Enum.TextTruncate.AtEnd
		oDesc.TextYAlignment = Enum.TextYAlignment.Top
		oDesc.TextXAlignment = Enum.TextXAlignment.Left
		oDesc.Parent = offerCard

		local buyBtn = Instance.new("TextButton")
		buyBtn.Size = UDim2.new(1, -20, 0, 32)
		buyBtn.Position = UDim2.new(0, 10, 1, -40)
		buyBtn.BackgroundColor3 = if afford then Color3.fromRGB(46, 178, 226) else Color3.fromRGB(34, 38, 52)
		buyBtn.Font = Enum.Font.FredokaOne
		buyBtn.Text = "COMPRAR  ◆ " .. tostring(offer.DiamondCost)
		buyBtn.TextColor3 = if afford then Color3.fromRGB(12, 16, 24) else UITheme.Colors.TextSecondary
		buyBtn.TextSize = 13
		buyBtn.AutoButtonColor = false
		buyBtn.BorderSizePixel = 0
		UITheme.Corner(buyBtn, 8)
		local bSt =
			UITheme.Stroke(buyBtn, if afford then Color3.fromRGB(160, 240, 255) else Color3.fromRGB(56, 62, 80), 1.2)
		UITheme.HoverScale(buyBtn, bSt, bSt.Color, UITheme.Colors.BorderActive)
		buyBtn.MouseButton1Click:Connect(function()
			local res = RollController.BuyDiamondItem(offer.Id)
			if res.Success then
				ctx.ShowToast(res.Message or "Compra realizada!", UITheme.Colors.EquippedGreen)
			else
				ctx.ShowToast(res.Error or "Não foi possível comprar.", UITheme.Colors.DangerRed)
			end
		end)
		buyBtn.Parent = offerCard
	end
end

return ForgeView
