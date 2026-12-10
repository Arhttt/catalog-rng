--!strict
-- ServerInit.server.luau
-- Ponto de entrada do Servidor: inicializa todos os serviços na ordem correta de dependência (§10.4).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")

-- Desativa o Shift-Lock padrão do Roblox (a trava de câmera agora fica no Ctrl via LocomotionController)
pcall(function()
	StarterPlayer.EnableMouseLockOption = false
end)
local function disableDefaultShiftLock(player: Player)
	player.DevEnableMouseLock = false
end
Players.PlayerAdded:Connect(disableDefaultShiftLock)
for _, player in ipairs(Players:GetPlayers()) do
	disableDefaultShiftLock(player)
end

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local Services = ServerScriptService.Services

local WorldSetup = require(Services.WorldSetup)
local ProfileDataService = require(Services.ProfileDataService)
local ZoneService = require(Services.ZoneService)
local PvpStateService = require(Services.PvpStateService)
local RollService = require(Services.RollService)
local CodesService = require(Services.CodesService)
local CustomizerService = require(Services.CustomizerService)
local CombatService = require(Services.CombatService)
local AdminService = require(Services.AdminService)

-- 1. Cria todos os RemoteEvents / RemoteFunctions antes de inicializar os serviços
RemotesRegistry.Get()

-- 2. Garante mapa inicial (RollZone + Barreira + BattleZone) se ainda não existir
WorldSetup.Init()

-- 3. Inicializa serviços na ordem de dependência
ProfileDataService.Init()
ZoneService.Init()
PvpStateService.Init()
RollService.Init()
CodesService.Init()
CustomizerService.Init()
CombatService.Init()
AdminService.Init()

print("[CatalogRNG] Servidor inicializado com sucesso!")
