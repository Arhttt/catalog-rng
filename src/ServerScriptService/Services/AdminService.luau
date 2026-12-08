--!strict
-- AdminService.luau
-- Serviço de Administração 100% server-authoritative (Zero Trust):
-- Bloqueado exclusivamente para a conta do dono do jogo (CreatorId + whitelist de nome/UserId).
-- Suporta Kick, Ban permanente (Players:BanAsync), Unban, Freeze, Coins, Giros, Sorte,
-- Desbloquear Tudo, Goto, Bring, WalkSpeed, Heal, Kill e Anúncio Global.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CatalogItems = require(ReplicatedStorage.Config.CatalogItems)
local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local RemotesRegistry = require(ReplicatedStorage.RemotesRegistry)
local ProfileDataService = require(script.Parent.ProfileDataService)

-- Lista explícita de ADMs (além do game.CreatorId automático do dono do place)
local ADMIN_USER_IDS: { [number]: boolean } = {}
local ADMIN_USERNAMES: { [string]: boolean } = {
	BRksthur = true,
}

-- Fallback em memória caso BanAsync falhe no Studio (sem acesso à API)
local sessionBannedIds: { [number]: string } = {}

local AdminService = {}

function AdminService.IsAdmin(player: Player): boolean
	if game.CreatorType == Enum.CreatorType.User and game.CreatorId > 0 and player.UserId == game.CreatorId then
		return true
	end
	if ADMIN_USER_IDS[player.UserId] then return true end
	if ADMIN_USERNAMES[player.Name] and RunService:IsStudio() then return true end
	if RunService:IsStudio() and player.UserId <= 0 then return true end
	return false
end

local function findTargetPlayer(targetUserId: unknown): Player?
	if type(targetUserId) ~= "number" then return nil end
	return Players:GetPlayerByUserId(targetUserId)
end

local function executeCommand(admin: Player, payload: unknown): { Success: boolean, Message: string }
	if not AdminService.IsAdmin(admin) then
		warn("[AdminService] Acesso negado para:", admin.Name, admin.UserId)
		return { Success = false, Message = "Acesso negado." }
	end
	if type(payload) ~= "table" then return { Success = false, Message = "Comando inválido." } end

	local cmd = (payload :: any).Command
	local targetId = (payload :: any).TargetUserId
	local rawValue = (payload :: any).Value
	local textValue = if type(rawValue) == "string" then rawValue else tostring(rawValue or "")
	local numValue = tonumber(rawValue) or 0

	if type(cmd) ~= "string" then return { Success = false, Message = "Comando ausente." } end

	-- Comandos globais / sem alvo online obrigatório
	if cmd == "Announce" then
		local msg = string.sub(textValue, 1, 140)
		if #msg == 0 then return { Success = false, Message = "Digite uma mensagem para anunciar." } end
		RemotesRegistry.Get().Admin.AdminBroadcast:FireAllClients({
			Sender = admin.DisplayName,
			Message = msg,
		})
		return { Success = true, Message = "Anúncio enviado para todos!" }
	elseif cmd == "Unban" then
		local uid = math.floor(numValue)
		if uid <= 0 then return { Success = false, Message = "Informe um UserId válido no campo de valor." } end
		sessionBannedIds[uid] = nil
		local ok, err = pcall(function()
			Players:UnbanAsync({ UserIds = { uid }, ApplyToUniverse = true })
		end)
		if not ok then
			return { Success = true, Message = "Removido do ban da sessão (API: " .. tostring(err) .. ")." }
		end
		return { Success = true, Message = "Jogador UserId " .. tostring(uid) .. " desbanido!" }
	end

	-- Comandos que exigem jogador alvo online
	local target = findTargetPlayer(targetId)
	if not target then return { Success = false, Message = "Selecione um jogador online." } end

	if cmd == "Kick" then
		if target == admin then return { Success = false, Message = "Você não pode kickar a si mesmo." } end
		local reason = if #textValue > 0 then textValue else "Expulso por um Administrador."
		target:Kick(reason)
		return { Success = true, Message = target.Name .. " foi kickado." }
	elseif cmd == "Ban" then
		if target == admin then return { Success = false, Message = "Você não pode banir a si mesmo." } end
		local reason = if #textValue > 0 then textValue else "Banido por um Administrador."
		sessionBannedIds[target.UserId] = reason
		local ok, err = pcall(function()
			Players:BanAsync({
				UserIds = { target.UserId },
				Duration = -1,
				DisplayReason = reason,
				PrivateReason = "AdminPanel ban by " .. admin.Name,
				ExcludeAltAccounts = false,
				ApplyToUniverse = true,
			})
		end)
		if not ok then
			target:Kick("Banido: " .. reason)
			return { Success = true, Message = target.Name .. " banido na sessão (API: " .. tostring(err) .. ")." }
		end
		return { Success = true, Message = target.Name .. " foi BANIDO permanentemente!" }
	elseif cmd == "GiveCoins" then
		local amt = math.floor(numValue)
		if amt == 0 then amt = 100 end
		if amt > 0 then
			ProfileDataService.AddCoins(target, amt)
		else
			ProfileDataService.DeductCoins(target, math.abs(amt))
		end
		ProfileDataService.NotifyClient(target)
		return { Success = true, Message = string.format("%+d Coins para %s.", amt, target.Name) }
	elseif cmd == "GiveDiamonds" then
		local amt = math.floor(numValue)
		if amt == 0 then amt = 25 end
		if amt > 0 then
			ProfileDataService.AddDiamonds(target, amt)
		else
			ProfileDataService.DeductDiamonds(target, math.abs(amt))
		end
		ProfileDataService.NotifyClient(target)
		return { Success = true, Message = string.format("%+d Diamantes para %s.", amt, target.Name) }
	elseif cmd == "GiveFragments" then
		local inv = ProfileDataService.GetInventory(target)
		if not inv then return { Success = false, Message = "Perfil não carregado." } end
		local amt = math.max(1, math.floor(if numValue > 0 then numValue else 5))
		for _, item in ipairs(CatalogItems.GetAllItems()) do
			if item.Rarity == "Impossible" then ProfileDataService.AddFragment(target, item.Id, amt) end
		end
		for _, w in ipairs(WeaponsData.GetAll()) do
			if w.Rarity == "Impossible" then ProfileDataService.AddFragment(target, w.Id, amt) end
		end
		ProfileDataService.NotifyClient(target)
		return {
			Success = true,
			Message = string.format("+%d Fragmentos Impossíveis adicionados para %s.", amt, target.Name),
		}
	elseif cmd == "GiveRolls" then
		local inv = ProfileDataService.GetInventory(target)
		if not inv then return { Success = false, Message = "Perfil não carregado." } end
		local amt = math.max(1, math.floor(if numValue ~= 0 then numValue else 50))
		inv.TotalRolls.Cosmetics = (inv.TotalRolls.Cosmetics or 0) + amt
		ProfileDataService.NotifyClient(target)
		return { Success = true, Message = string.format("+%d Giros adicionados para %s.", amt, target.Name) }
	elseif cmd == "SetLuck" then
		local inv = ProfileDataService.GetInventory(target)
		if not inv then return { Success = false, Message = "Perfil não carregado." } end
		local mult = math.clamp(if numValue > 0 then numValue else 1, 1, 100000)
		inv.LuckMultiplier = mult
		ProfileDataService.NotifyClient(target)
		return { Success = true, Message = string.format("Sorte de %s definida para x%s.", target.Name, tostring(mult)) }
	elseif cmd == "UnlockAll" then
		for _, item in ipairs(CatalogItems.GetAllItems()) do
			ProfileDataService.AddCosmetic(target, item.Category, item.Id, item.AssetId)
		end
		for _, w in ipairs(WeaponsData.GetAll()) do
			ProfileDataService.AddGear(target, w.Id, w.AssetModelId)
		end
		ProfileDataService.NotifyClient(target)
		return { Success = true, Message = "Todos os itens desbloqueados para " .. target.Name .. "!" }
	elseif cmd == "Freeze" then
		local char = target.Character
		local root = if char then char:FindFirstChild("HumanoidRootPart") else nil
		if not root or not root:IsA("BasePart") then
			return { Success = false, Message = "Personagem do alvo indisponível." }
		end
		root.Anchored = not root.Anchored
		return { Success = true, Message = target.Name .. (if root.Anchored then " congelado!" else " descongelado!") }
	elseif cmd == "Goto" then
		local aRoot = if admin.Character then admin.Character:FindFirstChild("HumanoidRootPart") else nil
		local tRoot = if target.Character then target.Character:FindFirstChild("HumanoidRootPart") else nil
		if not aRoot or not aRoot:IsA("BasePart") or not tRoot or not tRoot:IsA("BasePart") then
			return { Success = false, Message = "Personagens indisponíveis." }
		end
		aRoot.CFrame = tRoot.CFrame * CFrame.new(0, 0, 4)
		return { Success = true, Message = "Teleportado até " .. target.Name .. "." }
	elseif cmd == "Bring" then
		local aRoot = if admin.Character then admin.Character:FindFirstChild("HumanoidRootPart") else nil
		local tRoot = if target.Character then target.Character:FindFirstChild("HumanoidRootPart") else nil
		if not aRoot or not aRoot:IsA("BasePart") or not tRoot or not tRoot:IsA("BasePart") then
			return { Success = false, Message = "Personagens indisponíveis." }
		end
		tRoot.CFrame = aRoot.CFrame * CFrame.new(0, 0, -4)
		return { Success = true, Message = target.Name .. " puxado até você." }
	elseif cmd == "SetSpeed" then
		local hum = if target.Character then target.Character:FindFirstChildOfClass("Humanoid") else nil
		if not hum then return { Success = false, Message = "Humanoid não encontrado." } end
		local spd = math.clamp(if numValue > 0 then numValue else 16, 4, 200)
		hum.WalkSpeed = spd
		return { Success = true, Message = string.format("WalkSpeed de %s = %d.", target.Name, spd) }
	elseif cmd == "Heal" then
		local hum = if target.Character then target.Character:FindFirstChildOfClass("Humanoid") else nil
		if not hum then return { Success = false, Message = "Humanoid não encontrado." } end
		hum.Health = hum.MaxHealth
		return { Success = true, Message = target.Name .. " curado!" }
	elseif cmd == "Kill" then
		local hum = if target.Character then target.Character:FindFirstChildOfClass("Humanoid") else nil
		if not hum then return { Success = false, Message = "Humanoid não encontrado." } end
		hum.Health = 0
		return { Success = true, Message = target.Name .. " eliminado." }
	elseif cmd == "DataReset" then
		local ok = ProfileDataService.ResetProfile(target)
		if not ok then return { Success = false, Message = "Perfil de " .. target.Name .. " não carregado." } end
		return { Success = true, Message = "DataReset completo aplicado em " .. target.Name .. "!" }
	elseif cmd == "ToggleAdmin" then
		if target == admin then return { Success = false, Message = "Você não pode alterar seu próprio ADM." } end
		if game.CreatorType == Enum.CreatorType.User and game.CreatorId > 0 and target.UserId == game.CreatorId then
			return { Success = false, Message = "Não é possível remover o ADM do dono do jogo." }
		end
		local nowAdmin = not AdminService.IsAdmin(target)
		if nowAdmin then
			ADMIN_USER_IDS[target.UserId] = true
		else
			ADMIN_USER_IDS[target.UserId] = nil
			if ADMIN_USERNAMES[target.Name] then ADMIN_USERNAMES[target.Name] = nil end
		end
		RemotesRegistry.Get().Admin.AdminStatusChanged:FireClient(target, nowAdmin)
		return {
			Success = true,
			Message = target.Name .. (if nowAdmin then " agora é ADM!" else " perdeu o ADM."),
		}
	end

	return { Success = false, Message = "Comando desconhecido: " .. cmd }
end

function AdminService.Init()
	local remotes = RemotesRegistry.Get()
	remotes.Admin.CheckAdmin.OnServerInvoke = function(player: Player): boolean
		return AdminService.IsAdmin(player)
	end
	remotes.Admin.ExecuteCommand.OnServerInvoke = executeCommand

	Players.PlayerAdded:Connect(function(player: Player)
		local reason = sessionBannedIds[player.UserId]
		if reason then player:Kick("Banido: " .. reason) end
	end)
end

return AdminService
