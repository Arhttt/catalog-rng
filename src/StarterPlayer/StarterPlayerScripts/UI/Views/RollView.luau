--!strict
-- RollView.luau
-- 3 Cards Verticais de Caixas RNG no estilo exato da referência ("Select Save File"),
-- com link sublinhado "Ver Chances (%)" no rodapé do card e ações [X] Chances / [E] Girar Caixa.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local SkillTreeConfig = require(Config:WaitForChild("SkillTreeConfig"))
local LootPoolBuilder = require(Config:WaitForChild("LootPoolBuilder"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local CardFactory = require(UIFolder:WaitForChild("CardFactory"))
local CrateModels3D = require(UIFolder:WaitForChild("CrateModels3D"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local RollController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("RollController"))

local RollView = {}

local function getLocalLuck(inv: any): number
	if not inv then return 1 end
	local mult = math.max(1, inv.LuckMultiplier or 1) + SkillTreeConfig.GetLuckBonus(inv.SkillTree)
	if inv.ActivePotion and os.time() < inv.ActivePotion.ExpiresAt then
		mult *= inv.ActivePotion.Multiplier
	end
	return mult
end

local function triggerRoll(machineId: EconomyConfig.MachineId, ctx: ViewHelpers.ViewContext)
	if RollController.IsRolling() then return end
	local function doRoll()
		if RollController.IsRolling() then return end
		local res = RollController.RequestRoll(machineId)
		if not res.Success then
			ctx.ShowToast(res.Error or "Não foi possível girar.", UITheme.Colors.DangerRed)
			return
		end
		ctx.PlayRollAnimation(machineId, res, function()
			ctx.LastRollResult = res
			ctx.Refresh()
		end)
	end
	if ctx.ConfirmPityRoll then
		ctx.ConfirmPityRoll(machineId, doRoll)
	else
		doRoll()
	end
end

local function renderOdds(container: Frame, machineId: EconomyConfig.MachineId, ctx: ViewHelpers.ViewContext)
	local inv = ctx.GetInventory()
	local luck = getLocalLuck(inv)
	local machine = EconomyConfig.Machines[machineId]
	local pool = LootPoolBuilder.BuildPool(machineId)
	local odds = EconomyConfig.OddsPercent(LootPoolBuilder.ToWeightedOutcomes(pool, luck))

	ctx.SetHeaderTitle("Chances — " .. machine.DisplayName .. " (Sorte ×" .. tostring(luck) .. ")")
	ctx.SetFooterActions({
		{
			Key = "E",
			Label = "Girar Agora",
			Callback = function()
				ctx.OddsMachine = nil
				triggerRoll(machineId, ctx)
			end,
		},
	}, function()
		ctx.OddsMachine = nil
		ctx.Refresh()
	end)

	local scroll = ViewHelpers.CreateCardGrid(container, UDim2.fromScale(1, 1), nil, ctx.IsCompactLayout())
	for _, c in ipairs(pool) do
		local pct = odds[c.Id] or 0
		local r = Rarities[c.Rarity]
		local rCol = if r then r.Color else UITheme.Colors.TextSecondary
		local pctStr = if pct < 0.01 then string.format("%.4f%%", pct) else string.format("%.2f%%", pct)
		local rName = if r then r.DisplayName else c.Rarity
		local subText = if c.Rarity == "Impossible"
			then ("Impossível (Frag) • " .. pctStr)
			else (rName .. " • " .. pctStr)
		CardFactory.CreateItemCard({
			Parent = scroll,
			Name = "Odd_" .. c.Id,
			Title = c.DisplayName,
			Subtitle = subText,
			SubtitleColor = rCol,
			GlowColor = rCol,
			AssetId = c.AssetId,
			Starred = (EconomyConfig.RarityOrder[c.Rarity] or 1) >= 5,
		})
	end
end

function RollView.Render(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	if ctx.OddsMachine then
		renderOdds(container, ctx.OddsMachine, ctx)
		return
	end

	local inv = ctx.GetInventory()
	local compact = ctx.IsCompactLayout()
	local row = ViewHelpers.CreateShowcaseRow(container, compact)

	local cards: { { Id: EconomyConfig.MachineId, Lower: string, Desc: string, Color: Color3 } } = {
		{
			Id = "Cosmetics",
			Lower = "Acessórios New-Gen UGC",
			Desc = "Fones, óculos, cabelos, roupas streetwear e acessórios modernos da nova geração do Catálogo Roblox.",
			Color = Color3.fromRGB(110, 186, 255),
		},
		{
			Id = "Gears",
			Lower = "Gears OG do Roblox",
			Desc = "Relíquias clássicas do Roblox OG (Espadas, Coils, Bloxy Cola e Boombox) convertidas para a Arena PvP.",
			Color = Color3.fromRGB(224, 62, 58),
		},
		{
			Id = "Special",
			Lower = "Limiteds & Itens Caros R$",
			Desc = "Apenas itens Raros+ inspirados nos Limiteds mais valiosos do Roblox — Coroa Domino, Dominus e raridades.",
			Color = Color3.fromRGB(48, 206, 98),
		},
	}

	for idx, entry in ipairs(cards) do
		local m = EconomyConfig.Machines[entry.Id]
		local pity = if inv and inv.PityCounters then (inv.PityCounters[entry.Id] or 0) else 0
		local selected = (ctx.SelectedMachine == entry.Id)

		local costText = if m.Cost <= 0 then "GRÁTIS" else (tostring(m.Cost) .. " Coins")
		local captionText = if compact
			then (if selected then "CAIXA ATUAL" else "Toque para escolher")
			else (if selected then "CAIXA ATUAL  •  Clique para confirmar" else "Clique para escolher")
		local card, art = UITheme.CreateShowcaseCard({
			Parent = row,
			Name = "Machine_" .. entry.Id,
			LayoutOrder = idx,
			TopTitle = m.DisplayName,
			Subtitle = costText .. "  •  Pity " .. tostring(pity) .. "/500",
			SubtitleColor = if m.Cost <= 0 then UITheme.Colors.EquippedGreen else UITheme.Colors.WarmGold,
			LowerTitle = entry.Lower,
			Description = entry.Desc,
			BottomCaption = captionText,
			LinkText = "Ver Chances (%)",
			OnLinkClick = function()
				ctx.OddsMachine = entry.Id
				ctx.Refresh()
			end,
			AccentColor = entry.Color,
			Selected = selected,
			OnSelect = function()
				ctx.SelectedMachine = entry.Id
				ctx.ShowToast("Caixa selecionada: " .. m.DisplayName, entry.Color)
				if ctx.CloseMenu then
					ctx.CloseMenu()
				else
					ctx.Refresh()
				end
			end,
		})
		card.Size = if row:IsA("ScrollingFrame") then UDim2.new(0, 210, 1, -6) else UDim2.fromScale(0, 1)
		CrateModels3D.Create(art, entry.Id)
	end

	ctx.SetFooterActions({
		{
			Key = "X",
			Label = "Ver Chances",
			Callback = function()
				ctx.OddsMachine = ctx.SelectedMachine
				ctx.Refresh()
			end,
		},
		{
			Key = "E",
			Label = "Girar Caixa",
			Callback = function()
				triggerRoll(ctx.SelectedMachine, ctx)
			end,
		},
	})
end

return RollView
