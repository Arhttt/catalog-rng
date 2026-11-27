--!strict
-- MiniHUDBuilder.luau
-- HUD principal flutuante no estilo Cartoon (sem caixas escuras ao fundo), no layout pedido:
-- • Topo-Esquerdo (ao lado dos botões do Roblox): Moeda + Saldo ($Coins)
-- • Topo-Centro (horizontal, maior): Index, Gears, Poções e Arena
-- • Inferior-Esquerdo (compacto/menor): Buffs ativos (Sorte, Velocidade, Poção, Giros)
-- • Inferior-Centro (maior): Mochila | Botão Hero GIRAR (com seletor 1c/3c/10c reposicionado acima) | Skins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Config = ReplicatedStorage:WaitForChild("Config")
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local SkillTreeConfig = require(Config:WaitForChild("SkillTreeConfig"))

local UITheme = require(script.Parent.UITheme)
local HUDIcons = require(script.Parent.HUDIcons)

export type HUDTabId = "Roll" | "Skills" | "Forge" | "Gears" | "Cosmetics" | "Items" | "Skins" | "Index" | "Potions"

export type HUDCallbacks = {
	OnOpenTab: (tabId: HUDTabId) -> (),
	OnQuickRoll: (machineId: EconomyConfig.MachineId) -> (),
	OnToggleAutoRoll: ((enabled: boolean, machineId: EconomyConfig.MachineId) -> ())?,
	OnToggleArena: () -> (),
}

export type MiniHUDHandle = {
	UpdateFromInventory: (inv: any) -> (),
	SetZone: (inBattle: boolean) -> (),
	SetVisible: (visible: boolean) -> (),
	SetAutoRoll: (enabled: boolean) -> (),
	SetQuickMachine: (machineId: EconomyConfig.MachineId) -> (),
	GetQuickMachine: () -> EconomyConfig.MachineId,
	ShowToast: (msg: string, color: Color3?) -> (),
}

local MiniHUDBuilder = {}

local OUTLINE_DARK = Color3.fromRGB(16, 18, 26)
local TWEEN_BOUNCE = TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local function formatCompact(n: number): string
	if n >= 1e6 then return string.format("%.2fM", n / 1e6) end
	if n >= 1e4 then return string.format("%.1fK", n / 1e3) end
	return tostring(math.floor(n))
end

local function addTextOutline(lbl: TextLabel, thickness: number?)
	local st = Instance.new("UIStroke")
	st.Color = OUTLINE_DARK
	st.Thickness = thickness or 2.8
	st.LineJoinMode = Enum.LineJoinMode.Round
	st.Parent = lbl
end

local function attachCartoonHover(btn: GuiButton)
	local sc = Instance.new("UIScale")
	sc.Scale = 1
	sc.Parent = btn

	if not UserInputService.TouchEnabled then
		btn.MouseEnter:Connect(function()
			TweenService:Create(sc, TWEEN_BOUNCE, { Scale = 1.12 }):Play()
		end)
		btn.MouseLeave:Connect(function()
			TweenService:Create(sc, TWEEN_BOUNCE, { Scale = 1.0 }):Play()
		end)
	end
	btn.MouseButton1Down:Connect(function()
		TweenService:Create(sc, TWEEN_BOUNCE, { Scale = 0.93 }):Play()
	end)
	btn.MouseButton1Up:Connect(function()
		TweenService:Create(sc, TWEEN_BOUNCE, { Scale = if UserInputService.TouchEnabled then 1.0 else 1.08 }):Play()
	end)
end

local function createIconButton(
	parent: Instance,
	name: string,
	size: UDim2,
	labelText: string,
	drawIcon: (Instance) -> (),
	onClick: () -> (),
	labelColor: Color3?,
	textSize: number?
): (TextButton, TextLabel)
	local btn = Instance.new("TextButton")
	btn.Name = name
	btn.Size = size
	btn.BackgroundTransparency = 1
	btn.Text = ""
	btn.AutoButtonColor = false
	btn.BorderSizePixel = 0
	attachCartoonHover(btn)
	btn.MouseButton1Click:Connect(onClick)
	btn.Parent = parent

	local iconHolder = Instance.new("Frame")
	iconHolder.Size = UDim2.new(1, 0, 1, -22)
	iconHolder.Position = UDim2.fromOffset(0, 0)
	iconHolder.BackgroundTransparency = 1
	iconHolder.Parent = btn
	drawIcon(iconHolder)

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.new(1, 14, 0, 22)
	lbl.Position = UDim2.new(0.5, 0, 1, -20)
	lbl.AnchorPoint = Vector2.new(0.5, 0)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.Text = labelText
	lbl.TextColor3 = labelColor or Color3.fromRGB(255, 255, 255)
	lbl.TextSize = textSize or 16
	lbl.ZIndex = 6
	addTextOutline(lbl, 2.8)
	lbl.Parent = btn

	return btn, lbl
end

-- Buffs compactos/menores no canto inferior esquerdo
local function createBuffBadge(
	parent: Instance,
	name: string,
	drawIcon: (Instance) -> (),
	initialText: string
): (Frame, TextLabel)
	local tile = Instance.new("Frame")
	tile.Name = name
	tile.Size = UDim2.fromOffset(40, 40)
	tile.BackgroundTransparency = 1
	tile.BorderSizePixel = 0
	tile.Parent = parent

	local iconHolder = Instance.new("Frame")
	iconHolder.Size = UDim2.new(1, 0, 0, 24)
	iconHolder.BackgroundTransparency = 1
	iconHolder.Parent = tile
	drawIcon(iconHolder)

	local val = Instance.new("TextLabel")
	val.Size = UDim2.new(1, 8, 0, 14)
	val.Position = UDim2.new(0.5, 0, 1, -14)
	val.AnchorPoint = Vector2.new(0.5, 0)
	val.BackgroundTransparency = 1
	val.Font = Enum.Font.FredokaOne
	val.Text = initialText
	val.TextColor3 = Color3.fromRGB(255, 255, 255)
	val.TextSize = 11
	val.ZIndex = 6
	addTextOutline(val, 2.0)
	val.Parent = tile

	return tile, val
end

function MiniHUDBuilder.Create(screenGui: ScreenGui, cbs: HUDCallbacks): MiniHUDHandle
	local hudRoot = Instance.new("Frame")
	hudRoot.Name = "GameHUD"
	hudRoot.Size = UDim2.fromScale(1, 1)
	hudRoot.BackgroundTransparency = 1
	hudRoot.Parent = screenGui

	-- ── 1. TOPO-ESQUERDO (ao lado da topbar do Roblox): MOEDA + SALDO ───────
	local moneyPanel = Instance.new("Frame")
	moneyPanel.Name = "CoinsHUD"
	moneyPanel.Size = UDim2.fromOffset(180, 52)
	moneyPanel.Position = UDim2.fromOffset(212, 10)
	moneyPanel.AnchorPoint = Vector2.new(0, 0)
	moneyPanel.BackgroundTransparency = 1
	moneyPanel.BorderSizePixel = 0
	moneyPanel.Parent = hudRoot

	local moneyScale = Instance.new("UIScale")
	moneyScale.Scale = 1
	moneyScale.Parent = moneyPanel

	local coinHolder = Instance.new("Frame")
	coinHolder.Size = UDim2.fromOffset(48, 48)
	coinHolder.Position = UDim2.fromScale(0, 0.5)
	coinHolder.AnchorPoint = Vector2.new(0, 0.5)
	coinHolder.BackgroundTransparency = 1
	coinHolder.Parent = moneyPanel
	HUDIcons.Coin(coinHolder)

	local coinsLbl = Instance.new("TextLabel")
	coinsLbl.Size = UDim2.new(1, -54, 1, 0)
	coinsLbl.Position = UDim2.fromOffset(52, 0)
	coinsLbl.BackgroundTransparency = 1
	coinsLbl.Font = Enum.Font.FredokaOne
	coinsLbl.Text = "50"
	coinsLbl.TextColor3 = Color3.fromRGB(255, 232, 92)
	coinsLbl.TextSize = 30
	coinsLbl.TextXAlignment = Enum.TextXAlignment.Left
	addTextOutline(coinsLbl, 3.2)
	coinsLbl.Parent = moneyPanel

	-- Pílula de Diamantes logo abaixo das Coins (nunca colide com a barra central)
	local diamondPanel = Instance.new("Frame")
	diamondPanel.Name = "DiamondsHUD"
	diamondPanel.Size = UDim2.fromOffset(160, 38)
	diamondPanel.Position = UDim2.fromOffset(212, 58)
	diamondPanel.BackgroundTransparency = 1
	diamondPanel.BorderSizePixel = 0
	diamondPanel.Parent = hudRoot

	local diaScale = Instance.new("UIScale")
	diaScale.Scale = 1
	diaScale.Parent = diamondPanel

	local diaHolder = Instance.new("Frame")
	diaHolder.Size = UDim2.fromOffset(32, 32)
	diaHolder.Position = UDim2.new(0, 8, 0.5, 0)
	diaHolder.AnchorPoint = Vector2.new(0, 0.5)
	diaHolder.BackgroundTransparency = 1
	diaHolder.Parent = diamondPanel
	HUDIcons.Diamond(diaHolder)

	local diamondsLbl = Instance.new("TextLabel")
	diamondsLbl.Size = UDim2.new(1, -46, 1, 0)
	diamondsLbl.Position = UDim2.fromOffset(44, 0)
	diamondsLbl.BackgroundTransparency = 1
	diamondsLbl.Font = Enum.Font.FredokaOne
	diamondsLbl.Text = "0"
	diamondsLbl.TextColor3 = Color3.fromRGB(108, 228, 255)
	diamondsLbl.TextSize = 23
	diamondsLbl.TextXAlignment = Enum.TextXAlignment.Left
	addTextOutline(diamondsLbl, 2.8)
	diamondsLbl.Parent = diamondPanel

	-- ── 2. LATERAL DIREITA (2×3): INDEX, GEARS, POÇÕES, ARENA, SKILLS, FORJA ──
	local rightActions = Instance.new("Frame")
	rightActions.Name = "RightActionsGrid"
	rightActions.Size = UDim2.fromOffset(156, 238)
	rightActions.Position = UDim2.new(1, -14, 0.54, 0)
	rightActions.AnchorPoint = Vector2.new(1, 0.5)
	rightActions.BackgroundTransparency = 1
	rightActions.Parent = hudRoot

	local rightScale = Instance.new("UIScale")
	rightScale.Scale = 1
	rightScale.Parent = rightActions

	local rGrid = Instance.new("UIGridLayout")
	rGrid.CellSize = UDim2.fromOffset(72, 72)
	rGrid.CellPadding = UDim2.fromOffset(10, 10)
	rGrid.HorizontalAlignment = Enum.HorizontalAlignment.Right
	rGrid.VerticalAlignment = Enum.VerticalAlignment.Center
	rGrid.SortOrder = Enum.SortOrder.LayoutOrder
	rGrid.Parent = rightActions

	local idxBtn = createIconButton(
		rightActions,
		"IndexBtn",
		UDim2.fromOffset(72, 72),
		"INDEX",
		HUDIcons.Book,
		function()
			cbs.OnOpenTab("Index")
		end,
		nil,
		13
	)
	idxBtn.LayoutOrder = 1
	local gearBtn = createIconButton(
		rightActions,
		"GearsBtn",
		UDim2.fromOffset(72, 72),
		"GEARS",
		HUDIcons.Sword,
		function()
			cbs.OnOpenTab("Gears")
		end,
		nil,
		13
	)
	gearBtn.LayoutOrder = 2
	local shopBtn = createIconButton(
		rightActions,
		"ShopBtn",
		UDim2.fromOffset(72, 72),
		"POÇÕES",
		HUDIcons.Potion,
		function()
			cbs.OnOpenTab("Potions")
		end,
		nil,
		13
	)
	shopBtn.LayoutOrder = 3
	local arenaBtn, arenaLbl = createIconButton(
		rightActions,
		"ArenaBtn",
		UDim2.fromOffset(72, 72),
		"ARENA",
		HUDIcons.Portal,
		cbs.OnToggleArena,
		Color3.fromRGB(255, 118, 118),
		13
	)
	arenaBtn.LayoutOrder = 4
	local skillsBtn = createIconButton(
		rightActions,
		"SkillsBtn",
		UDim2.fromOffset(72, 72),
		"SKILLS",
		HUDIcons.SkillTree,
		function()
			cbs.OnOpenTab("Skills")
		end,
		Color3.fromRGB(130, 255, 175),
		13
	)
	skillsBtn.LayoutOrder = 5
	local forgeBtn = createIconButton(
		rightActions,
		"ForgeBtn",
		UDim2.fromOffset(72, 72),
		"FORJA",
		HUDIcons.Forge,
		function()
			cbs.OnOpenTab("Forge")
		end,
		Color3.fromRGB(255, 145, 210),
		13
	)
	forgeBtn.LayoutOrder = 6

	-- ── 3. INFERIOR-ESQUERDO (menor/compacto): BUFFS & STATS ────────────────
	local buffsRow = Instance.new("Frame")
	buffsRow.Name = "BuffsRow"
	buffsRow.Size = UDim2.fromOffset(190, 42)
	buffsRow.Position = UDim2.new(0, 14, 1, -12)
	buffsRow.AnchorPoint = Vector2.new(0, 1)
	buffsRow.BackgroundTransparency = 1
	buffsRow.Parent = hudRoot

	local buffsScale = Instance.new("UIScale")
	buffsScale.Scale = 1
	buffsScale.Parent = buffsRow

	local bLayout = Instance.new("UIListLayout")
	bLayout.FillDirection = Enum.FillDirection.Horizontal
	bLayout.SortOrder = Enum.SortOrder.LayoutOrder
	bLayout.Padding = UDim.new(0, 6)
	bLayout.Parent = buffsRow

	local _, luckVal = createBuffBadge(buffsRow, "LuckBuff", HUDIcons.Clover, "x1")
	local _, speedVal = createBuffBadge(buffsRow, "SpeedBuff", HUDIcons.Speed, "0.4s")
	local potionTile, potionVal = createBuffBadge(buffsRow, "PotionBuff", HUDIcons.Potion, "0s")
	potionTile.Visible = false
	local _, rollsVal = createBuffBadge(buffsRow, "RollsStat", function(p)
		HUDIcons.Die(p, 20)
	end, "0")
	speedVal.TextColor3 = Color3.fromRGB(215, 232, 255)
	rollsVal.TextColor3 = Color3.fromRGB(220, 232, 255)

	-- ── 4. INFERIOR-CENTRO (maior): MOCHILA | GIRAR (HERO) | SKINS ──────────
	local centerDock = Instance.new("Frame")
	centerDock.Name = "BottomCenterDock"
	centerDock.Size = UDim2.fromOffset(366, 152)
	centerDock.Position = UDim2.new(0.5, 0, 1, -14)
	centerDock.AnchorPoint = Vector2.new(0.5, 1)
	centerDock.BackgroundTransparency = 1
	centerDock.Parent = hudRoot

	local centerScale = Instance.new("UIScale")
	centerScale.Scale = 1
	centerScale.Parent = centerDock

	-- Botão AUTO centralizado acima do botão GIRAR (caixas são escolhidas pelo menu!)
	local quickMachine: EconomyConfig.MachineId = "Cosmetics"
	local autoEnabled = false
	local miniRow = Instance.new("Frame")
	miniRow.Size = UDim2.fromOffset(220, 30)
	miniRow.Position = UDim2.fromScale(0.5, 0)
	miniRow.AnchorPoint = Vector2.new(0.5, 0)
	miniRow.BackgroundTransparency = 1
	miniRow.Parent = centerDock

	local mLayout = Instance.new("UIListLayout")
	mLayout.FillDirection = Enum.FillDirection.Horizontal
	mLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	mLayout.SortOrder = Enum.SortOrder.LayoutOrder
	mLayout.Padding = UDim.new(0, 8)
	mLayout.Parent = miniRow

	-- Botão Toggle AUTO ROLL no estilo cartoon (libera após EconomyConfig.AutoRollUnlockRolls giros)
	local autoUnlockReq = EconomyConfig.AutoRollUnlockRolls or 50
	local currentTotalRolls = 0
	local autoBtn = Instance.new("TextButton")
	autoBtn.Name = "AutoRollBtn"
	autoBtn.LayoutOrder = 1
	autoBtn.Size = UDim2.fromOffset(104, 26)
	autoBtn.AutomaticSize = Enum.AutomaticSize.X
	autoBtn.BackgroundColor3 = Color3.fromRGB(36, 40, 52)
	autoBtn.Font = Enum.Font.FredokaOne
	autoBtn.Text = "AUTO 0/" .. tostring(autoUnlockReq)
	autoBtn.TextColor3 = Color3.fromRGB(178, 186, 206)
	autoBtn.TextSize = 13
	autoBtn.BorderSizePixel = 0
	autoBtn.AutoButtonColor = false
	UITheme.Corner(autoBtn, 9)
	local autoPad = Instance.new("UIPadding")
	autoPad.PaddingLeft, autoPad.PaddingRight = UDim.new(0, 12), UDim.new(0, 12)
	autoPad.Parent = autoBtn
	local autoStroke = Instance.new("UIStroke")
	autoStroke.Color = OUTLINE_DARK
	autoStroke.Thickness = 2.6
	autoStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	autoStroke.Parent = autoBtn
	attachCartoonHover(autoBtn)

	local shortMachineNames: { [string]: string } = {
		Cosmetics = "Cosméticos",
		Gears = "Gears",
		Special = "Especial",
	}

	local function applyAutoVisual(enabled: boolean)
		autoEnabled = enabled
		local unlocked = currentTotalRolls >= autoUnlockReq
		if not unlocked then
			autoEnabled = false
			autoBtn.BackgroundColor3 = Color3.fromRGB(36, 40, 52)
			autoBtn.TextColor3 = Color3.fromRGB(178, 186, 206)
			autoBtn.Text = "AUTO " .. tostring(currentTotalRolls) .. "/" .. tostring(autoUnlockReq)
			return
		end
		autoBtn.TextColor3 = Color3.fromRGB(255, 255, 255)
		autoBtn.BackgroundColor3 = if enabled then Color3.fromRGB(46, 214, 112) else Color3.fromRGB(48, 54, 72)
		local boxName = shortMachineNames[quickMachine] or tostring(quickMachine)
		autoBtn.Text = if enabled then ("AUTO: " .. boxName) else ("AUTO (" .. boxName .. ")")
	end

	autoBtn.MouseButton1Click:Connect(function()
		if currentTotalRolls < autoUnlockReq then
			if cbs.OnToggleAutoRoll then cbs.OnToggleAutoRoll(true, quickMachine) end
			return
		end
		local nextState = not autoEnabled
		applyAutoVisual(nextState)
		if cbs.OnToggleAutoRoll then cbs.OnToggleAutoRoll(nextState, quickMachine) end
	end)
	autoBtn.Parent = miniRow

	local dockRow = Instance.new("Frame")
	dockRow.Size = UDim2.new(1, 0, 0, 116)
	dockRow.Position = UDim2.new(0, 0, 1, -116)
	dockRow.BackgroundTransparency = 1
	dockRow.Parent = centerDock

	local dLayout = Instance.new("UIListLayout")
	dLayout.FillDirection = Enum.FillDirection.Horizontal
	dLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
	dLayout.VerticalAlignment = Enum.VerticalAlignment.Bottom
	dLayout.SortOrder = Enum.SortOrder.LayoutOrder
	dLayout.Padding = UDim.new(0, 20)
	dLayout.Parent = dockRow

	local bagBtn = createIconButton(
		dockRow,
		"BackpackBtn",
		UDim2.fromOffset(92, 92),
		"MOCHILA",
		HUDIcons.Backpack,
		function()
			cbs.OnOpenTab("Cosmetics")
		end,
		nil,
		16
	)
	bagBtn.LayoutOrder = 1

	local rollBtn, rollLbl = createIconButton(dockRow, "RollHeroBtn", UDim2.fromOffset(118, 112), "GIRAR", function(p)
		HUDIcons.Die(p, 64)
	end, function()
		cbs.OnQuickRoll(quickMachine)
	end, Color3.fromRGB(255, 236, 108), 19)
	rollBtn.LayoutOrder = 2

	-- Botãozinho cartoon de mudar de caixa no canto superior direito do dado GIRAR (sem caixa ao fundo!)
	local switchCrateBtn = Instance.new("TextButton")
	switchCrateBtn.Name = "SwitchCrateBtn"
	switchCrateBtn.Size = UDim2.fromOffset(44, 44)
	switchCrateBtn.Position = UDim2.new(1, -2, 0, 24)
	switchCrateBtn.AnchorPoint = Vector2.new(0.5, 0.5)
	switchCrateBtn.BackgroundTransparency = 1
	switchCrateBtn.Text = ""
	switchCrateBtn.AutoButtonColor = false
	switchCrateBtn.BorderSizePixel = 0
	switchCrateBtn.ZIndex = 10
	attachCartoonHover(switchCrateBtn)
	HUDIcons.Swap(switchCrateBtn)
	switchCrateBtn.MouseButton1Click:Connect(function()
		cbs.OnOpenTab("Roll")
	end)
	switchCrateBtn.Parent = rollBtn

	local skinsBtn = createIconButton(dockRow, "SkinsBtn", UDim2.fromOffset(92, 92), "SKINS", HUDIcons.Skins, function()
		cbs.OnOpenTab("Skins")
	end, nil, 16)
	skinsBtn.LayoutOrder = 3

	-- ── Toast / Anúncio Global no topo-centro ────────────────────────────────
	local toast = Instance.new("TextLabel")
	toast.Name = "ToastBanner"
	toast.Size = UDim2.new(0.72, 0, 0, 36)
	toast.Position = UDim2.new(0.5, 0, 0, 18)
	toast.AnchorPoint = Vector2.new(0.5, 0)
	toast.BackgroundTransparency = 1
	toast.Font = Enum.Font.FredokaOne
	toast.Text, toast.TextColor3, toast.TextSize = "", Color3.fromRGB(255, 255, 255), 18
	toast.Visible, toast.ZIndex = false, 35
	addTextOutline(toast, 2.8)
	toast.Parent = screenGui

	-- Atualizador de contagem regressiva da Poção ativa a cada 1s
	local activePotionExpires = 0
	task.spawn(function()
		while hudRoot.Parent do
			task.wait(1)
			local rem = activePotionExpires - os.time()
			if rem > 0 then
				potionTile.Visible = true
				potionVal.Text = if rem >= 60 then (tostring(math.ceil(rem / 60)) .. "m") else (tostring(rem) .. "s")
			else
				potionTile.Visible = false
			end
		end
	end)

	local toastToken = 0
	local inBattleZone = false
	local hudAllowed = true
	local function syncVisibility()
		hudRoot.Visible = (not inBattleZone) and hudAllowed
	end

	local function updateResponsiveLayout()
		local vp = screenGui.AbsoluteSize
		local vpX = math.max(320, vp.X)
		local vpY = math.max(320, vp.Y)
		local isTouch = UserInputService.TouchEnabled

		if not isTouch and vpX >= 900 and vpY >= 560 then
			moneyScale.Scale = 1
			moneyPanel.Position = UDim2.fromOffset(212, 10)
			diaScale.Scale = 1
			diamondPanel.Position = UDim2.fromOffset(212, 58)
			rightScale.Scale = 1
			rightActions.Position = UDim2.new(1, -14, 0.54, 0)
			buffsScale.Scale = 1
			buffsRow.Position = UDim2.new(0, 14, 1, -12)
			buffsRow.AnchorPoint = Vector2.new(0, 1)
			centerScale.Scale = 1
			centerDock.Position = UDim2.new(0.5, 0, 1, -14)
			toast.Size = UDim2.new(0.72, 0, 0, 36)
			toast.Position = UDim2.new(0.5, 0, 0, 18)
			toast.TextSize = 18
			return
		end

		toast.Size = UDim2.new(0.52, 0, 0, 26)
		toast.Position = UDim2.new(0.5, 0, 0, 32)
		toast.TextSize = 13
		toast.TextTruncate = Enum.TextTruncate.AtEnd

		centerScale.Scale = math.min(math.clamp((vpX - 24) / 420, 0.64, 0.92), if vpY < 480 then 0.76 else 0.92)
		centerDock.Position = UDim2.new(0.5, 0, 1, -8)

		rightScale.Scale = math.clamp((vpY - 140) / 260, 0.62, 0.88)
		rightActions.Position = UDim2.new(1, -10, if vpY < 500 then 0.39 else 0.46, 0)

		if vpX < 680 then
			moneyScale.Scale = 0.80
			moneyPanel.Position = UDim2.fromOffset(12, 54)
			diaScale.Scale = 0.80
			diamondPanel.Position = UDim2.fromOffset(12, 92)
			if isTouch then
				buffsScale.Scale = 0.85
				buffsRow.Position = UDim2.fromOffset(12, 126)
				buffsRow.AnchorPoint = Vector2.new(0, 0)
			else
				buffsScale.Scale = 0.85
				buffsRow.Position = UDim2.new(0, 14, 1, -12)
				buffsRow.AnchorPoint = Vector2.new(0, 1)
			end
		else
			moneyScale.Scale = 0.86
			moneyPanel.Position = UDim2.fromOffset(180, 8)
			diaScale.Scale = 0.86
			diamondPanel.Position = UDim2.fromOffset(180, 50)
			if isTouch then
				buffsScale.Scale = 0.86
				buffsRow.Position = UDim2.fromOffset(180, 88)
				buffsRow.AnchorPoint = Vector2.new(0, 0)
			else
				buffsScale.Scale = 0.92
				buffsRow.Position = UDim2.new(0, 14, 1, -12)
				buffsRow.AnchorPoint = Vector2.new(0, 1)
			end
		end
	end

	screenGui:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateResponsiveLayout)
	updateResponsiveLayout()

	return {
		UpdateFromInventory = function(inv: any)
			if not inv then return end
			coinsLbl.Text = formatCompact(inv.Coins or 0)
			diamondsLbl.Text = formatCompact(inv.Diamonds or 0)

			local skillLuck = SkillTreeConfig.GetLuckBonus(inv.SkillTree)
			local mult = math.max(1, inv.LuckMultiplier or 1) + skillLuck
			if inv.ActivePotion and os.time() < inv.ActivePotion.ExpiresAt then
				mult *= inv.ActivePotion.Multiplier
				activePotionExpires = inv.ActivePotion.ExpiresAt
				potionTile.Visible = true
				local rem = activePotionExpires - os.time()
				potionVal.Text = if rem >= 60 then (tostring(math.ceil(rem / 60)) .. "m") else (tostring(rem) .. "s")
			else
				activePotionExpires = 0
				potionTile.Visible = false
			end
			luckVal.Text = if mult == math.floor(mult) then ("x" .. tostring(mult)) else string.format("x%.1f", mult)
			luckVal.TextColor3 = if mult > 1 then Color3.fromRGB(116, 255, 134) else Color3.fromRGB(255, 255, 255)

			local spinDur = SkillTreeConfig.GetSpinDuration(inv.SkillTree)
			speedVal.Text = string.format("%.1fs", spinDur)
			local rollCount = SkillTreeConfig.GetRollCount(inv.SkillTree)
			rollLbl.Text = if rollCount > 1 then ("GIRAR ×" .. tostring(rollCount)) else "GIRAR"

			local total = 0
			if type(inv.TotalRolls) == "table" then
				for _, c in pairs(inv.TotalRolls) do
					total += c
				end
			end
			currentTotalRolls = total
			rollsVal.Text = formatCompact(total)
			applyAutoVisual(autoEnabled)
		end,
		SetZone = function(inBattle: boolean)
			inBattleZone = inBattle
			centerDock.Visible = not inBattle
			arenaLbl.Text = if inBattle then "SAIR" else "ARENA"
			syncVisibility()
		end,
		SetVisible = function(visible: boolean)
			hudAllowed = visible
			syncVisibility()
		end,
		SetAutoRoll = applyAutoVisual,
		SetQuickMachine = function(machineId: EconomyConfig.MachineId)
			quickMachine = machineId
			applyAutoVisual(autoEnabled)
		end,
		GetQuickMachine = function()
			return quickMachine
		end,
		ShowToast = function(msg: string, color: Color3?)
			toastToken += 1
			local myToken = toastToken
			toast.Text = msg
			toast.TextColor3 = color or Color3.fromRGB(255, 255, 255)
			toast.Visible = true
			task.delay(3.2, function()
				if toastToken == myToken then toast.Visible = false end
			end)
		end,
	}
end

return MiniHUDBuilder
