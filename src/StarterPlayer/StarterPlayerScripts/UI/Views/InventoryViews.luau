--!strict
-- InventoryViews.luau
-- Renderiza os dois compartimentos separados (Gears vs Cosméticos) no tema Dark Obsidian.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local CatalogItems = require(Config:WaitForChild("CatalogItems"))
local WeaponsData = require(Config:WaitForChild("WeaponsData"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local CardFactory = require(UIFolder:WaitForChild("CardFactory"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local ZoneController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("ZoneController"))
local RollController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("RollController"))

local InventoryViews = {}

function InventoryViews.RenderGears(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	ctx.SetFooterActions({
		{
			Key = "E",
			Label = if ZoneController.IsInBattleZone() then "Sair da Arena" else "Entrar na Arena",
			Callback = function()
				if ZoneController.IsInBattleZone() then
					ZoneController.RequestExitArena()
				else
					ZoneController.RequestEnterArena()
				end
			end,
		},
	})

	local inv = ctx.GetInventory()
	if not inv then return end

	local catCounts: { [string]: number } = { Todos = 0 }
	for gearId in pairs(inv.Gears) do
		local w = WeaponsData.GetById(gearId)
		if w then
			catCounts.Todos += 1
			local grp = WeaponsData.GetArchetypeCategory(w.Archetype)
			catCounts[grp] = (catCounts[grp] or 0) + 1
		end
	end

	local filterBar = Instance.new("ScrollingFrame")
	filterBar.Size = UDim2.new(1, 0, 0, 34)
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
	list.Padding = UDim.new(0, 8)
	list.Parent = filterBar

	local fPad = Instance.new("UIPadding")
	fPad.PaddingLeft, fPad.PaddingRight = UDim.new(0, 3), UDim.new(0, 3)
	fPad.Parent = filterBar

	local cats = {
		{ Key = "Todos", Label = "Todos" },
		{ Key = "Melee", Label = "Corpo a Corpo" },
		{ Key = "Ranged", Label = "Distância" },
		{ Key = "Potion", Label = "Poções" },
		{ Key = "Magic", Label = "Cajados / Coils" },
	}
	for idx, cat in ipairs(cats) do
		local active = (ctx.GearFilter == cat.Key)
		local cnt = catCounts[cat.Key] or 0
		local btn = Instance.new("TextButton")
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(0, 28)
		btn.AutomaticSize = Enum.AutomaticSize.X
		btn.BackgroundColor3 = if active then Color3.fromRGB(36, 48, 70) else Color3.fromRGB(20, 23, 31)
		btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
		btn.Text = cat.Label .. " (" .. tostring(cnt) .. ")"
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
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
		pad.Parent = btn
		btn.MouseButton1Click:Connect(function()
			ctx.GearFilter = cat.Key
			ctx.Refresh()
		end)
		btn.Parent = filterBar
	end

	local lobbyShowOn = (inv.ShowGearInLobby ~= false)
	local lobbyToggle = Instance.new("TextButton")
	lobbyToggle.Name = "LobbyGearToggle"
	lobbyToggle.LayoutOrder = 99
	lobbyToggle.Size = UDim2.fromOffset(0, 28)
	lobbyToggle.AutomaticSize = Enum.AutomaticSize.X
	lobbyToggle.BackgroundColor3 = if lobbyShowOn then Color3.fromRGB(28, 62, 46) else Color3.fromRGB(36, 30, 38)
	lobbyToggle.Font = Enum.Font.GothamBold
	lobbyToggle.Text = "Mão no Lobby: " .. (if lobbyShowOn then "ON" else "OFF")
	lobbyToggle.TextColor3 = if lobbyShowOn then UITheme.Colors.EquippedGreen else Color3.fromRGB(235, 130, 138)
	lobbyToggle.TextSize = 12
	lobbyToggle.AutoButtonColor = false
	lobbyToggle.BorderSizePixel = 0
	UITheme.Corner(lobbyToggle, 14)
	UITheme.Stroke(lobbyToggle, if lobbyShowOn then UITheme.Colors.EquippedGreen else Color3.fromRGB(165, 70, 82), 1.3)
	local tPad = Instance.new("UIPadding")
	tPad.PaddingLeft, tPad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
	tPad.Parent = lobbyToggle
	lobbyToggle.MouseButton1Click:Connect(function()
		local remotes = RemotesRegistry.Get()
		local res = remotes.Combat.ToggleLobbyGear:InvokeServer()
		if res and res.Success then
			ctx.ShowToast(
				if res.ShowGearInLobby then "Gear visível na mão no Lobby!" else "Gear ocultada na mão no Lobby.",
				if res.ShowGearInLobby then UITheme.Colors.EquippedGreen else UITheme.Colors.TextSecondary
			)
		end
	end)
	lobbyToggle.Parent = filterBar

	local scroll =
		ViewHelpers.CreateCardGrid(container, UDim2.new(1, 0, 1, -44), UDim2.fromOffset(0, 44), ctx.IsCompactLayout())
	local remotes = RemotesRegistry.Get()
	local query = ctx.GetSearchQuery()

	local listItems: { { Weapon: WeaponsData.WeaponEntry, Entry: any } } = {}
	for gearId, entry in pairs(inv.Gears) do
		local weapon = WeaponsData.GetById(gearId)
		if not weapon then continue end
		if ctx.GearFilter ~= "Todos" and WeaponsData.GetArchetypeCategory(weapon.Archetype) ~= ctx.GearFilter then
			continue
		end
		if
			not ViewHelpers.MatchesSearch(weapon.DisplayName .. " " .. weapon.Rarity .. " " .. weapon.RoleTag, query)
		then
			continue
		end
		table.insert(listItems, { Weapon = weapon, Entry = entry })
	end

	table.sort(listItems, function(a, b)
		local ra = EconomyConfig.RarityOrder[a.Weapon.Rarity] or 1
		local rb = EconomyConfig.RarityOrder[b.Weapon.Rarity] or 1
		if ra ~= rb then return ra > rb end
		return a.Weapon.DisplayName < b.Weapon.DisplayName
	end)

	for _, pair in ipairs(listItems) do
		local weapon = pair.Weapon
		local entry = pair.Entry
		local r = Rarities[weapon.Rarity]
		local rColor = if r then r.Color else UITheme.Colors.TextSecondary

		CardFactory.CreateItemCard({
			Parent = scroll,
			Name = weapon.Id,
			Title = weapon.DisplayName,
			Subtitle = weapon.RoleTag .. " • " .. tostring(weapon.BaseDamage) .. " DMG",
			SubtitleColor = rColor,
			GlowColor = rColor,
			AssetId = weapon.AssetModelId,
			Equipped = inv.EquippedGearId == weapon.Id,
			EquippedText = "Equipada",
			CountBadge = if entry.Count > 1 then ("x" .. tostring(entry.Count)) else nil,
			Starred = (EconomyConfig.RarityOrder[weapon.Rarity] or 1) >= 5,
			OnClick = function()
				local res = remotes.Combat.SelectGear:InvokeServer(weapon.Id)
				if res and res.Success then
					local handHint = if inv.ShowGearInLobby ~= false then " — visível na mão!" else ""
					ctx.ShowToast(
						"Gear equipada: " .. weapon.DisplayName .. " (" .. weapon.RoleTag .. ")" .. handHint,
						UITheme.Colors.EquippedGreen
					)
				end
			end,
		})
	end

	if #listItems == 0 then
		ViewHelpers.CreateEmptyState(
			container,
			"Nenhuma Gear encontrada neste filtro.\nGire a Caixa de Gears para desbloquear novas armas e builds!",
			"Ir para Caixas",
			function()
				if ctx.OpenTab then ctx.OpenTab("Roll") end
			end
		)
	end
end

function InventoryViews.RenderCosmetics(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	ctx.SetFooterActions({})

	local inv = ctx.GetInventory()
	if not inv then return end

	-- Contagem real por categoria para exibir nos filtros
	local catCounts: { [string]: number } = { Todos = 0 }
	for _, bucket in pairs(inv.Cosmetics) do
		for itemId, _ in pairs(bucket) do
			local item = CatalogItems.Items[itemId]
			if item then
				catCounts.Todos += 1
				catCounts[item.Category] = (catCounts[item.Category] or 0) + 1
			end
		end
	end

	local filterBar = Instance.new("ScrollingFrame")
	filterBar.Size = UDim2.new(1, 0, 0, 34)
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
	list.Padding = UDim.new(0, 8)
	list.Parent = filterBar

	local fPad = Instance.new("UIPadding")
	fPad.PaddingLeft, fPad.PaddingRight = UDim.new(0, 3), UDim.new(0, 3)
	fPad.Parent = filterBar

	local cats = {
		{ Key = "Todos", Label = "Todos" },
		{ Key = "Hair", Label = "Cabelos" },
		{ Key = "Hat", Label = "Chapéus" },
		{ Key = "Face", Label = "Rostos" },
		{ Key = "Shirt", Label = "Camisas" },
		{ Key = "Pants", Label = "Calças" },
		{ Key = "Accessory", Label = "Acessórios" },
	}

	for idx, cat in ipairs(cats) do
		local active = (ctx.CosmeticFilter == cat.Key)
		local cnt = catCounts[cat.Key] or 0
		local btn = Instance.new("TextButton")
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(0, 28)
		btn.AutomaticSize = Enum.AutomaticSize.X
		btn.BackgroundColor3 = if active then Color3.fromRGB(36, 48, 70) else Color3.fromRGB(20, 23, 31)
		btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
		btn.Text = cat.Label .. " (" .. tostring(cnt) .. ")"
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
		pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
		pad.Parent = btn
		btn.MouseButton1Click:Connect(function()
			ctx.CosmeticFilter = cat.Key
			ctx.Refresh()
		end)
		btn.Parent = filterBar
	end

	local scroll =
		ViewHelpers.CreateCardGrid(container, UDim2.new(1, 0, 1, -44), UDim2.fromOffset(0, 44), ctx.IsCompactLayout())
	local query = ctx.GetSearchQuery()
	local shown = 0

	for _, bucket in pairs(inv.Cosmetics) do
		for itemId, entry in pairs(bucket) do
			local item = CatalogItems.Items[itemId]
			if not item then continue end
			if ctx.CosmeticFilter ~= "Todos" and item.Category ~= ctx.CosmeticFilter then continue end
			if not ViewHelpers.MatchesSearch(item.DisplayName .. " " .. item.Rarity, query) then continue end
			shown += 1

			local r = Rarities[item.Rarity]
			local rColor = if r then r.Color else UITheme.Colors.TextSecondary
			CardFactory.CreateItemCard({
				Parent = scroll,
				Name = itemId,
				Title = item.DisplayName,
				Subtitle = CatalogItems.GetCategoryLabel(item.Category) .. " • " .. (if r
					then r.DisplayName
					else item.Rarity),
				SubtitleColor = rColor,
				GlowColor = rColor,
				AssetId = item.AssetId,
				CountBadge = if entry.Count > 1 then ("x" .. tostring(entry.Count)) else nil,
				Starred = (EconomyConfig.RarityOrder[item.Rarity] or 1) >= 5,
			})
		end
	end

	if shown == 0 then
		if #query > 0 then
			ViewHelpers.CreateEmptyState(
				container,
				"Nenhum resultado encontrado.\nTente limpar o filtro de busca acima."
			)
		else
			ViewHelpers.CreateEmptyState(
				container,
				"Nenhum cosmético encontrado.\nGire a Caixa de Cosméticos para desbloquear roupas e acessórios!",
				"Ir para Caixas",
				function()
					if ctx.OpenTab then ctx.OpenTab("Roll") end
				end
			)
		end
	end
end

local POTION_COLORS: { [string]: Color3 } = {
	SmallLuck = Color3.fromRGB(78, 178, 232),
	LargeLuck = Color3.fromRGB(152, 92, 235),
	LegendaryLuck = Color3.fromRGB(235, 184, 62),
	DivineLuck = Color3.fromRGB(255, 48, 148),
}

function InventoryViews.RenderItems(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	ctx.SetFooterActions({
		{
			Key = "E",
			Label = "Loja de Poções",
			Callback = function()
				if ctx.OpenTab then ctx.OpenTab("Potions") end
			end,
		},
	})

	local inv = ctx.GetInventory()
	if not inv then return end

	-- Banner de poção ativa no topo (se houver)
	local topOffset = 0
	if inv.ActivePotion and os.time() < inv.ActivePotion.ExpiresAt then
		local rem = inv.ActivePotion.ExpiresAt - os.time()
		local remStr = if rem >= 60
			then string.format("%dm %02ds", math.floor(rem / 60), rem % 60)
			else string.format("%ds", rem)
		local pInfo = EconomyConfig.Potions[inv.ActivePotion.Id]
		local pName = if pInfo then pInfo.DisplayName else ("Poção ×" .. tostring(inv.ActivePotion.Multiplier))

		local compactItems = ctx.IsCompactLayout()
		local activeBar = Instance.new("Frame")
		activeBar.Size = UDim2.new(1, 0, 0, if compactItems then 32 else 38)
		activeBar.BackgroundColor3 = Color3.fromRGB(24, 38, 32)
		activeBar.BorderSizePixel = 0
		UITheme.Corner(activeBar, 10)
		UITheme.Stroke(activeBar, UITheme.Colors.EquippedGreen, 1.3)
		activeBar.Parent = container

		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.new(1, -20, 1, 0)
		lbl.Position = UDim2.fromOffset(10, 0)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.GothamBold
		lbl.Text = if compactItems
			then ("POÇÃO ATIVA: " .. pName .. " • " .. remStr)
			else ("POÇÃO ATIVA: " .. pName .. "  •  Tempo restante: " .. remStr .. " (salva ao sair)")
		lbl.TextColor3 = UITheme.Colors.EquippedGreen
		lbl.TextSize = if compactItems then 11 else 13
		lbl.TextTruncate = Enum.TextTruncate.AtEnd
		lbl.TextXAlignment = Enum.TextXAlignment.Left
		lbl.Parent = activeBar

		topOffset = if compactItems then 38 else 46
	end

	local scroll = ViewHelpers.CreateCardGrid(
		container,
		UDim2.new(1, 0, 1, -topOffset),
		UDim2.fromOffset(0, topOffset),
		ctx.IsCompactLayout()
	)
	local query = ctx.GetSearchQuery()
	local ownedPotions = inv.OwnedPotions or {}
	local shown = 0

	for _, potionId in ipairs({ "SmallLuck", "LargeLuck", "LegendaryLuck", "DivineLuck" }) do
		local count = ownedPotions[potionId] or 0
		if count < 1 then continue end
		local p = EconomyConfig.Potions[potionId]
		if not p or not ViewHelpers.MatchesSearch(p.DisplayName, query) then continue end
		shown += 1

		local col = POTION_COLORS[potionId] or UITheme.Colors.WarmGold
		local mins = math.floor(p.DurationSeconds / 60)
		CardFactory.CreateItemCard({
			Parent = scroll,
			Name = "Item_" .. potionId,
			Title = p.DisplayName,
			Subtitle = tostring(mins) .. " min  •  " .. (if ctx.IsCompactLayout()
				then "Toque p/ Usar"
				else "Clique para Usar"),
			SubtitleColor = col,
			GlowColor = col,
			PotionId = potionId,
			CountBadge = "x" .. tostring(count),
			Starred = p.Multiplier >= 5,
			OnClick = function()
				local res = RollController.UsePotion(potionId)
				if res.Success then
					ctx.ShowToast("Poção usada: " .. p.DisplayName, UITheme.Colors.EquippedGreen)
				else
					ctx.ShowToast(res.Error or "Não foi possível usar a poção.", UITheme.Colors.DangerRed)
				end
			end,
		})
	end

	if shown == 0 then
		ViewHelpers.CreateEmptyState(
			container,
			"Seu inventário de itens está vazio.\nCompre Poções de Sorte na loja para guardar e usar quando quiser!",
			"Ir para Poções",
			function()
				if ctx.OpenTab then ctx.OpenTab("Potions") end
			end
		)
	end
end

return InventoryViews
