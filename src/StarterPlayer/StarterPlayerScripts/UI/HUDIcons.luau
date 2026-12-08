--!strict
-- HUDIcons.luau
-- Ícones PNG cartoon oficiais (Free Icon Pack v3.1 Outline 256px) enviados para o Roblox Asset Server,
-- renderizados em ImageLabel limpa sem caixas ao fundo.

local HUDIcons = {}

HUDIcons.Assets = {
	Coin = "rbxassetid://79683053277184",
	Die = "rbxassetid://80256855422708",
	Backpack = "rbxassetid://140557089547752",
	Skins = "rbxassetid://86040770752762",
	Shop = "rbxassetid://84497761279478",
	Potion = "rbxassetid://101685416755015",
	Book = "rbxassetid://79080066401295",
	Sword = "rbxassetid://111660597562816",
	Portal = "rbxassetid://129019161684667",
	Clover = "rbxassetid://130326657625178",
	Swap = "rbxassetid://100916799296655",
	SkillTree = "rbxassetid://87555680044956",
	Forge = "rbxassetid://105914056917476",
	-- Sunburst radial oficial enviado ao Roblox + ícones 2D novos do usuário
	Sunburst = "rbxassetid://122354674820472",
	Diamond = "rbxassetid://140732427806835",
	Speed = "",
}

local function makeIcon(parent: Instance, imageId: string, size: UDim2?): ImageLabel
	local img = Instance.new("ImageLabel")
	img.Name = "CartoonIcon"
	img.Size = size or UDim2.fromScale(0.92, 0.92)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.BackgroundTransparency = 1
	img.Image = imageId
	img.ScaleType = Enum.ScaleType.Fit
	img.ZIndex = 3
	img.Parent = parent
	return img
end

function HUDIcons.Coin(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Coin, UDim2.fromScale(0.96, 0.96))
end

function HUDIcons.Die(parent: Instance, sizePx: number): ImageLabel
	local px = math.max(28, math.floor(sizePx * 1.18))
	return makeIcon(parent, HUDIcons.Assets.Die, UDim2.fromOffset(px, px))
end

function HUDIcons.Backpack(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Backpack)
end

function HUDIcons.Skins(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Skins)
end

function HUDIcons.Shop(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Shop)
end

function HUDIcons.Book(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Book)
end

function HUDIcons.Sword(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Sword)
end

function HUDIcons.Portal(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Portal)
end

function HUDIcons.Clover(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Clover)
end

function HUDIcons.Potion(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Potion)
end

function HUDIcons.Swap(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Swap, UDim2.fromScale(1, 1))
end

local function makeBadgeIcon(
	parent: Instance,
	symbol: string,
	bgCol: Color3,
	borderCol: Color3,
	textCol: Color3,
	rot: number?,
	textSize: number?
): Frame
	local box = Instance.new("Frame")
	box.Size = UDim2.fromScale(0.72, 0.72)
	box.Position = UDim2.fromScale(0.5, 0.5)
	box.AnchorPoint = Vector2.new(0.5, 0.5)
	box.Rotation = rot or 0
	box.BackgroundColor3 = bgCol
	box.BorderSizePixel = 0
	box.ZIndex = 3
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.24, 0)
	c.Parent = box
	local st = Instance.new("UIStroke")
	st.Color = Color3.fromRGB(16, 18, 26)
	st.Thickness = 2.6
	st.Parent = box
	local inner = Instance.new("UIStroke")
	inner.Color = borderCol
	inner.Thickness = 1.2
	inner.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
	inner.Parent = box

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.Rotation = -(rot or 0)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.Text = symbol
	lbl.TextColor3 = textCol
	lbl.TextSize = textSize or 20
	lbl.ZIndex = 4
	local tSt = Instance.new("UIStroke")
	tSt.Color = Color3.fromRGB(16, 18, 26)
	tSt.Thickness = 2.0
	tSt.Parent = lbl
	lbl.Parent = box

	box.Parent = parent
	return box
end

function HUDIcons.Diamond(parent: Instance): GuiObject
	if #HUDIcons.Assets.Diamond > 0 then
		return makeIcon(parent, HUDIcons.Assets.Diamond, UDim2.fromScale(0.96, 0.96))
	end
	return makeBadgeIcon(
		parent,
		"◆",
		Color3.fromRGB(48, 198, 255),
		Color3.fromRGB(190, 246, 255),
		Color3.fromRGB(240, 252, 255),
		45
	)
end

function HUDIcons.Speed(parent: Instance): GuiObject
	if #HUDIcons.Assets.Speed > 0 then return makeIcon(parent, HUDIcons.Assets.Speed, UDim2.fromScale(0.96, 0.96)) end
	return makeBadgeIcon(
		parent,
		">>",
		Color3.fromRGB(48, 158, 255),
		Color3.fromRGB(180, 232, 255),
		Color3.fromRGB(245, 252, 255),
		0,
		12
	)
end

function HUDIcons.SkillTree(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.SkillTree, UDim2.fromScale(0.96, 0.96))
end

function HUDIcons.Forge(parent: Instance): ImageLabel
	return makeIcon(parent, HUDIcons.Assets.Forge, UDim2.fromScale(0.96, 0.96))
end

return HUDIcons
