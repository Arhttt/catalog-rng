--!strict
-- tests/test_services.luau
-- Testes de servico (servidor) com mocks: RollService (Pity + compra de pocao), CodesService e PvpStateService.

local roblox = require("@lune/roblox")
local Harness = require("./harness")

type AssertFn = (cond: boolean, msg: string) -> ()

local Vector3 = (roblox :: any).Vector3

-- ProfileDataService falso com um inventario em memoria por jogador.
local function fakeProfiles()
	local invs: { [any]: any } = {}
	local pds: any = { invs = invs, notified = 0 }
	function pds.Give(player: any, coins: number)
		invs[player] = {
			Coins = coins,
			Diamonds = 0,
			OwnedPotions = {},
			PityCounters = {},
			TotalRolls = {},
			SkillTree = {},
			Cosmetics = {},
			RedeemedCodes = {},
		}
		return invs[player]
	end
	function pds.GetInventory(player: any)
		return invs[player]
	end
	function pds.DeductCoins(player: any, amount: number): boolean
		local inv = invs[player]
		if not inv or inv.Coins < amount then return false end
		inv.Coins -= amount
		return true
	end
	function pds.AddCoins(player: any, amount: number)
		invs[player].Coins += amount
	end
	function pds.AddDiamonds(player: any, amount: number)
		invs[player].Diamonds += amount
	end
	function pds.AddPotion(player: any, id: string, amount: number)
		local inv = invs[player]
		inv.OwnedPotions[id] = (inv.OwnedPotions[id] or 0) + amount
	end
	function pds.NotifyClient()
		pds.notified += 1
	end
	function pds.GetEffectiveLuck()
		return 1
	end
	function pds.HasCosmeticById()
		return false
	end
	function pds.HasGear()
		return false
	end
	function pds.AddCosmetic() end
	function pds.AddGear() end
	function pds.AddFragment()
		return 1
	end
	return pds
end

local function testRollService(assertTrue: AssertFn)
	local pds = fakeProfiles()
	local ctx = Harness.new({
		["ServerScriptService/Services/ProfileDataService"] = pds,
		["ServerScriptService/Services/CustomizerService"] = { EmitGearChanged = function() end },
	})
	local EconomyConfig = ctx.load("ReplicatedStorage/Config/EconomyConfig")
	local RollService = ctx.load("ServerScriptService/Services/RollService")
	RollService.Init()
	local roll = ctx.remotes.Roll.RollRequest.OnServerInvoke
	local buy = ctx.remotes.Roll.BuyPotion.OnServerInvoke
	assertTrue(type(roll) == "function" and type(buy) == "function", "RollService.Init deve registrar Roll e BuyPotion")

	local order = EconomyConfig.RarityOrder
	local legendaryAt = EconomyConfig.PityThresholds.Legendary
	local godlyAt = EconomyConfig.PityThresholds.Godly

	-- Pity Lendario: o giro que completa o limiar garante Legendary ou melhor.
	for trial = 1, 25 do
		local p = Harness.fakePlayer("PityL" .. trial)
		local inv = pds.Give(p, 1e9)
		inv.PityCounters.Cosmetics = legendaryAt - 1
		ctx.advance(10)
		local res = roll(p, "Cosmetics")
		assertTrue(res.Success == true, "Giro com pity deve funcionar: " .. tostring(res.Error))
		if res.Success then
			assertTrue(
				(order[res.Rarity] or 0) >= order.Legendary,
				"Pity Lendario deve dar >= Legendary (veio " .. res.Rarity .. ")"
			)
			assertTrue(res.WasPity == true, "Resultado do pity deve marcar WasPity")
		end
	end

	-- Pity Godly: zera o contador ao bater o limiar maximo.
	local pg = Harness.fakePlayer("PityG")
	local invG = pds.Give(pg, 1e9)
	invG.PityCounters.Gears = godlyAt - 1
	ctx.advance(10)
	local resG = roll(pg, "Gears")
	assertTrue(resG.Success == true and (order[resG.Rarity] or 0) >= order.Godly, "Pity Godly deve dar >= Godly")
	assertTrue(resG.PityCount == 0, "Pity Godly deve zerar o contador (veio " .. tostring(resG.PityCount) .. ")")

	-- Contador sobe 1 por giro fora do limiar, sem WasPity.
	local pn = Harness.fakePlayer("PityN")
	local invN = pds.Give(pn, 1e9)
	invN.PityCounters.Cosmetics = 10
	ctx.advance(10)
	local resN = roll(pn, "Cosmetics")
	assertTrue(
		resN.Success == true and resN.PityCount == 11 and resN.WasPity == false,
		"Giro comum deve somar 1 ao pity"
	)

	-- Zero Trust do giro: tipo invalido, maquina inexistente, cooldown e saldo.
	assertTrue(roll(pn, 123).Success == false, "Giro com maquina nao-string deve falhar")
	assertTrue(roll(pn, "MaquinaFalsa").Success == false, "Giro com maquina inexistente deve falhar")
	ctx.advance(10)
	roll(pn, "Cosmetics")
	assertTrue(roll(pn, "Cosmetics").Success == false, "Giro repetido sem esperar o cooldown deve falhar")
	local pobre = Harness.fakePlayer("Pobre")
	pds.Give(pobre, 0)
	ctx.advance(10)
	if EconomyConfig.Machines.Gears.Cost > 0 then
		assertTrue(roll(pobre, "Gears").Success == false, "Giro sem coins deve falhar")
	end

	-- Compra de pocao (a mesma que a Loja usa).
	local pc = Harness.fakePlayer("Comprador")
	local small = EconomyConfig.Potions.SmallLuck
	local invC = pds.Give(pc, small.Cost * 2)
	assertTrue(buy(pc, "SmallLuck").Success == true, "Compra de SmallLuck com saldo deve funcionar")
	assertTrue(invC.OwnedPotions.SmallLuck == 1 and invC.Coins == small.Cost, "Compra deve debitar e guardar a pocao")
	assertTrue(buy(pc, "SmallLuck").Success == true, "Segunda compra com saldo exato deve funcionar")
	assertTrue(buy(pc, "SmallLuck").Success == false and invC.Coins == 0, "Compra sem saldo deve falhar sem debitar")
	assertTrue(buy(pc, 42).Success == false, "Compra com id nao-string deve falhar")
	assertTrue(buy(pc, "PocaoInventada").Success == false, "Compra de pocao inexistente deve falhar")
	for id, potion in EconomyConfig.Potions do
		if potion.DiamondCost ~= nil then
			pds.Give(pc, 1e9)
			assertTrue(buy(pc, id).Success == false, "Pocao de diamante nao pode ser comprada com coins: " .. id)
		end
	end
end

local function testCodesService(assertTrue: AssertFn)
	local pds = fakeProfiles()
	local ctx = Harness.new({ ["ServerScriptService/Services/ProfileDataService"] = pds })
	local CodesConfig = ctx.load("ReplicatedStorage/Config/CodesConfig")
	local CodesService = ctx.load("ServerScriptService/Services/CodesService")
	CodesService.Init()
	local redeem = ctx.remotes.Data.RedeemCode.OnServerInvoke
	assertTrue(type(redeem) == "function", "CodesService.Init deve registrar Data.RedeemCode")

	local entry: any = nil
	for _, e in CodesConfig.List do
		if e.Active and (e.ExpiresAt == nil or e.ExpiresAt > os.time()) and (e.Rewards.Coins or 0) > 0 then
			entry = e
			break
		end
	end
	assertTrue(entry ~= nil, "Deve existir ao menos 1 codigo ativo com Coins para o teste")
	if not entry then return end

	local p = Harness.fakePlayer("Codes")
	local inv = pds.Give(p, 0)
	local r1 = redeem(p, "  " .. string.lower(entry.Code) .. " ")
	assertTrue(r1.Success == true, "Codigo valido (com espacos/minusculas) deve resgatar: " .. tostring(r1.Error))
	assertTrue(inv.Coins == entry.Rewards.Coins, "Resgate deve creditar as Coins do codigo")
	assertTrue(redeem(p, entry.Code).Success == false, "Tentativa dentro de 1s deve cair no cooldown")
	ctx.advance(2)
	local r2 = redeem(p, entry.Code)
	assertTrue(r2.Success == false and inv.Coins == entry.Rewards.Coins, "Mesmo codigo nao pode ser resgatado 2x")
	ctx.advance(2)
	assertTrue(redeem(p, "CODIGO-QUE-NAO-EXISTE").Success == false, "Codigo inexistente deve falhar")
	ctx.advance(2)
	assertTrue(redeem(p, { "tabela" }).Success == false, "Codigo nao-string deve falhar")
	ctx.advance(2)
	local semPerfil = Harness.fakePlayer("SemPerfil")
	assertTrue(redeem(semPerfil, entry.Code).Success == false, "Sem perfil carregado deve falhar")
end

local function testPvp(assertTrue: AssertFn)
	local ctx = Harness.new()
	local PvpConfig = ctx.load("ReplicatedStorage/Config/PvpConfig")
	local Pvp = ctx.load("ServerScriptService/Services/PvpStateService")

	local zone = (roblox :: any).Instance.new("Part")
	zone.Size = Vector3.new(20, 10, 20)
	zone.CFrame = (roblox :: any).CFrame.new(0, 5, 0)
	ctx.tagged[PvpConfig.SAFE_ZONE_TAG] = { zone }

	assertTrue(PvpConfig.IsInsideSafeZone(Vector3.new(0, 3, 0), { zone }), "Ponto no centro deve estar na zona segura")
	assertTrue(not PvpConfig.IsInsideSafeZone(Vector3.new(30, 3, 0), { zone }), "Ponto fora deve estar fora da zona")

	local a = Harness.fakePlayer("A", Vector3.new(50, 3, 0))
	local b = Harness.fakePlayer("B", Vector3.new(55, 3, 0))
	assertTrue(not Pvp.PodeCausarDano(a, b), "PvP desligado por padrao: sem dano")
	assertTrue(Pvp.SetPvp(a, true).Success == true, "Ligar PvP de A")
	assertTrue(not Pvp.PodeCausarDano(a, b), "So A com PvP: sem dano")
	assertTrue(Pvp.SetPvp(b, true).Success == true, "Ligar PvP de B")
	assertTrue(Pvp.PodeCausarDano(a, b) and Pvp.PodeCausarDano(b, a), "Os dois com PvP fora da zona: dano liberado")
	assertTrue(not Pvp.PodeCausarDano(a, a), "Ninguem causa dano em si mesmo")
	b:SetPosition(Vector3.new(0, 3, 0))
	assertTrue(not Pvp.PodeCausarDano(a, b), "Alvo dentro da zona segura: sem dano")
	b:SetPosition(nil)
	assertTrue(not Pvp.PodeCausarDano(a, b), "Alvo sem personagem conta como seguro")
	b:SetPosition(Vector3.new(55, 3, 0))

	-- Combat tag: so desliga depois de 10s sem combate.
	ctx.advance(1)
	Pvp.RegisterCombat(a)
	local off = Pvp.SetPvp(a, false)
	assertTrue(off.Success == false and off.WaitSeconds == 10, "Em combate: desligar deve pedir 10s")
	assertTrue(Pvp.SetPvp(a, false).Success == false, "Spam de toggle deve ser recusado")
	ctx.advance(10.5)
	assertTrue(Pvp.SetPvp(a, false).Success == true and not Pvp.IsPvpOn(a), "Depois de 10s o PvP desliga")
	assertTrue(a:GetAttribute(PvpConfig.ATTRIBUTE_ON) == false, "Atributo PvpOn deve refletir o estado")
	assertTrue(not Pvp.PodeCausarDano(a, b), "Com A desligado: sem dano")
end

return function(assertTrue: AssertFn)
	testRollService(assertTrue)
	testCodesService(assertTrue)
	testPvp(assertTrue)
end
