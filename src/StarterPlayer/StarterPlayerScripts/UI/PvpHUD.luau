--!strict
-- PvpHUD.luau
-- Botão de ligar/desligar o PvP opcional do lobby + linha de status (zona segura / combat tag) e aviso.
-- Só pede ao servidor (ZoneController.RequestPvp); quem decide é o PvpStateService.

local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PvpConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PvpConfig"))
local UITheme = require(script.Parent:WaitForChild("UITheme"))
local JuicyUI = require(script.Parent:WaitForChild("JuicyUI"))
local ZoneController = require(script.Parent.Parent:WaitForChild("Controllers"):WaitForChild("ZoneController"))

local STATUS_INTERVAL = 0.2
local FEEDBACK_SECONDS = 3.2

local PvpHUD = {}

local function makeLabel(parent: Instance, name: string, size: UDim2, pos: UDim2, textSize: number): TextLabel
	local lbl = Instance.new("TextLabel")
	lbl.Name = name
	lbl.Size = size
	lbl.Position = pos
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.TextColor3 = Color3.new(1, 1, 1)
	lbl.TextSize = textSize
	lbl.TextXAlignment = Enum.TextXAlignment.Left
	lbl.Text = ""
	UITheme.AddTextOutline(lbl, 2)
	lbl.Parent = parent
	return lbl
end

function PvpHUD.Create(playerGui: Instance)
	local localPlayer = Players.LocalPlayer

	local gui = Instance.new("ScreenGui")
	gui.Name = "PvpHUD"
	gui.DisplayOrder = 9 -- abaixo do CatalogRNG_UI (10): menus abertos cobrem o botao de PvP
	gui.ResetOnSpawn = false
	gui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

	local holder = Instance.new("Frame")
	holder.Name = "PvpHolder"
	holder.Size = UDim2.fromOffset(240, 96)
	holder.Position = UDim2.fromOffset(212, 108)
	holder.BackgroundTransparency = 1
	holder.Parent = gui

	local button = Instance.new("TextButton")
	button.Name = "PvpToggleBtn"
	button.Size = UDim2.fromOffset(150, 40)
	button.Text = ""
	button.AutoButtonColor = false
	button.Parent = holder

	local btnLabel: TextLabel? = nil
	local function paint(on: boolean)
		local palette = if on then UITheme.JuicyPalettes.Crimson else UITheme.JuicyPalettes.Obsidian
		local face = JuicyUI.ApplyJuicyButtonLook(button, palette, {
			CornerRadius = 10,
			OuterStroke = 3,
			InnerStroke = 2.4,
			LipHeight = 4,
		})
		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.fromScale(1, 1)
		lbl.BackgroundTransparency = 1
		lbl.Font = Enum.Font.FredokaOne
		lbl.TextColor3 = Color3.new(1, 1, 1)
		lbl.TextSize = 16
		lbl.ZIndex = 5
		lbl.Text = if on then "⚔ PvP: LIGADO" else "🛡 PvP: DESLIGADO"
		UITheme.AddTextOutline(lbl, 2.2)
		lbl.Parent = face
		btnLabel = lbl
	end
	paint(ZoneController.IsPvpOn())
	JuicyUI.AttachSmooth(button, { HoverScale = 1.06, PressScale = 0.92 })

	local status = makeLabel(holder, "PvpStatus", UDim2.fromOffset(240, 20), UDim2.fromOffset(4, 44), 14)
	local feedback = makeLabel(holder, "PvpFeedback", UDim2.fromOffset(320, 20), UDim2.fromOffset(4, 66), 14)
	feedback.TextColor3 = UITheme.Colors.DangerRed

	local feedbackToken = 0
	local function showFeedback(msg: string, color: Color3)
		feedbackToken += 1
		local myToken = feedbackToken
		feedback.Text = msg
		feedback.TextColor3 = color
		task.delay(FEEDBACK_SECONDS, function()
			if feedbackToken == myToken then feedback.Text = "" end
		end)
	end

	button.MouseButton1Click:Connect(function()
		ZoneController.RequestPvp(not ZoneController.IsPvpOn())
	end)

	ZoneController.OnPvpFeedback(function(on: boolean, message: string?, _waitSeconds: number?)
		paint(on)
		if message then
			local color = if on then UITheme.Colors.DangerRed else UITheme.Colors.EquippedGreen
			showFeedback(message, color)
		end
	end)

	local acc = 0
	RunService.Heartbeat:Connect(function(dt: number)
		acc += dt
		if acc < STATUS_INTERVAL then return end
		acc = 0
		local char = localPlayer.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") else nil
		local safe = root ~= nil
			and root:IsA("BasePart")
			and PvpConfig.IsInsideSafeZone(root.Position, CollectionService:GetTagged(PvpConfig.SAFE_ZONE_TAG))
		local tagEnd = localPlayer:GetAttribute(PvpConfig.ATTRIBUTE_TAG_END)
		local remaining = if type(tagEnd) == "number" then tagEnd - workspace:GetServerTimeNow() else 0
		if ZoneController.IsPvpOn() and remaining > 0 then
			status.Text = "⏳ Em combate: " .. tostring(math.ceil(remaining)) .. "s"
			status.TextColor3 = UITheme.Colors.Gold
		elseif safe then
			status.Text = "🛡 Zona segura: sem dano PvP"
			status.TextColor3 = UITheme.Colors.EquippedGreen
		else
			status.Text = ""
		end
		if btnLabel and btnLabel.Parent == nil then paint(ZoneController.IsPvpOn()) end
	end)

	gui.Parent = playerGui
	return gui
end

return PvpHUD
