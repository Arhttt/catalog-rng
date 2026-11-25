--!strict
-- BoomboxUI.luau
-- Interface da Golden Boombox (exibida apenas quando o jogador equipa a Golden Boombox visível).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))

local localPlayer = Players.LocalPlayer
local boomboxGui: ScreenGui? = nil

local BoomboxUI = {}

function BoomboxUI.EnsureGui(): ScreenGui
	if boomboxGui and boomboxGui.Parent then return boomboxGui end
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "GoldenBoomboxUI"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 45
	gui.Enabled = false

	local panel = Instance.new("Frame")
	panel.Name = "Panel"
	panel.Size = UDim2.fromOffset(270, 128)
	panel.Position = UDim2.new(1, -288, 1, -152)
	panel.BackgroundColor3 = Color3.fromRGB(20, 22, 32)
	panel.BackgroundTransparency = 0.08
	panel.BorderSizePixel = 0
	local pCorner = Instance.new("UICorner")
	pCorner.CornerRadius = UDim.new(0, 12)
	pCorner.Parent = panel
	local pStroke = Instance.new("UIStroke")
	pStroke.Color = Color3.fromRGB(255, 210, 62)
	pStroke.Thickness = 1.8
	pStroke.Parent = panel
	panel.Parent = gui

	local title = Instance.new("TextLabel")
	title.Size = UDim2.new(1, -16, 0, 24)
	title.Position = UDim2.fromOffset(10, 6)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.GothamBlack
	title.TextSize = 13
	title.TextXAlignment = Enum.TextXAlignment.Left
	title.TextColor3 = Color3.fromRGB(255, 215, 78)
	title.Text = "GOLDEN BOOMBOX — MÚSICA"
	title.Parent = panel

	local box = Instance.new("TextBox")
	box.Name = "SongIdBox"
	box.Size = UDim2.new(1, -20, 0, 30)
	box.Position = UDim2.fromOffset(10, 34)
	box.BackgroundColor3 = Color3.fromRGB(32, 36, 52)
	box.Font = Enum.Font.GothamMedium
	box.TextSize = 13
	box.TextColor3 = Color3.new(1, 1, 1)
	box.PlaceholderColor3 = Color3.fromRGB(150, 160, 185)
	box.PlaceholderText = "Digite o ID da música (ex: 9040601928)"
	box.Text = ""
	box.ClearTextOnFocus = false
	box.BorderSizePixel = 0
	local bCorner = Instance.new("UICorner")
	bCorner.CornerRadius = UDim.new(0, 8)
	bCorner.Parent = box
	box.Parent = panel

	local playBtn = Instance.new("TextButton")
	playBtn.Size = UDim2.new(0.46, 0, 0, 28)
	playBtn.Position = UDim2.fromOffset(10, 70)
	playBtn.BackgroundColor3 = Color3.fromRGB(52, 210, 118)
	playBtn.Font = Enum.Font.GothamBlack
	playBtn.TextSize = 12
	playBtn.TextColor3 = Color3.fromRGB(14, 24, 18)
	playBtn.Text = "▶ Tocar"
	playBtn.BorderSizePixel = 0
	local plC = Instance.new("UICorner")
	plC.CornerRadius = UDim.new(0, 7)
	plC.Parent = playBtn
	playBtn.Parent = panel

	local stopBtn = Instance.new("TextButton")
	stopBtn.Size = UDim2.new(0.46, 0, 0, 28)
	stopBtn.Position = UDim2.new(0.54, -10, 0, 70)
	stopBtn.BackgroundColor3 = Color3.fromRGB(220, 68, 76)
	stopBtn.Font = Enum.Font.GothamBlack
	stopBtn.TextSize = 12
	stopBtn.TextColor3 = Color3.new(1, 1, 1)
	stopBtn.Text = "⏹ Parar"
	stopBtn.BorderSizePixel = 0
	local stC = Instance.new("UICorner")
	stC.CornerRadius = UDim.new(0, 7)
	stC.Parent = stopBtn
	stopBtn.Parent = panel

	local preset1 = Instance.new("TextButton")
	preset1.Size = UDim2.new(0.46, 0, 0, 20)
	preset1.Position = UDim2.fromOffset(10, 102)
	preset1.BackgroundColor3 = Color3.fromRGB(42, 48, 66)
	preset1.Font = Enum.Font.GothamBold
	preset1.TextSize = 11
	preset1.TextColor3 = Color3.fromRGB(235, 220, 155)
	preset1.Text = "♪ Beat 1"
	preset1.BorderSizePixel = 0
	local p1C = Instance.new("UICorner")
	p1C.CornerRadius = UDim.new(0, 6)
	p1C.Parent = preset1
	preset1.Parent = panel

	local preset2 = Instance.new("TextButton")
	preset2.Size = UDim2.new(0.46, 0, 0, 20)
	preset2.Position = UDim2.new(0.54, -10, 0, 102)
	preset2.BackgroundColor3 = Color3.fromRGB(42, 48, 66)
	preset2.Font = Enum.Font.GothamBold
	preset2.TextSize = 11
	preset2.TextColor3 = Color3.fromRGB(235, 220, 155)
	preset2.Text = "♪ Beat 2"
	preset2.BorderSizePixel = 0
	local p2C = Instance.new("UICorner")
	p2C.CornerRadius = UDim.new(0, 6)
	p2C.Parent = preset2
	preset2.Parent = panel

	local function firePlay(idStr: string)
		RemotesRegistry.Get().Combat.CombatAction:FireServer({
			Action = "BoomboxPlay",
			SongId = idStr,
		})
	end

	playBtn.MouseButton1Click:Connect(function()
		firePlay(box.Text)
	end)
	stopBtn.MouseButton1Click:Connect(function()
		RemotesRegistry.Get().Combat.CombatAction:FireServer({ Action = "BoomboxStop" })
	end)
	preset1.MouseButton1Click:Connect(function()
		box.Text = "9040601928"
		firePlay("9040601928")
	end)
	preset2.MouseButton1Click:Connect(function()
		box.Text = "7147484622"
		firePlay("7147484622")
	end)

	gui.Parent = playerGui
	boomboxGui = gui
	return gui
end

function BoomboxUI.BindCharacter(char: Model)
	local function updateVis()
		local gearVisible = char:GetAttribute("GearVisible") == true
		local gearId = tostring(char:GetAttribute("EquippedGearId") or "")
		local gui = BoomboxUI.EnsureGui()
		gui.Enabled = gearVisible and (gearId == "golden_boombox")
	end
	char:GetAttributeChangedSignal("GearVisible"):Connect(updateVis)
	char:GetAttributeChangedSignal("EquippedGearId"):Connect(updateVis)
	updateVis()
end

return BoomboxUI
