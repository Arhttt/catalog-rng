--!strict
-- ZoneController.luau
-- Controla o estado local da zona (RollZone vs BattleZone) e o PvP opcional do lobby.
-- "Combate liberado" = estar na Arena antiga OU estar com o PvP ligado (estado vem do servidor).
-- IsInBattleZone() continua com o mesmo nome para os consumidores antigos (HUD, locomoção), mas agora
-- significa "combate liberado"; com a Arena desligada, entrar/sair da Arena vira ligar/desligar o PvP.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))
local PvpConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PvpConfig"))

export type ZoneType = "RollZone" | "BattleZone"
export type ZoneListener = (newZone: ZoneType, notice: string?) -> ()
export type PvpFeedbackListener = (pvpOn: boolean, message: string?, waitSeconds: number?) -> ()

local currentZone: ZoneType = "RollZone"
local pvpOn = false
local listeners: { ZoneListener } = {}
local pvpListeners: { PvpFeedbackListener } = {}
local pvpRequestInFlight = false

local ZoneController = {}

local function effectiveZone(): ZoneType
	if pvpOn then return "BattleZone" end
	return currentZone
end

local function fireZone(notice: string?)
	local zone = effectiveZone()
	for _, callback in ipairs(listeners) do
		task.spawn(callback, zone, notice)
	end
end

local function firePvp(message: string?, waitSeconds: number?)
	for _, callback in ipairs(pvpListeners) do
		task.spawn(callback, pvpOn, message, waitSeconds)
	end
end

-- Mantido pelo nome antigo: true quando o combate está liberado (Arena antiga ou PvP ligado).
function ZoneController.IsInBattleZone(): boolean
	return effectiveZone() == "BattleZone"
end

function ZoneController.IsCombatEnabled(): boolean
	return effectiveZone() == "BattleZone"
end

function ZoneController.IsPvpOn(): boolean
	return pvpOn
end

function ZoneController.GetZone(): ZoneType
	return effectiveZone()
end

function ZoneController.OnZoneChanged(callback: ZoneListener)
	table.insert(listeners, callback)
end

function ZoneController.OnPvpFeedback(callback: PvpFeedbackListener)
	table.insert(pvpListeners, callback)
end

-- Pede ao servidor para ligar/desligar o PvP (não bloqueia quem chama).
function ZoneController.RequestPvp(wantOn: boolean)
	if pvpRequestInFlight then return end
	pvpRequestInFlight = true
	task.spawn(function()
		local remotes = RemotesRegistry.Get()
		local ok, result = pcall(function()
			return remotes.Pvp.TogglePvp:InvokeServer(wantOn)
		end)
		pvpRequestInFlight = false
		if not ok or type(result) ~= "table" then
			firePvp("Não foi possível alterar o PvP agora.", nil)
			return
		end
		local data = result :: { [string]: any }
		if data.Success ~= true then
			local waitSeconds = if type(data.WaitSeconds) == "number" then data.WaitSeconds else nil
			firePvp(if type(data.Error) == "string" then data.Error else nil, waitSeconds)
		end
	end)
end

function ZoneController.GetCombatToggleLabel(): string
	if PvpConfig.ARENA_LEGACY_ENABLED then
		return if currentZone == "BattleZone" then "Sair da Arena" else "Entrar na Arena"
	end
	return if pvpOn then "Desligar PvP" else "Ligar PvP"
end

function ZoneController.RequestEnterArena()
	if not PvpConfig.ARENA_LEGACY_ENABLED then
		ZoneController.RequestPvp(true)
		return
	end
	local remotes = RemotesRegistry.Get()
	remotes.Zone.RequestPortal:FireServer("BattleZone")
end

function ZoneController.RequestExitArena()
	if not PvpConfig.ARENA_LEGACY_ENABLED then
		ZoneController.RequestPvp(false)
		return
	end
	local remotes = RemotesRegistry.Get()
	remotes.Zone.RequestPortal:FireServer("RollZone")
end

function ZoneController.Init()
	local remotes = RemotesRegistry.Get()
	pvpOn = Players.LocalPlayer:GetAttribute(PvpConfig.ATTRIBUTE_ON) == true

	remotes.Zone.ZoneChanged.OnClientEvent:Connect(function(zoneName: unknown, notice: unknown)
		if zoneName ~= "RollZone" and zoneName ~= "BattleZone" then return end
		currentZone = zoneName :: ZoneType
		fireZone(if type(notice) == "string" then notice else nil)
	end)

	remotes.Pvp.PvpChanged.OnClientEvent:Connect(function(on: unknown)
		if type(on) ~= "boolean" or on == pvpOn then return end
		local before = effectiveZone()
		pvpOn = on
		firePvp(if on then "PvP LIGADO: cuidado fora das zonas seguras!" else "PvP desligado.", nil)
		if effectiveZone() ~= before then fireZone(nil) end
	end)
end

return ZoneController
