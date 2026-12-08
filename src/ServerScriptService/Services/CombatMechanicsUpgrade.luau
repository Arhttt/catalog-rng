--!strict
-- CombatMechanicsUpgrade.luau
-- Upgrades determinísticos e server-authoritative portados da mescla híbrida:
--   • Parry Perfeito (0.15s ao iniciar Block, anti-spam 1.5s, stun 0.65s no atacante)
--   • Crítico Determinístico 1.5x (Backstab arco traseiro 120° ou Sweetspot nos 30% externos)
--   • Combo Scaling justo (100% / 85% / 70% / 50%) para evitar stunlock infinito

local CombatMechanicsUpgrade = {}

CombatMechanicsUpgrade.PARRY_WINDOW = 0.15
CombatMechanicsUpgrade.PARRY_ANTI_SPAM_COOLDOWN = 1.50
CombatMechanicsUpgrade.PARRY_STUN_DURATION = 0.65
CombatMechanicsUpgrade.CRIT_MULTIPLIER = 1.5
CombatMechanicsUpgrade.BACKSTAB_COS_THRESHOLD = math.cos(math.rad(60)) -- 120° traseiro
CombatMechanicsUpgrade.SWEETSPOT_OUTER_FRACTION = 0.30
CombatMechanicsUpgrade.COMBO_RESET_SECONDS = 3.0

local COMBO_TIERS: { { MaxHits: number, Multiplier: number } } = {
	{ MaxHits = 4, Multiplier = 1.00 },
	{ MaxHits = 8, Multiplier = 0.85 },
	{ MaxHits = 12, Multiplier = 0.70 },
	{ MaxHits = math.huge, Multiplier = 0.50 },
}

type ParryState = {
	WindowEnd: number,
	NextAllowed: number,
}

type ComboState = {
	Hits: number,
	LastHitTime: number,
}

local parryStates: { [any]: ParryState } = setmetatable({}, { __mode = "k" }) :: any
local comboStates: { [any]: ComboState } = setmetatable({}, { __mode = "k" }) :: any

local function isFinite(n: number): boolean
	return type(n) == "number" and n == n and math.abs(n) ~= math.huge
end

function CombatMechanicsUpgrade.OnBlockStart(entityKey: any, now: number): boolean
	if entityKey == nil or not isFinite(now) then return false end
	local state = parryStates[entityKey]
	if not state then
		state = { WindowEnd = 0, NextAllowed = 0 }
		parryStates[entityKey] = state
	end
	if now < state.NextAllowed then
		state.WindowEnd = 0
		return false
	end
	state.WindowEnd = now + CombatMechanicsUpgrade.PARRY_WINDOW
	state.NextAllowed = now + CombatMechanicsUpgrade.PARRY_ANTI_SPAM_COOLDOWN
	return true
end

function CombatMechanicsUpgrade.TryConsumeParry(entityKey: any, now: number): boolean
	if entityKey == nil or not isFinite(now) then return false end
	local state = parryStates[entityKey]
	if not state or state.WindowEnd <= 0 then return false end
	if now <= state.WindowEnd then
		state.WindowEnd = 0
		return true
	end
	state.WindowEnd = 0
	return false
end

function CombatMechanicsUpgrade.EvaluateCrit(
	attackerPos: Vector3,
	targetPos: Vector3,
	targetLook: Vector3,
	rangeVal: number,
	skipSweetspot: boolean?
): (boolean, ("Backstab" | "Sweetspot")?)
	local rawToAttacker = Vector3.new(attackerPos.X - targetPos.X, 0, attackerPos.Z - targetPos.Z)
	local dist = rawToAttacker.Magnitude
	local flatLook = Vector3.new(targetLook.X, 0, targetLook.Z)

	if dist > 0.05 and flatLook.Magnitude > 0.05 then
		local dot = flatLook.Unit:Dot(rawToAttacker.Unit)
		-- targetLook aponta para frente do alvo; atacante atrás => dot <= -cos(60°) = -0.5
		if dot <= -CombatMechanicsUpgrade.BACKSTAB_COS_THRESHOLD then return true, "Backstab" end
	end

	if skipSweetspot ~= true and isFinite(rangeVal) and rangeVal >= 4 then
		local innerLimit = rangeVal * (1.0 - CombatMechanicsUpgrade.SWEETSPOT_OUTER_FRACTION)
		local outerLimit = rangeVal * 1.20
		if dist >= innerLimit and dist <= outerLimit then return true, "Sweetspot" end
	end

	return false, nil
end

function CombatMechanicsUpgrade.RegisterComboHit(targetKey: any, now: number): (number, number)
	if targetKey == nil or not isFinite(now) then return 1, 1.0 end
	local state = comboStates[targetKey]
	if not state or (now - state.LastHitTime) > CombatMechanicsUpgrade.COMBO_RESET_SECONDS then
		state = { Hits = 1, LastHitTime = now }
		comboStates[targetKey] = state
	else
		state.Hits += 1
		state.LastHitTime = now
	end

	local mult = 0.50
	for _, tier in ipairs(COMBO_TIERS) do
		if state.Hits <= tier.MaxHits then
			mult = tier.Multiplier
			break
		end
	end
	return state.Hits, mult
end

function CombatMechanicsUpgrade.ClearEntity(entityKey: any)
	if entityKey == nil then return end
	parryStates[entityKey] = nil
	comboStates[entityKey] = nil
end

function CombatMechanicsUpgrade.ResetAll()
	table.clear(parryStates)
	table.clear(comboStates)
end

return CombatMechanicsUpgrade
