--!strict
-- PvpStateService.luau
-- Estado de PvP opcional por jogador no lobby aberto (Zero Trust: só o servidor decide).
--   • PvP desligado por padrão; o cliente só PEDE para alternar (Pvp.TogglePvp), com rate-limit e lock.
--   • Para DESLIGAR, o jogador precisa estar há COMBAT_TAG_SECONDS sem dar nem levar dano (combat tag).
--   • PodeCausarDano(atacante, alvo): true só se os dois estiverem com PvP ligado e fora de PvpSafeZone.
-- Módulo independente de propósito: o combate novo vai reaproveitar este serviço como está.

local CollectionService = game:GetService("CollectionService")
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local PvpConfig = require(ReplicatedStorage.Config.PvpConfig)

export type ToggleResult = {
	Success: boolean,
	PvpOn: boolean,
	Error: string?,
	WaitSeconds: number?,
}
export type ChangeCallback = (player: Player, pvpOn: boolean) -> ()

type PlayerPvpState = {
	On: boolean,
	LastCombat: number,
	LastToggle: number,
	InFlight: boolean,
}

local states: { [Player]: PlayerPvpState } = {}
local listeners: { ChangeCallback } = {}
local healthConns: { [Player]: RBXScriptConnection } = {}

local PvpStateService = {}

local function getState(player: Player): PlayerPvpState
	local s = states[player]
	if not s then
		s = { On = false, LastCombat = -math.huge, LastToggle = -math.huge, InFlight = false }
		states[player] = s
	end
	return s
end

local function getRoot(player: Player): BasePart?
	local char = player.Character
	local root = if char then char:FindFirstChild("HumanoidRootPart") else nil
	return if root and root:IsA("BasePart") then root else nil
end

local function setIndicator(player: Player, on: boolean)
	local char = player.Character
	local head = if char then char:FindFirstChild("Head") else nil
	if not head or not head:IsA("BasePart") then return end
	local existing = head:FindFirstChild(PvpConfig.INDICATOR_NAME)
	if not on then
		if existing then existing:Destroy() end
		return
	end
	if existing then return end

	local bb = Instance.new("BillboardGui")
	bb.Name = PvpConfig.INDICATOR_NAME
	bb.Size = UDim2.fromOffset(70, 30)
	bb.StudsOffset = Vector3.new(0, 3.4, 0)
	bb.MaxDistance = 140
	bb.LightInfluence = 0
	bb.AlwaysOnTop = false
	bb.Adornee = head

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundTransparency = 1
	lbl.Font = Enum.Font.FredokaOne
	lbl.Text = "⚔ PvP"
	lbl.TextScaled = true
	lbl.TextColor3 = Color3.fromRGB(255, 86, 100)
	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.fromRGB(20, 8, 12)
	stroke.Thickness = 2.4
	stroke.Parent = lbl
	lbl.Parent = bb

	bb.Parent = head
end

local function applyState(player: Player, on: boolean)
	local s = getState(player)
	s.On = on
	player:SetAttribute(PvpConfig.ATTRIBUTE_ON, on)
	setIndicator(player, on)
	RemotesRegistry.Get().Pvp.PvpChanged:FireClient(player, on)
	for _, callback in ipairs(listeners) do
		task.spawn(callback, player, on)
	end
end

function PvpStateService.IsPvpOn(player: Player): boolean
	local s = states[player]
	return s ~= nil and s.On
end

function PvpStateService.IsInSafeZone(player: Player): boolean
	local root = getRoot(player)
	if not root then return true end
	return PvpConfig.IsInsideSafeZone(root.Position, CollectionService:GetTagged(PvpConfig.SAFE_ZONE_TAG))
end

-- Segundos que ainda faltam do combat tag (0 = livre para desligar).
function PvpStateService.GetCombatTagRemaining(player: Player): number
	local s = states[player]
	if not s then return 0 end
	return math.max(0, PvpConfig.COMBAT_TAG_SECONDS - (os.clock() - s.LastCombat))
end

-- Marca que o jogador deu ou levou dano agora (renova o combat tag).
function PvpStateService.RegisterCombat(player: Player)
	local s = getState(player)
	s.LastCombat = os.clock()
	player:SetAttribute(PvpConfig.ATTRIBUTE_TAG_END, workspace:GetServerTimeNow() + PvpConfig.COMBAT_TAG_SECONDS)
end

function PvpStateService.PodeCausarDano(atacante: Player, alvo: Player): boolean
	if atacante == alvo then return false end
	if not PvpStateService.IsPvpOn(atacante) or not PvpStateService.IsPvpOn(alvo) then return false end
	if PvpStateService.IsInSafeZone(atacante) or PvpStateService.IsInSafeZone(alvo) then return false end
	return true
end

function PvpStateService.SetPvp(player: Player, wantOn: boolean): ToggleResult
	local s = getState(player)
	if s.InFlight then return { Success = false, PvpOn = s.On, Error = "Aguarde um instante." } end
	local now = os.clock()
	if now - s.LastToggle < PvpConfig.TOGGLE_COOLDOWN then
		return { Success = false, PvpOn = s.On, Error = "Aguarde um instante." }
	end

	s.InFlight = true
	s.LastToggle = now
	local result: ToggleResult
	if wantOn == s.On then
		result = { Success = true, PvpOn = s.On }
	elseif not wantOn and PvpStateService.GetCombatTagRemaining(player) > 0 then
		local waitSeconds = math.ceil(PvpStateService.GetCombatTagRemaining(player))
		result = {
			Success = false,
			PvpOn = true,
			Error = "Em combate! Aguarde " .. tostring(waitSeconds) .. "s para desligar o PvP.",
			WaitSeconds = waitSeconds,
		}
	else
		applyState(player, wantOn)
		result = { Success = true, PvpOn = wantOn }
	end
	s.InFlight = false
	return result
end

function PvpStateService.OnChanged(callback: ChangeCallback)
	table.insert(listeners, callback)
end

local function bindCharacter(player: Player, char: Model)
	local old = healthConns[player]
	if old then old:Disconnect() end
	local hum = char:WaitForChild("Humanoid", 10)
	if not hum or not hum:IsA("Humanoid") then return end
	local lastHealth = hum.Health
	healthConns[player] = hum.HealthChanged:Connect(function(health: number)
		if health < lastHealth - 0.01 then PvpStateService.RegisterCombat(player) end
		lastHealth = health
	end)
	char:WaitForChild("Head", 10)
	if player.Character == char then setIndicator(player, PvpStateService.IsPvpOn(player)) end
end

-- Zonas seguras: invisíveis, sem colisão/toque, num grupo que não colide com nada (CanQuery fica ligado).
local function setupSafeZonePart(inst: Instance)
	if not inst:IsA("BasePart") then return end
	inst.Anchored = true
	inst.Transparency = 1
	inst.CanCollide = false
	inst.CanTouch = false
	inst.CanQuery = true
	inst.CollisionGroup = PvpConfig.SAFE_ZONE_COLLISION_GROUP
end

local function setupSafeZones()
	local group = PvpConfig.SAFE_ZONE_COLLISION_GROUP
	local ok, err = pcall(function()
		if not PhysicsService:IsCollisionGroupRegistered(group) then PhysicsService:RegisterCollisionGroup(group) end
		for _, info in ipairs(PhysicsService:GetRegisteredCollisionGroups()) do
			PhysicsService:CollisionGroupSetCollidable(group, info.name, false)
		end
	end)
	if not ok then warn("[PvpStateService] Grupo de colisão das zonas seguras:", err) end
	CollectionService:GetInstanceAddedSignal(PvpConfig.SAFE_ZONE_TAG):Connect(setupSafeZonePart)
	for _, inst in ipairs(CollectionService:GetTagged(PvpConfig.SAFE_ZONE_TAG)) do
		setupSafeZonePart(inst)
	end
end

local function onPlayerAdded(player: Player)
	getState(player)
	player:SetAttribute(PvpConfig.ATTRIBUTE_ON, false)
	player.CharacterAdded:Connect(function(char: Model)
		bindCharacter(player, char)
	end)
	if player.Character then task.spawn(bindCharacter, player, player.Character) end
end

function PvpStateService.Init()
	local remotes = RemotesRegistry.Get()
	setupSafeZones()
	remotes.Pvp.TogglePvp.OnServerInvoke = function(player: Player, wantOn: unknown): ToggleResult
		local desired = if type(wantOn) == "boolean" then wantOn else not PvpStateService.IsPvpOn(player)
		return PvpStateService.SetPvp(player, desired)
	end

	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player: Player)
		local conn = healthConns[player]
		if conn then conn:Disconnect() end
		healthConns[player] = nil
		states[player] = nil
	end)
	for _, player in ipairs(Players:GetPlayers()) do
		onPlayerAdded(player)
	end
end

return PvpStateService
