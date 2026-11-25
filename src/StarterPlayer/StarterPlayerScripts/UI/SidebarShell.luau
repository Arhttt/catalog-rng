--!strict
-- SidebarShell.luau
-- Janela modal moderna Dark Obsidian com alta UX:
-- • Container unificado arredondado com respiro da topbar do Roblox e animação suave de abertura
-- • Cabeçalho limpo com título, pílula de Coins e botão [✕] de fechar
-- • Abas em pílula com contraste claro + barra de busca com botão de limpar [×]
-- • Rodapé integrado com atalhos clicáveis ([Q] Voltar, [X], [E]).

local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local UITheme = require(script.Parent.UITheme)

export type TabId = "Roll" | "Skills" | "Forge" | "Gears" | "Cosmetics" | "Items" | "Skins" | "Index" | "Potions"

export type FooterAction = {
	Key: "X" | "E",
	Label: string,
	Callback: () -> (),
}

export type ShellHandle = {
	Backdrop: Frame,
	ContentBody: Frame,
	GetSearchText: () -> string,
	IsCompact: () -> boolean,
	SetActiveTab: (tabId: TabId) -> (),
	SetHeaderTitle: (title: string) -> (),
	SetCoinsText: (text: string) -> (),
	SetDiamondsText: (text: string) -> (),
	SetFooterActions: (actions: { FooterAction }, onBack: (() -> ())?) -> (),
	SetVisible: (visible: boolean) -> (),
}

local COMPACT_BREAKPOINT_X = 720
local ACCENT_BLUE = Color3.fromRGB(88, 174, 255)

local TAB_DEFS: { { Id: TabId, Label: string, Header: string } } = {
	{ Id = "Gears", Label = "Gears", Header = "Inventário — Gears de Arena" },
	{ Id = "Cosmetics", Label = "Cosméticos", Header = "Inventário — Cosméticos" },
	{ Id = "Items", Label = "Itens", Header = "Inventário — Itens & Poções" },
	{ Id = "Skins", Label = "Skins", Header = "Selecionar Skin Salva" },
	{ Id = "Potions", Label = "Poções", Header = "Loja de Poções de Sorte" },
}

local STANDALONE_HEADERS: { [TabId]: string } = {
	Roll = "Selecionar Caixa RNG",
	Skills = "Árvore de Habilidades",
	Forge = "Forja Impossível & Diamantes",
	Index = "Index do Catálogo",
}

local SidebarShell = {}

function SidebarShell.Create(
	screenGui: ScreenGui,
	onTabSelected: (tabId: TabId) -> (),
	onSearchChanged: () -> (),
	onClose: () -> (),
	onBreakpointChanged: () -> ()
): ShellHandle
	-- Fundo escurecido translúcido clicável fora para fechar
	local backdrop = Instance.new("Frame")
	backdrop.Name = "ObsidianOverlay"
	backdrop.Size = UDim2.fromScale(1, 1)
	backdrop.BackgroundColor3 = UITheme.Colors.Backdrop
	backdrop.BackgroundTransparency = 0.34
	backdrop.BorderSizePixel = 0
	backdrop.Visible = false
	backdrop.ZIndex = 10
	backdrop.Parent = screenGui

	-- Janela modal unificada (com respiro superior para nunca colidir com a topbar do Roblox)
	local window = Instance.new("Frame")
	window.Name = "MenuWindow"
	window.Size = UDim2.new(0.88, 0, 1, -84)
	window.Position = UDim2.new(0.5, 0, 0.5, 18)
	window.AnchorPoint = Vector2.new(0.5, 0.5)
	window.BackgroundColor3 = Color3.fromRGB(13, 15, 20)
	window.BackgroundTransparency = 0.05
	window.BorderSizePixel = 0
	window.ClipsDescendants = true
	window.ZIndex = 11
	UITheme.Corner(window, 14)
	UITheme.Stroke(window, Color3.fromRGB(58, 66, 86), 1.5)
	window.Parent = backdrop

	local winScale = Instance.new("UIScale")
	winScale.Scale = 1
	winScale.Parent = window

	local maxC = Instance.new("UISizeConstraint")
	maxC.MaxSize = Vector2.new(1120, 760)
	maxC.MinSize = Vector2.new(320, 320)
	maxC.Parent = window

	-- ── 1. CABEÇALHO UNIFICADO (Título + Pílula de Coins + Botão Fechar ✕) ──
	local header = Instance.new("Frame")
	header.Name = "HeaderBar"
	header.Size = UDim2.new(1, 0, 0, 56)
	header.BackgroundColor3 = Color3.fromRGB(18, 21, 29)
	header.BackgroundTransparency = 0.05
	header.BorderSizePixel = 0
	header.ZIndex = 12
	header.Parent = window

	local headerLine = Instance.new("Frame")
	headerLine.Size = UDim2.new(1, 0, 0, 1)
	headerLine.Position = UDim2.new(0, 0, 1, -1)
	headerLine.BackgroundColor3 = Color3.fromRGB(44, 50, 66)
	headerLine.BorderSizePixel = 0
	headerLine.ZIndex = 13
	headerLine.Parent = header

	local titleLbl = Instance.new("TextLabel")
	titleLbl.Size = UDim2.new(1, -334, 1, 0)
	titleLbl.Position = UDim2.fromOffset(22, 0)
	titleLbl.BackgroundTransparency = 1
	titleLbl.Font = Enum.Font.GothamBold
	titleLbl.Text = "Selecionar Caixa RNG"
	titleLbl.TextColor3 = UITheme.Colors.TextPrimary
	titleLbl.TextSize = 20
	titleLbl.TextXAlignment = Enum.TextXAlignment.Left
	titleLbl.TextTruncate = Enum.TextTruncate.AtEnd
	titleLbl.ZIndex = 13
	titleLbl.Parent = header

	-- Pílula destacada de Diamantes no cabeçalho
	local diaPill = Instance.new("Frame")
	diaPill.Name = "DiamondsPill"
	diaPill.Size = UDim2.fromOffset(96, 32)
	diaPill.Position = UDim2.new(1, -210, 0.5, 0)
	diaPill.AnchorPoint = Vector2.new(1, 0.5)
	diaPill.BackgroundColor3 = Color3.fromRGB(18, 30, 42)
	diaPill.BorderSizePixel = 0
	diaPill.ZIndex = 13
	UITheme.Corner(diaPill, 16)
	UITheme.Stroke(diaPill, Color3.fromRGB(62, 185, 240), 1.2)
	diaPill.Parent = header

	local diaLbl = Instance.new("TextLabel")
	diaLbl.Size = UDim2.new(1, -12, 1, 0)
	diaLbl.Position = UDim2.fromOffset(6, 0)
	diaLbl.BackgroundTransparency = 1
	diaLbl.Font = Enum.Font.GothamBold
	diaLbl.Text = "◆ 0"
	diaLbl.TextColor3 = Color3.fromRGB(108, 228, 255)
	diaLbl.TextSize = 14
	diaLbl.ZIndex = 14
	diaLbl.Parent = diaPill

	-- Pílula destacada de Coins no cabeçalho
	local coinsPill = Instance.new("Frame")
	coinsPill.Name = "CoinsPill"
	coinsPill.Size = UDim2.fromOffset(142, 32)
	coinsPill.Position = UDim2.new(1, -60, 0.5, 0)
	coinsPill.AnchorPoint = Vector2.new(1, 0.5)
	coinsPill.BackgroundColor3 = Color3.fromRGB(28, 26, 20)
	coinsPill.BorderSizePixel = 0
	coinsPill.ZIndex = 13
	UITheme.Corner(coinsPill, 16)
	UITheme.Stroke(coinsPill, Color3.fromRGB(145, 118, 52), 1.2)
	coinsPill.Parent = header

	local coinsLbl = Instance.new("TextLabel")
	coinsLbl.Size = UDim2.new(1, -16, 1, 0)
	coinsLbl.Position = UDim2.fromOffset(8, 0)
	coinsLbl.BackgroundTransparency = 1
	coinsLbl.Font = Enum.Font.GothamBold
	coinsLbl.Text = "$50 Coins"
	coinsLbl.TextColor3 = UITheme.Colors.Gold
	coinsLbl.TextSize = 14
	coinsLbl.ZIndex = 14
	coinsLbl.Parent = coinsPill

	-- Botão Fechar (✕) claro e intuitivo no canto superior direito
	local closeBtn = Instance.new("TextButton")
	closeBtn.Name = "CloseBtn"
	closeBtn.Size = UDim2.fromOffset(34, 34)
	closeBtn.Position = UDim2.new(1, -14, 0.5, 0)
	closeBtn.AnchorPoint = Vector2.new(1, 0.5)
	closeBtn.BackgroundColor3 = Color3.fromRGB(30, 34, 46)
	closeBtn.Font = Enum.Font.GothamBold
	closeBtn.Text = "X"
	closeBtn.TextColor3 = UITheme.Colors.TextSecondary
	closeBtn.TextSize = 15
	closeBtn.AutoButtonColor = false
	closeBtn.BorderSizePixel = 0
	closeBtn.ZIndex = 14
	UITheme.Corner(closeBtn, 9)
	local closeStroke = UITheme.Stroke(closeBtn, Color3.fromRGB(54, 60, 78), 1.2)
	closeBtn.MouseEnter:Connect(function()
		TweenService:Create(
			closeBtn,
			TweenInfo.new(0.12),
			{ BackgroundColor3 = UITheme.Colors.DangerRed, TextColor3 = UITheme.Colors.TextPrimary }
		):Play()
		closeStroke.Color = UITheme.Colors.DangerRed
	end)
	closeBtn.MouseLeave:Connect(function()
		TweenService:Create(
			closeBtn,
			TweenInfo.new(0.12),
			{ BackgroundColor3 = Color3.fromRGB(30, 34, 46), TextColor3 = UITheme.Colors.TextSecondary }
		):Play()
		closeStroke.Color = Color3.fromRGB(54, 60, 78)
	end)
	closeBtn.MouseButton1Click:Connect(onClose)
	closeBtn.Parent = header

	-- ── 2. FAIXA DE ABAS PRINCIPAIS + BUSCA COM LIMPAR ──────────────────────
	local navBar = Instance.new("Frame")
	navBar.Name = "NavBar"
	navBar.Size = UDim2.new(1, -36, 0, 40)
	navBar.Position = UDim2.fromOffset(18, 66)
	navBar.BackgroundTransparency = 1
	navBar.ZIndex = 12
	navBar.Parent = window

	local tabsScroll = Instance.new("ScrollingFrame")
	tabsScroll.Size = UDim2.new(1, -214, 1, 0)
	tabsScroll.BackgroundTransparency = 1
	tabsScroll.BorderSizePixel = 0
	tabsScroll.ScrollBarThickness = 0
	tabsScroll.AutomaticCanvasSize = Enum.AutomaticSize.X
	tabsScroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	tabsScroll.ZIndex = 12
	tabsScroll.Parent = navBar

	local tl = Instance.new("UIListLayout")
	tl.FillDirection = Enum.FillDirection.Horizontal
	tl.VerticalAlignment = Enum.VerticalAlignment.Center
	tl.SortOrder = Enum.SortOrder.LayoutOrder
	tl.Padding = UDim.new(0, 8)
	tl.Parent = tabsScroll

	local tPad = Instance.new("UIPadding")
	tPad.PaddingLeft, tPad.PaddingRight = UDim.new(0, 3), UDim.new(0, 3)
	tPad.Parent = tabsScroll

	-- Campo de busca com borda ativa e botão [×] para limpar
	local searchWrap = Instance.new("Frame")
	searchWrap.Name = "SearchWrap"
	searchWrap.Size = UDim2.fromOffset(200, 34)
	searchWrap.Position = UDim2.fromScale(1, 0.5)
	searchWrap.AnchorPoint = Vector2.new(1, 0.5)
	searchWrap.BackgroundColor3 = Color3.fromRGB(20, 23, 32)
	searchWrap.BorderSizePixel = 0
	searchWrap.ZIndex = 12
	UITheme.Corner(searchWrap, 9)
	local searchStroke = UITheme.Stroke(searchWrap, Color3.fromRGB(48, 54, 70), 1.2)
	searchWrap.Parent = navBar

	local searchBox = Instance.new("TextBox")
	searchBox.Size = UDim2.new(1, -34, 1, 0)
	searchBox.Position = UDim2.fromOffset(10, 0)
	searchBox.BackgroundTransparency = 1
	searchBox.Font = Enum.Font.Gotham
	searchBox.PlaceholderText = "Buscar itens..."
	searchBox.PlaceholderColor3 = UITheme.Colors.TextMuted
	searchBox.Text, searchBox.TextColor3, searchBox.TextSize = "", UITheme.Colors.TextPrimary, 13
	searchBox.TextXAlignment = Enum.TextXAlignment.Left
	searchBox.ClearTextOnFocus = false
	searchBox.ZIndex = 13
	searchBox.Focused:Connect(function()
		searchStroke.Color = ACCENT_BLUE
	end)
	searchBox.FocusLost:Connect(function()
		searchStroke.Color = Color3.fromRGB(48, 54, 70)
	end)
	searchBox.Parent = searchWrap

	local clearBtn = Instance.new("TextButton")
	clearBtn.Size = UDim2.fromOffset(22, 22)
	clearBtn.Position = UDim2.new(1, -6, 0.5, 0)
	clearBtn.AnchorPoint = Vector2.new(1, 0.5)
	clearBtn.BackgroundColor3 = Color3.fromRGB(42, 48, 64)
	clearBtn.Font = Enum.Font.GothamBold
	clearBtn.Text = "x"
	clearBtn.TextColor3 = UITheme.Colors.TextPrimary
	clearBtn.TextSize = 12
	clearBtn.Visible = false
	clearBtn.BorderSizePixel = 0
	clearBtn.ZIndex = 14
	UITheme.Corner(clearBtn, 11)
	clearBtn.MouseButton1Click:Connect(function()
		searchBox.Text = ""
	end)
	clearBtn.Parent = searchWrap

	searchBox:GetPropertyChangedSignal("Text"):Connect(function()
		clearBtn.Visible = #searchBox.Text > 0
		onSearchChanged()
	end)

	local tabMap: { [TabId]: { Btn: TextButton, Stroke: UIStroke, Header: string } } = {}
	for idx, def in ipairs(TAB_DEFS) do
		local btn = Instance.new("TextButton")
		btn.Name = "Tab_" .. def.Id
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(100, 34)
		btn.BackgroundColor3 = Color3.fromRGB(22, 25, 34)
		btn.Font = Enum.Font.GothamBold
		btn.Text = def.Label
		btn.TextColor3 = UITheme.Colors.TextSecondary
		btn.TextSize = 13
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		btn.ZIndex = 13
		UITheme.Corner(btn, 9)
		local st = UITheme.Stroke(btn, Color3.fromRGB(44, 50, 66), 1.2)
		btn.MouseButton1Click:Connect(function()
			onTabSelected(def.Id)
		end)
		btn.Parent = tabsScroll
		tabMap[def.Id] = { Btn = btn, Stroke = st, Header = def.Header }
	end

	-- ── 3. CORPO CENTRAL DENTRO DA JANELA MODAL ─────────────────────────────
	local contentBody = Instance.new("Frame")
	contentBody.Name = "ContentBody"
	contentBody.Size = UDim2.new(1, -36, 1, -172)
	contentBody.Position = UDim2.fromOffset(18, 116)
	contentBody.BackgroundTransparency = 1
	contentBody.ClipsDescendants = true
	contentBody.ZIndex = 12
	contentBody.Parent = window

	-- ── 4. RODAPÉ INTEGRADO COM ATALHOS CLICÁVEIS ───────────────────────────
	local footerBar = Instance.new("Frame")
	footerBar.Name = "KeycapFooter"
	footerBar.Size = UDim2.new(1, 0, 0, 48)
	footerBar.Position = UDim2.new(0, 0, 1, -48)
	footerBar.BackgroundColor3 = Color3.fromRGB(16, 19, 26)
	footerBar.BorderSizePixel = 0
	footerBar.ZIndex = 15
	footerBar.Parent = window

	local topLine = Instance.new("Frame")
	topLine.Size = UDim2.new(1, 0, 0, 1)
	topLine.BackgroundColor3 = Color3.fromRGB(44, 50, 66)
	topLine.BorderSizePixel = 0
	topLine.ZIndex = 16
	topLine.Parent = footerBar

	local hintLbl = Instance.new("TextLabel")
	hintLbl.Size = UDim2.fromScale(0.45, 1)
	hintLbl.Position = UDim2.fromOffset(18, 0)
	hintLbl.BackgroundTransparency = 1
	hintLbl.Font = Enum.Font.Gotham
	hintLbl.Text = "Atalho: [M] Abrir/Fechar Menu"
	hintLbl.TextColor3 = UITheme.Colors.TextMuted
	hintLbl.TextSize = 12
	hintLbl.TextXAlignment = Enum.TextXAlignment.Left
	hintLbl.ZIndex = 16
	hintLbl.Parent = footerBar

	local keysRow = Instance.new("Frame")
	keysRow.Size = UDim2.new(0.55, -24, 1, 0)
	keysRow.Position = UDim2.new(1, -18, 0, 0)
	keysRow.AnchorPoint = Vector2.new(1, 0)
	keysRow.BackgroundTransparency = 1
	keysRow.ZIndex = 16
	keysRow.Parent = footerBar

	local kLayout = Instance.new("UIListLayout")
	kLayout.FillDirection = Enum.FillDirection.Horizontal
	kLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	kLayout.VerticalAlignment = Enum.VerticalAlignment.Center
	kLayout.SortOrder = Enum.SortOrder.LayoutOrder
	kLayout.Padding = UDim.new(0, 16)
	kLayout.Parent = keysRow

	local activeBackCb: () -> () = onClose
	local activeKeyCallbacks: { [string]: () -> () } = {}

	local function setFooterActions(actions: { FooterAction }, onBack: (() -> ())?)
		for _, ch in ipairs(keysRow:GetChildren()) do
			if not ch:IsA("UIListLayout") then ch:Destroy() end
		end
		table.clear(activeKeyCallbacks)
		activeBackCb = onBack or onClose

		local backBtn = UITheme.CreateKeycapAction(keysRow, "Q", "Voltar", function()
			activeBackCb()
		end)
		backBtn.LayoutOrder = 1
		backBtn.ZIndex = 17

		for i, act in ipairs(actions) do
			activeKeyCallbacks[act.Key] = act.Callback
			local b = UITheme.CreateKeycapAction(keysRow, act.Key, act.Label, act.Callback)
			b.LayoutOrder = i + 1
			b.ZIndex = 17
		end
	end

	UserInputService.InputBegan:Connect(function(input: InputObject, gp: boolean)
		if not backdrop.Visible or screenGui:FindFirstChild("RollRouletteOverlay") ~= nil then return end

		if input.KeyCode == Enum.KeyCode.Escape then
			activeBackCb()
			return
		end

		if gp or UserInputService:GetFocusedTextBox() ~= nil then return end

		if input.KeyCode == Enum.KeyCode.Q or input.KeyCode == Enum.KeyCode.Backspace then
			activeBackCb()
		elseif input.KeyCode == Enum.KeyCode.X and activeKeyCallbacks["X"] then
			activeKeyCallbacks["X"]()
		elseif input.KeyCode == Enum.KeyCode.E and activeKeyCallbacks["E"] then
			activeKeyCallbacks["E"]()
		end
	end)

	local isCompact = false
	local currentActiveTab: TabId = "Cosmetics"

	local function applyTabChrome()
		local isStandalone = STANDALONE_HEADERS[currentActiveTab] ~= nil
		local isIndex = (currentActiveTab == "Index")
		if isStandalone then
			if isIndex and not isCompact then
				navBar.Visible = true
				tabsScroll.Visible = false
				searchWrap.Visible = true
				searchWrap.Size = UDim2.fromOffset(260, 34)
				searchWrap.Position = UDim2.fromScale(0, 0.5)
				searchWrap.AnchorPoint = Vector2.new(0, 0.5)
				contentBody.Position = UDim2.fromOffset(18, 116)
				contentBody.Size = UDim2.new(1, -36, 1, -172)
			else
				navBar.Visible = false
				contentBody.Position = UDim2.fromOffset(18, 68)
				contentBody.Size = UDim2.new(1, -36, 1, -124)
			end
		else
			navBar.Visible = true
			tabsScroll.Visible = true
			searchWrap.Visible = not isCompact
			searchWrap.Size = UDim2.fromOffset(200, 34)
			searchWrap.Position = UDim2.fromScale(1, 0.5)
			searchWrap.AnchorPoint = Vector2.new(1, 0.5)
			tabsScroll.Size = if isCompact then UDim2.fromScale(1, 1) else UDim2.new(1, -214, 1, 0)
			contentBody.Position = UDim2.fromOffset(18, 116)
			contentBody.Size = UDim2.new(1, -36, 1, -172)
		end
	end

	local function updateResponsive(notify: boolean)
		local nextCompact = backdrop.AbsoluteSize.X < COMPACT_BREAKPOINT_X
		isCompact = nextCompact
		hintLbl.Visible = not isCompact
		titleLbl.TextSize = if isCompact then 16 else 20
		applyTabChrome()
		if notify then onBreakpointChanged() end
	end
	backdrop:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if (backdrop.AbsoluteSize.X < COMPACT_BREAKPOINT_X) ~= isCompact then updateResponsive(true) end
	end)
	updateResponsive(false)
	setFooterActions({}, onClose)

	return {
		Backdrop = backdrop,
		ContentBody = contentBody,
		GetSearchText = function()
			return searchBox.Text
		end,
		IsCompact = function()
			return isCompact
		end,
		SetActiveTab = function(activeId: TabId)
			currentActiveTab = activeId
			local standaloneHeader = STANDALONE_HEADERS[activeId]
			for id, item in pairs(tabMap) do
				local active = (id == activeId)
				item.Btn.BackgroundColor3 = if active then ACCENT_BLUE else Color3.fromRGB(22, 25, 34)
				item.Btn.TextColor3 = if active then UITheme.Colors.TextDark else UITheme.Colors.TextSecondary
				item.Stroke.Color = if active then Color3.fromRGB(165, 214, 255) else Color3.fromRGB(44, 50, 66)
				if active then titleLbl.Text = item.Header end
			end
			if standaloneHeader then
				titleLbl.Text = standaloneHeader
				if activeId ~= "Index" and #searchBox.Text > 0 then searchBox.Text = "" end
			end
			applyTabChrome()
		end,
		SetHeaderTitle = function(title: string)
			titleLbl.Text = title
		end,
		SetCoinsText = function(text: string)
			coinsLbl.Text = text
		end,
		SetDiamondsText = function(text: string)
			diaLbl.Text = text
		end,
		SetFooterActions = setFooterActions,
		SetVisible = function(visible: boolean)
			backdrop.Visible = visible
			UITheme.SetMenuBlur(visible)
			if visible then
				winScale.Scale = 0.96
				TweenService
					:Create(
						winScale,
						TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
						{ Scale = 1 }
					)
					:Play()
			end
		end,
	}
end

return SidebarShell
