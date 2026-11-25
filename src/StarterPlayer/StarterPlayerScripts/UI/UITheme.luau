--!strict
-- UITheme.luau
-- Tema Dark Obsidian Minimalista (bordas finas retas 1.5px, cards verticais escuros,
-- tipografia limpa branca/dourada e rodapé com teclas em pílula branca: Esc / X / E).

local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local UITheme = {}

UITheme.Colors = {
	Backdrop = Color3.fromRGB(9, 10, 13),
	WindowBg = Color3.fromRGB(14, 15, 18),
	PanelBg = Color3.fromRGB(12, 13, 16),
	CardBg = Color3.fromRGB(16, 17, 21),
	CardHover = Color3.fromRGB(22, 24, 30),
	InputBg = Color3.fromRGB(20, 21, 26),

	Border = Color3.fromRGB(56, 59, 68),
	BorderSoft = Color3.fromRGB(38, 40, 48),
	BorderActive = Color3.fromRGB(242, 244, 248),

	WarmGold = Color3.fromRGB(218, 194, 136),
	Gold = Color3.fromRGB(245, 202, 86),
	EquippedGreen = Color3.fromRGB(96, 224, 136),
	MoneyGreen = Color3.fromRGB(108, 228, 148),
	DangerRed = Color3.fromRGB(228, 78, 92),

	-- Aliases para compatibilidade com módulos utilitários
	PurpleStart = Color3.fromRGB(238, 240, 246),
	PurpleEnd = Color3.fromRGB(205, 210, 222),
	CtaStart = Color3.fromRGB(240, 242, 248),
	CtaEnd = Color3.fromRGB(215, 220, 232),

	TextPrimary = Color3.fromRGB(242, 244, 248),
	TextSecondary = Color3.fromRGB(164, 169, 180),
	TextMuted = Color3.fromRGB(118, 123, 134),
	TextDark = Color3.fromRGB(14, 15, 19),
}

export type ShowcaseCardProps = {
	Parent: Instance,
	Name: string,
	TopTitle: string,
	Subtitle: string,
	SubtitleColor: Color3?,
	LowerTitle: string,
	Description: string,
	BottomCaption: string?,
	LinkText: string?,
	OnLinkClick: (() -> ())?,
	AccentColor: Color3?,
	Selected: boolean?,
	LayoutOrder: number?,
	OnSelect: (() -> ())?,
}

function UITheme.Corner(parent: Instance, radius: number?)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius or 8)
	c.Parent = parent
end

function UITheme.Stroke(parent: Instance, color: Color3?, thickness: number?, transparency: number?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = color or UITheme.Colors.Border
	s.Thickness = thickness or 1.4
	s.Transparency = transparency or 0
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = parent
	return s
end

function UITheme.Padding(parent: Instance, pad: number)
	local p = Instance.new("UIPadding")
	p.PaddingTop, p.PaddingBottom = UDim.new(0, pad), UDim.new(0, pad)
	p.PaddingLeft, p.PaddingRight = UDim.new(0, pad), UDim.new(0, pad)
	p.Parent = parent
end

function UITheme.ApplyGradient(parent: Instance, c0: Color3, c1: Color3, rotation: number?): UIGradient
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new(c0, c1)
	g.Rotation = rotation or 0
	g.Parent = parent
	return g
end

function UITheme.ApplySoftGlow(parent: Instance, glowColor: Color3, maxOpacity: number?): Frame
	local glow = Instance.new("Frame")
	glow.Name = "VignetteGlow"
	glow.Size = UDim2.fromScale(1, 1)
	glow.BackgroundColor3 = glowColor
	glow.BorderSizePixel = 0
	glow.ZIndex = 1

	local op = maxOpacity or 0.78
	local grad = Instance.new("UIGradient")
	grad.Rotation = 90
	grad.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.96),
		NumberSequenceKeypoint.new(0.45, op),
		NumberSequenceKeypoint.new(1, 0.96),
	})
	grad.Parent = glow
	glow.Parent = parent
	return glow
end

function UITheme.SetMenuBlur(enabled: boolean)
	local existingBlur = Lighting:FindFirstChild("CatalogRNG_MenuBlur")
	local blur: BlurEffect
	if existingBlur and existingBlur:IsA("BlurEffect") then
		blur = existingBlur
	else
		local created = Instance.new("BlurEffect")
		created.Name = "CatalogRNG_MenuBlur"
		created.Size = 0
		created.Parent = Lighting
		blur = created
	end
	TweenService:Create(blur, TweenInfo.new(0.22), {
		Size = if enabled then 9 else 0,
	}):Play()
end

function UITheme.HoverScale(button: GuiObject, stroke: UIStroke?, idleColor: Color3, hoverColor: Color3)
	button.MouseEnter:Connect(function()
		if stroke then TweenService:Create(stroke, TweenInfo.new(0.14), { Color = hoverColor }):Play() end
	end)
	button.MouseLeave:Connect(function()
		if stroke then TweenService:Create(stroke, TweenInfo.new(0.14), { Color = idleColor }):Play() end
	end)
end

-- Tecla branca em formato pílula + rótulo branco ao lado (Ex: [Esc] Voltar   [X] Deletar   [E] Carregar)
function UITheme.CreateKeycapAction(parent: Instance, keyText: string, labelText: string, onClick: () -> ()): TextButton
	local wrap = Instance.new("TextButton")
	wrap.Name = "Key_" .. keyText
	wrap.Size = UDim2.fromOffset(0, 32)
	wrap.AutomaticSize = Enum.AutomaticSize.X
	wrap.BackgroundTransparency = 1
	wrap.Text = ""
	wrap.AutoButtonColor = false
	wrap.MouseButton1Click:Connect(onClick)
	wrap.Parent = parent

	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.Padding = UDim.new(0, 8)
	layout.Parent = wrap

	local pill = Instance.new("TextLabel")
	pill.LayoutOrder = 1
	pill.Size = UDim2.fromOffset(math.max(26, #keyText * 10 + 14), 24)
	pill.BackgroundColor3 = UITheme.Colors.TextPrimary
	pill.Font = Enum.Font.GothamBold
	pill.Text = keyText
	pill.TextColor3 = UITheme.Colors.TextDark
	pill.TextSize = 13
	pill.BorderSizePixel = 0
	UITheme.Corner(pill, 12)
	pill.Parent = wrap

	local lbl = Instance.new("TextLabel")
	lbl.LayoutOrder = 2
	lbl.Size = UDim2.fromOffset(0, 24)
	lbl.AutomaticSize = Enum.AutomaticSize.X
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.GothamMedium
	lbl.Text = labelText
	lbl.TextColor3 = UITheme.Colors.TextPrimary
	lbl.TextSize = 14
	lbl.TextXAlignment = Enum.TextXAlignment.Left
	lbl.Parent = wrap

	return wrap
end

-- Card Vertical Showcase (exatamente igual aos 3 cards da imagem de referência!)
function UITheme.CreateShowcaseCard(props: ShowcaseCardProps): (TextButton, Frame)
	local card = Instance.new("TextButton")
	card.Name = props.Name
	card.LayoutOrder = props.LayoutOrder or 1
	card.Text = ""
	card.AutoButtonColor = false
	card.BackgroundColor3 = UITheme.Colors.CardBg
	card.BackgroundTransparency = 0.04
	card.BorderSizePixel = 0
	card.ClipsDescendants = true
	UITheme.Corner(card, 12)

	local isSelected = props.Selected == true
	local idleBorder = if isSelected then UITheme.Colors.BorderActive else UITheme.Colors.Border
	local stroke = UITheme.Stroke(card, idleBorder, if isSelected then 2.0 else 1.4)

	-- Área visual central com vinheta suave (onde entra o Viewport 3D / Avatar / Caixa)
	local artArea = Instance.new("Frame")
	artArea.Name = "ArtArea"
	artArea.Size = UDim2.fromScale(1, 0.54)
	artArea.Position = UDim2.fromScale(0, 0.14)
	artArea.BackgroundColor3 = props.AccentColor or Color3.fromRGB(36, 40, 52)
	artArea.BackgroundTransparency = 0.72
	artArea.BorderSizePixel = 0
	artArea.ZIndex = 1
	artArea.Parent = card

	local fadeTop = Instance.new("Frame")
	fadeTop.Size = UDim2.fromScale(1, 1)
	fadeTop.BackgroundColor3 = UITheme.Colors.CardBg
	fadeTop.BorderSizePixel = 0
	fadeTop.ZIndex = 4
	local fg = Instance.new("UIGradient")
	fg.Rotation = 90
	fg.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.22, 0.85),
		NumberSequenceKeypoint.new(0.74, 0.85),
		NumberSequenceKeypoint.new(1, 0),
	})
	fg.Parent = fadeTop
	fadeTop.Parent = artArea

	-- Cabeçalho superior (Título + Subtítulo dourado/colorido)
	local topTitle = Instance.new("TextLabel")
	topTitle.Size = UDim2.new(1, -20, 0, 28)
	topTitle.Position = UDim2.fromOffset(10, 14)
	topTitle.BackgroundTransparency = 1
	topTitle.Font = Enum.Font.GothamBold
	topTitle.Text = props.TopTitle
	topTitle.TextColor3 = UITheme.Colors.TextPrimary
	topTitle.TextSize = 21
	topTitle.TextTruncate = Enum.TextTruncate.AtEnd
	topTitle.ZIndex = 6
	topTitle.Parent = card

	local subLbl = Instance.new("TextLabel")
	subLbl.Size = UDim2.new(1, -20, 0, 18)
	subLbl.Position = UDim2.fromOffset(10, 44)
	subLbl.BackgroundTransparency = 1
	subLbl.Font = Enum.Font.GothamMedium
	subLbl.Text = props.Subtitle
	subLbl.TextColor3 = props.SubtitleColor or UITheme.Colors.WarmGold
	subLbl.TextSize = 13
	subLbl.ZIndex = 6
	subLbl.Parent = card

	-- Título secundário e descrição (parte inferior, igual "Broken Oath" / "New Beginnings")
	local lowerTitle = Instance.new("TextLabel")
	lowerTitle.Size = UDim2.new(1, -24, 0, 24)
	lowerTitle.Position = UDim2.new(0, 12, 0.62, 0)
	lowerTitle.BackgroundTransparency = 1
	lowerTitle.Font = Enum.Font.GothamBold
	lowerTitle.Text = props.LowerTitle
	lowerTitle.TextColor3 = UITheme.Colors.TextPrimary
	lowerTitle.TextSize = 16
	lowerTitle.ZIndex = 6
	lowerTitle.Parent = card

	local desc = Instance.new("TextLabel")
	desc.Size = UDim2.new(1, -28, 0, 58)
	desc.Position = UDim2.new(0, 14, 0.68, 4)
	desc.BackgroundTransparency = 1
	desc.Font = Enum.Font.Gotham
	desc.Text = props.Description
	desc.TextColor3 = UITheme.Colors.TextSecondary
	desc.TextSize = 12
	desc.TextWrapped = true
	desc.TextYAlignment = Enum.TextYAlignment.Top
	desc.ZIndex = 6
	desc.Parent = card

	-- Rodapé interno do card ("Modifiers:" ou link sublinhado "Ver Chances")
	if props.BottomCaption then
		local cap = Instance.new("TextLabel")
		cap.Size = UDim2.new(1, -20, 0, 18)
		cap.Position = UDim2.new(0, 10, 1, -48)
		cap.BackgroundTransparency = 1
		cap.Font = Enum.Font.GothamMedium
		cap.Text = props.BottomCaption
		cap.TextColor3 = UITheme.Colors.TextMuted
		cap.TextSize = 12
		cap.ZIndex = 6
		cap.Parent = card
	end

	if props.LinkText and props.OnLinkClick then
		local linkBtn = Instance.new("TextButton")
		linkBtn.Size = UDim2.fromOffset(140, 24)
		linkBtn.Position = UDim2.new(0.5, 0, 1, -28)
		linkBtn.AnchorPoint = Vector2.new(0.5, 0)
		linkBtn.BackgroundTransparency = 1
		linkBtn.Font = Enum.Font.GothamMedium
		linkBtn.Text = props.LinkText
		linkBtn.TextColor3 = UITheme.Colors.TextPrimary
		linkBtn.TextSize = 13
		linkBtn.ZIndex = 8
		linkBtn.MouseButton1Click:Connect(props.OnLinkClick)
		linkBtn.Parent = card

		local underline = Instance.new("Frame")
		underline.Size = UDim2.new(0.75, 0, 0, 1)
		underline.Position = UDim2.new(0.5, 0, 1, -2)
		underline.AnchorPoint = Vector2.new(0.5, 0)
		underline.BackgroundColor3 = UITheme.Colors.TextSecondary
		underline.BorderSizePixel = 0
		underline.ZIndex = 8
		underline.Parent = linkBtn
	end

	if props.OnSelect then
		card.MouseButton1Click:Connect(props.OnSelect)
		UITheme.HoverScale(card, stroke, idleBorder, UITheme.Colors.BorderActive)
	end

	card.Parent = props.Parent
	return card, artArea
end

return UITheme
