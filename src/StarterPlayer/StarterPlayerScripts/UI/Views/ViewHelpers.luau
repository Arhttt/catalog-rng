--!strict
-- ViewHelpers.luau
-- Tipos compartilhados e grids responsivos para todas as views em UI/Views/.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local EconomyConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EconomyConfig"))
local UITheme = require(script.Parent.Parent.UITheme)
local JuicyUI = require(script.Parent.Parent.JuicyUI)
local SidebarShell = require(script.Parent.Parent.SidebarShell)

export type DraftSkinState = {
	Name: string,
	HairId: number?,
	HatIds: { number },
	FaceId: number?,
	SkinToneId: string?,
	ShirtId: number?,
	PantsId: number?,
	AccessoryIds: { number },
}

export type ViewContext = {
	GetInventory: () -> any?,
	GetSearchQuery: () -> string,
	IsCompactLayout: () -> boolean,
	ShowToast: (msg: string, color: Color3?) -> (),
	SetHeaderTitle: (title: string) -> (),
	SetFooterActions: (actions: { SidebarShell.FooterAction }, onBack: (() -> ())?) -> (),
	OpenTab: ((tabId: SidebarShell.TabId) -> ())?,
	CloseMenu: (() -> ())?,
	Refresh: () -> (),
	PlayRollAnimation: (machineId: EconomyConfig.MachineId, result: any, onFinish: () -> ()) -> (),
	ConfirmPityRoll: ((machineId: EconomyConfig.MachineId, onProceed: () -> ()) -> ())?,
	CosmeticFilter: string,
	GearFilter: string,
	SelectedMachine: EconomyConfig.MachineId,
	SelectedPotion: string,
	SelectedSkinSlot: string?,
	EditingSkin: boolean,
	OddsMachine: EconomyConfig.MachineId?,
	LastRollResult: any?,
	DraftSkin: DraftSkinState,
}

local ViewHelpers = {}

function ViewHelpers.ClearContainer(container: Instance)
	for _, child in ipairs(container:GetChildren()) do
		if not child:IsA("UIPadding") then child:Destroy() end
	end
end

function ViewHelpers.MatchesSearch(text: string, query: string): boolean
	if #query == 0 then return true end
	return string.find(string.lower(text), string.lower(query), 1, true) ~= nil
end

-- Cria a faixa de 3 Cards Verticais lado a lado (igual à referência "Select Save File")
function ViewHelpers.CreateShowcaseRow(parent: Instance, compact: boolean): Frame | ScrollingFrame
	local parentW = if parent:IsA("GuiObject") then parent.AbsoluteSize.X else 0
	local useHorizontalScroll = compact and (parentW > 0 and parentW < 560)
	if useHorizontalScroll then
		local scroll = Instance.new("ScrollingFrame")
		scroll.Size = UDim2.fromScale(1, 1)
		scroll.BackgroundTransparency = 1
		scroll.BorderSizePixel = 0
		scroll.ScrollBarThickness = 4
		scroll.AutomaticCanvasSize = Enum.AutomaticSize.X
		scroll.CanvasSize = UDim2.new(0, 0, 0, 0)
		scroll.Parent = parent

		local ll = Instance.new("UIListLayout")
		ll.FillDirection = Enum.FillDirection.Horizontal
		ll.SortOrder = Enum.SortOrder.LayoutOrder
		ll.Padding = UDim.new(0, 12)
		ll.Parent = scroll
		return scroll
	end

	local row = Instance.new("Frame")
	row.Name = "ShowcaseRow"
	row.Size = UDim2.fromScale(1, 1)
	row.BackgroundTransparency = 1
	row.Parent = parent

	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, if compact then 2 else 6)
	pad.PaddingBottom = UDim.new(0, if compact then 4 else 12)
	pad.PaddingLeft = UDim.new(0, if compact then 2 else 6)
	pad.PaddingRight = UDim.new(0, if compact then 2 else 6)
	pad.Parent = row

	local ll = Instance.new("UIListLayout")
	ll.FillDirection = Enum.FillDirection.Horizontal
	ll.HorizontalFlex = Enum.UIFlexAlignment.Fill
	ll.SortOrder = Enum.SortOrder.LayoutOrder
	ll.Padding = UDim.new(0, if compact then 10 else 18)
	ll.Parent = row
	return row
end

function ViewHelpers.CreateCardGrid(parent: Instance, size: UDim2, pos: UDim2?, compact: boolean): ScrollingFrame
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "CardsScroll"
	scroll.Size = size
	scroll.Position = pos or UDim2.new()
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.ClipsDescendants = true
	scroll.ScrollBarThickness = 5
	scroll.ScrollBarImageColor3 = UITheme.Colors.BorderActive
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	scroll.Parent = parent

	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 14)
	pad.PaddingLeft = UDim.new(0, 6)
	pad.PaddingRight = UDim.new(0, 14)
	pad.Parent = scroll

	local grid = Instance.new("UIGridLayout")
	grid.CellSize = if compact then UDim2.fromOffset(118, 134) else UDim2.fromOffset(156, 174)
	grid.CellPadding = UDim2.fromOffset(if compact then 8 else 12, if compact then 8 else 12)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = scroll
	return scroll
end

function ViewHelpers.CreateEmptyState(parent: Instance, text: string, ctaLabel: string?, onCta: (() -> ())?)
	local parts = string.split(text, "\n")
	local titleText = parts[1] or text
	local subText = if #parts > 1 then table.concat(parts, " ", 2) else ""

	local card = Instance.new("Frame")
	card.Name = "EmptyStateCard"
	card.Size = UDim2.new(0.92, 0, 0, if ctaLabel then 166 else 120)
	card.Position = UDim2.fromScale(0.5, 0.48)
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.BackgroundColor3 = Color3.fromRGB(20, 23, 32)
	card.BorderSizePixel = 0
	UITheme.Corner(card, 14)
	UITheme.Stroke(card, Color3.fromRGB(48, 56, 74), 1.3)
	local emptyConstraint = Instance.new("UISizeConstraint")
	emptyConstraint.MaxSize = Vector2.new(390, 180)
	emptyConstraint.MinSize = Vector2.new(250, 110)
	emptyConstraint.Parent = card
	card.Parent = parent

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, -28, 0, 26)
	title.Position = UDim2.fromOffset(14, 18)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.GothamBold
	title.Text = titleText
	title.TextColor3 = UITheme.Colors.TextPrimary
	title.TextSize = 16
	title.TextWrapped = true
	title.TextTruncate = Enum.TextTruncate.AtEnd
	title.Parent = card

	if #subText > 0 then
		local sub = Instance.new("TextLabel")
		sub.Size = UDim2.new(1, -32, 0, 44)
		sub.Position = UDim2.fromOffset(16, 48)
		sub.BackgroundTransparency = 1
		sub.Font = Enum.Font.Gotham
		sub.Text = subText
		sub.TextColor3 = UITheme.Colors.TextSecondary
		sub.TextSize = 12
		sub.TextWrapped = true
		sub.TextTruncate = Enum.TextTruncate.AtEnd
		sub.Parent = card
	end

	if ctaLabel and onCta then
		local btn = Instance.new("TextButton")
		btn.Size = UDim2.fromOffset(176, 38)
		btn.Position = UDim2.new(0.5, 0, 1, -22)
		btn.AnchorPoint = Vector2.new(0.5, 1)
		btn.BackgroundColor3 = Color3.fromRGB(88, 174, 255)
		btn.Font = Enum.Font.GothamBold
		btn.Text = ctaLabel
		btn.TextColor3 = UITheme.Colors.TextDark
		btn.Text = ""
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		local ctaFace = JuicyUI.ApplyJuicyButtonLook(btn, UITheme.JuicyPalettes.Azure, {
			CornerRadius = 10,
			OuterStroke = 3.2,
			InnerStroke = 2.6,
			LipHeight = 5,
		})
		local ctaLbl = Instance.new("TextLabel")
		ctaLbl.Size = UDim2.fromScale(1, 1)
		ctaLbl.BackgroundTransparency = 1
		ctaLbl.Font = Enum.Font.FredokaOne
		ctaLbl.Text = ctaLabel
		ctaLbl.TextColor3 = Color3.new(1, 1, 1)
		ctaLbl.TextSize = 15
		ctaLbl.ZIndex = 5
		UITheme.AddTextOutline(ctaLbl, 2.2)
		ctaLbl.Parent = ctaFace
		JuicyUI.AttachSmooth(btn, { HoverScale = 1.06, PressScale = 0.92 })
		btn.MouseButton1Click:Connect(onCta)
		btn.Parent = card
	end
end

return ViewHelpers
