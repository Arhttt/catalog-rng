--!strict
-- RollAnimator.luau
-- Spin cinematográfico em tela cheia escura:
-- • Fundo escuro tela inteira + blur sutil na câmera (sem janela, sem caixas, sem bordas!)
-- • Itens passando livremente no centro apenas com o blur colorido da raridade atrás, nome e raridade
-- • Marcadores discretos (setas ▲/▼) no centro sem cortar o item
-- • Na revelação, os outros itens somem, o vencedor centraliza com aura expandida e
--   as informações de raridade, coins e Pity aparecem limpas lá embaixo na tela.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local Utility = ReplicatedStorage:WaitForChild("Utility")
local SoundManager = require(Utility:WaitForChild("SoundManager"))
local VFXHelper = require(Utility:WaitForChild("VFXHelper"))
local VFXPrimitives = require(Utility:WaitForChild("VFXPrimitives"))

local UITheme = require(script.Parent.UITheme)
local StripBuilder = require(script.Parent.RollStripBuilder)

local SPIN_DURATION = 3.25
local isPlaying = false
local isMinimized = false
local savedMiniPos: UDim2? = nil

local RollAnimator = {}

function RollAnimator.IsPlaying(): boolean
	return isPlaying
end

function RollAnimator.IsMinimized(): boolean
	return isMinimized
end

-- Cria vinheta lateral escura para os itens entrarem e saírem suavemente da escuridão
local function createEdgeFade(parent: Instance, isRight: boolean)
	local fade = Instance.new("Frame")
	fade.Size = UDim2.fromScale(0.22, 1)
	fade.Position = UDim2.fromScale(if isRight then 0.78 else 0, 0)
	fade.BackgroundColor3 = Color3.fromRGB(6, 7, 11)
	fade.BorderSizePixel = 0
	fade.ZIndex = 96
	local grad = Instance.new("UIGradient")
	grad.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, if isRight then 1 else 0),
		NumberSequenceKeypoint.new(1, if isRight then 0 else 1),
	})
	grad.Parent = fade
	fade.Parent = parent
end

-- Esmaece todos os descendentes visuais de um slot não-vencedor no momento da revelação
local function fadeOutSlot(slot: Frame)
	for _, d in ipairs(slot:GetDescendants()) do
		if d:IsA("ImageLabel") then
			TweenService:Create(d, TweenInfo.new(0.32), { ImageTransparency = 1 }):Play()
		elseif d:IsA("TextLabel") then
			TweenService:Create(d, TweenInfo.new(0.32), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
		elseif d:IsA("Frame") then
			TweenService:Create(d, TweenInfo.new(0.32), { BackgroundTransparency = 1 }):Play()
		end
	end
end

export type AutoRollOptions = {
	AutoCloseDelay: number,
	OnStopAuto: () -> (),
}

function RollAnimator.Play(
	screenGui: ScreenGui,
	machineId: EconomyConfig.MachineId,
	result: any,
	onComplete: () -> (),
	autoOptions: AutoRollOptions?
)
	if isPlaying then return end
	isPlaying = true

	local rInfo = Rarities[result.Rarity]
	local winColor = if rInfo then rInfo.Color else UITheme.Colors.PurpleEnd
	local winLabel = if rInfo then rInfo.DisplayName else tostring(result.Rarity)
	local winDenom = if rInfo then rInfo.ChanceDenominator else 1
	local isHighTier = (EconomyConfig.RarityOrder[result.Rarity] or 1) >= EconomyConfig.RarityOrder.Legendary
	local spinDuration = math.clamp(tonumber(result.SpinDuration) or SPIN_DURATION, 0.4, 15.0)
	local rollCount = math.max(1, tonumber(result.RollCount) or 1)
	local isFragment = (result.IsFragment == true)

	-- Blur cinematográfico temporário na câmera durante o spin (desligado quando minimizado)
	local camBlur = Instance.new("BlurEffect")
	camBlur.Name = "CatalogRNG_SpinBlur"
	camBlur.Size = 0
	camBlur.Parent = Lighting
	if not isMinimized then TweenService:Create(camBlur, TweenInfo.new(0.28), { Size = 14 }):Play() end

	-- Fundo escuro cobrindo 100% da tela (incluindo topbar, sem borda nem modal!)
	local overlay = Instance.new("TextButton")
	overlay.Name = "RollRouletteOverlay"
	overlay.Size = UDim2.new(1, 0, 1, 140)
	overlay.Position = UDim2.fromOffset(0, -70)
	overlay.BackgroundColor3 = Color3.fromRGB(6, 7, 11)
	overlay.BackgroundTransparency = 1
	overlay.BorderSizePixel = 0
	overlay.Text = ""
	overlay.AutoButtonColor = false
	overlay.Visible = not isMinimized
	overlay.ZIndex = 90
	overlay.Parent = screenGui
	if not isMinimized then
		TweenService:Create(overlay, TweenInfo.new(0.25), { BackgroundTransparency = 0.02 }):Play()
	else
		overlay.BackgroundTransparency = 0.02
	end

	-- ── MINI CARD ARRASTÁVEL (Modo Minimizado com posição salva entre giros) ──
	local isTouchOnly = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
	local vpSize = screenGui.AbsoluteSize
	local stageScaleFactor = if vpSize.Y < 540
		then math.clamp(vpSize.Y / 560, 0.66, 0.92)
		elseif vpSize.X < 680 then math.clamp(vpSize.X / 720, 0.72, 0.94)
		else 1.0
	local isCompactHeight = vpSize.Y < 540

	local miniCompactScale = if UserInputService.TouchEnabled
			or vpSize.Y < 540
			or vpSize.X < 720
		then (if vpSize.Y < 450 then 0.64 else 0.72)
		else 1.0
	local defaultMiniPos = if miniCompactScale < 1
		then UDim2.new(0.5, 0, 0, math.floor(114 * miniCompactScale) + 34)
		else UDim2.new(0.5, 0, 1, -176)

	local miniPanel = Instance.new("Frame")
	miniPanel.Name = "MiniRollPanel"
	miniPanel.Size = UDim2.fromOffset(304, 114)
	miniPanel.Position = savedMiniPos or defaultMiniPos
	miniPanel.AnchorPoint = Vector2.new(0.5, 1)
	miniPanel.Active = true
	miniPanel.BackgroundColor3 = Color3.fromRGB(14, 16, 22)
	miniPanel.BackgroundTransparency = 0.06
	miniPanel.BorderSizePixel = 0
	miniPanel.Visible = isMinimized
	miniPanel.ZIndex = 95
	UITheme.Corner(miniPanel, 12)
	local miniStroke = UITheme.Stroke(miniPanel, Color3.fromRGB(66, 76, 98), 1.6)
	if miniCompactScale < 1 then
		local miniScale = Instance.new("UIScale")
		miniScale.Scale = miniCompactScale
		miniScale.Parent = miniPanel
	end
	miniPanel.Parent = screenGui

	-- Permite arrastar o mini painel com mouse ou toque, mantendo dentro da tela
	local draggingMini = false
	local dragStartMouse = Vector3.zero
	local dragStartPos = miniPanel.Position
	miniPanel.InputBegan:Connect(function(input: InputObject)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			draggingMini = true
			dragStartMouse = input.Position
			dragStartPos = miniPanel.Position
			miniStroke.Color = Color3.fromRGB(120, 180, 255)
		end
	end)
	local dragChangedConn = UserInputService.InputChanged:Connect(function(input: InputObject)
		if not draggingMini then return end
		if
			input.UserInputType ~= Enum.UserInputType.MouseMovement
			and input.UserInputType ~= Enum.UserInputType.Touch
		then
			return
		end
		local delta = input.Position - dragStartMouse
		local viewSize = screenGui.AbsoluteSize
		local panelSize = miniPanel.AbsoluteSize
		local rawX = dragStartPos.X.Scale * viewSize.X + dragStartPos.X.Offset + delta.X
		local rawY = dragStartPos.Y.Scale * viewSize.Y + dragStartPos.Y.Offset + delta.Y
		local halfW = panelSize.X * 0.5
		local clampedX = math.clamp(rawX, halfW + 8, math.max(halfW + 8, viewSize.X - halfW - 8))
		local clampedY = math.clamp(rawY, panelSize.Y + 8, math.max(panelSize.Y + 8, viewSize.Y - 8))
		local nextPos = UDim2.fromOffset(math.floor(clampedX), math.floor(clampedY))
		miniPanel.Position = nextPos
		savedMiniPos = nextPos
	end)
	local dragEndedConn = UserInputService.InputEnded:Connect(function(input: InputObject)
		if
			draggingMini
			and (
				input.UserInputType == Enum.UserInputType.MouseButton1
				or input.UserInputType == Enum.UserInputType.Touch
			)
		then
			draggingMini = false
			miniStroke.Color = Color3.fromRGB(66, 76, 98)
		end
	end)

	local miniHeader = Instance.new("Frame")
	miniHeader.Size = UDim2.new(1, -16, 0, 24)
	miniHeader.Position = UDim2.fromOffset(8, 6)
	miniHeader.BackgroundTransparency = 1
	miniHeader.ZIndex = 96
	miniHeader.Parent = miniPanel

	local machineShortNames: { [string]: string } = {
		Cosmetics = "Cosméticos",
		Gears = "Gears",
		Special = "Especial",
	}
	local shortCrateName = machineShortNames[machineId] or EconomyConfig.Machines[machineId].DisplayName

	local miniTitle = Instance.new("TextLabel")
	miniTitle.Size = UDim2.new(1, if autoOptions then -126 else -70, 1, 0)
	miniTitle.BackgroundTransparency = 1
	miniTitle.Font = Enum.Font.GothamBold
	local batchPrefix = if rollCount > 1 then ("×" .. tostring(rollCount) .. " ") else ""
	miniTitle.Text = (if autoOptions then ("AUTO " .. batchPrefix .. "• ") else ("GIRO " .. batchPrefix .. "• "))
		.. shortCrateName
	miniTitle.TextColor3 = if autoOptions then Color3.fromRGB(78, 228, 134) else UITheme.Colors.WarmGold
	miniTitle.TextSize = 11
	miniTitle.TextTruncate = Enum.TextTruncate.AtEnd
	miniTitle.TextXAlignment = Enum.TextXAlignment.Left
	miniTitle.ZIndex = 97
	miniTitle.Parent = miniHeader

	local expandBtn = Instance.new("TextButton")
	expandBtn.Name = "ExpandRollBtn"
	expandBtn.Size = UDim2.fromOffset(64, 22)
	expandBtn.Position = UDim2.new(1, if autoOptions then -58 else 0, 0.5, 0)
	expandBtn.AnchorPoint = Vector2.new(1, 0.5)
	expandBtn.BackgroundColor3 = Color3.fromRGB(34, 40, 56)
	expandBtn.Font = Enum.Font.GothamBold
	expandBtn.Text = "Expandir"
	expandBtn.TextColor3 = UITheme.Colors.TextPrimary
	expandBtn.TextSize = 11
	expandBtn.AutoButtonColor = false
	expandBtn.BorderSizePixel = 0
	expandBtn.ZIndex = 98
	UITheme.Corner(expandBtn, 6)
	expandBtn.Parent = miniHeader

	local miniStopBtn: TextButton? = nil
	if autoOptions then
		local sb = Instance.new("TextButton")
		sb.Name = "MiniStopAutoBtn"
		sb.Size = UDim2.fromOffset(52, 22)
		sb.Position = UDim2.fromScale(1, 0.5)
		sb.AnchorPoint = Vector2.new(1, 0.5)
		sb.BackgroundColor3 = UITheme.Colors.DangerRed
		sb.Font = Enum.Font.GothamBold
		sb.Text = "Parar"
		sb.TextColor3 = Color3.fromRGB(255, 255, 255)
		sb.TextSize = 11
		sb.AutoButtonColor = false
		sb.BorderSizePixel = 0
		sb.ZIndex = 98
		UITheme.Corner(sb, 6)
		sb.Parent = miniHeader
		miniStopBtn = sb
	end

	local miniThumbWrap = Instance.new("Frame")
	miniThumbWrap.Size = UDim2.fromOffset(68, 68)
	miniThumbWrap.Position = UDim2.fromOffset(10, 36)
	miniThumbWrap.BackgroundColor3 = Color3.fromRGB(22, 25, 36)
	miniThumbWrap.BorderSizePixel = 0
	miniThumbWrap.ZIndex = 96
	UITheme.Corner(miniThumbWrap, 10)
	local miniThumbStroke = UITheme.Stroke(miniThumbWrap, Color3.fromRGB(72, 82, 104), 1.6)
	miniThumbWrap.Parent = miniPanel

	local miniThumb = Instance.new("ImageLabel")
	miniThumb.Size = UDim2.fromScale(0.88, 0.88)
	miniThumb.Position = UDim2.fromScale(0.5, 0.5)
	miniThumb.AnchorPoint = Vector2.new(0.5, 0.5)
	miniThumb.BackgroundTransparency = 1
	miniThumb.ScaleType = Enum.ScaleType.Fit
	miniThumb.Image = "rbxthumb://type=Asset&id=" .. tostring(tonumber(result.AssetId) or 0) .. "&w=150&h=150"
	miniThumb.ZIndex = 97
	miniThumb.Parent = miniThumbWrap

	local miniItemName = Instance.new("TextLabel")
	miniItemName.Size = UDim2.new(1, -96, 0, 22)
	miniItemName.Position = UDim2.fromOffset(88, 38)
	miniItemName.BackgroundTransparency = 1
	miniItemName.Font = Enum.Font.GothamBold
	miniItemName.Text = "Girando..."
	miniItemName.TextColor3 = UITheme.Colors.TextPrimary
	miniItemName.TextSize = 14
	miniItemName.TextXAlignment = Enum.TextXAlignment.Left
	miniItemName.TextTruncate = Enum.TextTruncate.AtEnd
	miniItemName.ZIndex = 97
	miniItemName.Parent = miniPanel

	local miniRarityLbl = Instance.new("TextLabel")
	miniRarityLbl.Size = UDim2.new(1, -96, 0, 18)
	miniRarityLbl.Position = UDim2.fromOffset(88, 61)
	miniRarityLbl.BackgroundTransparency = 1
	miniRarityLbl.Font = Enum.Font.GothamBold
	miniRarityLbl.Text = EconomyConfig.Machines[machineId].DisplayName
	miniRarityLbl.TextColor3 = UITheme.Colors.TextSecondary
	miniRarityLbl.TextSize = 12
	miniRarityLbl.TextXAlignment = Enum.TextXAlignment.Left
	miniRarityLbl.ZIndex = 97
	miniRarityLbl.Parent = miniPanel

	local miniSubLbl = Instance.new("TextLabel")
	miniSubLbl.Size = UDim2.new(1, -96, 0, 18)
	miniSubLbl.Position = UDim2.fromOffset(88, 84)
	miniSubLbl.BackgroundTransparency = 1
	miniSubLbl.Font = Enum.Font.GothamMedium
	miniSubLbl.Text = "Pity "
		.. tostring(tonumber(result.PityCount) or 0)
		.. "/"
		.. tostring(EconomyConfig.PityThresholds.Legendary)
	miniSubLbl.TextColor3 = UITheme.Colors.TextMuted
	miniSubLbl.TextSize = 11
	miniSubLbl.TextXAlignment = Enum.TextXAlignment.Left
	miniSubLbl.ZIndex = 97
	miniSubLbl.Parent = miniPanel

	-- Botão "Minimizar" centralizado logo acima de "PARAR AUTO" (ou centralizado embaixo no giro manual)
	local minimizeBtn = Instance.new("TextButton")
	minimizeBtn.Name = "MinimizeRollBtn"
	minimizeBtn.Size = UDim2.fromOffset(156, 32)
	minimizeBtn.Position = UDim2.new(
		0.5,
		0,
		1,
		if isCompactHeight then (if autoOptions then -114 else -82) else (if autoOptions then -130 else -92)
	)
	minimizeBtn.AnchorPoint = Vector2.new(0.5, 1)
	minimizeBtn.BackgroundColor3 = Color3.fromRGB(28, 33, 46)
	minimizeBtn.Font = Enum.Font.GothamBold
	minimizeBtn.Text = "Minimizar"
	minimizeBtn.TextColor3 = UITheme.Colors.TextPrimary
	minimizeBtn.TextSize = 13
	minimizeBtn.AutoButtonColor = false
	minimizeBtn.BorderSizePixel = 0
	minimizeBtn.ZIndex = 99
	UITheme.Corner(minimizeBtn, 9)
	UITheme.Stroke(minimizeBtn, Color3.fromRGB(68, 78, 102), 1.4)
	minimizeBtn.Parent = overlay

	local revealed, finished = false, false
	local autoStopped = false
	local closeOverlay: () -> () = function() end

	local function applyMinimized(minState: boolean)
		isMinimized = minState
		overlay.Visible = not minState
		miniPanel.Visible = minState
		TweenService:Create(camBlur, TweenInfo.new(0.18), { Size = if minState then 0 else 14 }):Play()
		if minState and revealed and (not autoOptions or autoStopped) then
			task.delay(1.5, function()
				if not finished and isMinimized then closeOverlay() end
			end)
		end
	end
	minimizeBtn.MouseButton1Click:Connect(function()
		applyMinimized(true)
	end)
	expandBtn.MouseButton1Click:Connect(function()
		applyMinimized(false)
	end)

	-- Blur radial cinematográfico ultra-suave perfeitamente alinhado ao centro do thumbnail (-36px com scale 1.2x)!
	local winBackdropLayers: { Frame } = {}
	for i = 1, 10 do
		local ratio = i / 10
		local d = math.floor(140 + ratio * 380)
		local g = Instance.new("Frame")
		g.Size = UDim2.fromOffset(d, d)
		g.Position = UDim2.new(0.5, 0, 0.49, -36)
		g.AnchorPoint = Vector2.new(0.5, 0.5)
		g.BackgroundColor3 = winColor
		g.BackgroundTransparency = 1
		g.BorderSizePixel = 0
		g.ZIndex = 91
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(1, 0)
		c.Parent = g
		g.Parent = overlay
		table.insert(winBackdropLayers, g)
	end

	-- Área central horizontal alta o suficiente para nunca cortar o blur no topo nem embaixo
	local stagePadY = 90
	local stage = Instance.new("Frame")
	stage.Size = UDim2.new(1 / stageScaleFactor, 0, 0, StripBuilder.CARD_HEIGHT + stagePadY * 2)
	stage.Position = UDim2.fromScale(0.5, 0.49)
	stage.AnchorPoint = Vector2.new(0.5, 0.5)
	stage.BackgroundTransparency = 1
	stage.ClipsDescendants = true
	stage.ZIndex = 92
	stage.Parent = overlay

	if stageScaleFactor < 1 then
		local stScale = Instance.new("UIScale")
		stScale.Scale = stageScaleFactor
		stScale.Parent = stage
	end

	local strip = Instance.new("Frame")
	strip.Size = UDim2.fromOffset(StripBuilder.TOTAL_SLOTS * StripBuilder.CARD_STEP, StripBuilder.CARD_HEIGHT)
	strip.Position = UDim2.fromOffset(0, stagePadY)
	strip.BackgroundTransparency = 1
	strip.ZIndex = 92
	strip.Parent = stage

	local winnerItem: StripBuilder.StripItem = {
		DisplayName = tostring(result.DisplayName),
		AssetId = tonumber(result.AssetId) or 0,
		Rarity = tostring(result.Rarity),
	}
	local winnerCard, allCards = StripBuilder.Populate(strip, machineId, winnerItem)

	-- Vinhetas escuras nas bordas esquerda/direita da tela
	createEdgeFade(stage, false)
	createEdgeFade(stage, true)

	-- Marcadores discretos (▼ acima e ▲ abaixo do centro, sem linha cortando o item!)
	local function makeMarker(yOffset: number, glyph: string): TextLabel
		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.fromOffset(24, 18)
		lbl.Position = UDim2.new(0.5, 0, 0.5, yOffset)
		lbl.AnchorPoint = Vector2.new(0.5, 0.5)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.GothamBold
		lbl.Text = glyph
		lbl.TextColor3 = Color3.fromRGB(220, 224, 236)
		lbl.TextTransparency = 0.25
		lbl.TextSize = 14
		lbl.ZIndex = 97
		lbl.Parent = stage
		return lbl
	end
	local topArrow = makeMarker(-(StripBuilder.CARD_HEIGHT * 0.5 + 14), "▼")
	local botArrow = makeMarker(StripBuilder.CARD_HEIGHT * 0.5 + 14, "▲")

	-- Tag discreta "✨ NOVO ITEM!" ou Fragmento Impossível acima da área central
	local newBadge = Instance.new("TextLabel")
	newBadge.Size = UDim2.new(0.86, 0, 0, 28)
	newBadge.Position = UDim2.new(0.5, 0, 0.5, -(StripBuilder.CARD_HEIGHT * 0.5 + 34))
	newBadge.AnchorPoint = Vector2.new(0.5, 1)
	newBadge.BackgroundTransparency = 1
	newBadge.Font = Enum.Font.GothamBold
	newBadge.Text = if isFragment
		then string.format(
			"◆ FRAGMENTO IMPOSSÍVEL (%d/%d) — FORJE NA ABA FORJA!",
			tonumber(result.FragmentCount) or 1,
			tonumber(result.FragmentsRequired) or 5
		)
		elseif result.IsNew then "✨ NOVO NO CATÁLOGO!"
		else ""
	newBadge.TextColor3 = winColor
	newBadge.TextTransparency = 1
	newBadge.TextSize = 18
	newBadge.ZIndex = 98
	newBadge.Parent = overlay

	-- Barra compacta de Multi-Roll (mostra todos os itens do lote quando RollCount > 1)
	local batchResults = if type(result.BatchResults) == "table" then result.BatchResults else nil
	local multiStrip: Frame? = nil
	if batchResults and #batchResults > 1 then
		local count = #batchResults
		local cardW, gap = 74, 8
		local totalW = count * cardW + (count - 1) * gap
		local mFrame = Instance.new("Frame")
		mFrame.Name = "MultiRollSummary"
		mFrame.Size = UDim2.fromOffset(totalW, 64)
		mFrame.Position = UDim2.new(0.5, 0, 0.49, math.floor(128 * stageScaleFactor))
		mFrame.AnchorPoint = Vector2.new(0.5, 0)
		mFrame.BackgroundTransparency = 1
		mFrame.Visible = false
		mFrame.ZIndex = 97
		mFrame.Parent = overlay

		local maxMultiW = math.max(320, vpSize.X) - 24
		if totalW > maxMultiW then
			local mScale = Instance.new("UIScale")
			mScale.Scale = maxMultiW / totalW
			mScale.Parent = mFrame
		end

		local mLayout = Instance.new("UIListLayout")
		mLayout.FillDirection = Enum.FillDirection.Horizontal
		mLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
		mLayout.SortOrder = Enum.SortOrder.LayoutOrder
		mLayout.Padding = UDim.new(0, gap)
		mLayout.Parent = mFrame

		for idx, pick in ipairs(batchResults) do
			local pr = Rarities[pick.Rarity]
			local pCol = if pr then pr.Color else UITheme.Colors.TextSecondary
			local miniCard = Instance.new("Frame")
			miniCard.LayoutOrder = idx
			miniCard.Size = UDim2.fromOffset(cardW, 64)
			miniCard.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
			miniCard.BackgroundTransparency = 0.12
			miniCard.BorderSizePixel = 0
			miniCard.ZIndex = 98
			UITheme.Corner(miniCard, 8)
			UITheme.Stroke(miniCard, pCol, 1.4)
			miniCard.Parent = mFrame

			local th = Instance.new("ImageLabel")
			th.Size = UDim2.fromOffset(42, 42)
			th.Position = UDim2.new(0.5, 0, 0, 4)
			th.AnchorPoint = Vector2.new(0.5, 0)
			th.BackgroundTransparency = 1
			th.ScaleType = Enum.ScaleType.Fit
			th.Image = "rbxthumb://type=Asset&id=" .. tostring(tonumber(pick.AssetId) or 0) .. "&w=150&h=150"
			th.ZIndex = 99
			th.Parent = miniCard

			local tag = Instance.new("TextLabel")
			tag.Size = UDim2.new(1, -6, 0, 14)
			tag.Position = UDim2.new(0, 3, 1, -16)
			tag.BackgroundTransparency = 1
			tag.Font = Enum.Font.GothamBold
			tag.Text = if pick.IsFragment
				then ("FRAG " .. tostring(pick.FragmentCount or 1) .. "/5")
				elseif pick.IsNew then "NOVO"
				elseif (pick.DiamondsAwarded or 0) > 0 then ("◆+" .. tostring(pick.DiamondsAwarded))
				else ("+" .. tostring(pick.CoinsAwarded or 0) .. "c")
			tag.TextColor3 = if (pick.DiamondsAwarded or 0) > 0 then Color3.fromRGB(108, 228, 255) else pCol
			tag.TextSize = 9
			tag.TextTruncate = Enum.TextTruncate.AtEnd
			tag.ZIndex = 99
			tag.Parent = miniCard
		end
		multiStrip = mFrame
	end

	-- Rodapé lá embaixo na tela: informações de Pity, raridade e coins (exatamente como na referência!)
	local pityMax = EconomyConfig.PityThresholds.Legendary
	local pityNow = tonumber(result.PityCount) or 0
	local bottomInfo = Instance.new("TextLabel")
	bottomInfo.Name = "PityFooterInfo"
	bottomInfo.Size = UDim2.new(0.92, 0, 0, 28)
	bottomInfo.Position = UDim2.new(
		0.5,
		0,
		1,
		if isCompactHeight then (if autoOptions then -164 else -134) else (if autoOptions then -196 else -158)
	)
	bottomInfo.AnchorPoint = Vector2.new(0.5, 1)
	bottomInfo.BackgroundTransparency = 1
	bottomInfo.Font = Enum.Font.GothamMedium
	bottomInfo.Text = string.format(
		"Roletando %s  •  Pity %d/%d",
		EconomyConfig.Machines[machineId].DisplayName,
		math.max(0, pityNow - 1),
		pityMax
	)
	bottomInfo.TextColor3 = Color3.fromRGB(168, 174, 190)
	bottomInfo.TextSize = 15
	bottomInfo.ZIndex = 98
	bottomInfo.Parent = overlay

	local hintLbl = Instance.new("TextLabel")
	hintLbl.Size = UDim2.new(0.9, 0, 0, 20)
	hintLbl.Position = UDim2.new(
		0.5,
		0,
		1,
		if isCompactHeight then (if autoOptions then -142 else -112) else (if autoOptions then -170 else -132)
	)
	hintLbl.AnchorPoint = Vector2.new(0.5, 1)
	hintLbl.BackgroundTransparency = 1
	hintLbl.Font = Enum.Font.Gotham
	hintLbl.Text = if autoOptions then "Auto Roll ativo..." else ""
	hintLbl.TextColor3 = Color3.fromRGB(118, 124, 140)
	hintLbl.TextSize = 12
	hintLbl.ZIndex = 98
	hintLbl.Parent = overlay

	if autoOptions then
		local stopBtn = Instance.new("TextButton")
		stopBtn.Name = "StopAutoRollBtn"
		stopBtn.Size = UDim2.fromOffset(156, 36)
		stopBtn.Position = UDim2.new(0.5, 0, 1, if isCompactHeight then -76 else -86)
		stopBtn.AnchorPoint = Vector2.new(0.5, 1)
		stopBtn.BackgroundColor3 = UITheme.Colors.DangerRed
		stopBtn.Font = Enum.Font.FredokaOne
		stopBtn.Text = "PARAR AUTO"
		stopBtn.TextColor3 = Color3.fromRGB(255, 255, 255)
		stopBtn.TextSize = 16
		stopBtn.AutoButtonColor = false
		stopBtn.BorderSizePixel = 0
		stopBtn.ZIndex = 99
		UITheme.Corner(stopBtn, 10)
		local st = Instance.new("UIStroke")
		st.Color = Color3.fromRGB(16, 18, 26)
		st.Thickness = 2.6
		st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		st.Parent = stopBtn
		stopBtn.MouseButton1Click:Connect(function()
			autoStopped = true
			autoOptions.OnStopAuto()
			stopBtn.Visible = false
			if miniStopBtn then miniStopBtn.Visible = false end
			hintLbl.Text = if isTouchOnly
				then "Auto Roll desativado • Toque para continuar"
				else "Auto Roll desativado • Clique para continuar"
			miniTitle.Text = "GIRO • " .. shortCrateName
		end)
		stopBtn.Parent = overlay

		if miniStopBtn then
			miniStopBtn.MouseButton1Click:Connect(function()
				autoStopped = true
				autoOptions.OnStopAuto()
				stopBtn.Visible = false
				miniStopBtn.Visible = false
				hintLbl.Text = if isTouchOnly
					then "Auto Roll desativado • Toque para continuar"
					else "Auto Roll desativado • Clique para continuar"
				miniTitle.Text = "GIRO • " .. shortCrateName
				if revealed and isMinimized then
					task.delay(0.6, function()
						if not finished and isMinimized then closeOverlay() end
					end)
				end
			end)
		end
	end

	local vpWidth = math.max(360, screenGui.AbsoluteSize.X) / stageScaleFactor
	local exactCenterX = (vpWidth * 0.5)
		- ((StripBuilder.WINNER_INDEX - 1) * StripBuilder.CARD_STEP + StripBuilder.CARD_WIDTH * 0.5)
	local jitter = math.random(-math.floor(StripBuilder.CARD_WIDTH * 0.16), math.floor(StripBuilder.CARD_WIDTH * 0.16))
	local targetX = exactCenterX + jitter
	local startX = vpWidth * 0.5

	local elapsed, lastSlot = 0, -1
	local lastTickSoundTime = 0
	local renderConn: RBXScriptConnection? = nil
	local inputConn: RBXScriptConnection? = nil

	closeOverlay = function()
		if finished then return end
		finished = true
		if renderConn then renderConn:Disconnect() end
		if inputConn then inputConn:Disconnect() end
		dragChangedConn:Disconnect()
		dragEndedConn:Disconnect()
		camBlur:Destroy()
		overlay:Destroy()
		miniPanel:Destroy()
		isPlaying = false
		onComplete()
	end

	local function triggerReveal()
		if revealed then return end
		revealed = true

		-- Centraliza perfeitamente o item vencedor usando o tamanho real da tela (mesmo se minimizado)
		local liveCenterX = ((math.max(360, screenGui.AbsoluteSize.X) / stageScaleFactor) * 0.5)
			- ((StripBuilder.WINNER_INDEX - 1) * StripBuilder.CARD_STEP + StripBuilder.CARD_WIDTH * 0.5)
		TweenService:Create(strip, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			Position = UDim2.fromOffset(math.floor(liveCenterX), stagePadY),
		}):Play()
		TweenService:Create(topArrow, TweenInfo.new(0.25), { TextTransparency = 1 }):Play()
		TweenService:Create(botArrow, TweenInfo.new(0.25), { TextTransparency = 1 }):Play()

		for _, card in ipairs(allCards) do
			if card ~= winnerCard then fadeOutSlot(card) end
		end

		-- Aumenta suavemente o item vencedor e acende o blur da raridade ao fundo
		if winnerCard then
			local sc = Instance.new("UIScale")
			sc.Scale = 1
			sc.Parent = winnerCard
			TweenService
				:Create(sc, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.2 })
				:Play()
		end
		for idx, g in ipairs(winBackdropLayers) do
			local targetT = 0.945 + (idx / #winBackdropLayers) * 0.042
			TweenService:Create(g, TweenInfo.new(0.45), { BackgroundTransparency = targetT }):Play()
		end
		if result.IsNew or isFragment then
			TweenService:Create(newBadge, TweenInfo.new(0.3), { TextTransparency = 0 }):Play()
		end
		if multiStrip then multiStrip.Visible = true end

		if isHighTier then
			VFXHelper.PunchFOV(-5.5, 0.35)
			local lp = Players.LocalPlayer
			local char = if lp then lp.Character else nil
			local hrp = if char then char:FindFirstChild("HumanoidRootPart") else nil
			if hrp and hrp:IsA("BasePart") then
				VFXPrimitives.SpawnShockRing(hrp.Position - Vector3.new(0, 2.0, 0), winColor, 18, 0.65, Vector3.yAxis)
				VFXPrimitives.SpawnFlameBurst(hrp.Position, winColor, Color3.new(1, 1, 1), 10, 2.2, 14, 0.72)
			end
			local flash = Instance.new("Frame")
			flash.Size = UDim2.fromScale(1, 1)
			flash.BackgroundColor3 = winColor
			flash.BackgroundTransparency = 0.45
			flash.BorderSizePixel = 0
			flash.ZIndex = 99
			flash.Parent = overlay
			local tw = TweenService:Create(flash, TweenInfo.new(0.65), { BackgroundTransparency = 1 })
			tw:Play()
			tw.Completed:Connect(function()
				flash:Destroy()
			end)
		end

		-- Informações de Raridade, recompensa de repetido (Coins + Diamantes) e Pity bem limpas lá embaixo na tela!
		local coinsAwarded = tonumber(result.CoinsAwarded) or 0
		local diamondsAwarded = tonumber(result.DiamondsAwarded) or 0
		local rewardParts: { string } = {}
		if coinsAwarded > 0 then table.insert(rewardParts, string.format("+%d Coins", coinsAwarded)) end
		if diamondsAwarded > 0 then table.insert(rewardParts, string.format("+◆%d Diamantes", diamondsAwarded)) end
		local rewardText = if #rewardParts > 0
			then table.concat(rewardParts, "  ")
			elseif isFragment then string.format(
				"Fragmento %d/%d",
				tonumber(result.FragmentCount) or 1,
				tonumber(result.FragmentsRequired) or 5
			)
			else "Item Novo!"
		local batchTag = if rollCount > 1 then ("  •  ×" .. tostring(rollCount) .. " Giros") else ""
		bottomInfo.Text = string.format(
			"[%s • 1/%d]  •  %s%s  •  Pity %d/%d",
			winLabel,
			winDenom,
			rewardText,
			batchTag,
			pityNow,
			pityMax
		)
		bottomInfo.TextColor3 = Color3.fromRGB(238, 242, 250)
		-- Atualiza o mini card do canto superior direito com o item vencedor
		miniThumb.Image = "rbxthumb://type=Asset&id=" .. tostring(tonumber(result.AssetId) or 0) .. "&w=150&h=150"
		miniThumbStroke.Color = winColor
		miniStroke.Color = winColor
		miniItemName.Text = tostring(result.DisplayName)
		miniRarityLbl.Text = string.format("%s • 1/%d", winLabel, winDenom)
		miniRarityLbl.TextColor3 = winColor
		miniSubLbl.Text = if #rewardParts > 0
			then table.concat(rewardParts, "  ")
			elseif isFragment then rewardText
			else "✨ Item Novo!"
		miniSubLbl.TextColor3 = if diamondsAwarded > 0
			then Color3.fromRGB(108, 228, 255)
			elseif coinsAwarded > 0 then UITheme.Colors.Gold
			else UITheme.Colors.EquippedGreen

		if autoOptions and not autoStopped then
			hintLbl.Text = "Auto Roll ("
				.. EconomyConfig.Machines[machineId].DisplayName
				.. ") • Próximo giro em instantes..."
			local autoDelay = if isHighTier
				then math.max(autoOptions.AutoCloseDelay, 2.2)
				else autoOptions.AutoCloseDelay
			task.delay(autoDelay, function()
				if not finished and not autoStopped then closeOverlay() end
			end)
		else
			hintLbl.Text = if isTouchOnly
				then "Toque em qualquer lugar para continuar"
				else "Clique em qualquer lugar ou pressione [Space] para continuar"
			-- Se estiver minimizado em giro manual, fecha sozinho após exibir o resultado
			if isMinimized then
				task.delay(2.0, function()
					if not finished and isMinimized then closeOverlay() end
				end)
			end
		end
	end

	overlay.MouseButton1Click:Connect(function()
		if revealed then closeOverlay() end
	end)
	inputConn = UserInputService.InputBegan:Connect(function(input: InputObject, gp: boolean)
		if not revealed then return end
		if input.KeyCode == Enum.KeyCode.Escape then
			closeOverlay()
			return
		end
		if gp then return end
		if
			input.KeyCode == Enum.KeyCode.Space
			or input.KeyCode == Enum.KeyCode.Return
			or input.KeyCode == Enum.KeyCode.Q
			or input.KeyCode == Enum.KeyCode.Backspace
		then
			closeOverlay()
		end
	end)

	renderConn = RunService.RenderStepped:Connect(function(dt: number)
		if revealed then return end
		elapsed += dt
		local t = math.clamp(elapsed / spinDuration, 0, 1)
		local curX = startX + (targetX - startX) * (1 - math.pow(1 - t, 4.4))
		strip.Position = UDim2.fromOffset(math.floor(curX), stagePadY)

		local slot = math.floor(((vpWidth * 0.5) - curX) / StripBuilder.CARD_STEP) + 1
		if slot ~= lastSlot then
			lastSlot = slot
			local nowClk = os.clock()
			if nowClk - lastTickSoundTime >= 0.05 then
				lastTickSoundTime = nowClk
				local softPitch = 1.12 + t * 0.24
				local volScale = if isMinimized then 0.5 else 1.0
				SoundManager.PlayUISound("RollTick", softPitch, volScale)
			end
			-- Espelha o item passando no mini spinner do canto superior direito
			local slotCard = allCards[math.clamp(slot, 1, #allCards)]
			if slotCard then
				local img = slotCard:FindFirstChildWhichIsA("ImageLabel", true)
				if img then miniThumb.Image = img.Image end
				local nameLbl = slotCard:FindFirstChild("ItemName", true)
				if nameLbl and nameLbl:IsA("TextLabel") then miniItemName.Text = nameLbl.Text end
				local rarLbl = slotCard:FindFirstChild("ItemRarity", true)
				if rarLbl and rarLbl:IsA("TextLabel") then
					miniRarityLbl.Text = rarLbl.Text
					miniRarityLbl.TextColor3 = rarLbl.TextColor3
					miniThumbStroke.Color = rarLbl.TextColor3
				end
			end
		end
		if t >= 1 then
			if renderConn then renderConn:Disconnect() end
			triggerReveal()
		end
	end)
end

return RollAnimator
