--!strict
-- ShopView.luau
-- Loja com abas. "Poções" usa a vitrine existente (CollectionViews.RenderPotions, compra validada no servidor
-- via Roll.BuyPotion). As outras abas são setores reservados: mostram "Em breve" sem produto nem preço.

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local CollectionViews = require(script.Parent.CollectionViews)

local ShopView = {}

type ShopTab = { Key: string, Label: string, Soon: string? }

local TABS: { ShopTab } = {
	{ Key = "Potions", Label = "🧪 Poções" },
	{ Key = "Weapons", Label = "⚔ Armas", Soon = "Armas à venda" },
	{ Key = "Cosmetics", Label = "👕 Visuais", Soon = "Visuais à venda" },
	{ Key = "Offers", Label = "🏷 Ofertas", Soon = "Ofertas especiais" },
}

local currentTab = "Potions"

local function createTabBar(container: Frame, ctx: ViewHelpers.ViewContext)
	local bar = Instance.new("ScrollingFrame")
	bar.Name = "ShopTabs"
	bar.Size = UDim2.new(1, 0, 0, 36)
	bar.BackgroundTransparency = 1
	bar.BorderSizePixel = 0
	bar.ScrollBarThickness = 0
	bar.ScrollingDirection = Enum.ScrollingDirection.X
	bar.AutomaticCanvasSize = Enum.AutomaticSize.X
	bar.CanvasSize = UDim2.new(0, 0, 0, 0)
	bar.Parent = container

	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Padding = UDim.new(0, 8)
	list.Parent = bar

	local pad = Instance.new("UIPadding")
	pad.PaddingLeft, pad.PaddingRight = UDim.new(0, 3), UDim.new(0, 3)
	pad.Parent = bar

	for idx, tab in ipairs(TABS) do
		local active = (currentTab == tab.Key)
		local btn = Instance.new("TextButton")
		btn.Name = "Tab_" .. tab.Key
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(0, 30)
		btn.AutomaticSize = Enum.AutomaticSize.X
		btn.BackgroundColor3 = if active then Color3.fromRGB(58, 40, 86) else Color3.fromRGB(20, 23, 31)
		btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
		btn.Text = if tab.Soon then tab.Label .. "  •  em breve" else tab.Label
		btn.TextColor3 = if active then Color3.fromRGB(226, 200, 255) else UITheme.Colors.TextSecondary
		btn.TextSize = 13
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		UITheme.Corner(btn, 14)
		UITheme.Stroke(
			btn,
			if active then Color3.fromRGB(167, 110, 235) else Color3.fromRGB(42, 48, 62),
			if active then 1.4 else 1
		)
		local bPad = Instance.new("UIPadding")
		bPad.PaddingLeft, bPad.PaddingRight = UDim.new(0, 14), UDim.new(0, 14)
		bPad.Parent = btn
		btn.MouseButton1Click:Connect(function()
			if currentTab == tab.Key then return end
			currentTab = tab.Key
			ctx.Refresh()
		end)
		btn.Parent = bar
	end
end

function ShopView.Render(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	createTabBar(container, ctx)

	local content = Instance.new("Frame")
	content.Name = "ShopContent"
	content.Size = UDim2.new(1, 0, 1, -42)
	content.Position = UDim2.fromOffset(0, 42)
	content.BackgroundTransparency = 1
	content.Parent = container

	local tab: ShopTab = TABS[1]
	for _, t in TABS do
		if t.Key == currentTab then tab = t end
	end

	if tab.Soon then
		ctx.SetFooterActions({})
		ViewHelpers.CreateEmptyState(
			content,
			"🚧 Em breve!\n" .. tab.Soon .. " chegam nas próximas atualizações. Por enquanto, confira as Poções."
		)
		return
	end
	CollectionViews.RenderPotions(content, ctx)
end

-- Ao abrir a loja pelo balcão ou pelo botão do HUD, começa sempre na aba que funciona.
function ShopView.ResetTab()
	currentTab = "Potions"
end

return ShopView
