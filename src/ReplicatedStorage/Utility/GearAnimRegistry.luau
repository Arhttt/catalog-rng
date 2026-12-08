--!strict
-- GearAnimRegistry.luau
-- Animações FK puras em R6 para todas as 29 Gears (15 AnimFamilies + 16 SkillKinds).
-- Inclui Idle, Walk, Run, Jump/Fall, Equip, Block, BlockedHit, Combo M1 (4 golpes +
-- Uppercut/Downslam), M2 (Guard Break), todas as Skills [E]/[R] e pulso virtual em
-- RightGearGrip / LeftGearGrip. Usa conjugação exata (c0Rot:Inverse() * R * c0Rot).

local GearAnimClips = require(script.Parent:WaitForChild("GearAnimClips"))

local GearAnimRegistry = {}

export type RigPose = {
	RootPos: Vector3,
	Torso: CFrame,
	Head: CFrame,
	RightArm: CFrame,
	LeftArm: CFrame,
	RightLeg: CFrame,
	LeftLeg: CFrame,
	RightWrist: CFrame,
	LeftWrist: CFrame,
	AllowSpin: boolean?,
}

-- Convenção Roblox Arm-Space (usada em evalRunPose/evalWalkPose):
-- pitchX < 0 -> levanta/aponta PARA FRENTE (-Z) | pitchX > 0 -> puxa PARA TRÁS (+Z)
-- rollY > 0 -> abre Direita (+X) / fecha Esquerda | yawZ > 0 -> gira para Esquerda (-X)
local function euler(pitchX: number, rollY: number, yawZ: number): CFrame
	return CFrame.fromEulerAnglesYXZ(-math.rad(pitchX), math.rad(yawZ), math.rad(rollY))
end

local function fromBlenderPos(bx: number, by: number, bz: number): Vector3
	return Vector3.new(-bx, bz, by)
end

local function toMotorSpace(motor: Motor6D, charRot: CFrame): CFrame
	local c0Rot = motor.C0.Rotation
	return c0Rot:Inverse() * charRot * c0Rot
end

local function smoothstep(t: number): number
	local c = math.clamp(t, 0, 1)
	return c * c * (3 - 2 * c)
end

local function _lerpNum(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- Subdivide giros acima de 115 deg em passos seguros para CFrame:Lerp nunca inverter o arco
local function lerpMultiStepYaw(yawStart: number, yawEnd: number, t: number): number
	local p = math.clamp(t, 0, 1)
	local delta = yawEnd - yawStart
	if math.abs(delta) <= 115 then return yawStart + delta * p end
	local segments = math.max(2, math.ceil(math.abs(delta) / 110))
	local segFloat = p * segments
	local idx = math.min(segments - 1, math.floor(segFloat))
	local frac = segFloat - idx
	local a = yawStart + delta * (idx / segments)
	local b = yawStart + delta * ((idx + 1) / segments)
	return a + (b - a) * frac
end

-- Curva 4 fases TSB: Antecipacao (0..0.24), Estalo Ativo (0.24..0.52), Hold (0.52..0.72), Recovery (0.72..1.0)
local function swingEnvelope(t: number, windFrac: number?): (number, number)
	local wf = windFrac or 0.24
	local p = math.clamp(t, 0, 1)
	if p < wf then
		local k = smoothstep(p / wf)
		return 1, k -- fase 1: idle -> windup
	elseif p < 0.52 then
		local k = 1 - (1 - math.clamp((p - wf) / (0.52 - wf), 0, 1)) ^ 3
		return 2, k -- fase 2: windup -> impact (explosivo)
	elseif p < 0.74 then
		return 3, 1 -- fase 3: impacto/follow-through firme
	else
		local k = smoothstep((p - 0.74) / 0.26)
		return 4, k -- fase 4: impact -> recovery (idle)
	end
end

local function blendPoses(a: RigPose, b: RigPose, alpha: number, customTorso: CFrame?): RigPose
	local t = math.clamp(alpha, 0, 1)
	return {
		RootPos = a.RootPos:Lerp(b.RootPos, t),
		Torso = customTorso or a.Torso:Lerp(b.Torso, t),
		Head = a.Head:Lerp(b.Head, t),
		RightArm = a.RightArm:Lerp(b.RightArm, t),
		LeftArm = a.LeftArm:Lerp(b.LeftArm, t),
		RightLeg = a.RightLeg:Lerp(b.RightLeg, t),
		LeftLeg = a.LeftLeg:Lerp(b.LeftLeg, t),
		RightWrist = a.RightWrist:Lerp(b.RightWrist, t),
		LeftWrist = a.LeftWrist:Lerp(b.LeftWrist, t),
		AllowSpin = a.AllowSpin or b.AllowSpin,
	}
end

local function makePose(
	rPos: Vector3,
	torso: CFrame,
	head: CFrame,
	rArm: CFrame,
	lArm: CFrame,
	rLeg: CFrame,
	lLeg: CFrame,
	rWrist: CFrame?,
	lWrist: CFrame?,
	allowSpin: boolean?
): RigPose
	return {
		RootPos = rPos,
		Torso = torso,
		Head = head,
		RightArm = rArm,
		LeftArm = lArm,
		RightLeg = rLeg,
		LeftLeg = lLeg,
		RightWrist = rWrist or CFrame.identity,
		LeftWrist = lWrist or CFrame.identity,
		AllowSpin = allowSpin,
	}
end

-- =============================================================================
-- POSTURAS DE BRAÇO / TRONCO / PULSO POR FAMÍLIA (Idle & Walk & Run)
-- =============================================================================
local function getIdleUpper(family: string, b: number): (CFrame, CFrame, CFrame, CFrame, CFrame)
	if family == "Katana" then
		-- Postura iaijutsu baixa na cintura, lâmina pronta
		return euler(5, 0, 18 + b * 1.5),
			euler(-4, 0, -16),
			euler(-28 + b * 2, 18, -14),
			euler(-22, -16, 12),
			euler(10, 0, 0)
	elseif family == "Greatsword" or family == "Hammer" then
		-- Espadão / Martelo apoiado com autoridade sobre o ombro direito
		return euler(3, 0, 22 + b * 1.5),
			euler(-2, 0, -20),
			euler(-136 + b * 2, 24, -14),
			euler(-26, -14, 14),
			euler(-14, 0, -8)
	elseif family == "Daggers" then
		-- Assassino inclinado, duas adagas abertas em X
		return euler(8, 0, 12 + b * 1.8),
			euler(-5, 0, -10),
			euler(-34 + b * 2.5, 22, -16),
			euler(-34 - b * 2.5, -22, 16),
			euler(12, 0, 0)
	elseif family == "Shield" then
		-- Espada pronta na direita, Escudo Korblox cobrindo o flanco esquerdo frontal
		return euler(4, 0, -14 + b * 1.2),
			euler(-3, 0, 12),
			euler(-28 + b * 2, 16, -8),
			euler(-52 + b * 1.5, 18, 22),
			euler(8, 0, 0)
	elseif family == "Pistol" or family == "Rifle" then
		-- Mira pronta à frente sem bloquear visão
		return euler(4, 0, 16 + b), euler(-3, 0, -14), euler(-78 + b * 1.5, -6, 6), euler(-46, -24, 20), CFrame.identity
	elseif family == "Blowgun" then
		return euler(5, 0, 10 + b),
			euler(-4, 0, -10),
			euler(-36 + b * 1.5, 14, -8),
			euler(-28, -18, 12),
			CFrame.identity
	elseif family == "Rocket" then
		-- Lança-foguetes apoiado no ombro direito
		return euler(2, 0, 14 + b),
			euler(-2, 0, -12),
			euler(-84 + b * 1.5, 14, -6),
			euler(-28, -14, 14),
			CFrame.identity
	elseif family == "Throw" then
		return euler(4, 0, 10 + b), euler(-3, 0, -8), euler(-32 + b * 2, 18, -10), euler(-20, -14, 10), CFrame.identity
	elseif family == "Staff" then
		-- Cajado firme vertical/diagonal com topo para cima
		return euler(3, 0, 12 + b),
			euler(-2, 0, -10),
			euler(-44 + b * 2, 16, -12),
			euler(-20, -16, 12),
			euler(-18, 0, 0)
	elseif family == "Potion" then
		return euler(3, 0, 8 + b), euler(-2, 0, -6), euler(-42 + b * 2.5, 10, -8), euler(-16, -12, 8), CFrame.identity
	elseif family == "Coil" then
		-- Braço direito solto exibindo a mola (punho fechado / postura boxeadora)
		return euler(6, 0, 16 + b * 1.5),
			euler(-4, 0, -14),
			euler(-48 + b * 2.5, 16, -12),
			euler(-44 - b * 2.0, -18, 14),
			CFrame.identity
	elseif family == "Boombox" then
		-- Golden Boombox apoiada no ombro direito balançando no beat
		return euler(-2 + b * 2, 0, -8),
			euler(2 + b * 2.5, 4 * b, 10),
			euler(-122 + b * 3, 18, -10),
			euler(-22, -16, 12),
			CFrame.identity
	end
	-- Sword padrão: postura duelista R6 (espada apontada pra frente-baixo, braço livre relaxado)
	return euler(4, 0, 12 + b * 1.5),
		euler(-3, 0, -10),
		euler(-24 + b * 2.0, 20, -10),
		euler(-16 - b * 1.5, -14, 10),
		euler(12, 0, 0)
end

local function getBlockUpper(family: string): (CFrame, CFrame, CFrame, CFrame, CFrame)
	if family == "Shield" then
		return euler(6, 0, -24), euler(-4, 0, 22), euler(-42, 28, -14), euler(-88, 32, 34), euler(0, 0, 0)
	elseif family == "Greatsword" or family == "Hammer" then
		return euler(8, 0, 14), euler(-6, 0, -12), euler(-94, -36, 26), euler(-78, 32, -24), euler(-25, 0, 35)
	elseif family == "Daggers" then
		return euler(8, 0, 0), euler(-5, 0, 0), euler(-86, -28, 22), euler(-86, 28, -22), euler(-10, 0, 0)
	elseif family == "Coil" then
		return euler(8, 0, -12), euler(-5, 0, 10), euler(-96, -26, 24), euler(-96, 26, -24), CFrame.identity
	end
	return euler(6, 0, -16), euler(-4, 0, 14), euler(-92, -32, 24), euler(-74, 30, -22), euler(-18, 0, 38)
end

function GearAnimRegistry.EvalLocomotion(
	family: string,
	state: "Idle" | "Walk" | "Run" | "Jump" | "Fall" | "Block" | "BlockedHit",
	phase: number,
	velY: number
): RigPose
	local s = math.sin(phase)
	local _c = math.cos(phase)

	if state == "Block" or state == "BlockedHit" then
		local recoil = if state == "BlockedHit" then 10 else 0
		local torso, head, rArm, lArm, rWrist = getBlockUpper(family)
		return makePose(
			Vector3.new(0, -0.08, 0.08 * (recoil / 10)),
			torso * euler(-recoil, 0, 0),
			head,
			rArm * euler(recoil, 0, 0),
			lArm * euler(recoil, 0, 0),
			euler(-14, 6, -6),
			euler(16, -6, 6),
			rWrist
		)
	end

	if state == "Jump" or state == "Fall" then
		local rising = velY > 2.0 or state == "Jump"
		local t, h, ra, _la, rw = getIdleUpper(family, 0)
		local legR = if rising then euler(-30, 5, 0) else euler(-18, 6, 0)
		local legL = if rising then euler(20, -5, 0) else euler(24, -6, 0)
		local rArm = if family == "Greatsword"
				or family == "Hammer"
				or family == "Boombox"
				or family == "Rocket"
			then ra
			else euler(-48, 22, -10)
		return makePose(
			Vector3.zero,
			t * euler(if rising then 10 else 18, 0, 0),
			h,
			rArm,
			euler(-52, -20, 10),
			legR,
			legL,
			rw
		)
	end

	if state == "Run" then
		local _s2 = math.sin(2 * phase)
		local c2 = math.cos(2 * phase)
		local stride = s + 0.18 * math.sin(3 * phase)
		local bobZ = 0.08 + 0.18 * -c2
		local rLeg = euler(-60 * stride + 4, 4, 0)
		local lLeg = euler(60 * stride + 4, -4, 0)

		local rArm: CFrame
		local lArm = euler(58 * stride - 10, -14, 8)
		local rWrist = CFrame.identity
		local torso = euler(22 + 3 * -c2, 5 * s, -12 * s)
		local head = euler(-18, -3 * s, 10 * s)

		if family == "Sword" or family == "Katana" then
			-- Corrida anime estilosa com espada puxada para trás-direita
			rArm = euler(46 + 6 * s, 32, -16)
			rWrist = euler(-14, 0, 0)
		elseif family == "Daggers" then
			rArm = euler(48 + 8 * s, 28, -14)
			lArm = euler(48 - 8 * s, -28, 14)
			rWrist = euler(-12, 0, 0)
		elseif family == "Greatsword" or family == "Hammer" or family == "Boombox" or family == "Rocket" then
			local _, _, baseRa, _, baseRw = getIdleUpper(family, s * 0.6)
			rArm = baseRa * euler(4 * s, 0, 0)
			rWrist = baseRw
			torso = euler(16 + 2 * -c2, 4 * s, -8 * s)
		elseif family == "Shield" then
			rArm = euler(42 + 6 * s, 26, -12)
			lArm = euler(-54, 18, 20)
		elseif family == "Pistol" or family == "Rifle" then
			rArm = euler(-66 + 4 * s, -4, 6)
		else
			rArm = euler(-58 * stride + 4, 16, -6)
		end

		return makePose(
			fromBlenderPos(-0.08 * s, -0.10 * -c2, bobZ),
			torso,
			head,
			rArm,
			lArm,
			rLeg,
			lLeg,
			rWrist,
			CFrame.identity
		)
	end

	if state == "Walk" then
		local bobZ = math.abs(s) * 0.07
		local rLeg = euler(-28 * s + 2, 2, 0)
		local lLeg = euler(28 * s + 2, -2, 0)
		local _, _, baseRa, baseLa, baseRw = getIdleUpper(family, s * 0.4)
		local rArm: CFrame
		if family == "Sword" or family == "Katana" or family == "Daggers" then
			rArm = euler(20 + 6 * s, 24, -10)
		elseif family == "Coil" then
			rArm = euler(-24 * s, 10, -4)
		else
			rArm = baseRa * euler(5 * s, 0, 0)
		end
		local lArm = if family == "Shield" then baseLa else euler(24 * s, -10, 4)
		return makePose(
			fromBlenderPos(-0.05 * s, 0, bobZ),
			euler(5, 2.5 * s, -6 * s),
			euler(-3, -1.5 * s, 4 * s),
			rArm,
			lArm,
			rLeg,
			lLeg,
			baseRw
		)
	end

	-- Idle respiração suave
	local torso, head, rArm, lArm, rWrist = getIdleUpper(family, s)
	return makePose(Vector3.new(0, 0.03 * s, 0), torso, head, rArm, lArm, euler(5, 5, -4), euler(-6, -5, 4), rWrist)
end

-- =============================================================================
-- ANIMAÇÃO DE EQUIPAR (0.28s)
-- =============================================================================
function GearAnimRegistry.EvalEquip(family: string, t: number): RigPose
	local p = math.clamp(t, 0, 1)
	local k = math.sin(p * math.pi)
	local idle = GearAnimRegistry.EvalLocomotion(family, "Idle", 0, 0)
	local drawArm: CFrame
	local drawWrist = CFrame.identity
	if family == "Katana" or family == "Sword" or family == "Greatsword" then
		drawArm = euler(-78 * k - 22 * (1 - k), 36 * k + 18 * (1 - k), -24 * k)
		drawWrist = euler(20 * k, 0, 0)
	elseif family == "Potion" or family == "Throw" then
		drawArm = euler(-95 * k - 35 * (1 - k), 14, -8)
	elseif family == "Shield" then
		drawArm = euler(-65 * k, 22, -10)
		return makePose(
			idle.RootPos,
			idle.Torso,
			idle.Head,
			drawArm,
			euler(-80 * k - 48 * (1 - k), 24, 24),
			idle.RightLeg,
			idle.LeftLeg
		)
	else
		drawArm = euler(-84 * k - 30 * (1 - k), 12, -8)
	end
	return makePose(
		idle.RootPos,
		idle.Torso * euler(6 * k, 0, -18 * k),
		idle.Head,
		drawArm,
		idle.LeftArm,
		idle.RightLeg,
		idle.LeftLeg,
		drawWrist
	)
end

-- =============================================================================
-- COMBO M1 (4 GOLPES + UPPERCUT / DOWNSLAM) & M2 POR ARQUÉTIPOS
-- =============================================================================
function GearAnimRegistry.EvalAttack(
	family: string,
	weaponId: string,
	kind: "M1" | "M2",
	step: number,
	variant: string?,
	t: number,
	basePose: RigPose
): RigPose
	local clip = GearAnimClips.GetAttackClip(family, weaponId, kind, step, variant)
	if clip then return GearAnimClips.Sample(clip, t, basePose) end

	local phaseIdx, k =
		swingEnvelope(t, if kind == "M2" or family == "Greatsword" or family == "Hammer" then 0.30 else 0.22)

	-- Helper para interpolar entre Idle -> Wind -> Hit -> Idle dentro das 4 fases
	local function eval4Phase(windPose: RigPose, hitPose: RigPose): RigPose
		if phaseIdx == 1 then
			return blendPoses(basePose, windPose, k)
		elseif phaseIdx == 2 then
			return blendPoses(windPose, hitPose, k)
		elseif phaseIdx == 3 then
			return hitPose
		else
			return blendPoses(hitPose, basePose, k)
		end
	end

	-- 1. Armas de Fogo (Pistol, Rifle, Blowgun, Rocket, Throw) + healing_potion arremessado
	if family == "Pistol" or family == "Rifle" then
		local recoil = if phaseIdx == 1
			then -0.15 * k
			elseif phaseIdx == 2 then math.sin(k * math.pi)
			else (if phaseIdx == 3 then 0.25 else 0.25 * (1 - k))
		local wind = makePose(
			Vector3.new(0, -0.04, 0),
			euler(4, 0, 26),
			euler(-2, 0, -24),
			euler(-92, -6, 6),
			euler(-58, -28, 22),
			euler(-10, 6, -6),
			euler(12, -6, 6),
			CFrame.identity
		)
		local shot = makePose(
			Vector3.new(0, -0.05, 0.14),
			euler(-6, 0, 22),
			euler(4, 0, -20),
			euler(-118 - (if kind == "M2" then 18 else 0), -6, 10),
			euler(-68, -26, 22),
			euler(-12, 6, -6),
			euler(14, -6, 6),
			euler(14 * math.max(0, recoil), 0, 0)
		)
		return eval4Phase(wind, shot)
	elseif family == "Blowgun" then
		local aim = makePose(
			Vector3.new(0, -0.06, 0),
			euler(8, 0, 14),
			euler(-4, 0, -12),
			euler(-96, -24, 34), -- eleva o tubo na linha da boca
			euler(-72, -16, 18),
			euler(-10, 6, -4),
			euler(12, -6, 4)
		)
		local puff = makePose(
			Vector3.new(0, -0.08, 0.08),
			euler(2, 0, 12),
			euler(4, 0, -10),
			euler(-106, -22, 32),
			euler(-78, -16, 18),
			euler(-10, 6, -4),
			euler(12, -6, 4)
		)
		return eval4Phase(aim, puff)
	elseif family == "Rocket" then
		local aim = makePose(
			Vector3.new(0, -0.05, 0.06),
			euler(4, 0, 20),
			euler(-2, 0, -18),
			euler(-94, 14, -6),
			euler(-48, -20, 22),
			euler(-12, 6, -6),
			euler(16, -6, 6)
		)
		local blast = makePose(
			Vector3.new(0, -0.10, 0.26),
			euler(-18, 0, 16),
			euler(12, 0, -14),
			euler(-122, 16, -6),
			euler(-64, -22, 22),
			euler(-22, 6, -6),
			euler(26, -6, 6),
			euler(16, 0, 0)
		)
		return eval4Phase(aim, blast)
	elseif family == "Throw" or (family == "Potion" and weaponId == "healing_potion") then
		local wind = makePose(
			Vector3.new(0, -0.05, 0.08),
			euler(-8, 0, 42),
			euler(4, 0, -36),
			euler(48, 34, -18),
			euler(-55, -24, 24),
			euler(-14, 6, -6),
			euler(16, -6, 6)
		)
		local throwPose = makePose(
			Vector3.new(0, -0.10, -0.22),
			euler(22, 0, -34),
			euler(-12, 0, 30),
			euler(-96, -18, 22),
			euler(24, -24, -14),
			euler(18, 6, 4),
			euler(-22, -6, -4),
			euler(42, 0, 0)
		)
		return eval4Phase(wind, throwPose)
	end

	-- 2. Finisher M1 #4 especial: Uppercut / Downslam
	if kind == "M2" or variant == "Downslam" then
		local isHeavy = (family == "Greatsword" or family == "Hammer")
		local wind = makePose(
			Vector3.new(0, 0.08, 0.12),
			euler(-14, 0, 20),
			euler(10, 0, -16),
			euler(-166, 16, -8),
			if isHeavy then euler(-142, -16, 12) else euler(-68, -22, 18),
			euler(-16, 5, -4),
			euler(20, -5, 4),
			euler(-16, 0, 0)
		)
		local slam = makePose(
			Vector3.new(0, -0.24, -0.34),
			euler(28, 0, -24),
			euler(-14, 0, 20),
			euler(-34, -18, 20),
			if isHeavy then euler(-42, 22, -18) else euler(32, -24, -14),
			euler(26, 6, 6),
			euler(-28, -6, -6),
			euler(56, 0, 0)
		)
		return eval4Phase(wind, slam)
	elseif variant == "Uppercut" then
		local wind = makePose(
			Vector3.new(0, -0.16, 0.10),
			euler(16, 0, 32),
			euler(-8, 0, -26),
			euler(28, 42, -18),
			euler(-32, -22, 16),
			euler(-20, 6, -6),
			euler(24, -6, 6)
		)
		local hit = makePose(
			Vector3.new(0, 0.22, -0.26),
			euler(-18, 0, -34),
			euler(12, 0, 30),
			euler(-154, -22, 26),
			euler(32, -24, -16),
			euler(18, 5, 4),
			euler(-22, -5, -4),
			euler(24, 0, 0)
		)
		return eval4Phase(wind, hit)
	end

	-- 3. Staffs (Cajados): conjuração mágica com avanço do cajado à frente
	if family == "Staff" then
		if step == 1 or step == 3 then
			local wind = makePose(
				Vector3.zero,
				euler(-6, 0, 26),
				euler(4, 0, -22),
				euler(-46, 36, -14),
				euler(-44, -22, 16),
				euler(-10, 5, -4),
				euler(12, -5, 4),
				euler(-10, 0, 0)
			)
			local cast = makePose(
				Vector3.new(0, -0.06, -0.18),
				euler(14, 0, -28),
				euler(-8, 0, 24),
				euler(-98, -20, 22),
				euler(-18, -20, 10),
				euler(14, 5, 4),
				euler(-16, -5, -4),
				euler(58, 0, 0)
			)
			return eval4Phase(wind, cast)
		elseif step == 2 then
			local wind = makePose(
				Vector3.zero,
				euler(10, 0, -24),
				euler(-4, 0, 20),
				euler(-86, -30, 24),
				euler(-30, -20, 12),
				euler(10, 5, 4),
				euler(-12, -5, -4),
				euler(-10, 0, 0)
			)
			local cast = makePose(
				Vector3.new(0, -0.08, -0.20),
				euler(14, 0, 30),
				euler(-6, 0, -24),
				euler(-88, 54, -22),
				euler(-42, -24, 18),
				euler(-12, 5, -4),
				euler(14, -5, 4),
				euler(58, 0, 0)
			)
			return eval4Phase(wind, cast)
		else
			-- 4º M1: cajado erguido -> crava para frente disparando orbe
			local wind = makePose(
				Vector3.new(0, 0.08, 0.08),
				euler(-12, 0, 12),
				euler(10, 0, -10),
				euler(-158, 12, -8),
				euler(-82, -20, 18),
				euler(-14, 5, -4),
				euler(16, -5, 4),
				euler(-10, 0, 0)
			)
			local slam = makePose(
				Vector3.new(0, -0.16, -0.28),
				euler(24, 0, -18),
				euler(-12, 0, 16),
				euler(-68, -14, 14),
				euler(18, -22, -12),
				euler(22, 6, 4),
				euler(-24, -6, -4),
				euler(58, 0, 0)
			)
			return eval4Phase(wind, slam)
		end
	end

	-- 4. Dual-Wield Daggers: cortes alternados super rápidos entre Braço Direito & Esquerdo + X final
	if family == "Daggers" then
		if step == 1 then
			-- Adaga direita corta diagonal R -> L
			local w = makePose(
				Vector3.zero,
				euler(8, 0, 30),
				euler(-4, 0, -26),
				euler(-78, 56, -16),
				euler(-32, -24, 16),
				euler(-12, 5, -4),
				euler(14, -5, 4),
				euler(-12, 0, 0)
			)
			local h = makePose(
				Vector3.new(0, -0.08, -0.20),
				euler(14, 0, -32),
				euler(-8, 0, 28),
				euler(-92, -34, 28),
				euler(20, -22, -10),
				euler(14, 5, 4),
				euler(-16, -5, -4),
				euler(38, 0, 0)
			)
			return eval4Phase(w, h)
		elseif step == 2 then
			-- Adaga ESQUERDA corta diagonal L -> R!
			local w = makePose(
				Vector3.zero,
				euler(8, 0, -30),
				euler(-4, 0, 26),
				euler(-32, 24, -16),
				euler(-78, -56, 16),
				euler(12, 5, 4),
				euler(-14, -5, -4),
				CFrame.identity,
				euler(-12, 0, 0)
			)
			local h = makePose(
				Vector3.new(0, -0.08, -0.20),
				euler(14, 0, 32),
				euler(-8, 0, -28),
				euler(20, 22, 10),
				euler(-92, 34, -28),
				euler(-14, 5, -4),
				euler(16, -5, 4),
				CFrame.identity,
				euler(38, 0, 0)
			)
			return eval4Phase(w, h)
		elseif step == 3 then
			-- Corte duplo em tesoura (X cruzado) com as duas adagas
			local w = makePose(
				Vector3.new(0, -0.10, 0.08),
				euler(12, 0, 0),
				euler(-6, 0, 0),
				euler(-62, 68, -24),
				euler(-62, -68, 24),
				euler(-14, 6, -4),
				euler(16, -6, 4),
				euler(-12, 0, 0),
				euler(-12, 0, 0)
			)
			local h = makePose(
				Vector3.new(0, -0.10, -0.28),
				euler(18, 0, 0),
				euler(-10, 0, 0),
				euler(-92, -36, 30),
				euler(-92, 36, -30),
				euler(18, 6, 4),
				euler(-20, -6, -4),
				euler(48, 0, 0),
				euler(48, 0, 0)
			)
			return eval4Phase(w, h)
		else
			-- 4º M1: Giro completo 360° cortando com as duas lâminas abertas
			local yaw = lerpMultiStepYaw(-45, 340, math.clamp((t - 0.12) / 0.68, 0, 1))
			local spinPose = makePose(
				Vector3.new(0, -0.12, -0.24),
				euler(16, 4, yaw),
				euler(-8, 0, -yaw * 0.25),
				euler(-88, 36, -18),
				euler(-88, -36, 18),
				euler(14, 6, yaw),
				euler(-16, -6, yaw),
				euler(38, 0, 0),
				euler(38, 0, 0),
				true
			)
			if t < 0.15 then
				return blendPoses(basePose, spinPose, t / 0.15)
			elseif t > 0.78 then
				return blendPoses(spinPose, basePose, (t - 0.78) / 0.22)
			end
			return spinPose
		end
	end

	-- 5. Shield (Korblox Sword & Shield): M1 #3 faz SHIELD BASH físico com o braço esquerdo!
	if family == "Shield" and step == 3 then
		local wind = makePose(
			Vector3.new(0, -0.06, 0.10),
			euler(8, 0, -34),
			euler(-4, 0, 28),
			euler(24, 28, -14),
			euler(-72, -36, 22),
			euler(-14, 6, -4),
			euler(16, -6, 4)
		)
		local bash = makePose(
			Vector3.new(0, -0.12, -0.34),
			euler(20, 0, 38),
			euler(-10, 0, -34),
			euler(32, 26, -12),
			euler(-104, 26, -18),
			euler(-16, 6, -4),
			euler(22, -6, 4),
			CFrame.identity,
			euler(0, -18, 0)
		)
		return eval4Phase(wind, bash)
	end

	-- 6. Coils (Speed/Gravity Coil) & Boombox: Socos / Batidas estilizadas
	if family == "Coil" or family == "Boombox" then
		if step == 1 then
			local w = makePose(
				Vector3.zero,
				euler(8, 0, 32),
				euler(-4, 0, -28),
				euler(18, 20, -10),
				euler(-52, -16, 14),
				euler(-10, 5, -4),
				euler(12, -5, 4)
			)
			local h = makePose(
				Vector3.new(0, -0.08, -0.22),
				euler(16, 0, -36),
				euler(-8, 0, 32),
				euler(-96, -14, 18),
				euler(24, -18, -12),
				euler(16, 5, 4),
				euler(-18, -5, -4)
			)
			return eval4Phase(w, h)
		elseif step == 2 then
			local w = makePose(
				Vector3.zero,
				euler(8, 0, -32),
				euler(-4, 0, 28),
				euler(-48, 18, -12),
				euler(20, -20, 10),
				euler(10, 5, 4),
				euler(-12, -5, -4)
			)
			local h = makePose(
				Vector3.new(0, -0.08, -0.22),
				euler(16, 0, 36),
				euler(-8, 0, -32),
				euler(24, 18, 12),
				euler(-96, 14, -18),
				euler(-16, 5, -4),
				euler(18, -5, 4)
			)
			return eval4Phase(w, h)
		elseif step == 3 then
			-- Gancho ascendente direito
			local w = makePose(
				Vector3.new(0, -0.14, 0.08),
				euler(14, 0, 26),
				euler(-6, 0, -22),
				euler(22, 34, -16),
				euler(-36, -18, 14),
				euler(-16, 5, -4),
				euler(18, -5, 4)
			)
			local h = makePose(
				Vector3.new(0, 0.06, -0.24),
				euler(-10, 0, -28),
				euler(6, 0, 24),
				euler(-144, -18, 22),
				euler(28, -22, -14),
				euler(14, 5, 4),
				euler(-16, -5, -4)
			)
			return eval4Phase(w, h)
		else
			-- Haymaker giratório 360°
			local yaw = lerpMultiStepYaw(-40, 340, math.clamp((t - 0.12) / 0.66, 0, 1))
			local spinPose = makePose(
				Vector3.new(0, -0.10, -0.28),
				euler(18, 6, yaw),
				euler(-8, 0, -yaw * 0.2),
				euler(-96, 18, -16),
				euler(26, -24, 14),
				euler(16, 6, yaw),
				euler(-18, -6, yaw),
				CFrame.identity,
				CFrame.identity,
				true
			)
			if t < 0.14 then
				return blendPoses(basePose, spinPose, t / 0.14)
			elseif t > 0.78 then
				return blendPoses(spinPose, basePose, (t - 0.78) / 0.22)
			end
			return spinPose
		end
	end

	-- 7. Swords, Katana, Greatswords, Hammers, Potions Melee (combo 4 hits característico)
	local heavy = (family == "Greatsword" or family == "Hammer")
	local lArmSupport = if heavy then euler(-78, 26, -22) else euler(-14, -18, 10)

	if step == 1 then
		-- Corte diagonal alto Direita -> Esquerda
		local w = makePose(
			Vector3.new(0, -0.05, 0.08),
			euler(-6, 0, 34),
			euler(4, 0, -28),
			euler(-118, 52, -20),
			euler(-36, -20, 14),
			euler(-12, 5, -4),
			euler(14, -5, 4),
			euler(-14, 0, -14)
		)
		local h = makePose(
			Vector3.new(0, -0.10, -0.22),
			euler(14, 0, -38),
			euler(-8, 0, 34),
			euler(-78, -32, 28),
			lArmSupport,
			euler(16, 5, 4),
			euler(-18, -5, -4),
			euler(36, 0, 22)
		)
		return eval4Phase(w, h)
	elseif step == 2 then
		-- Corte reverso Esquerda -> Direita (backhand fluido)
		local w = makePose(
			Vector3.new(0, -0.06, 0.04),
			euler(10, 0, -38),
			euler(-4, 0, 32),
			euler(-84, -36, 32),
			euler(14, -20, -10),
			euler(10, 5, 4),
			euler(-12, -5, -4),
			euler(-18, 0, 24)
		)
		local h = makePose(
			Vector3.new(0, -0.10, -0.24),
			euler(14, 0, 36),
			euler(-8, 0, -32),
			euler(-86, 66, -24),
			euler(-34, -22, 16),
			euler(-14, 5, -4),
			euler(16, -5, 4),
			euler(34, 0, -24)
		)
		return eval4Phase(w, h)
	elseif step == 3 then
		-- Corte ascendente diagonal (Katana saca baixo-quadril; outros cortam de baixo p/ cima)
		local w = makePose(
			Vector3.new(0, -0.14, 0.08),
			euler(16, 0, 26),
			euler(-8, 0, -22),
			euler(-26, 44, -14),
			euler(-26, -18, 12),
			euler(-16, 5, -4),
			euler(18, -5, 4),
			euler(-10, 0, 0)
		)
		local h = makePose(
			Vector3.new(0, 0.04, -0.26),
			euler(-6, 0, -26),
			euler(4, 0, 22),
			euler(-142, -20, 22),
			euler(20, -20, -12),
			euler(14, 5, 4),
			euler(-16, -5, -4),
			euler(32, 0, 0)
		)
		return eval4Phase(w, h)
	else
		-- 4º M1 Finisher: Sword/Katana fazem giro 360° limpo (subdividido <= 115 deg); Greatsword/Hammer fazem Overhead Cleave pesado
		if heavy then
			local w = makePose(
				Vector3.new(0, 0.10, 0.14),
				euler(-16, 0, 16),
				euler(10, 0, -14),
				euler(-168, 18, -10),
				euler(-144, -18, 12),
				euler(-16, 5, -4),
				euler(20, -5, 4),
				euler(-18, 0, 0)
			)
			local h = makePose(
				Vector3.new(0, -0.22, -0.34),
				euler(28, 0, -22),
				euler(-14, 0, 18),
				euler(-36, -16, 18),
				euler(-42, 22, -16),
				euler(26, 6, 4),
				euler(-28, -6, -4),
				euler(54, 0, 0)
			)
			return eval4Phase(w, h)
		else
			local yaw = lerpMultiStepYaw(-35, 340, math.clamp((t - 0.12) / 0.68, 0, 1))
			local spinPose = makePose(
				Vector3.new(0, -0.10, -0.26),
				euler(14, 6, yaw),
				euler(-6, 0, -yaw * 0.2),
				euler(-88, 42, -18),
				euler(18, -28, 12),
				euler(14, 6, yaw),
				euler(-16, -6, yaw),
				euler(38, 0, -18),
				CFrame.identity,
				true
			)
			if t < 0.14 then
				return blendPoses(basePose, spinPose, t / 0.14)
			elseif t > 0.78 then
				return blendPoses(spinPose, basePose, (t - 0.78) / 0.22)
			end
			return spinPose
		end
	end
end

-- =============================================================================
-- SKILLS [E] E [R] — ANIMAÇÕES PRÓPRIAS PARA TODOS OS 16 SkillKinds
-- =============================================================================
function GearAnimRegistry.EvalSkill(
	family: string,
	weaponId: string,
	skillKind: string,
	t: number,
	basePose: RigPose,
	slot: number?
): RigPose
	local phaseIdx, k = swingEnvelope(t, 0.24)
	local function eval4Phase(windPose: RigPose, hitPose: RigPose): RigPose
		if phaseIdx == 1 then
			return blendPoses(basePose, windPose, k)
		elseif phaseIdx == 2 then
			return blendPoses(windPose, hitPose, k)
		elseif phaseIdx == 3 then
			return hitPose
		else
			return blendPoses(hitPose, basePose, k)
		end
	end

	-- Poses especiais dedicadas por WeaponId + Slot (1 = [E], 2 = [R])
	if weaponId == "ronin_katana" and slot == 1 then
		-- Postura Iaijutsu baixa na cintura -> estalo explosivo após o corte
		local crouch = makePose(
			Vector3.new(0, -0.22, 0.08),
			euler(28, 0, 46),
			euler(-14, 0, -40),
			euler(-18, 28, -28),
			euler(-46, -24, 24),
			euler(-24, 8, -4),
			euler(26, -8, 4),
			euler(14, 0, 0)
		)
		local snap = makePose(
			Vector3.new(0, -0.10, -0.34),
			euler(18, 0, -48),
			euler(-10, 0, 42),
			euler(-86, -42, 34),
			euler(28, -26, -16),
			euler(18, 6, 4),
			euler(-20, -6, -4),
			euler(46, 0, 18)
		)
		return eval4Phase(crouch, snap)
	elseif
		(
			weaponId == "illumina"
			or weaponId == "red_hyperlaser"
			or weaponId == "crimson_staff"
			or weaponId == "ivory_periastron"
			or weaponId == "rainbow_periastron"
		) and slot == 2
	then
		-- Ergue arma para o céu invocando o ataque orbital / meteoro / espadas celestiais
		local hoist = makePose(
			Vector3.new(0, -0.08, 0.06),
			euler(-14, 0, 18),
			euler(18, 0, -14),
			euler(-164, 14, -8),
			euler(-78, -22, 18),
			euler(-14, 5, -4),
			euler(16, -5, 4),
			euler(-14, 0, 0)
		)
		local release = makePose(
			Vector3.new(0, -0.14, -0.22),
			euler(14, 0, -20),
			euler(-6, 0, 16),
			euler(-104, -10, 14),
			euler(-52, -24, 18),
			euler(16, 5, 4),
			euler(-18, -5, -4),
			euler(52, 0, 0)
		)
		return eval4Phase(hoist, release)
	elseif weaponId == "epicsauce" and (slot == 2 or skillKind == "FlameCone") then
		-- Inclina cabeça para trás e dispara Baforada Infernal na altura da boca
		local inhale = makePose(
			Vector3.new(0, -0.06, 0.08),
			euler(-18, 0, 0),
			euler(-28, 0, 0),
			euler(-36, 26, -14),
			euler(-36, -26, 14),
			euler(-10, 5, -4),
			euler(12, -5, 4)
		)
		local breath = makePose(
			Vector3.new(0, -0.10, -0.24),
			euler(24, 0, 0),
			euler(10, 0, 0),
			euler(-32, 38, -18),
			euler(-32, -38, 18),
			euler(14, 6, 4),
			euler(-16, -6, -4)
		)
		return eval4Phase(inhale, breath)
	elseif weaponId == "golden_boombox" and slot == 2 then
		-- Ergue Boombox acima do ombro no compasso até o Bass Drop
		local wind = makePose(
			Vector3.new(0, 0.06, 0),
			euler(-10, 0, -14),
			euler(6, 0, 12),
			euler(-154, 16, -10),
			euler(-44, -22, 16),
			euler(-10, 5, -4),
			euler(12, -5, 4)
		)
		local drop = makePose(
			Vector3.new(0, -0.22, -0.14),
			euler(20, 0, 14),
			euler(-10, 0, -12),
			euler(-82, 24, -12),
			euler(-78, -28, 18),
			euler(18, 8, 4),
			euler(-20, -8, -4)
		)
		return eval4Phase(wind, drop)
	elseif weaponId == "subspace_tripmine" and slot == 2 then
		-- Puxão interno da implosão -> abertura explosiva warp
		local pull = makePose(
			Vector3.new(0, -0.14, 0.08),
			euler(16, 0, 0),
			euler(-8, 0, 0),
			euler(-74, -36, 28),
			euler(-74, 36, -28),
			euler(-14, 6, -4),
			euler(16, -6, 4)
		)
		local burst = makePose(
			Vector3.new(0, 0.08, -0.16),
			euler(-16, 0, 0),
			euler(12, 0, 0),
			euler(-92, 54, -28),
			euler(-92, -54, 28),
			euler(14, 8, 4),
			euler(-16, -8, -4)
		)
		return eval4Phase(pull, burst)
	elseif weaponId == "korblox_shield" and slot == 1 then
		-- Escudo Korblox plantado à frente em investida pesada
		local brace = makePose(
			Vector3.new(0, -0.10, 0.12),
			euler(12, 0, -32),
			euler(-6, 0, 26),
			euler(26, 26, -12),
			euler(-84, 18, 22),
			euler(-14, 6, -4),
			euler(16, -6, 4)
		)
		local charge = makePose(
			Vector3.new(0, -0.14, -0.34),
			euler(22, 0, 24),
			euler(-10, 0, -20),
			euler(32, 24, -10),
			euler(-98, 26, -18),
			euler(18, 6, 4),
			euler(-22, -6, -4),
			CFrame.identity,
			euler(0, -16, 0)
		)
		return eval4Phase(brace, charge)
	end

	if skillKind == "DrinkBuff" then
		-- Poção: eleva braço direito + inclina pulso e cabeça suavemente para levar o bocal à boca sem atravessar rosto
		local p = math.clamp(t, 0, 1)
		local sip = math.sin(math.min(p * 1.15, 1) * math.pi)
		return makePose(
			Vector3.zero,
			euler(-10 * sip, 0, 8 * sip),
			euler(-22 * sip, 0, -6 * sip),
			euler(-28 * (1 - sip) - 118 * sip, 12 * (1 - sip) - 18 * sip, -8 * (1 - sip) + 28 * sip),
			euler(-18, -14, 10),
			euler(5, 5, -4),
			euler(-6, -5, 4),
			euler(-46 * sip, 0, 10 * sip)
		)
	elseif skillKind == "Cyclone" then
		-- Giro contínuo 720° em passos <= 115 deg com braços/espada abertos
		local yaw = lerpMultiStepYaw(0, 720, math.clamp((t - 0.08) / 0.76, 0, 1))
		local spin = makePose(
			Vector3.new(0, -0.10, 0),
			euler(14, 8, yaw),
			euler(-6, 0, -yaw * 0.1),
			euler(-88, 34, -14),
			if family == "Daggers" or family == "Coil" then euler(-88, -34, 14) else euler(-42, -32, 16),
			euler(12, 8, yaw),
			euler(-14, -8, yaw),
			euler(34, 0, 0),
			euler(28, 0, 0),
			true
		)
		if t < 0.10 then
			return blendPoses(basePose, spin, t / 0.10)
		elseif t > 0.84 then
			return blendPoses(spin, basePose, (t - 0.84) / 0.16)
		end
		return spin
	elseif skillKind == "Lunge" or skillKind == "BlinkStrike" then
		local wind = makePose(
			Vector3.new(0, -0.14, 0.12),
			euler(18, 0, 38),
			euler(-10, 0, -34),
			euler(28, 32, -16),
			euler(-58, -18, 16),
			euler(-18, 6, -6),
			euler(22, -6, 6),
			euler(-12, 0, 0)
		)
		local lunge = makePose(
			Vector3.new(0, -0.18, -0.40),
			euler(26, 0, -36),
			euler(-14, 0, 32),
			euler(-96, -12, 16),
			euler(36, -26, -18),
			euler(24, 6, 4),
			euler(-26, -6, -4),
			euler(68, 0, 0)
		)
		return eval4Phase(wind, lunge)
	elseif skillKind == "Uppercut" then
		local wind = makePose(
			Vector3.new(0, -0.18, 0.10),
			euler(18, 0, 34),
			euler(-10, 0, -28),
			euler(30, 40, -18),
			euler(-36, -20, 14),
			euler(-22, 6, -6),
			euler(26, -6, 6)
		)
		local lift = makePose(
			Vector3.new(0, 0.24, -0.26),
			euler(-20, 0, -38),
			euler(14, 0, 34),
			euler(-158, -22, 26),
			euler(32, -24, -14),
			euler(18, 5, 4),
			euler(-22, -5, -4),
			euler(24, 0, 0)
		)
		return eval4Phase(wind, lift)
	elseif skillKind == "Slam" or skillKind == "MeteorSlam" or skillKind == "Nova" then
		local apexY = if skillKind == "MeteorSlam" then 0.35 else 0.12
		local wind = makePose(
			Vector3.new(0, apexY, 0.10),
			euler(-18, 0, 10),
			euler(12, 0, -8),
			euler(-168, 16, -8),
			euler(-138, -16, 10),
			euler(-24, 5, -4),
			euler(26, -5, 4),
			euler(-18, 0, 0)
		)
		local smash = makePose(
			Vector3.new(0, -0.26, -0.34),
			euler(30, 0, -14),
			euler(-16, 0, 12),
			euler(-36, -12, 14),
			euler(-38, 16, -14),
			euler(26, 6, 4),
			euler(-28, -6, -4),
			euler(58, 0, 0)
		)
		return eval4Phase(wind, smash)
	elseif skillKind == "ShieldBastion" then
		local wind = makePose(
			Vector3.new(0, -0.06, 0.10),
			euler(8, 0, -34),
			euler(-4, 0, 28),
			euler(16, 28, -14),
			euler(-78, -32, 22),
			euler(-14, 6, -4),
			euler(16, -6, 4)
		)
		local bash = makePose(
			Vector3.new(0, -0.10, -0.26),
			euler(14, 0, 28),
			euler(-8, 0, -24),
			euler(-42, 26, -14),
			euler(-104, 24, -20),
			euler(-14, 6, -4),
			euler(18, -6, 4),
			CFrame.identity,
			euler(0, -18, 0)
		)
		return eval4Phase(wind, bash)
	elseif skillKind == "Beam" or skillKind == "FlameCone" or skillKind == "Barrage" then
		local isStaff = (family == "Staff")
		local wind = makePose(
			Vector3.new(0, -0.06, 0.08),
			euler(6, 0, 26),
			euler(-4, 0, -22),
			euler(-76, 18, -10),
			euler(-58, -22, 18),
			euler(-12, 6, -4),
			euler(14, -6, 4),
			if isStaff then euler(-10, 0, 0) else CFrame.identity
		)
		local fire = makePose(
			Vector3.new(0, -0.08, 0.14),
			euler(-4, 0, 18),
			euler(4, 0, -16),
			euler(-102, -4, 12),
			euler(-74, -20, 18),
			euler(-14, 6, -4),
			euler(16, -6, 4),
			if isStaff then euler(64, 0, 0) else euler(8, 0, 0)
		)
		return eval4Phase(wind, fire)
	elseif skillKind == "RocketJump" then
		local wind = makePose(
			Vector3.new(0, -0.18, 0),
			euler(28, 0, 8),
			euler(-12, 0, -6),
			euler(-42, 16, -8),
			euler(-36, -18, 12),
			euler(-24, 6, -4),
			euler(26, -6, 4)
		)
		local jump = makePose(
			Vector3.new(0, 0.25, 0),
			euler(-16, 0, 0),
			euler(12, 0, 0),
			euler(-36, 22, -10),
			euler(-64, -22, 14),
			euler(-36, 6, 0),
			euler(28, -6, 0)
		)
		return eval4Phase(wind, jump)
	elseif skillKind == "ExplosiveShot" or skillKind == "SplashBomb" or skillKind == "Tripmine" then
		local isGun = (family == "Pistol" or family == "Rifle" or family == "Rocket" or family == "Blowgun")
		if isGun then
			local wind = makePose(
				Vector3.zero,
				euler(4, 0, 20),
				euler(-2, 0, -18),
				euler(-92, 6, 0),
				euler(-54, -22, 20),
				euler(-10, 6, -4),
				euler(12, -6, 4)
			)
			local blast = makePose(
				Vector3.new(0, -0.06, 0.22),
				euler(-14, 0, 16),
				euler(8, 0, -14),
				euler(-120, 8, 4),
				euler(-66, -24, 20),
				euler(-18, 6, -4),
				euler(22, -6, 4),
				euler(14, 0, 0)
			)
			return eval4Phase(wind, blast)
		else
			local wind = makePose(
				Vector3.zero,
				euler(-10, 0, 38),
				euler(6, 0, -32),
				euler(44, 32, -16),
				euler(-52, -22, 22),
				euler(-12, 6, -4),
				euler(14, -6, 4)
			)
			local lob = makePose(
				Vector3.new(0, -0.10, -0.22),
				euler(20, 0, -32),
				euler(-10, 0, 28),
				euler(-98, -16, 20),
				euler(22, -22, -14),
				euler(16, 6, 4),
				euler(-20, -6, -4),
				euler(40, 0, 0)
			)
			return eval4Phase(wind, lob)
		end
	end

	return basePose
end

function GearAnimRegistry.GetActionDuration(
	kind: string,
	family: string,
	skillKind: string?,
	swingSpeed: number,
	weaponId: string?,
	step: number?,
	variant: string?
): number
	local spd = math.clamp(swingSpeed or 1.0, 0.72, 1.40)
	if kind == "M1" or kind == "M2" then
		local clipDur = GearAnimClips.GetActionDuration(family, weaponId, kind, step, variant, spd)
		if clipDur then return clipDur end
	end
	if kind == "Skill" then
		if skillKind == "Cyclone" then
			return 0.72
		elseif skillKind == "MeteorSlam" then
			return 0.68
		elseif skillKind == "DrinkBuff" then
			return 0.65
		elseif skillKind == "Slam" or skillKind == "Nova" then
			return 0.56
		else
			return 0.48
		end
	elseif kind == "M2" then
		return 0.52 / spd
	elseif family == "Greatsword" or family == "Hammer" then
		return 0.46 / spd
	elseif family == "Daggers" or family == "Coil" then
		return 0.34 / spd
	else
		return 0.40 / spd
	end
end

-- =============================================================================
-- APLICAÇÃO SEGURA NO R6 (Conjungação C0 + Clamp RootJoint + Pulsos Virtuais)
-- =============================================================================
function GearAnimRegistry.ApplyPose(
	motors: { [string]: Motor6D },
	cache: { [string]: CFrame },
	pose: RigPose,
	alpha: number
)
	local rootJoint = motors.RootJoint or motors["Root Hip"]
	if rootJoint and rootJoint.Parent then
		local torsoRot = pose.Torso
		if not pose.AllowSpin then
			local rx, ry, rz = torsoRot:ToEulerAnglesYXZ()
			rx = math.clamp(rx, -0.44, 0.42)
			rz = math.clamp(rz, -0.22, 0.22)
			torsoRot = CFrame.fromEulerAnglesYXZ(rx, ry, rz)
		end
		local rotTarget = toMotorSpace(rootJoint, torsoRot)
		local posLocal = rootJoint.C0.Rotation:Inverse() * pose.RootPos
		local target = CFrame.new(posLocal) * rotTarget
		local prev = cache.RootJoint or rootJoint.Transform
		local nextCF = prev:Lerp(target, alpha)
		cache.RootJoint = nextCF
		rootJoint.Transform = nextCF
	end

	local jointMap: { { Name: string, Rot: CFrame } } = {
		{ Name = "Neck", Rot = pose.Head },
		{ Name = "Right Hip", Rot = pose.RightLeg },
		{ Name = "Left Hip", Rot = pose.LeftLeg },
		{ Name = "Right Shoulder", Rot = pose.RightArm },
		{ Name = "Left Shoulder", Rot = pose.LeftArm },
	}
	for _, item in ipairs(jointMap) do
		local m = motors[item.Name]
		if m and m.Parent then
			local target = toMotorSpace(m, item.Rot)
			local prev = cache[item.Name] or m.Transform
			local nextCF = prev:Lerp(target, alpha)
			cache[item.Name] = nextCF
			m.Transform = nextCF
		end
	end

	-- Pulsos virtuais (RightGearGrip & LeftGearGrip) conjugados no espaço C0 do motor
	for _, wItem in ipairs({
		{ Name = "RightGearGrip", Rot = pose.RightWrist },
		{ Name = "LeftGearGrip", Rot = pose.LeftWrist },
	}) do
		local wm = motors[wItem.Name]
		if wm and wm.Parent then
			local target = toMotorSpace(wm, wItem.Rot)
			local prev = cache[wItem.Name] or wm.Transform
			local nextCF = prev:Lerp(target, alpha)
			cache[wItem.Name] = nextCF
			wm.Transform = nextCF
		end
	end
end

return GearAnimRegistry
