--!strict
-- AdminController.luau
-- Verifica com o Servidor se o jogador local é Administrador e inicializa o AdminPanelUI
-- além de escutar Anúncios Globais enviados pelo Painel de ADM.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))
local UITheme = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("UITheme"))
local AdminPanelUI = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("AdminPanelUI"))

local AdminController = {}

local function showAdminBanner(playerGui: PlayerGui, sender: string, message: string)
	local existing = playerGui:FindFirstChild("CatalogRNG_AdminBroadcast")
	if existing then existing:Destroy() end

	local gui = Instance.new("ScreenGui")
	gui.Name = "CatalogRNG_AdminBroadcast"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 60
	gui.Parent = playerGui

	local banner = Instance.new("Frame")
	banner.Size = UDim2.new(0.68, 0, 0, 56)
	banner.Position = UDim2.new(0.5, 0, 0, 96)
	banner.AnchorPoint = Vector2.new(0.5, 0)
	banner.BackgroundColor3 = Color3.fromRGB(20, 18, 14)
	banner.BackgroundTransparency = 0.06
	banner.BorderSizePixel = 0
	UITheme.Corner(banner, 12)
	UITheme.Stroke(banner, UITheme.Colors.Gold, 2.0)
	banner.Parent = gui

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.new(1, -24, 1, 0)
	lbl.Position = UDim2.fromOffset(12, 0)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.GothamBold
	lbl.Text = string.format("[ADM %s]  %s", sender, message)
	lbl.TextColor3 = UITheme.Colors.Gold
	lbl.TextSize = 17
	lbl.TextWrapped = true
	lbl.Parent = banner

	task.delay(6, function()
		if gui.Parent then gui:Destroy() end
	end)
end

function AdminController.Init()
	local localPlayer = Players.LocalPlayer
	local playerGui = localPlayer:WaitForChild("PlayerGui") :: PlayerGui
	local remotes = RemotesRegistry.Get()

	-- Todos os jogadores recebem anúncios globais do ADM
	remotes.Admin.AdminBroadcast.OnClientEvent:Connect(function(data: any)
		if type(data) == "table" then
			showAdminBanner(playerGui, tostring(data.Sender or "ADM"), tostring(data.Message or ""))
		end
	end)

	local function openPanelIfMissing()
		if playerGui:FindFirstChild("CatalogRNG_AdminUI") then return end
		AdminPanelUI.Create(playerGui, function(cmd: string, targetUserId: number?, value: any)
			local callOk, res = pcall(function()
				return remotes.Admin.ExecuteCommand:InvokeServer({
					Command = cmd,
					TargetUserId = targetUserId,
					Value = value,
				})
			end)
			if not callOk or type(res) ~= "table" then
				return { Success = false, Message = "Erro ao executar comando." }
			end
			return res
		end)
	end

	remotes.Admin.AdminStatusChanged.OnClientEvent:Connect(function(granted: unknown)
		if granted == true then
			openPanelIfMissing()
		else
			local existing = playerGui:FindFirstChild("CatalogRNG_AdminUI")
			if existing then existing:Destroy() end
		end
	end)

	-- Apenas o dono/ADM autorizado recebe o painel
	task.spawn(function()
		local ok, isAdmin = pcall(function()
			return remotes.Admin.CheckAdmin:InvokeServer()
		end)
		if not ok or isAdmin ~= true then return end
		openPanelIfMissing()
	end)
end

return AdminController
