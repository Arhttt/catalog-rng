--!strict
-- CollectionViews.luau
-- 1) RenderIndex: Enciclopédia com silhuetas escuras (???) e taxa 1/X no tema Dark Obsidian.
-- 2) RenderPotions: 3 Cards Verticais de Poções de Sorte (igual à referência) + [E] Comprar Poção.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local CatalogItems = require(Config:WaitForChild("CatalogItems"))
local WeaponsData = require(Config:WaitForChild("WeaponsData"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local CardFactory = require(UIFolder:WaitForChild("CardFactory"))
local PotionModels3D = require(UIFolder:WaitForChild("PotionModels3D"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local RollController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("RollController"))

local CollectionViews = {}
local indexFilter = "Todos"

function CollectionViews.RenderIndex(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	ctx.SetFooterActions({})

	local inv = ctx.GetInventory()
	local query = ctx.GetSearchQuery()

	local function hasCosmetic(id: string): boolean
		if not inv then return false end
		for _, bucket in pairs(inv.Cosmetics) do
			if bucket[id] ~= nil then return true end
		end
		return false
	end

	type IndexEntry = {
		RawId: string,
		Id: string,
		Title: string,
		Category: string,
		Rarity: string,
		AssetId: number,
		Owned: boolean,
	}

	local allEntries: { IndexEntry } = {}
	local counts: { [string]: number } = { Todos = 0, Desbloqueados = 0, Faltando = 0 }
	local ownedTotal = 0

	for _, weapon in ipairs(WeaponsData.GetAll()) do
		local owned = inv ~= nil and inv.Gears[weapon.Id] ~= nil
		counts.Todos += 1
		counts.Gear = (counts.Gear or 0) + 1
		if owned then
			ownedTotal += 1
			counts.Desbloqueados += 1
		else
			counts.Faltando += 1
		end
		table.insert(allEntries, {
			RawId = weapon.Id,
			Id = "IdxGear_" .. weapon.Id,
			Title = if owned then weapon.DisplayName else "??? (Gear)",
			Category = "Gear",
			Rarity = weapon.Rarity,
			AssetId = weapon.AssetModelId,
			Owned = owned,
		})
	end

	for _, item in ipairs(CatalogItems.GetAllItems()) do
		local owned = hasCosmetic(item.Id)
		local catLabel = CatalogItems.GetCategoryLabel(item.Category)
		counts.Todos += 1
		counts[item.Category] = (counts[item.Category] or 0) + 1
		if owned then
			ownedTotal += 1
			counts.Desbloqueados += 1
		else
			counts.Faltando += 1
		end
		table.insert(
			allEntries,
			{
				RawId = item.Id,
				Id = "IdxCos_" .. item.Id,
				Title = if owned then item.DisplayName else ("??? (" .. catLabel .. ")"),
				Category = item.Category,
				Rarity = item.Rarity,
				AssetId = item.AssetId,
				Owned = owned,
			} :: IndexEntry
		)
	end

	table.sort(allEntries, function(a, b)
		local ra = EconomyConfig.RarityOrder[a.Rarity] or 1
		local rb = EconomyConfig.RarityOrder[b.Rarity] or 1
		if ra ~= rb then return ra > rb end
		if a.Owned ~= b.Owned then return a.Owned end
		return a.Title < b.Title
	end)

	local pct = if counts.Todos > 0 then math.floor((ownedTotal / counts.Todos) * 100) else 0
	ctx.SetHeaderTitle(string.format("Index do Catálogo  •  %d/%d (%d%%)", ownedTotal, counts.Todos, pct))

	local compactIdx = ctx.IsCompactLayout()
	local filterBar = Instance.new("ScrollingFrame")
	filterBar.Size = UDim2.new(1, 0, 0, if compactIdx then 28 else 34)
	filterBar.BackgroundTransparency = 1
	filterBar.BorderSizePixel = 0
	filterBar.ScrollBarThickness = 0
	filterBar.AutomaticCanvasSize = Enum.AutomaticSize.X
	filterBar.CanvasSize = UDim2.new(0, 0, 0, 0)
	filterBar.Parent = container

	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, 7)
	list.Parent = filterBar

	local fPad = Instance.new("UIPadding")
	fPad.PaddingLeft, fPad.PaddingRight = UDim.new(0, 3), UDim.new(0, 3)
	fPad.Parent = filterBar

	local filters = {
		{ Key = "Todos", Label = "Todos" },
		{ Key = "Desbloqueados", Label = "Desbloqueados" },
		{ Key = "Faltando", Label = "Faltando" },
		{ Key = "Gear", Label = "Gears" },
		{ Key = "Hair", Label = "Cabelos" },
		{ Key = "Hat", Label = "Chapéus" },
		{ Key = "Face", Label = "Rostos" },
		{ Key = "Shirt", Label = "Camisas" },
		{ Key = "Pants", Label = "Calças" },
		{ Key = "Accessory", Label = "Acessórios" },
	}

	for idx, f in ipairs(filters) do
		local active = (indexFilter == f.Key)
		local cnt = counts[f.Key] or 0
		local btn = Instance.new("TextButton")
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(0, 28)
		btn.AutomaticSize = Enum.AutomaticSize.X
		btn.BackgroundColor3 = if active then Color3.fromRGB(36, 48, 70) else Color3.fromRGB(20, 23, 31)
		btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
		btn.Text = f.Label .. " (" .. tostring(cnt) .. ")"
		btn.TextColor3 = if active then Color3.fromRGB(165, 218, 255) else UITheme.Colors.TextSecondary
		btn.TextSize = 12
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		UITheme.Corner(btn, 14)
		UITheme.Stroke(
			btn,
			if active then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(42, 48, 62),
			if active then 1.4 else 1
		)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 11), UDim.new(0, 11)
		pad.Parent = btn
		btn.MouseButton1Click:Connect(function()
			indexFilter = f.Key
			ctx.Refresh()
		end)
		btn.Parent = filterBar
	end

	local scrollTop = if compactIdx then 34 else 44
	local scroll = ViewHelpers.CreateCardGrid(
		container,
		UDim2.new(1, 0, 1, -scrollTop),
		UDim2.fromOffset(0, scrollTop),
		compactIdx
	)
	local shown = 0

	for _, e in ipairs(allEntries) do
		if indexFilter == "Desbloqueados" and not e.Owned then continue end
		if indexFilter == "Faltando" and e.Owned then continue end
		if
			indexFilter ~= "Todos"
			and indexFilter ~= "Desbloqueados"
			and indexFilter ~= "Faltando"
			and e.Category ~= indexFilter
		then
			continue
		end
		if not ViewHelpers.MatchesSearch(e.Title .. " " .. e.Rarity, query) then continue end
		shown += 1

		local r = Rarities[e.Rarity]
		local denom = if r then r.ChanceDenominator else 1
		local frags = if inv and type(inv.Fragments) == "table" then (inv.Fragments[e.RawId] or 0) else 0
		local subStr = if (not e.Owned and e.Rarity == "Impossible" and frags > 0)
			then string.format("Impossível • Frag %d/%d", frags, EconomyConfig.ImpossibleFragmentsRequired)
			else ((if r then r.DisplayName else e.Rarity) .. " • 1/" .. tostring(denom))
		CardFactory.CreateItemCard({
			Parent = scroll,
			Name = e.Id,
			Title = e.Title,
			Subtitle = subStr,
			SubtitleColor = if e.Owned and r
				then r.Color
				elseif frags > 0 and r then r.Color
				else UITheme.Colors.TextMuted,
			GlowColor = if e.Owned and r then r.Color else nil,
			AssetId = e.AssetId,
			Locked = not e.Owned,
			Starred = e.Owned,
		})
	end

	if shown == 0 then
		ViewHelpers.CreateEmptyState(
			container,
			"Nenhum item encontrado neste filtro.\nTente selecionar outra categoria ou limpar a busca."
		)
	end
end

function CollectionViews.RenderPotions(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	local inv = ctx.GetInventory()
	local activeId = if inv
			and inv.ActivePotion
			and os.time() < inv.ActivePotion.ExpiresAt
		then inv.ActivePotion.Id
		else nil

	local compact = ctx.IsCompactLayout()
	local row = ViewHelpers.CreateShowcaseRow(container, compact)

	local function buySelected(potionId: string)
		local p = EconomyConfig.Potions[potionId]
		if not p then return end
		local res = RollController.BuyPotion(potionId)
		if res.Success then
			ctx.ShowToast("Guardada na aba Itens: " .. p.DisplayName, UITheme.Colors.EquippedGreen)
		else
			ctx.ShowToast(res.Error or "Coins insuficientes.", UITheme.Colors.DangerRed)
		end
	end

	local defs = {
		{
			Id = "SmallLuck",
			Color = Color3.fromRGB(78, 178, 232),
			Lower = "Brisa da Fortuna",
			Desc = "Dobra o peso de itens Raros, Épicos, Lendários, Míticos e Divinos durante 5 minutos.",
		},
		{
			Id = "LargeLuck",
			Color = Color3.fromRGB(152, 92, 235),
			Lower = "Elixir Arcano",
			Desc = "Multiplica sua sorte por 5× durante 5 minutos — ideal para buscar Lendários e Míticos.",
		},
		{
			Id = "LegendaryLuck",
			Color = Color3.fromRGB(235, 184, 62),
			Lower = "Bênção Celestial",
			Desc = "Multiplicador extremo de 10× por 3 minutos para caçar Dominus Empyreus e Rainbow Periastron.",
		},
	}

	local ownedPotions = if inv and inv.OwnedPotions then inv.OwnedPotions else {}

	for idx, entry in ipairs(defs) do
		local p = EconomyConfig.Potions[entry.Id]
		if not p then continue end
		local isSel = (ctx.SelectedPotion == entry.Id)
		local isActive = (activeId == entry.Id)
		local ownedCount = ownedPotions[entry.Id] or 0
		local caption = if isActive
			then "POÇÃO ATIVA ✓  •  Mochila: x" .. tostring(ownedCount)
			elseif ownedCount > 0 then (if compact
				then ("Na mochila: x" .. tostring(ownedCount))
				else ("Na mochila: x" .. tostring(ownedCount) .. "  •  [E] COMPRAR"))
			elseif isSel then (if compact
				then "SELECIONADA  •  Toque p/ comprar"
				else "SELECIONADA  •  [E] COMPRAR")
			else (if compact then "Toque para selecionar" else "Clique para selecionar")

		local card, art = UITheme.CreateShowcaseCard({
			Parent = row,
			Name = p.Id,
			LayoutOrder = idx,
			TopTitle = "Sorte ×" .. tostring(p.Multiplier),
			Subtitle = tostring(p.Cost) .. " Coins  •  " .. tostring(math.floor(p.DurationSeconds / 60)) .. " min",
			SubtitleColor = if isActive then UITheme.Colors.EquippedGreen else UITheme.Colors.WarmGold,
			LowerTitle = entry.Lower,
			Description = entry.Desc,
			BottomCaption = caption,
			AccentColor = entry.Color,
			Selected = isSel,
			OnSelect = function()
				if ctx.SelectedPotion == entry.Id then
					buySelected(entry.Id)
				else
					ctx.SelectedPotion = entry.Id
					ctx.Refresh()
				end
			end,
		})
		card.Size = if row:IsA("ScrollingFrame") then UDim2.new(0, 210, 1, -6) else UDim2.fromScale(0, 1)
		PotionModels3D.Create(art, entry.Id, true)
	end

	ctx.SetFooterActions({
		{
			Key = "E",
			Label = "Comprar Poção",
			Callback = function()
				buySelected(ctx.SelectedPotion)
			end,
		},
	})
end

return CollectionViews
