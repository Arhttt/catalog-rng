--!strict
-- CardFactory.luau
-- Cards de item no estilo Dark Obsidian minimalista (cantos retos 2px, borda fina 1.4px,
-- destaque branco/esmeralda quando equipado e vinheta suave da raridade).

local UITheme = require(script.Parent.UITheme)
local ViewportPreview = require(script.Parent.ViewportPreview)
local PotionModels3D = require(script.Parent.PotionModels3D)

export type ItemCardProps = {
	Parent: Instance,
	Name: string,
	Title: string,
	Subtitle: string,
	SubtitleColor: Color3,
	GlowColor: Color3?,
	AssetId: number?,
	PreviewKind: ("Crate" | "Potion")?,
	PotionId: string?,
	Locked: boolean?,
	Equipped: boolean?,
	EquippedText: string?,
	CountBadge: string?,
	Starred: boolean?,
	OnClick: (() -> ())?,
}

local CardFactory = {}

function CardFactory.CreateItemCard(props: ItemCardProps): TextButton
	local card = Instance.new("TextButton")
	card.Name = props.Name
	card.Text = ""
	card.AutoButtonColor = false
	card.BackgroundColor3 = UITheme.Colors.CardBg
	card.BorderSizePixel = 0
	card.ClipsDescendants = true
	UITheme.Corner(card, 10)

	local isEquipped = props.Equipped == true
	local borderColor = if isEquipped then UITheme.Colors.EquippedGreen else (props.GlowColor or UITheme.Colors.Border)
	local stroke = UITheme.Stroke(card, borderColor, if isEquipped then 3.2 else 2.2)

	-- Faixa no topo na cor da raridade
	if props.GlowColor or isEquipped then
		local topBar = Instance.new("Frame")
		topBar.Size = UDim2.new(1, 0, 0, 4)
		topBar.BackgroundColor3 = if isEquipped then UITheme.Colors.EquippedGreen else props.GlowColor :: Color3
		topBar.BorderSizePixel = 0
		topBar.ZIndex = 5
		topBar.Parent = card
	end

	local glowColor = if isEquipped then UITheme.Colors.EquippedGreen else props.GlowColor
	if glowColor then UITheme.ApplySoftGlow(card, glowColor, if isEquipped then 0.80 else 0.86) end

	-- Estrela superior esquerda
	local star = Instance.new("TextLabel")
	star.Size = UDim2.fromOffset(20, 20)
	star.Position = UDim2.fromOffset(7, 6)
	star.BackgroundTransparency = 1
	star.Font = Enum.Font.GothamBold
	star.Text = if props.Starred then "★" else "☆"
	star.TextColor3 = if props.Starred then UITheme.Colors.WarmGold else UITheme.Colors.TextMuted
	star.TextSize = 14
	star.ZIndex = 5
	star.Parent = card

	if isEquipped then
		local eq = Instance.new("TextLabel")
		eq.Size = UDim2.new(0.68, 0, 0, 18)
		eq.Position = UDim2.new(1, -8, 0, 7)
		eq.AnchorPoint = Vector2.new(1, 0)
		eq.BackgroundTransparency = 1
		eq.Font = Enum.Font.GothamBold
		eq.Text = (props.EquippedText or "Equipada") .. " ✓"
		eq.TextColor3 = UITheme.Colors.EquippedGreen
		eq.TextSize = 11
		eq.TextTruncate = Enum.TextTruncate.AtEnd
		eq.TextXAlignment = Enum.TextXAlignment.Right
		eq.ZIndex = 5
		eq.Parent = card
	elseif props.CountBadge then
		local cnt = Instance.new("TextLabel")
		cnt.Size = UDim2.fromOffset(50, 18)
		cnt.Position = UDim2.new(1, -8, 0, 7)
		cnt.AnchorPoint = Vector2.new(1, 0)
		cnt.BackgroundTransparency = 1
		cnt.Font = Enum.Font.GothamMedium
		cnt.Text = props.CountBadge
		cnt.TextColor3 = UITheme.Colors.TextSecondary
		cnt.TextSize = 11
		cnt.TextXAlignment = Enum.TextXAlignment.Right
		cnt.ZIndex = 5
		cnt.Parent = card
	end

	if props.AssetId then
		ViewportPreview.CreateAssetThumbnail(card, props.AssetId, props.Locked)
	elseif props.PotionId then
		PotionModels3D.Create(card, props.PotionId, false)
	elseif props.PreviewKind then
		ViewportPreview.Create3DIcon(card, props.PreviewKind, props.GlowColor or UITheme.Colors.WarmGold)
	end

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, -16, 0, 20)
	title.Position = UDim2.new(0, 8, 1, -38)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.GothamBold
	title.Text = props.Title
	title.TextColor3 = if props.Locked then UITheme.Colors.TextMuted else UITheme.Colors.TextPrimary
	title.TextSize = 13
	title.TextTruncate = Enum.TextTruncate.AtEnd
	title.TextXAlignment = Enum.TextXAlignment.Center
	title.ZIndex = 5
	title.Parent = card

	local sub = Instance.new("TextLabel")
	sub.Size = UDim2.new(1, -16, 0, 16)
	sub.Position = UDim2.new(0, 8, 1, -19)
	sub.BackgroundTransparency = 1
	sub.Font = Enum.Font.GothamMedium
	sub.Text = props.Subtitle
	sub.TextColor3 = props.SubtitleColor
	sub.TextSize = 11
	sub.TextTruncate = Enum.TextTruncate.AtEnd
	sub.TextXAlignment = Enum.TextXAlignment.Center
	sub.ZIndex = 5
	sub.Parent = card

	if props.OnClick then
		card.MouseButton1Click:Connect(props.OnClick)
		UITheme.HoverScale(card, stroke, borderColor, UITheme.Colors.BorderActive)
	end

	card.Parent = props.Parent
	return card
end

return CardFactory
