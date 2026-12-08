--!strict
-- CodesModal.luau
-- Modal responsivo (Desktop, Tablet e Phone) para resgate de códigos promocionais (FW_Codes).

local UITheme = require(script.Parent.UITheme)
local JuicyUI = require(script.Parent.JuicyUI)

export type RedeemResponse = {
	Success: boolean,
	Code: string?,
	Message: string?,
	Error: string?,
}

export type CodesModalCallbacks = {
	OnRedeem: (code: string) -> RedeemResponse,
	ShowToast: (msg: string, color: Color3?) -> (),
}

export type CodesModalHandle = {
	Open: () -> (),
	Close: () -> (),
	IsOpen: () -> boolean,
	UpdateFromInventory: (inv: any) -> (),
}

local CodesModal = {}

function CodesModal.Create(screenGui: ScreenGui, cbs: CodesModalCallbacks): CodesModalHandle
	local overlay = Instance.new("Frame")
	overlay.Name = "CodesModalOverlay"
	overlay.Size = UDim2.fromScale(1, 1)
	overlay.BackgroundColor3 = Color3.new(0, 0, 0)
	overlay.BackgroundTransparency = 0.45
	overlay.BorderSizePixel = 0
	overlay.Visible = false
	overlay.ZIndex = 95
	overlay.Parent = screenGui

	-- Botão invisível atrás do card para fechar ao clicar fora
	local backdropDismiss = Instance.new("TextButton")
	backdropDismiss.Name = "BackdropDismiss"
	backdropDismiss.Size = UDim2.fromScale(1, 1)
	backdropDismiss.BackgroundTransparency = 1
	backdropDismiss.Text = ""
	backdropDismiss.AutoButtonColor = false
	backdropDismiss.BorderSizePixel = 0
	backdropDismiss.ZIndex = 95
	backdropDismiss.Parent = overlay

	local card = Instance.new("Frame")
	card.Name = "Card"
	card.Size = UDim2.new(0.92, 0, 0, 272)
	card.Position = UDim2.fromScale(0.5, 0.5)
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.BackgroundColor3 = UITheme.Colors.WindowBg
	card.BorderSizePixel = 0
	card.ZIndex = 96
	UITheme.Corner(card, 16)
	UITheme.Stroke(card, UITheme.Colors.Gold, 2.2)

	local sizeConstraint = Instance.new("UISizeConstraint")
	sizeConstraint.MaxSize = Vector2.new(440, 290)
	sizeConstraint.MinSize = Vector2.new(280, 235)
	sizeConstraint.Parent = card

	local cardScale = Instance.new("UIScale")
	cardScale.Scale = 1
	cardScale.Parent = card

	local function updateCardScale()
		local vpY = screenGui.AbsoluteSize.Y
		cardScale.Scale = if vpY > 0 and vpY < 320 then math.clamp((vpY - 24) / 280, 0.72, 1.0) else 1.0
	end
	screenGui:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateCardScale)
	updateCardScale()

	card.Parent = overlay

	local titleLbl = Instance.new("TextLabel")
	titleLbl.Name = "Title"
	titleLbl.Size = UDim2.new(1, -68, 0, 34)
	titleLbl.Position = UDim2.fromOffset(20, 16)
	titleLbl.BackgroundTransparency = 1
	titleLbl.Font = Enum.Font.FredokaOne
	titleLbl.TextSize = 23
	titleLbl.TextXAlignment = Enum.TextXAlignment.Left
	titleLbl.TextColor3 = UITheme.Colors.Gold
	titleLbl.Text = "RESGATAR CÓDIGO"
	titleLbl.ZIndex = 97
	UITheme.AddTextOutline(titleLbl, 2.2)
	titleLbl.Parent = card

	local closeBtn = Instance.new("TextButton")
	closeBtn.Name = "CloseBtn"
	closeBtn.Size = UDim2.fromOffset(34, 34)
	closeBtn.Position = UDim2.new(1, -16, 0, 16)
	closeBtn.AnchorPoint = Vector2.new(1, 0)
	closeBtn.BackgroundColor3 = UITheme.Colors.DangerRed
	closeBtn.Font = Enum.Font.FredokaOne
	closeBtn.TextSize = 18
	closeBtn.TextColor3 = Color3.fromRGB(255, 255, 255)
	closeBtn.Text = "X"
	closeBtn.AutoButtonColor = false
	closeBtn.BorderSizePixel = 0
	closeBtn.ZIndex = 98
	UITheme.Corner(closeBtn, 10)
	UITheme.Stroke(closeBtn, Color3.fromRGB(16, 18, 26), 2.2)
	JuicyUI.AttachSmooth(closeBtn, { HoverScale = 1.08, PressScale = 0.92 })
	closeBtn.Parent = card

	local subtitleLbl = Instance.new("TextLabel")
	subtitleLbl.Name = "Subtitle"
	subtitleLbl.Size = UDim2.new(1, -40, 0, 36)
	subtitleLbl.Position = UDim2.fromOffset(20, 52)
	subtitleLbl.BackgroundTransparency = 1
	subtitleLbl.Font = Enum.Font.GothamMedium
	subtitleLbl.TextSize = 14
	subtitleLbl.TextWrapped = true
	subtitleLbl.TextXAlignment = Enum.TextXAlignment.Left
	subtitleLbl.TextYAlignment = Enum.TextYAlignment.Top
	subtitleLbl.TextColor3 = UITheme.Colors.TextSecondary
	subtitleLbl.Text = "Digite um código promocional para ganhar recompensas!"
	subtitleLbl.ZIndex = 97
	subtitleLbl.Parent = card

	local inputBox = Instance.new("TextBox")
	inputBox.Name = "CodeInput"
	inputBox.Size = UDim2.new(1, -40, 0, 46)
	inputBox.Position = UDim2.fromOffset(20, 96)
	inputBox.BackgroundColor3 = UITheme.Colors.InputBg
	inputBox.Font = Enum.Font.GothamBold
	inputBox.TextSize = 18
	inputBox.TextColor3 = UITheme.Colors.TextPrimary
	inputBox.PlaceholderColor3 = UITheme.Colors.TextMuted
	inputBox.PlaceholderText = "Ex: WELCOME"
	inputBox.Text = ""
	inputBox.ClearTextOnFocus = false
	inputBox.BorderSizePixel = 0
	inputBox.ZIndex = 97
	UITheme.Corner(inputBox, 10)
	UITheme.Stroke(inputBox, UITheme.Colors.Border, 1.8)
	inputBox.Parent = card

	local feedbackLbl = Instance.new("TextLabel")
	feedbackLbl.Name = "Feedback"
	feedbackLbl.Size = UDim2.new(1, -40, 0, 30)
	feedbackLbl.Position = UDim2.fromOffset(20, 148)
	feedbackLbl.BackgroundTransparency = 1
	feedbackLbl.Font = Enum.Font.GothamBold
	feedbackLbl.TextSize = 13
	feedbackLbl.TextWrapped = true
	feedbackLbl.TextXAlignment = Enum.TextXAlignment.Left
	feedbackLbl.TextColor3 = UITheme.Colors.TextSecondary
	feedbackLbl.Text = ""
	feedbackLbl.ZIndex = 97
	feedbackLbl.Parent = card

	local redeemBtn = Instance.new("TextButton")
	redeemBtn.Name = "RedeemBtn"
	redeemBtn.Size = UDim2.new(1, -40, 0, 44)
	redeemBtn.Position = UDim2.fromOffset(20, 184)
	redeemBtn.BackgroundColor3 = UITheme.Colors.EquippedGreen
	redeemBtn.Font = Enum.Font.FredokaOne
	redeemBtn.TextSize = 19
	redeemBtn.TextColor3 = Color3.fromRGB(14, 24, 18)
	redeemBtn.Text = "RESGATAR"
	redeemBtn.AutoButtonColor = false
	redeemBtn.BorderSizePixel = 0
	redeemBtn.ZIndex = 97
	UITheme.Corner(redeemBtn, 12)
	UITheme.Stroke(redeemBtn, Color3.fromRGB(16, 18, 26), 2.4)
	JuicyUI.AttachSmooth(redeemBtn, { HoverScale = 1.04, PressScale = 0.94 })
	redeemBtn.Parent = card

	local countLbl = Instance.new("TextLabel")
	countLbl.Name = "RedeemedCount"
	countLbl.Size = UDim2.new(1, -40, 0, 22)
	countLbl.Position = UDim2.new(0, 20, 1, -30)
	countLbl.BackgroundTransparency = 1
	countLbl.Font = Enum.Font.GothamMedium
	countLbl.TextSize = 12
	countLbl.TextXAlignment = Enum.TextXAlignment.Center
	countLbl.TextColor3 = UITheme.Colors.TextMuted
	countLbl.Text = "Códigos resgatados: 0"
	countLbl.ZIndex = 97
	countLbl.Parent = card

	local isSubmitting = false

	local function setFeedback(msg: string, color: Color3)
		feedbackLbl.Text = msg
		feedbackLbl.TextColor3 = color
	end

	local function closeModal()
		overlay.Visible = false
	end

	local function openModal()
		setFeedback("", UITheme.Colors.TextSecondary)
		overlay.Visible = true
		task.defer(function()
			if overlay.Visible then inputBox:CaptureFocus() end
		end)
	end

	local function submitCode()
		if isSubmitting then return end
		local raw = string.match(inputBox.Text, "^%s*(.-)%s*$") or ""
		if #raw == 0 then
			setFeedback("Digite um código antes de resgatar.", UITheme.Colors.DangerRed)
			return
		end

		isSubmitting = true
		redeemBtn.Text = "RESGATANDO..."
		redeemBtn.BackgroundColor3 = UITheme.Colors.Border
		setFeedback("Validando código...", UITheme.Colors.TextSecondary)

		task.spawn(function()
			local res = cbs.OnRedeem(raw)
			isSubmitting = false
			redeemBtn.Text = "RESGATAR"
			redeemBtn.BackgroundColor3 = UITheme.Colors.EquippedGreen

			if res and res.Success then
				local okMsg = res.Message or "Código resgatado com sucesso!"
				inputBox.Text = ""
				setFeedback(okMsg, UITheme.Colors.EquippedGreen)
				cbs.ShowToast(okMsg, UITheme.Colors.EquippedGreen)
			else
				local errMsg = (if res then res.Error else nil) or "Código inválido ou já resgatado."
				setFeedback(errMsg, UITheme.Colors.DangerRed)
			end
		end)
	end

	backdropDismiss.MouseButton1Click:Connect(closeModal)
	closeBtn.MouseButton1Click:Connect(closeModal)
	redeemBtn.MouseButton1Click:Connect(submitCode)
	inputBox.FocusLost:Connect(function(enterPressed: boolean)
		if enterPressed and overlay.Visible then submitCode() end
	end)

	return {
		Open = openModal,
		Close = closeModal,
		IsOpen = function()
			return overlay.Visible
		end,
		UpdateFromInventory = function(inv: any)
			local total = 0
			if inv and type(inv.RedeemedCodes) == "table" then
				for _, redeemed in pairs(inv.RedeemedCodes) do
					if redeemed == true then
						total += 1
					end
				end
			end
			countLbl.Text = "Códigos resgatados: " .. tostring(total)
		end,
	}
end

return CodesModal
