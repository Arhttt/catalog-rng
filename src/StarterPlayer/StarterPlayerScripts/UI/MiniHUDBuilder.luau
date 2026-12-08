--!strict
-- MiniHUDBuilder.luau
-- HUD principal flutuante no estilo Cartoon (sem caixas escuras ao fundo), no layout pedido:
-- • Topo-Esquerdo (ao lado dos botões do Roblox): Moeda + Saldo ($Coins)
-- • Topo-Centro (horizontal, maior): Index, Gears, Poções e Arena
-- • Inferior-Esquerdo (compacto/menor): Buffs ativos (Sorte, Velocidade, Poção, Giros)
-- • Inferior-Centro (maior): Mochila | Botão Hero GIRAR (com seletor 1c/3c/10c reposicionado acima) | Skins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Config = ReplicatedStorage:WaitForChild("Config")
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local SkillTreeConfig = require(Config:WaitForChild("SkillTreeConfig"))

local UITheme = require(script.Parent.UITheme)
local JuicyUI = require(script.Parent.JuicyUI)
local HUDIcons = require(script.Parent.HUDIcons)

export type HUDTabId = "Roll" | "Skills" | "Forge" | "Gears" | "Cosmetics" | "Items" | "Skins" | "Index" | "Potions"

export type HUDCallbacks = {
	OnOpenTab: (tabId: HUDTabId) -> (),
	OnOpenCodes: (() -> ())?,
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
	JuicyUI.AttachSmooth(btn, { HoverScale = 1.10, PressScale = 0.90 })
end

local function createIconButton(
	parent: Instance,
	name: string,
	size: UDim2,
	labelText: string,
	drawIcon: (Instance) -> (),
	onClick: () -> (),
	labelColor: Color3?,
	textSize: number?,
	palette: JuicyUI.JuicyPalette?,
	withSpin: boolean?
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

	local contentHost: Instance = btn
	if palette then
		local bgCard = Instance.new("Frame")
		bgCard.Name = "JuicyCard"
		bgCard.Size = UDim2.fromScale(1, 1)
		bgCard.ZIndex = 1
		bgCard.Parent = btn
		local innerFace = JuicyUI.ApplyJuicyButtonLook(bgCard, palette, {
			CornerRadius = 12,
			OuterStroke = 3.8,
			InnerStroke = 3.4,
			LipHeight = 6,
		})
		if withSpin ~= false then
			local burst = JuicyUI.CreateSunburstBackdrop(innerFace, HUDIcons.Assets.Sunburst, Color3.new(1, 1, 1), 0.34)
			JuicyUI.AttachSpin(burst, 20)
		end
		contentHost = innerFace
	end

	local iconHolder = Instance.new("Frame")
	iconHolder.Name = "Icon_lean"
	iconHolder.Size = UDim2.fromScale(0.76, 0.72)
	iconHolder.Position = UDim2.fromScale(0.5, 0.43)
	iconHolder.AnchorPoint = Vector2.new(0.5, 0.5)
	iconHolder.BackgroundTransparency = 1
	iconHolder.ZIndex = 4
	iconHolder.Parent = contentHost
	drawIcon(iconHolder)
	JuicyUI.AttachLean(btn, iconHolder, 14)

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.new(1, 12, 0, 20)
	lbl.Position = UDim2.new(0.5, 0, 1, -18)
	lbl.AnchorPoint = Vector2.new(0.5, 0)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.Text = labelText
	lbl.TextColor3 = labelColor or Color3.fromRGB(255, 255, 255)
	lbl.TextSize = textSize or 15
	lbl.ZIndex = 6
	addTextOutline(lbl, 2.6)
	lbl.Parent = contentHost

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

	-- ── 1. TOPO-ESQUERDO (ao lado da topbar do Roblox): APENAS ÍCONES + NÚMEROS ─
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
	coinHolder.Size = UDim2.fromOffset(44, 44)
	coinHolder.Position = UDim2.new(0, 2, 0.5, 0)
	coinHolder.AnchorPoint = Vector2.new(0, 0.5)
	coinHolder.BackgroundTransparency = 1
	coinHolder.ZIndex = 4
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
	coinsLbl.ZIndex = 5
	addTextOutline(coinsLbl, 3.2)
	coinsLbl.Parent = moneyPanel

	-- Diamantes logo abaixo das Coins (apenas ícone + número, sem caixa ao fundo)
	local diamondPanel = Instance.new("Frame")
	diamondPanel.Name = "DiamondsHUD"
	diamondPanel.Size = UDim2.fromOffset(160, 40)
	diamondPanel.Position = UDim2.fromOffset(212, 58)
	diamondPanel.BackgroundTransparency = 1
	diamondPanel.BorderSizePixel = 0
	diamondPanel.Parent = hudRoot

	local diaScale = Instance.new("UIScale")
	diaScale.Scale = 1
	diaScale.Parent = diamondPanel

	local diaHolder = Instance.new("Frame")
	diaHolder.Size = UDim2.fromOffset(34, 34)
	diaHolder.Position = UDim2.new(0, 6, 0.5, 0)
	diaHolder.AnchorPoint = Vector2.new(0, 0.5)
	diaHolder.BackgroundTransparency = 1
	diaHolder.ZIndex = 4
	diaHolder.Parent = diamondPanel
	HUDIcons.Diamond(diaHolder)

	local diamondsLbl = Instance.new("TextLabel")
	diamondsLbl.Size = UDim2.new(1, -48, 1, 0)
	diamondsLbl.Position = UDim2.fromOffset(46, 0)
	diamondsLbl.BackgroundTransparency = 1
	diamondsLbl.Font = Enum.Font.FredokaOne
	diamondsLbl.Text = "0"
	diamondsLbl.TextColor3 = Color3.fromRGB(226, 138, 255)
	diamondsLbl.TextSize = 24
	diamondsLbl.TextXAlignment = Enum.TextXAlignment.Left
	diamondsLbl.ZIndex = 5
	addTextOutline(diamondsLbl, 2.8)
	diamondsLbl.Parent = diamondPanel

	-- ── 2. LATERAL DIREITA (substituída pelos botões Framewisp FW_* 2×2) ─────
	local rightActions = Instance.new("Frame")
	rightActions.Name = "RightActionsGrid"
	rightActions.Size = UDim2.fromOffset(156, 156)
	rightActions.Position = UDim2.new(1, -14, 0.5, 0)
	rightActions.AnchorPoint = Vector2.new(1, 0.5)
	rightActions.BackgroundTransparency = 1
	rightActions.Visible = false
	rightActions.Parent = hudRoot

	local rightScale = Instance.new("UIScale")
	rightScale.Scale = 1
	rightScale.Parent = rightActions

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

	local rollBtn, rollLbl = createIconButton(dockRow, "RollHeroBtn", UDim2.fromOffset(122, 116), "GIRAR", function(p)
		HUDIcons.Die(p, 82)
	end, function()
		cbs.OnQuickRoll(quickMachine)
	end, Color3.fromRGB(255, 240, 120), 21, nil, false)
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

	-- Integração automática (inclusive via ChildAdded) com todos os botões Framewisp (StarterGui/FW_*)
	local showToast: ((msg: string, color: Color3?) -> ())? = nil
	local boundFramewispGuis: { ScreenGui } = {}
	local boundSet: { [Instance]: boolean } = {}
	local hasFwRoll = false
	local fwCallbacks: { [string]: () -> () } = {
		FW_Index = function()
			cbs.OnOpenTab("Index")
		end,
		FW_Codes = function()
			if cbs.OnOpenCodes then
				cbs.OnOpenCodes()
			elseif showToast then
				showToast("Códigos indisponíveis no momento.", UITheme.Colors.Gold)
			end
		end,
		FW_Potions = function()
			cbs.OnOpenTab("Potions")
		end,
		FW_Skills = function()
			cbs.OnOpenTab("Skills")
		end,
		FW_Cosmetics = function()
			cbs.OnOpenTab("Cosmetics")
		end,
		FW_Skins = function()
			cbs.OnOpenTab("Skins")
		end,
		FW_Roll = function()
			cbs.OnQuickRoll(quickMachine)
		end,
		FW_Boxes = function()
			cbs.OnOpenTab("Roll")
		end,
	}

	local refreshLayout: (() -> ())? = nil
	local function tryBindFramewisp(inst: Instance)
		if boundSet[inst] then return end
		if not inst:IsA("ScreenGui") then return end
		local cb = fwCallbacks[inst.Name]
		if not cb then return end
		boundSet[inst] = true
		inst.DisplayOrder = 1
		table.insert(boundFramewispGuis, inst)
		inst.Enabled = hudRoot.Visible

		if inst.Name == "FW_Roll" then
			hasFwRoll = true
			rollBtn.Active = false
			rollBtn.Selectable = false
			for _, child in ipairs(rollBtn:GetChildren()) do
				if child:IsA("GuiObject") and child ~= switchCrateBtn then child.Visible = false end
			end
		elseif inst.Name == "FW_Boxes" then
			switchCrateBtn.Visible = false
		end

		local fwBtn = inst:FindFirstChildOfClass("TextButton") or inst:FindFirstChildWhichIsA("GuiButton", true)
		if fwBtn then
			fwBtn.MouseButton1Click:Connect(cb)
			if refreshLayout then refreshLayout() end
		else
			inst.DescendantAdded:Connect(function(ch: Instance)
				if ch:IsA("GuiButton") then
					ch.MouseButton1Click:Connect(cb)
					if refreshLayout then refreshLayout() end
				end
			end)
		end
	end

	local pg = screenGui.Parent
	if pg then
		for _, ch in ipairs(pg:GetChildren()) do
			tryBindFramewisp(ch)
		end
		pg.ChildAdded:Connect(tryBindFramewisp)
	end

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
	showToast = function(msg: string, color: Color3?)
		toastToken += 1
		local myToken = toastToken
		toast.Text = msg
		toast.TextColor3 = color or Color3.fromRGB(255, 255, 255)
		toast.Visible = true
		task.delay(3.2, function()
			if toastToken == myToken then toast.Visible = false end
		end)
	end
	local inBattleZone = false
	local hudAllowed = true
	local function syncVisibility()
		local show = (not inBattleZone) and hudAllowed
		hudRoot.Visible = show
		for _, fwGui in ipairs(boundFramewispGuis) do
			if fwGui.Parent then fwGui.Enabled = show end
		end
	end

	local function layoutFramewispButtons(s: number, vpX: number, vpY: number, isTouch: boolean): (number, number)
		local fwScale = s
		if isTouch and vpY < 500 then
			fwScale = math.clamp((vpY - 135) / 285, 0.56, 0.72)
		elseif isTouch and vpX < 520 then
			fwScale = math.clamp((vpX - 24) / 480, 0.62, 0.78)
		end

		local rSize = math.round(78 * fwScale)
		local rGap = math.round(10 * fwScale)
		local rMargin = math.round((if isTouch then 12 else 16) * fwScale)
		local rowStep = rSize + rGap
		local colLeftX = -(rMargin + rSize + rGap)
		local colRightX = -rMargin
		local rightCenterY = if isTouch and vpY < 500 then 0.34 elseif isTouch then 0.42 else 0.5

		local codesAnchor = Vector2.new(0, 0.5)
		local codesPos = UDim2.new(0, rMargin, 0.5, 0)
		if isTouch and vpY < 500 and vpX < 680 then
			codesAnchor = Vector2.new(0, 0)
			codesPos = UDim2.fromOffset(172, 8)
		elseif isTouch and vpY < 500 then
			codesAnchor = Vector2.new(0, 0)
			codesPos = UDim2.fromOffset(14, 58)
		elseif isTouch then
			codesAnchor = Vector2.new(0, 0.5)
			codesPos = UDim2.new(0, rMargin, 0.36, 0)
		end

		local rollBottomMargin = math.round((if isTouch or vpY < 560 then 10 else 14) * fwScale)
		local rollHeight = math.round(128 * fwScale)

		local specs: { [string]: { Anchor: Vector2, Pos: UDim2, Size: UDim2 } } = {
			FW_Index = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colLeftX, rightCenterY, -rowStep),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Boxes = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colRightX, rightCenterY, -rowStep),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Potions = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colLeftX, rightCenterY, 0),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Skills = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colRightX, rightCenterY, 0),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Cosmetics = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colLeftX, rightCenterY, rowStep),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Skins = {
				Anchor = Vector2.new(1, 0.5),
				Pos = UDim2.new(1, colRightX, rightCenterY, rowStep),
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Codes = {
				Anchor = codesAnchor,
				Pos = codesPos,
				Size = UDim2.fromOffset(rSize, rSize),
			},
			FW_Roll = {
				Anchor = Vector2.new(0.5, 1),
				Pos = UDim2.new(0.5, 0, 1, -rollBottomMargin),
				Size = UDim2.fromOffset(math.round(108 * fwScale), rollHeight),
			},
		}

		for _, fwGui in ipairs(boundFramewispGuis) do
			local spec = specs[fwGui.Name]
			if spec and fwGui.Parent then
				local rootObj = fwGui:FindFirstChildOfClass("TextButton")
					or fwGui:FindFirstChildOfClass("Frame")
					or fwGui:FindFirstChildOfClass("ImageButton")
				if rootObj then
					rootObj.AnchorPoint = spec.Anchor
					rootObj.Position = spec.Pos
					rootObj.Size = spec.Size
				end
			end
		end

		return rollBottomMargin, rollHeight
	end

	local function updateResponsiveLayout()
		local vp = screenGui.AbsoluteSize
		local vpX = math.max(320, vp.X)
		local vpY = math.max(320, vp.Y)
		local isTouch = UserInputService.TouchEnabled

		if not isTouch and vpX >= 900 and vpY >= 560 then
			local s = math.clamp(math.min(vpX / 1280, vpY / 720), 0.92, 1.50)
			moneyScale.Scale = s
			moneyPanel.Position = UDim2.fromOffset(212, math.round(10 * s))
			diaScale.Scale = s
			diamondPanel.Position = UDim2.fromOffset(212, math.round(58 * s))
			rightScale.Scale = s
			rightActions.Position = UDim2.new(1, -math.round(14 * s), 0.5, 0)
			buffsScale.Scale = s
			buffsRow.Position = UDim2.new(0, math.round(14 * s), 1, -math.round(12 * s))
			buffsRow.AnchorPoint = Vector2.new(0, 1)
			centerScale.Scale = s
			local rollMargin, rollHeight = layoutFramewispButtons(s, vpX, vpY, false)
			local baseBottom = math.round(14 * s)
			local dockBottom = if hasFwRoll
				then math.max(baseBottom, rollMargin + rollHeight + 6 - math.round(122 * s))
				else baseBottom
			centerDock.Position = UDim2.new(0.5, 0, 1, -dockBottom)
			toast.Size = UDim2.new(0.72, 0, 0, math.round(36 * s))
			toast.Position = UDim2.new(0.5, 0, 0, math.round(18 * s))
			toast.TextSize = math.round(18 * s)
			return
		end

		toast.Size = UDim2.new(0.52, 0, 0, 26)
		toast.Position = UDim2.new(0.5, 0, 0, 32)
		toast.TextSize = 13
		toast.TextTruncate = Enum.TextTruncate.AtEnd

		local compactScale = math.min(math.clamp((vpX - 24) / 420, 0.64, 0.92), if vpY < 480 then 0.76 else 0.92)
		centerScale.Scale = compactScale
		rightScale.Scale = math.clamp((vpY - 140) / 260, 0.62, 0.88)
		rightActions.Position = UDim2.new(1, -10, if vpY < 500 then 0.39 else 0.46, 0)
		local rollMargin, rollHeight = layoutFramewispButtons(compactScale, vpX, vpY, isTouch)
		local compactBottom = if hasFwRoll
			then math.max(8, rollMargin + rollHeight + 6 - math.round(122 * compactScale))
			else 8
		centerDock.Position = UDim2.new(0.5, 0, 1, -compactBottom)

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

	refreshLayout = updateResponsiveLayout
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
			if showToast then showToast(msg, color) end
		end,
	}
end

return MiniHUDBuilder
