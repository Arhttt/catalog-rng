--!strict
-- AdminPanelUI.luau
-- Interface do Painel de Administração (exclusiva para o dono do jogo):
-- • Botão discreto "ADM" no topo-esquerdo + atalho [F2]
-- • Lista de jogadores online à esquerda + comandos organizados em Moderação, Economia e Movimento à direita
-- • Campo de entrada para valor/motivo/UserId/anúncio + feedback imediato do servidor.

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(script.Parent.UITheme)

export type RunCommandFn = (cmd: string, targetUserId: number?, value: any) -> { Success: boolean, Message: string }

local AdminPanelUI = {}

function AdminPanelUI.Create(playerGui: PlayerGui, runCommand: RunCommandFn)
	local gui = Instance.new("ScreenGui")
	gui.Name = "CatalogRNG_AdminUI"
	gui.ResetOnSpawn = false
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.DisplayOrder = 40
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = playerGui

	-- Botão flutuante discreto "ADM" no canto inferior direito (não atrapalha HUD nem Tab)
	local openBtn = Instance.new("TextButton")
	openBtn.Name = "OpenAdminBtn"
	openBtn.Size = UDim2.fromOffset(74, 34)
	openBtn.Position = UDim2.new(1, -16, 1, -16)
	openBtn.AnchorPoint = Vector2.new(1, 1)
	openBtn.BackgroundColor3 = Color3.fromRGB(28, 24, 18)
	openBtn.Font = Enum.Font.FredokaOne
	openBtn.Text = "ADM"
	openBtn.TextColor3 = UITheme.Colors.Gold
	openBtn.TextSize = 16
	openBtn.AutoButtonColor = false
	openBtn.BorderSizePixel = 0
	UITheme.Corner(openBtn, 10)
	local openStroke = UITheme.Stroke(openBtn, UITheme.Colors.Gold, 2.0)
	UITheme.HoverScale(openBtn, openStroke, UITheme.Colors.Gold, Color3.fromRGB(255, 255, 255))
	openBtn.Parent = gui

	-- Fundo escurecido clicável fora da janela para fechar facilmente no celular/desktop
	local backdrop = Instance.new("TextButton")
	backdrop.Name = "AdminBackdrop"
	backdrop.Size = UDim2.fromScale(1, 1)
	backdrop.BackgroundColor3 = Color3.new(0, 0, 0)
	backdrop.BackgroundTransparency = 0.45
	backdrop.Text = ""
	backdrop.AutoButtonColor = false
	backdrop.BorderSizePixel = 0
	backdrop.Visible = false
	backdrop.ZIndex = 1
	backdrop.Parent = gui

	-- Janela Modal ADM
	local win = Instance.new("Frame")
	win.Name = "AdminWindow"
	win.Size = UDim2.fromOffset(760, 490)
	win.Position = UDim2.fromScale(0.5, 0.5)
	win.AnchorPoint = Vector2.new(0.5, 0.5)
	win.BackgroundColor3 = Color3.fromRGB(13, 15, 21)
	win.BackgroundTransparency = 0.04
	win.BorderSizePixel = 0
	win.Visible = false
	win.ClipsDescendants = true
	win.ZIndex = 2
	UITheme.Corner(win, 14)
	UITheme.Stroke(win, UITheme.Colors.Gold, 1.6)
	win.Parent = gui

	local winScale = Instance.new("UIScale")
	winScale.Scale = 1
	winScale.Parent = win

	local isTouchOnly = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

	-- Cabeçalho
	local header = Instance.new("Frame")
	header.Size = UDim2.new(1, 0, 0, 50)
	header.BackgroundColor3 = Color3.fromRGB(20, 22, 30)
	header.BorderSizePixel = 0
	header.Parent = win

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, -90, 1, 0)
	title.Position = UDim2.fromOffset(18, 0)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.GothamBold
	title.Text = if isTouchOnly then "PAINEL DE ADMINISTRAÇÃO" else "PAINEL DE ADMINISTRAÇÃO  •  [F2]"
	title.TextColor3 = UITheme.Colors.Gold
	title.TextSize = 17
	title.TextXAlignment = Enum.TextXAlignment.Left
	title.Parent = header

	local closeBtn = Instance.new("TextButton")
	closeBtn.Size = UDim2.fromOffset(32, 32)
	closeBtn.Position = UDim2.new(1, -12, 0.5, 0)
	closeBtn.AnchorPoint = Vector2.new(1, 0.5)
	closeBtn.BackgroundColor3 = Color3.fromRGB(36, 40, 54)
	closeBtn.Font = Enum.Font.GothamBold
	closeBtn.Text = "X"
	closeBtn.TextColor3 = UITheme.Colors.TextPrimary
	closeBtn.TextSize = 14
	closeBtn.BorderSizePixel = 0
	UITheme.Corner(closeBtn, 8)
	closeBtn.Parent = header

	-- Coluna Esquerda: Lista de Jogadores Online
	local leftCol = Instance.new("Frame")
	leftCol.Size = UDim2.new(0, 210, 1, -104)
	leftCol.Position = UDim2.fromOffset(14, 62)
	leftCol.BackgroundColor3 = Color3.fromRGB(18, 21, 29)
	leftCol.BorderSizePixel = 0
	UITheme.Corner(leftCol, 10)
	UITheme.Stroke(leftCol, Color3.fromRGB(44, 50, 66), 1.2)
	leftCol.Parent = win

	local pHeader = Instance.new("TextLabel")
	pHeader.Size = UDim2.new(1, -16, 0, 28)
	pHeader.Position = UDim2.fromOffset(8, 4)
	pHeader.BackgroundTransparency = 1
	pHeader.Font = Enum.Font.GothamBold
	pHeader.Text = "JOGADORES ONLINE"
	pHeader.TextColor3 = UITheme.Colors.TextSecondary
	pHeader.TextSize = 11
	pHeader.TextXAlignment = Enum.TextXAlignment.Left
	pHeader.Parent = leftCol

	local playersScroll = Instance.new("ScrollingFrame")
	playersScroll.Size = UDim2.new(1, -12, 1, -38)
	playersScroll.Position = UDim2.fromOffset(6, 34)
	playersScroll.BackgroundTransparency = 1
	playersScroll.BorderSizePixel = 0
	playersScroll.ScrollBarThickness = 4
	playersScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	playersScroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	playersScroll.Parent = leftCol

	local pLayout = Instance.new("UIListLayout")
	pLayout.Padding = UDim.new(0, 6)
	pLayout.SortOrder = Enum.SortOrder.Name
	pLayout.Parent = playersScroll

	local selectedUserId: number = Players.LocalPlayer.UserId

	local function refreshPlayers()
		for _, c in ipairs(playersScroll:GetChildren()) do
			if c:IsA("TextButton") then c:Destroy() end
		end
		local stillHere = false
		for _, plr in ipairs(Players:GetPlayers()) do
			if plr.UserId == selectedUserId then stillHere = true end
		end
		if not stillHere then selectedUserId = Players.LocalPlayer.UserId end

		for _, plr in ipairs(Players:GetPlayers()) do
			local active = (plr.UserId == selectedUserId)
			local btn = Instance.new("TextButton")
			btn.Name = plr.Name
			btn.Size = UDim2.new(1, -6, 0, 34)
			btn.BackgroundColor3 = if active then Color3.fromRGB(48, 88, 152) else Color3.fromRGB(26, 30, 42)
			btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
			btn.Text = plr.DisplayName .. (if plr == Players.LocalPlayer then " (Você)" else "")
			btn.TextColor3 = UITheme.Colors.TextPrimary
			btn.TextSize = 12
			btn.TextTruncate = Enum.TextTruncate.AtEnd
			btn.AutoButtonColor = false
			btn.BorderSizePixel = 0
			UITheme.Corner(btn, 8)
			btn.MouseButton1Click:Connect(function()
				selectedUserId = plr.UserId
				refreshPlayers()
			end)
			btn.Parent = playersScroll
		end
	end

	-- Coluna Direita: Input + Seções de Comandos
	local rightCol = Instance.new("Frame")
	rightCol.Size = UDim2.new(1, -250, 1, -104)
	rightCol.Position = UDim2.fromOffset(236, 62)
	rightCol.BackgroundTransparency = 1
	rightCol.Parent = win

	local inputBox = Instance.new("TextBox")
	inputBox.Size = UDim2.new(1, 0, 0, 36)
	inputBox.BackgroundColor3 = Color3.fromRGB(22, 25, 35)
	inputBox.Font = Enum.Font.Gotham
	inputBox.PlaceholderText = "Valor / Motivo do Kick ou Ban / UserId (Unban) / Mensagem de Anúncio..."
	inputBox.PlaceholderColor3 = UITheme.Colors.TextMuted
	inputBox.Text = ""
	inputBox.TextColor3 = UITheme.Colors.TextPrimary
	inputBox.TextSize = 12
	inputBox.TextXAlignment = Enum.TextXAlignment.Left
	inputBox.ClearTextOnFocus = false
	inputBox.BorderSizePixel = 0
	UITheme.Corner(inputBox, 8)
	UITheme.Stroke(inputBox, Color3.fromRGB(54, 62, 82), 1.2)
	UITheme.Padding(inputBox, 10)
	inputBox.Parent = rightCol

	local cmdsScroll = Instance.new("ScrollingFrame")
	cmdsScroll.Size = UDim2.new(1, 0, 1, -46)
	cmdsScroll.Position = UDim2.fromOffset(0, 46)
	cmdsScroll.BackgroundTransparency = 1
	cmdsScroll.BorderSizePixel = 0
	cmdsScroll.ScrollBarThickness = 4
	cmdsScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	cmdsScroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	cmdsScroll.Parent = rightCol

	local cLayout = Instance.new("UIListLayout")
	cLayout.Padding = UDim.new(0, 12)
	cLayout.SortOrder = Enum.SortOrder.LayoutOrder
	cLayout.Parent = cmdsScroll

	local statusLbl = Instance.new("TextLabel")
	statusLbl.Size = UDim2.new(1, -28, 0, 28)
	statusLbl.Position = UDim2.new(0, 14, 1, -34)
	statusLbl.BackgroundTransparency = 1
	statusLbl.Font = Enum.Font.GothamMedium
	statusLbl.Text = "Selecione um jogador à esquerda e clique em um comando."
	statusLbl.TextColor3 = UITheme.Colors.TextSecondary
	statusLbl.TextSize = 12
	statusLbl.TextXAlignment = Enum.TextXAlignment.Left
	statusLbl.Parent = win

	local function trigger(cmd: string, fixedVal: any?)
		local val = if fixedVal ~= nil then fixedVal else inputBox.Text
		local res = runCommand(cmd, selectedUserId, val)
		statusLbl.Text = res.Message
		statusLbl.TextColor3 = if res.Success then UITheme.Colors.EquippedGreen else UITheme.Colors.DangerRed
	end

	local function addSection(
		order: number,
		secTitle: string,
		buttons: { { Label: string, Color: Color3, Cmd: string, Val: any? } }
	)
		local sec = Instance.new("Frame")
		sec.LayoutOrder = order
		sec.Size = UDim2.new(1, -8, 0, 0)
		sec.AutomaticSize = Enum.AutomaticSize.Y
		sec.BackgroundTransparency = 1
		sec.Parent = cmdsScroll

		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.new(1, 0, 0, 18)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.GothamBold
		lbl.Text = secTitle
		lbl.TextColor3 = UITheme.Colors.TextSecondary
		lbl.TextSize = 11
		lbl.TextXAlignment = Enum.TextXAlignment.Left
		lbl.Parent = sec

		local gridWrap = Instance.new("Frame")
		gridWrap.Size = UDim2.fromScale(1, 0)
		gridWrap.Position = UDim2.fromOffset(0, 22)
		gridWrap.AutomaticSize = Enum.AutomaticSize.Y
		gridWrap.BackgroundTransparency = 1
		gridWrap.Parent = sec

		local g = Instance.new("UIGridLayout")
		g.CellSize = UDim2.fromOffset(156, 34)
		g.CellPadding = UDim2.fromOffset(8, 8)
		g.SortOrder = Enum.SortOrder.LayoutOrder
		g.Parent = gridWrap

		for idx, b in ipairs(buttons) do
			local btn = Instance.new("TextButton")
			btn.LayoutOrder = idx
			btn.BackgroundColor3 = b.Color
			btn.Font = Enum.Font.GothamBold
			btn.Text = b.Label
			btn.TextColor3 = Color3.fromRGB(255, 255, 255)
			btn.TextSize = 12
			btn.AutoButtonColor = false
			btn.BorderSizePixel = 0
			UITheme.Corner(btn, 8)
			btn.MouseButton1Click:Connect(function()
				trigger(b.Cmd, b.Val)
			end)
			btn.Parent = gridWrap
		end
	end

	local red = Color3.fromRGB(196, 52, 66)
	local orange = Color3.fromRGB(198, 114, 38)
	local blue = Color3.fromRGB(48, 118, 206)
	local green = Color3.fromRGB(38, 152, 86)
	local purple = Color3.fromRGB(124, 68, 202)
	local slate = Color3.fromRGB(52, 60, 78)

	addSection(1, "MODERAÇÃO", {
		{ Label = "Kickar", Color = orange, Cmd = "Kick" },
		{ Label = "Banir Permanente", Color = red, Cmd = "Ban" },
		{ Label = "Desbanir (UserId)", Color = slate, Cmd = "Unban" },
		{ Label = "Dar / Tirar ADM", Color = purple, Cmd = "ToggleAdmin" },
		{ Label = "Data Reset", Color = red, Cmd = "DataReset" },
		{ Label = "Congelar / Soltar", Color = blue, Cmd = "Freeze" },
		{ Label = "Eliminar (Kill)", Color = red, Cmd = "Kill" },
		{ Label = "Curar (100% HP)", Color = green, Cmd = "Heal" },
	})

	addSection(2, "ECONOMIA & RNG", {
		{ Label = "+100 Coins", Color = green, Cmd = "GiveCoins", Val = 100 },
		{ Label = "+1.000 Coins", Color = green, Cmd = "GiveCoins", Val = 1000 },
		{ Label = "Dar Coins (Valor)", Color = blue, Cmd = "GiveCoins" },
		{ Label = "+25 Diamantes", Color = Color3.fromRGB(36, 168, 212), Cmd = "GiveDiamonds", Val = 25 },
		{ Label = "+250 Diamantes", Color = Color3.fromRGB(36, 168, 212), Cmd = "GiveDiamonds", Val = 250 },
		{ Label = "Dar Diamantes", Color = blue, Cmd = "GiveDiamonds" },
		{ Label = "+5 Frags Imposs.", Color = Color3.fromRGB(205, 42, 128), Cmd = "GiveFragments", Val = 5 },
		{ Label = "+50 Giros", Color = purple, Cmd = "GiveRolls", Val = 50 },
		{ Label = "Sorte x10", Color = purple, Cmd = "SetLuck", Val = 10 },
		{ Label = "Sorte x100", Color = orange, Cmd = "SetLuck", Val = 100 },
		{ Label = "Resetar Sorte x1", Color = slate, Cmd = "SetLuck", Val = 1 },
		{ Label = "Desbloquear Tudo", Color = Color3.fromRGB(178, 134, 28), Cmd = "UnlockAll" },
	})

	addSection(3, "MOVIMENTO & SERVIDOR", {
		{ Label = "Ir Até (Goto)", Color = blue, Cmd = "Goto" },
		{ Label = "Puxar (Bring)", Color = blue, Cmd = "Bring" },
		{ Label = "Velocidade 50", Color = green, Cmd = "SetSpeed", Val = 50 },
		{ Label = "Velocidade 16", Color = slate, Cmd = "SetSpeed", Val = 16 },
		{ Label = "Anúncio Global", Color = orange, Cmd = "Announce" },
	})

	local function computeResponsiveLayout(): number
		local vp = gui.AbsoluteSize
		local vpX = math.max(320, vp.X)
		local vpY = math.max(320, vp.Y)
		local isCompact = UserInputService.TouchEnabled or vpX < 840 or vpY < 560

		if not isCompact then
			openBtn.Size = UDim2.fromOffset(74, 34)
			openBtn.Position = UDim2.new(1, -16, 1, -16)
			openBtn.AnchorPoint = Vector2.new(1, 1)
			openBtn.TextSize = 16
			closeBtn.Size = UDim2.fromOffset(32, 32)
			win.Position = UDim2.fromScale(0.5, 0.5)
			return 1
		end

		openBtn.Size = UDim2.fromOffset(54, 24)
		openBtn.Position = UDim2.new(0.5, 0, 0, 6)
		openBtn.AnchorPoint = Vector2.new(0.5, 0)
		openBtn.TextSize = 12
		closeBtn.Size = UDim2.fromOffset(38, 38)
		local scaleW = (vpX - 36) / 760
		local scaleH = (vpY - 78) / 490
		local targetScale = math.clamp(math.min(scaleW, scaleH), 0.42, 0.84)
		win.Position = UDim2.new(0.5, 0, 0.5, 18)
		return targetScale
	end

	local function applyResponsiveScale()
		winScale.Scale = computeResponsiveLayout()
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(applyResponsiveScale)
	applyResponsiveScale()

	local function setOpen(open: boolean)
		backdrop.Visible = open
		win.Visible = open
		if open then
			refreshPlayers()
			local targetScale = computeResponsiveLayout()
			winScale.Scale = targetScale * 0.94
			TweenService:Create(
				winScale,
				TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
				{ Scale = targetScale }
			):Play()
		end
	end

	backdrop.MouseButton1Click:Connect(function()
		setOpen(false)
	end)
	openBtn.MouseButton1Click:Connect(function()
		setOpen(not win.Visible)
	end)
	closeBtn.MouseButton1Click:Connect(function()
		setOpen(false)
	end)
	Players.PlayerAdded:Connect(function()
		if win.Visible then refreshPlayers() end
	end)
	Players.PlayerRemoving:Connect(function()
		if win.Visible then task.defer(refreshPlayers) end
	end)

	UserInputService.InputBegan:Connect(function(input: InputObject, gp: boolean)
		if gp then return end
		if input.KeyCode == Enum.KeyCode.F2 then setOpen(not win.Visible) end
	end)
end

return AdminPanelUI
