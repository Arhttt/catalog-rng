--!strict
-- LoadingScreen.luau
-- Tela de carregamento Dark Obsidian exibida instantaneamente ao entrar até o perfil e a skin
-- do jogador terminarem de carregar (evita câmera parada no chão ou HUD com valores 0/50).

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local LoadingScreen = {}

local gui: ScreenGui? = nil
local backdrop: Frame? = nil
local titleLbl: TextLabel? = nil
local subLbl: TextLabel? = nil
local barFill: Frame? = nil
local dismissed = false
local inventoryReady = false

local function tryDismiss()
	if dismissed then return end
	local player = Players.LocalPlayer
	local char = player.Character
	local hasRoot = char ~= nil and char:FindFirstChild("HumanoidRootPart") ~= nil
	if not (inventoryReady and hasRoot) then return end

	dismissed = true
	local g = gui
	local bg = backdrop
	if not g or not bg then return end

	if barFill then
		TweenService:Create(barFill, TweenInfo.new(0.18), { Size = UDim2.fromScale(1, 1) }):Play()
	end
	if subLbl then
		subLbl.Text = "Pronto!"
	end

	task.delay(0.15, function()
		if not g.Parent then return end
		for _, desc in ipairs(g:GetDescendants()) do
			if desc:IsA("Frame") then
				TweenService:Create(desc, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
					BackgroundTransparency = 1,
				}):Play()
			elseif desc:IsA("TextLabel") then
				TweenService:Create(desc, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
					TextTransparency = 1,
				}):Play()
			elseif desc:IsA("UIStroke") then
				TweenService:Create(desc, TweenInfo.new(0.35), { Transparency = 1 }):Play()
			end
		end
		task.delay(0.38, function()
			if g.Parent then g:Destroy() end
			gui = nil
		end)
	end)
end

function LoadingScreen.MarkInventoryReady()
	inventoryReady = true
	tryDismiss()
end

function LoadingScreen.Show()
	if gui or dismissed then return end
	local player = Players.LocalPlayer
	local playerGui = player:WaitForChild("PlayerGui")

	local sg = Instance.new("ScreenGui")
	sg.Name = "CatalogRNG_Loading"
	sg.IgnoreGuiInset = true
	sg.ResetOnSpawn = false
	sg.DisplayOrder = 150
	sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BackgroundColor3 = Color3.fromRGB(10, 12, 18)
	bg.BorderSizePixel = 0
	bg.Parent = sg

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(0.8, 0, 0, 48)
	title.Position = UDim2.new(0.5, 0, 0.44, 0)
	title.AnchorPoint = Vector2.new(0.5, 0.5)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.FredokaOne
	title.Text = "CATALOG RNG"
	title.TextColor3 = Color3.fromRGB(242, 245, 255)
	title.TextSize = 38
	title.Parent = bg

	local sub = Instance.new("TextLabel")
	sub.Size = UDim2.new(0.8, 0, 0, 24)
	sub.Position = UDim2.new(0.5, 0, 0.44, 42)
	sub.AnchorPoint = Vector2.new(0.5, 0.5)
	sub.BackgroundTransparency = 1
	sub.Font = Enum.Font.GothamMedium
	sub.Text = "Carregando perfil e vestindo sua skin..."
	sub.TextColor3 = Color3.fromRGB(152, 162, 184)
	sub.TextSize = 14
	sub.Parent = bg

	local barBg = Instance.new("Frame")
	barBg.Size = UDim2.fromOffset(260, 8)
	barBg.Position = UDim2.new(0.5, 0, 0.44, 72)
	barBg.AnchorPoint = Vector2.new(0.5, 0.5)
	barBg.BackgroundColor3 = Color3.fromRGB(24, 28, 40)
	barBg.BorderSizePixel = 0
	local c1 = Instance.new("UICorner")
	c1.CornerRadius = UDim.new(1, 0)
	c1.Parent = barBg
	barBg.Parent = bg

	local fill = Instance.new("Frame")
	fill.Size = UDim2.fromScale(0.18, 1)
	fill.BackgroundColor3 = Color3.fromRGB(88, 174, 255)
	fill.BorderSizePixel = 0
	local c2 = Instance.new("UICorner")
	c2.CornerRadius = UDim.new(1, 0)
	c2.Parent = fill
	fill.Parent = barBg

	sg.Parent = playerGui
	gui = sg
	backdrop = bg
	titleLbl = title
	subLbl = sub
	barFill = fill

	TweenService:Create(fill, TweenInfo.new(2.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = UDim2.fromScale(0.85, 1),
	}):Play()

	local function watchCharacter(char: Model)
		task.spawn(function()
			char:WaitForChild("HumanoidRootPart", 8)
			tryDismiss()
		end)
	end
	player.CharacterAdded:Connect(watchCharacter)
	if player.Character then
		watchCharacter(player.Character)
	end

	-- Fallback de segurança para nunca travar na tela de loading
	task.delay(8.0, function()
		if not dismissed then
			inventoryReady = true
			dismissed = true
			if sg.Parent then sg:Destroy() end
			gui = nil
		end
	end)
end

return LoadingScreen
