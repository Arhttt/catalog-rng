--!strict
-- SkillTreeView.luau
-- Skill Tree em Colmeia Hexagonal (Hex Grid) inspirada em árvores de RPG/Idle:
-- • Hexágonos regulares pointy-top com borda branca nítida e preenchimento colorido por ramo
-- • 3 ramos conectados ao Núcleo RNG central: Sorte Permanente (Verde), Velocidade de Giro (Azul) e Multi-Giro (Roxo/Magenta)
-- • Clique direto no próximo hexágono disponível para evoluir com Diamantes + painel de detalhes ao passar o mouse.

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local SkillTreeConfig = require(Config:WaitForChild("SkillTreeConfig"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local HUDIcons = require(UIFolder:WaitForChild("HUDIcons"))
local ViewHelpers = require(script.Parent.ViewHelpers)
local RollController = require(UIFolder.Parent:WaitForChild("Controllers"):WaitForChild("RollController"))

local SkillTreeView = {}

type HexTheme = {
	Top: Color3,
	Bottom: Color3,
	Border: Color3,
	Glow: Color3,
}

local BRANCH_THEMES: { [string]: HexTheme } = {
	Luck = {
		Top = Color3.fromRGB(58, 208, 96),
		Bottom = Color3.fromRGB(16, 118, 52),
		Border = Color3.fromRGB(244, 250, 255),
		Glow = Color3.fromRGB(72, 238, 120),
	},
	RollSpeed = {
		Top = Color3.fromRGB(56, 178, 252),
		Bottom = Color3.fromRGB(18, 92, 178),
		Border = Color3.fromRGB(244, 250, 255),
		Glow = Color3.fromRGB(80, 205, 255),
	},
	MultiRoll = {
		Top = Color3.fromRGB(204, 52, 208),
		Bottom = Color3.fromRGB(116, 18, 134),
		Border = Color3.fromRGB(244, 250, 255),
		Glow = Color3.fromRGB(236, 98, 245),
	},
	Hub = {
		Top = Color3.fromRGB(248, 198, 58),
		Bottom = Color3.fromRGB(164, 102, 18),
		Border = Color3.fromRGB(255, 246, 208),
		Glow = Color3.fromRGB(255, 214, 96),
	},
	Locked = {
		Top = Color3.fromRGB(36, 40, 52),
		Bottom = Color3.fromRGB(20, 22, 30),
		Border = Color3.fromRGB(88, 96, 116),
		Glow = Color3.fromRGB(64, 70, 88),
	},
	GamePass = {
		Top = Color3.fromRGB(54, 46, 26),
		Bottom = Color3.fromRGB(26, 22, 14),
		Border = Color3.fromRGB(238, 192, 72),
		Glow = Color3.fromRGB(245, 202, 86),
	},
}

-- Coordenadas axiais (q, r) em grade hexagonal pointy-top encadeadas ao redor do centro (0, 0)
local BRANCH_COORDS: { [string]: { { number } } } = {
	Luck = {
		{ -1, 0 },
		{ -1, -1 },
		{ -2, 0 },
		{ -2, -1 },
		{ -3, 0 },
	},
	RollSpeed = {
		{ 1, 0 },
		{ 2, -1 },
		{ 2, 0 },
		{ 3, -1 },
		{ 3, 0 },
	},
	MultiRoll = {
		{ 0, 1 },
		{ -1, 1 },
		{ -1, 2 },
		{ 0, 2 },
	},
}

local SQRT3 = math.sqrt(3)
local TWEEN_HOVER = TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local function addOutline(lbl: TextLabel, thickness: number?)
	local st = Instance.new("UIStroke")
	st.Color = Color3.fromRGB(10, 12, 18)
	st.Thickness = thickness or 2.2
	st.LineJoinMode = Enum.LineJoinMode.Round
	st.Parent = lbl
end

-- Constrói um hexágono regular pointy-top perfeito usando 3 retângulos a 0°, 60° e -60°
local function buildHexShape(parent: Instance, radius: number, borderPx: number, theme: HexTheme, dimmed: boolean)
	local outerW = math.ceil(SQRT3 * radius)
	local outerH = math.ceil(radius)
	local innerR = math.max(10, radius - borderPx)
	local innerW = math.ceil(SQRT3 * innerR)
	local innerH = math.ceil(innerR)

	local borderCol = theme.Border
	for _, rot in ipairs({ 0, 60, -60 }) do
		local b = Instance.new("Frame")
		b.Size = UDim2.fromOffset(outerW, outerH)
		b.Position = UDim2.fromScale(0.5, 0.5)
		b.AnchorPoint = Vector2.new(0.5, 0.5)
		b.Rotation = rot
		b.BackgroundColor3 = borderCol
		b.BackgroundTransparency = if dimmed then 0.35 else 0
		b.BorderSizePixel = 0
		b.ZIndex = 2
		b.Parent = parent
	end

	for _, rot in ipairs({ 0, 60, -60 }) do
		local f = Instance.new("Frame")
		f.Size = UDim2.fromOffset(innerW, innerH)
		f.Position = UDim2.fromScale(0.5, 0.5)
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Rotation = rot
		f.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
		f.BackgroundTransparency = if dimmed then 0.2 else 0
		f.BorderSizePixel = 0
		f.ZIndex = 3

		local grad = Instance.new("UIGradient")
		grad.Color = ColorSequence.new(theme.Top, theme.Bottom)
		grad.Rotation = 90 - rot
		grad.Parent = f

		f.Parent = parent
	end
end

local function drawBranchIcon(parent: Instance, branchId: string)
	if branchId == "Luck" then
		HUDIcons.Clover(parent)
	elseif branchId == "RollSpeed" then
		HUDIcons.Die(parent, 32)
	elseif branchId == "MultiRoll" then
		HUDIcons.Swap(parent)
	else
		HUDIcons.Diamond(parent)
	end
end

function SkillTreeView.Render(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	local inv = ctx.GetInventory()
	if not inv then return end

	local diamonds = math.floor(inv.Diamonds or 0)
	local skills = inv.SkillTree or {}
	local compact = ctx.IsCompactLayout()

	ctx.SetHeaderTitle(
		if compact
			then "Árvore de Habilidades"
			else ("Árvore de Habilidades  •  ◆ " .. tostring(diamonds) .. " Diamantes")
	)
	ctx.SetFooterActions({
		{
			Key = "E",
			Label = "Ir para Caixas",
			Callback = function()
				if ctx.OpenTab then ctx.OpenTab("Roll") end
			end,
		},
	})

	-- Fundo escuro profundo estilo constelação / colmeia (igual à referência)
	local stage = Instance.new("Frame")
	stage.Name = "HexTreeStage"
	stage.Size = UDim2.fromScale(1, 1)
	stage.BackgroundColor3 = Color3.fromRGB(9, 10, 14)
	stage.BorderSizePixel = 0
	stage.ClipsDescendants = true
	UITheme.Corner(stage, 12)
	UITheme.Stroke(stage, Color3.fromRGB(40, 46, 62), 1.3)
	stage.Parent = container

	-- Brilho radial suave atrás do centro da árvore
	for i = 1, 5 do
		local d = 160 + i * 95
		local halo = Instance.new("Frame")
		halo.Size = UDim2.fromOffset(d, d)
		halo.Position = UDim2.fromScale(0.5, 0.44)
		halo.AnchorPoint = Vector2.new(0.5, 0.5)
		halo.BackgroundColor3 = Color3.fromRGB(96, 130, 195)
		halo.BackgroundTransparency = 0.94 + i * 0.01
		halo.BorderSizePixel = 0
		halo.ZIndex = 1
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(1, 0)
		c.Parent = halo
		halo.Parent = stage
	end

	-- Legenda compacta dos 3 ramos (no celular fica na coluna direita, fora da colmeia!)
	local sidePanelW = 192
	local legend = Instance.new("Frame")
	legend.Name = "BranchLegend"
	if compact then
		legend.Size = UDim2.fromOffset(sidePanelW, 42)
		legend.Position = UDim2.new(1, -8, 0, 8)
		legend.AnchorPoint = Vector2.new(1, 0)
	else
		legend.Size = UDim2.fromOffset(252, 54)
		legend.Position = UDim2.fromOffset(14, 12)
	end
	legend.BackgroundColor3 = Color3.fromRGB(14, 16, 23)
	legend.BackgroundTransparency = 0.22
	legend.BorderSizePixel = 0
	legend.ZIndex = 15
	UITheme.Corner(legend, 9)
	UITheme.Stroke(legend, Color3.fromRGB(44, 50, 68), 1.1)
	legend.Parent = stage

	local legendLines = {
		{
			Color = BRANCH_THEMES.Luck.Top,
			Text = string.format(
				"● Sorte: +%.1fx (Nv.%d/5)",
				SkillTreeConfig.GetLuckBonus(skills),
				SkillTreeConfig.GetLevel(skills, "Luck")
			),
		},
		{ Color = Color3.fromRGB(170, 178, 198), Text = "🔒 Mais de 1 Giro: Bloqueado" },
	}
	for i, item in ipairs(legendLines) do
		local l = Instance.new("TextLabel")
		l.Size = UDim2.new(1, -14, 0, if compact then 15 else 20)
		l.Position = UDim2.fromOffset(8, (if compact then 5 else 7) + (i - 1) * (if compact then 15 else 20))
		l.BackgroundTransparency = 1
		l.Font = Enum.Font.GothamBold
		l.Text = item.Text
		l.TextColor3 = item.Color
		l.TextSize = if compact then 10 else 11
		l.TextTruncate = Enum.TextTruncate.AtEnd
		l.TextXAlignment = Enum.TextXAlignment.Left
		l.ZIndex = 16
		l.Parent = legend
	end

	-- Cartão de detalhes interativo (no celular fica na coluna direita logo abaixo da legenda, sem cobrir hexágonos)
	local infoCard = Instance.new("Frame")
	infoCard.Name = "HexDetailCard"
	if compact then
		infoCard.Size = UDim2.new(0, sidePanelW, 1, -78)
		infoCard.Position = UDim2.new(1, -8, 0, 70)
		infoCard.AnchorPoint = Vector2.new(1, 0)
	else
		infoCard.Size = UDim2.fromOffset(284, 96)
		infoCard.Position = UDim2.new(1, -14, 1, -12)
		infoCard.AnchorPoint = Vector2.new(1, 1)
	end
	infoCard.BackgroundColor3 = Color3.fromRGB(14, 17, 25)
	infoCard.BackgroundTransparency = 0.12
	infoCard.BorderSizePixel = 0
	infoCard.ZIndex = 15
	UITheme.Corner(infoCard, 10)
	local infoStroke = UITheme.Stroke(infoCard, Color3.fromRGB(64, 198, 255), 1.3)
	infoCard.Parent = stage

	local infoTitle = Instance.new("TextLabel")
	infoTitle.Size = UDim2.new(1, -16, 0, if compact then 18 else 20)
	infoTitle.Position = UDim2.fromOffset(8, if compact then 7 else 8)
	infoTitle.BackgroundTransparency = 1
	infoTitle.Font = Enum.Font.FredokaOne
	infoTitle.Text = "ÁRVORE HEXAGONAL"
	infoTitle.TextColor3 = Color3.fromRGB(115, 232, 255)
	infoTitle.TextSize = if compact then 12 else 14
	infoTitle.TextXAlignment = Enum.TextXAlignment.Left
	infoTitle.TextTruncate = Enum.TextTruncate.AtEnd
	infoTitle.ZIndex = 16
	infoTitle.Parent = infoCard

	local infoDesc = Instance.new("TextLabel")
	infoDesc.Size = if compact then UDim2.new(1, -16, 1, -50) else UDim2.new(1, -18, 0, 36)
	infoDesc.Position = UDim2.fromOffset(8, if compact then 26 else 30)
	infoDesc.BackgroundTransparency = 1
	infoDesc.Font = Enum.Font.Gotham
	infoDesc.Text = if compact
		then "Toque em um hexágono para ver detalhes ou evoluir com Diamantes."
		else "Clique em um hexágono disponível para evoluir com Diamantes (ganhos em repetidos Épico+)."
	infoDesc.TextColor3 = UITheme.Colors.TextSecondary
	infoDesc.TextSize = if compact then 10 else 11
	infoDesc.TextWrapped = true
	infoDesc.TextTruncate = Enum.TextTruncate.AtEnd
	infoDesc.TextYAlignment = Enum.TextYAlignment.Top
	infoDesc.TextXAlignment = Enum.TextXAlignment.Left
	infoDesc.ZIndex = 16
	infoDesc.Parent = infoCard

	local infoFooter = Instance.new("TextLabel")
	infoFooter.Size = UDim2.new(1, -16, 0, 16)
	infoFooter.Position = UDim2.new(0, 8, 1, if compact then -20 else -24)
	infoFooter.BackgroundTransparency = 1
	infoFooter.Font = Enum.Font.GothamBold
	infoFooter.Text = "Seus Diamantes: ◆ " .. tostring(diamonds)
	infoFooter.TextColor3 = Color3.fromRGB(240, 246, 255)
	infoFooter.TextSize = if compact then 10 else 11
	infoFooter.TextTruncate = Enum.TextTruncate.AtEnd
	infoFooter.TextXAlignment = Enum.TextXAlignment.Left
	infoFooter.ZIndex = 16
	infoFooter.Parent = infoCard

	local function setDetail(title: string, desc: string, footer: string, col: Color3)
		infoTitle.Text = title
		infoTitle.TextColor3 = col
		infoDesc.Text = desc
		infoFooter.Text = footer
		infoStroke.Color = col
	end

	-- Container centralizado da colmeia hexagonal com auto-escala responsiva
	local hexRadius = 54
	local hexGap = 7
	local stepR = hexRadius + hexGap * 0.58

	local hexBoard = Instance.new("Frame")
	hexBoard.Name = "HexBoard"
	hexBoard.Size = UDim2.fromOffset(780, 410)
	hexBoard.Position = if compact then UDim2.new(0.5, -(sidePanelW * 0.5 + 4), 0.5, 0) else UDim2.fromScale(0.5, 0.45)
	hexBoard.AnchorPoint = Vector2.new(0.5, 0.5)
	hexBoard.BackgroundTransparency = 1
	hexBoard.ZIndex = 4
	hexBoard.Parent = stage

	local boardScale = Instance.new("UIScale")
	boardScale.Scale = 1
	boardScale.Parent = hexBoard

	local function updateBoardScale()
		local sz = stage.AbsoluteSize
		if sz.X <= 0 or sz.Y <= 0 then return end
		local availW = if compact then math.max(220, sz.X - sidePanelW - 24) else (sz.X - 24)
		local availH = sz.Y - 16
		local sx = availW / 760
		local sy = availH / 400
		boardScale.Scale = math.clamp(math.min(sx, sy), 0.36, 1.08)
	end
	stage:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateBoardScale)
	task.defer(updateBoardScale)

	local originX = 390
	local originY = 176

	local function axialToPx(q: number, r: number): (number, number)
		local x = originX + stepR * SQRT3 * (q + r * 0.5)
		local y = originY + stepR * 1.5 * r
		return math.floor(x), math.floor(y)
	end

	local function createHexNode(props: {
		Name: string,
		Q: number,
		R: number,
		Theme: HexTheme,
		Dimmed: boolean,
		TopBadge: string,
		TopColor: Color3?,
		Title: string,
		BottomText: string,
		BottomColor: Color3,
		IconBranch: string,
		Clickable: boolean,
		OnHover: () -> (),
		OnClick: (() -> ())?,
	})
		local px, py = axialToPx(props.Q, props.R)
		local outerW = math.ceil(SQRT3 * hexRadius)
		local outerH = math.ceil(2 * hexRadius)

		local btn = Instance.new("TextButton")
		btn.Name = props.Name
		btn.Size = UDim2.fromOffset(outerW, outerH)
		btn.Position = UDim2.fromOffset(px, py)
		btn.AnchorPoint = Vector2.new(0.5, 0.5)
		btn.BackgroundTransparency = 1
		btn.Text = ""
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		btn.ZIndex = 5
		btn.Parent = hexBoard

		local sc = Instance.new("UIScale")
		sc.Scale = 1
		sc.Parent = btn

		buildHexShape(btn, hexRadius, 3.5, props.Theme, props.Dimmed)

		-- Rótulo superior (ex: "✓", "Nv.1", "5/5")
		local topLbl = Instance.new("TextLabel")
		topLbl.Size = UDim2.new(0.76, 0, 0, 16)
		topLbl.Position = UDim2.new(0.5, 0, 0, 11)
		topLbl.AnchorPoint = Vector2.new(0.5, 0)
		topLbl.BackgroundTransparency = 1
		topLbl.Font = Enum.Font.FredokaOne
		topLbl.Text = props.TopBadge
		topLbl.TextColor3 = props.TopColor or Color3.fromRGB(255, 255, 255)
		topLbl.TextSize = 11
		topLbl.ZIndex = 6
		addOutline(topLbl, 2.0)
		topLbl.Parent = btn

		-- Ícone central
		local iconWrap = Instance.new("Frame")
		iconWrap.Size = UDim2.fromOffset(38, 38)
		iconWrap.Position = UDim2.fromScale(0.5, 0.43)
		iconWrap.AnchorPoint = Vector2.new(0.5, 0.5)
		iconWrap.BackgroundTransparency = 1
		iconWrap.ZIndex = 6
		iconWrap.Parent = btn
		drawBranchIcon(iconWrap, props.IconBranch)

		-- Nome da habilidade
		local titleLbl = Instance.new("TextLabel")
		titleLbl.Size = UDim2.new(0.92, 0, 0, 22)
		titleLbl.Position = UDim2.fromScale(0.5, 0.67)
		titleLbl.AnchorPoint = Vector2.new(0.5, 0.5)
		titleLbl.BackgroundTransparency = 1
		titleLbl.Font = Enum.Font.FredokaOne
		titleLbl.Text = props.Title
		titleLbl.TextColor3 = if props.Dimmed then Color3.fromRGB(185, 192, 210) else Color3.fromRGB(255, 255, 255)
		titleLbl.TextSize = 11
		titleLbl.TextWrapped = true
		titleLbl.ZIndex = 6
		addOutline(titleLbl, 2.0)
		titleLbl.Parent = btn

		-- Rodapé (Custo ◆ X ou ATIVO ✓)
		local botLbl = Instance.new("TextLabel")
		botLbl.Size = UDim2.new(0.78, 0, 0, 16)
		botLbl.Position = UDim2.new(0.5, 0, 1, -13)
		botLbl.AnchorPoint = Vector2.new(0.5, 1)
		botLbl.BackgroundTransparency = 1
		botLbl.Font = Enum.Font.FredokaOne
		botLbl.Text = props.BottomText
		botLbl.TextColor3 = props.BottomColor
		botLbl.TextSize = 11
		botLbl.ZIndex = 6
		addOutline(botLbl, 2.0)
		botLbl.Parent = btn

		btn.MouseEnter:Connect(function()
			btn.ZIndex = 12
			TweenService:Create(sc, TWEEN_HOVER, { Scale = if props.Clickable then 1.11 else 1.05 }):Play()
			props.OnHover()
		end)
		btn.MouseLeave:Connect(function()
			btn.ZIndex = 5
			TweenService:Create(sc, TWEEN_HOVER, { Scale = 1.0 }):Play()
		end)
		btn.MouseButton1Click:Connect(function()
			props.OnHover()
			if props.Clickable and props.OnClick then props.OnClick() end
		end)
	end

	-- ── 1. HEXÁGONO CENTRAL (NÚCLEO RNG) ─────────────────────────────────────
	local totalLevels = SkillTreeConfig.GetLevel(skills, "Luck")
	local maxTotalLevels = SkillTreeConfig.GetMaxLevel("Luck")

	createHexNode({
		Name = "Hex_Hub",
		Q = 0,
		R = 0,
		Theme = BRANCH_THEMES.Hub,
		Dimmed = false,
		TopBadge = tostring(totalLevels) .. "/" .. tostring(maxTotalLevels),
		TopColor = Color3.fromRGB(255, 246, 185),
		Title = "Núcleo RNG",
		BottomText = "◆ " .. tostring(diamonds),
		BottomColor = Color3.fromRGB(115, 238, 255),
		IconBranch = "Hub",
		Clickable = false,
		OnHover = function()
			setDetail(
				"NÚCLEO RNG (" .. tostring(totalLevels) .. "/" .. tostring(maxTotalLevels) .. ")",
				string.format("Sorte Extra: +%.1fx  •  1x Giro por rodada", SkillTreeConfig.GetLuckBonus(skills)),
				"Evolua os hexágonos de Sorte com Diamantes!",
				BRANCH_THEMES.Hub.Top
			)
		end,
	})

	-- ── 2. HEXÁGONOS DOS RAMOS ───────────────────────────────────────────────
	local function doUpgrade(branchId: SkillTreeConfig.SkillBranchId)
		local res = RollController.UpgradeSkill(branchId)
		if res.Success then
			ctx.ShowToast(
				"Habilidade evoluída para Nível " .. tostring(res.NewLevel) .. "!",
				UITheme.Colors.EquippedGreen
			)
		else
			ctx.ShowToast(res.Error or "Diamantes insuficientes!", UITheme.Colors.DangerRed)
		end
	end

	for _, branch in ipairs(SkillTreeConfig.Branches) do
		local curLv = SkillTreeConfig.GetLevel(skills, branch.Id)
		local nextTier = SkillTreeConfig.GetNextTier(skills, branch.Id)
		local coords = BRANCH_COORDS[branch.Id] or {}
		local baseTheme = BRANCH_THEMES[branch.Id] or BRANCH_THEMES.Luck
		local isBranchLocked = (branch.Locked == true)
		local isGamePassBranch = (not isBranchLocked) and (branch.GamePassOnly == true)

		for idx, tier in ipairs(branch.Tiers) do
			local qr = coords[idx]
			if not qr then continue end

			local unlocked = (not isBranchLocked) and not isGamePassBranch and (tier.Level <= curLv)
			local isNext = not isBranchLocked
				and not isGamePassBranch
				and (nextTier ~= nil and tier.Level == nextTier.Level)
			local canAfford = isNext and (diamonds >= tier.Cost)
			local isLocked = isBranchLocked or isGamePassBranch or ((not unlocked) and not isNext)

			local hexTheme = if isBranchLocked
				then BRANCH_THEMES.Locked
				elseif isGamePassBranch then BRANCH_THEMES.GamePass
				elseif isLocked then BRANCH_THEMES.Locked
				else baseTheme
			local topBadge = if isBranchLocked
				then "🔒 BLOQ."
				elseif isGamePassBranch then "🔒 PASS"
				elseif unlocked then ("✓ " .. tostring(tier.Level) .. "/" .. tostring(#branch.Tiers))
				else (tostring(tier.Level) .. "/" .. tostring(#branch.Tiers))
			local bottomText = if isBranchLocked
				then "Bloqueado"
				elseif isGamePassBranch then "GAMEPASS"
				elseif unlocked then tier.StatLabel
				elseif isNext then ("◆ " .. tostring(tier.Cost))
				else "Bloq."
			local bottomCol = if isBranchLocked
				then Color3.fromRGB(155, 162, 180)
				elseif isGamePassBranch then UITheme.Colors.Gold
				elseif unlocked then Color3.fromRGB(160, 255, 185)
				elseif canAfford then Color3.fromRGB(125, 240, 255)
				elseif isNext then Color3.fromRGB(255, 130, 138)
				else Color3.fromRGB(155, 162, 180)

			createHexNode({
				Name = "Hex_" .. branch.Id .. "_" .. tostring(tier.Level),
				Q = qr[1],
				R = qr[2],
				Theme = hexTheme,
				Dimmed = isLocked,
				TopBadge = topBadge,
				TopColor = if isBranchLocked
					then Color3.fromRGB(170, 178, 198)
					elseif isGamePassBranch then UITheme.Colors.Gold
					elseif unlocked then Color3.fromRGB(185, 255, 195)
					else Color3.fromRGB(255, 255, 255),
				Title = tier.Name,
				BottomText = bottomText,
				BottomColor = bottomCol,
				IconBranch = branch.Id,
				Clickable = isNext or isGamePassBranch or isBranchLocked,
				OnHover = function()
					if isBranchLocked then
						setDetail(
							"🔒 " .. branch.DisplayName .. " (Bloqueado)",
							tier.Name .. ": " .. tier.Description,
							branch.LockedReason or "Esta habilidade está bloqueada no momento.",
							Color3.fromRGB(170, 178, 198)
						)
						return
					end
					if isGamePassBranch then
						local pName = branch.GamePassName or branch.DisplayName
						setDetail(
							"🔒 " .. pName .. " (Gamepass)",
							tier.Name .. ": " .. tier.Description,
							"Exclusivo de Gamepass — em breve disponível!",
							UITheme.Colors.Gold
						)
						return
					end
					local status = if unlocked
						then "✓ DESBLOQUEADO (" .. tier.StatLabel .. ")"
						elseif canAfford then ("CLIQUE PARA EVOLUIR  •  Custo: ◆ " .. tostring(tier.Cost))
						elseif isNext then ("Faltam ◆ " .. tostring(tier.Cost - diamonds) .. " Diamantes")
						else ("Bloqueado • Desbloqueie o Nv. " .. tostring(tier.Level - 1) .. " primeiro")
					setDetail(
						branch.DisplayName .. " — Nv. " .. tostring(tier.Level),
						tier.Name .. ": " .. tier.Description,
						status,
						baseTheme.Top
					)
				end,
				OnClick = function()
					if isBranchLocked then
						ctx.ShowToast(
							"🔒 " .. (branch.LockedReason or "Mais de 1 giro está bloqueado no momento."),
							UITheme.Colors.Gold
						)
						return
					end
					if isGamePassBranch then
						local passId = branch.GamePassId or 0
						if passId > 0 then
							pcall(function()
								MarketplaceService:PromptGamePassPurchase(Players.LocalPlayer, passId)
							end)
						else
							local pName = branch.GamePassName or branch.DisplayName
							ctx.ShowToast(
								"🔒 " .. pName .. " é exclusivo de Gamepass (em breve)!",
								UITheme.Colors.Gold
							)
						end
						return
					end
					doUpgrade(branch.Id)
				end,
			})
		end
	end
end

return SkillTreeView
