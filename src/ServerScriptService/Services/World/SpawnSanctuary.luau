--!strict
-- SpawnSanctuary.luau
-- Santuário de Spawn em ruínas voxel antigas (fiel à foto de referência!):
-- • Plataforma circular elevada em blocos voxel de pedra desgastada com escombros na base
-- • 4 escadarias largas de pedra mista (clara, cobble e ardósia escura)
-- • Anéis concêntricos de pedra esculpida, musgo, tufos de grama e canais sutis de água
-- • Muros e pilares quebrados nas bordas + 8 monólitos fraturados flutuando com lascas de pedra
--   (tagueados "FloatingSpawnPillar" para animação suave de levitação no cliente)
-- • ZERO raios de luz indo para o céu!

local CollectionService = game:GetService("CollectionService")

local WP = require(script.Parent.WorldPrimitives)
local Nature = require(script.Parent.NatureProps)

local SpawnSanctuary = {}

local STONE_SHADES = {
	Color3.fromRGB(116, 120, 130),
	Color3.fromRGB(98, 102, 112),
	Color3.fromRGB(134, 138, 148),
	Color3.fromRGB(82, 86, 96),
	Color3.fromRGB(152, 156, 166),
}

local MOSS_SHADES = {
	Color3.fromRGB(108, 136, 86),
	Color3.fromRGB(90, 122, 74),
	Color3.fromRGB(122, 144, 96),
}

local function stoneColor(seed: number): Color3
	return STONE_SHADES[(math.abs(seed) % #STONE_SHADES) + 1]
end

local function stoneMat(seed: number): Enum.Material
	local m = math.abs(seed) % 3
	if m == 0 then
		return Enum.Material.Cobblestone
	elseif m == 1 then
		return Enum.Material.Slate
	else
		return Enum.Material.Rock
	end
end

-- Helper: constrói uma escadaria larga de pedra mista (idêntica à escada frontal da foto!)
local function buildGrandStaircase(parent: Instance, center: Vector3, yawDeg: number, startDist: number, topY: number)
	local baseCF = CFrame.new(center) * CFrame.Angles(0, math.rad(yawDeg), 0)
	local steps = 6
	local stepW = 14.4
	local segsAcross = 6
	local segW = stepW / segsAcross
	local stepRun = 1.95
	local stepRise = topY / steps

	for s = 1, steps do
		local yTop = s * stepRise - 0.14
		local zDist = startDist + (steps - s) * stepRun
		for ix = 1, segsAcross do
			local xOff = -stepW * 0.5 + (ix - 0.5) * segW
			local seed = s * 17 + ix * 31 + yawDeg
			local col = if s % 2 == 0 and (ix >= 2 and ix <= 5) then STONE_SHADES[5] else stoneColor(seed)
			-- Sem sobreposição em X/Z (segW/stepRun exatos) e micro-variação de altura para ZERO Z-fighting!
			local microY = ((seed % 5) - 2) * 0.018
			local hStep = math.max(0.4, yTop + microY)
			WP.Part({
				Name = "StepBlock",
				Size = Vector3.new(segW - 0.01, hStep, stepRun - 0.01),
				CFrame = baseCF * CFrame.new(xOff, hStep * 0.5, zDist),
				Color = col,
				Material = stoneMat(seed),
				Parent = parent,
			})
		end
	end

	-- Escombros caídos nas laterais da base da escada (igual aos blocos soltos na grama da foto!)
	for _, side in ipairs({ -1, 1 }) do
		for r = 1, 3 do
			local rx = side * (stepW * 0.5 + 1.4 + r * 1.3)
			local rz = startDist + (steps - 1) * stepRun - r * 1.1
			local rh = 0.7 + (r % 2) * 0.8
			WP.Part({
				Name = "BaseRubble",
				Size = Vector3.new(1.7, rh, 1.7),
				CFrame = baseCF * CFrame.new(rx, rh * 0.5, rz),
				Color = stoneColor(r * 13 + side * 7),
				Material = Enum.Material.Cobblestone,
				Parent = parent,
			})
		end
	end
end

-- Helper: constrói um monólito de pedra fraturado flutuante com lascas voando abaixo (animado no cliente!)
local function buildFloatingMonolith(parent: Instance, pos: Vector3, seed: number, heightScale: number)
	local m = Instance.new("Model")
	m.Name = "FloatingPillar_" .. tostring(seed)
	m.Parent = parent

	-- Bloco âncora central (PrimaryPart para :PivotTo suave!)
	local core = WP.Part({
		Name = "MonolithCore",
		Size = Vector3.new(3.2, 5.4 * heightScale, 3.2),
		CFrame = CFrame.new(pos),
		Color = stoneColor(seed),
		Material = Enum.Material.Cobblestone,
		CanCollide = false,
		Parent = m,
	})
	m.PrimaryPart = core

	-- Blocos voxel escalonados fraturados ao redor do núcleo (silhueta idêntica aos blocos voadores da foto!)
	local chunks = {
		{ Off = Vector3.new(1.1, 1.6 * heightScale, 0.4), Size = Vector3.new(2.2, 3.4 * heightScale, 2.2) },
		{ Off = Vector3.new(-1.0, 0.65 * heightScale, -0.7), Size = Vector3.new(2.1, 3.6 * heightScale, 2.0) },
		{ Off = Vector3.new(0.4, -2.0 * heightScale, -0.8), Size = Vector3.new(1.8, 2.6 * heightScale, 1.9) },
		{ Off = Vector3.new(-0.7, 3.1 * heightScale, 0.5), Size = Vector3.new(1.9, 2.1 * heightScale, 1.8) },
		{ Off = Vector3.new(0.9, -0.6 * heightScale, 1.1), Size = Vector3.new(1.5, 2.4 * heightScale, 1.5) },
	}
	for idx, ch in ipairs(chunks) do
		WP.Part({
			Name = "Chunk_" .. tostring(idx),
			Size = ch.Size,
			CFrame = CFrame.new(pos + ch.Off),
			Color = stoneColor(seed + idx * 11),
			Material = stoneMat(seed + idx),
			CanCollide = false,
			Parent = m,
		})
	end

	-- 3 lascas minúsculas flutuando logo abaixo do monólito (detalhe característico da foto!)
	local chips = {
		{ Off = Vector3.new(-0.8, -4.4 * heightScale, 0.6), Size = Vector3.new(0.85, 1.1, 0.85) },
		{ Off = Vector3.new(0.9, -5.4 * heightScale, -0.5), Size = Vector3.new(0.7, 0.9, 0.7) },
		{ Off = Vector3.new(-0.2, -6.5 * heightScale, -0.2), Size = Vector3.new(0.55, 0.75, 0.55) },
	}
	for idx, cp in ipairs(chips) do
		WP.Part({
			Name = "Chip_" .. tostring(idx),
			Size = cp.Size,
			CFrame = CFrame.new(pos + cp.Off),
			Color = stoneColor(seed + idx * 5),
			Material = Enum.Material.Slate,
			CanCollide = false,
			Parent = m,
		})
	end

	-- Poeira mineral super sutil caindo das pedras levitando
	local dust = Instance.new("ParticleEmitter")
	dust.Color = ColorSequence.new(Color3.fromRGB(190, 200, 214), Color3.fromRGB(140, 150, 165))
	dust.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.24), NumberSequenceKeypoint.new(1, 0) })
	dust.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
	dust.Speed = NumberRange.new(0.4, 1.2)
	dust.Acceleration = Vector3.new(0, -1.5, 0)
	dust.Lifetime = NumberRange.new(1.5, 2.8)
	dust.Rate = 4
	dust.Parent = core

	-- Atributos de levitação lidos pelo WorldAnimator no cliente (60 FPS suaves!)
	m:SetAttribute("FloatAmp", 1.15 + (seed % 4) * 0.28)
	m:SetAttribute("FloatSpeed", 0.85 + (seed % 5) * 0.14)
	m:SetAttribute("FloatPhase", (seed * 1.37) % (math.pi * 2))
	CollectionService:AddTag(m, "FloatingSpawnPillar")
end

-- Constrói o Santuário de Spawn completo no centro da ilha
function SpawnSanctuary.Build(hubFolder: Instance, center: Vector3)
	local P = WP.Palette
	local plaza = Instance.new("Model")
	plaza.Name = "SpawnPlaza"
	plaza.Parent = hubFolder

	local topY = 4.6
	local cell = 2.6
	local maxG = 9 -- raio ~23.4 studs

	-- 1. Plataforma circular voxel elevada com borda externa em blocos de pedra e miolo concêntrico com musgo
	for gx = -maxG, maxG do
		for gz = -maxG, maxG do
			local r = math.sqrt(gx * gx + gz * gz)
			local ang = math.atan2(gz, gx)
			local hash = math.abs(gx * 29 + gz * 43 + gx * gz * 7)
			local maxR = 8.45 + math.sin(ang * 4) * 0.22

			if r <= maxR then
				local wx = center.X + gx * cell
				local wz = center.Z + gz * cell
				local h = topY
				local col = stoneColor(hash)
				local mat = stoneMat(hash)

				if r > 7.45 then
					-- Borda externa esculpida levemente irregular (efeito de muralha de pedra antiga!)
					h = topY - ((hash % 3 == 0) and 0.35 or 0)
					col = stoneColor(hash + 2)
				elseif r > 5.8 then
					-- Calçada de pedra polida/cobble ao redor do pátio
					h = topY
					col = if hash % 4 == 0 then MOSS_SHADES[(hash % 3) + 1] else STONE_SHADES[5]
					mat = if hash % 4 == 0 then Enum.Material.Grass else Enum.Material.Cobblestone
				elseif r > 4.6 then
					-- Canalzinho rebaixado de pedra com musgo e água sutil (como no anel interno da foto!)
					h = topY - 0.55
					col = MOSS_SHADES[(hash % 3) + 1]
					mat = Enum.Material.Cobblestone
				elseif r > 2.6 then
					-- Anel interno elevado com pedras antigas e placas de musgo verde
					h = topY - 0.15
					if hash % 3 == 0 then
						col = MOSS_SHADES[(hash % 3) + 1]
						mat = Enum.Material.Grass
					else
						col = STONE_SHADES[3]
						mat = Enum.Material.Slate
					end
				else
					-- Miolo central do Spawn (pedra esculpida limpa, SEM raio de luz!)
					h = topY + 0.15
					col = if r < 1.2 then STONE_SHADES[5] else STONE_SHADES[1]
					mat = Enum.Material.Marble
				end

				-- Micro-variação orgânica de altura + largura exata sem sobreposição = ZERO Z-fighting!
				local microY = ((hash % 7) - 3) * 0.016
				local finalH = h + microY
				WP.Part({
					Name = "DaisCol",
					Size = Vector3.new(cell - 0.01, finalH, cell - 0.01),
					CFrame = CFrame.new(wx, center.Y + finalH * 0.5, wz),
					Color = col,
					Material = mat,
					Parent = plaza,
				})
			end
		end
	end

	-- 2. Quatro escadarias largas de pedra mista (começando fora do raio do dais para nunca sobrepor!)
	for _, yaw in ipairs({ 0, 90, 180, 270 }) do
		buildGrandStaircase(plaza, center, yaw, 23.6, topY)
	end

	-- 3. Tufos de grama e musgo crescendo nas frestas do anel interno (idêntico à foto!)
	for _, gOff in ipairs({
		Vector3.new(-7.5, topY, -6.5),
		Vector3.new(7.8, topY, -7.2),
		Vector3.new(-8.2, topY, 7.0),
		Vector3.new(6.8, topY, 7.6),
		Vector3.new(-12.5, topY, 2.2),
		Vector3.new(12.2, topY, -2.5),
		Vector3.new(-3.2, topY, -11.5),
		Vector3.new(3.8, topY, 11.2),
	}) do
		Nature.CreateGrassTuft(plaza, center + gOff)
	end

	-- 4. Ruínas de muros e pilares quebrados erguendo-se nas 4 diagonais da borda (deixando escadas 100% livres!)
	local wallAngles = { 34, 56, 124, 146, 214, 236, 304, 326 }
	for idx, deg in ipairs(wallAngles) do
		local rad = math.rad(deg)
		local isTall = (idx % 2 == 1)
		local rWall = 19.2
		local bx = center.X + math.cos(rad) * rWall
		local bz = center.Z + math.sin(rad) * rWall
		local baseH = if isTall then 11.8 else 7.6

		-- Conjunto de 4 colunas voxel escalonadas formando a parede quebrada com topo serrilhado
		for k = 0, 3 do
			local subAng = rad + (k - 1.5) * 0.115
			local sr = rWall + ((k % 2 == 0) and 0.35 or -1.05)
			local px = center.X + math.cos(subAng) * sr
			local pz = center.Z + math.sin(subAng) * sr
			local h = baseH - math.abs(k - 1.5) * 2.2 + ((idx + k) % 3) * 1.1 + k * 0.07
			local w = 2.55 - (k % 2) * 0.14
			WP.Part({
				Name = "BrokenWallCol",
				Size = Vector3.new(w, h, w),
				CFrame = CFrame.new(px, center.Y + topY + h * 0.5 + 0.04, pz),
				Color = stoneColor(idx * 7 + k * 13),
				Material = stoneMat(idx + k),
				Parent = plaza,
			})
		end

		-- Contraforte externo na parede quebrada
		WP.Part({
			Name = "OuterButtress",
			Size = Vector3.new(2.8, baseH * 0.55, 2.8),
			CFrame = CFrame.new(bx + math.cos(rad) * 2.1, center.Y + topY + baseH * 0.275, bz + math.sin(rad) * 2.1),
			Color = stoneColor(idx * 19),
			Material = Enum.Material.Cobblestone,
			Parent = plaza,
		})
	end

	-- 5. 8 Pilares / Monólitos quebrados LEVITANDO no ar acima das ruínas (com animação suave!)
	local floatingSpecs = {
		-- Camada média flutuando logo acima dos muros quebrados
		{ Deg = 38, R = 19.0, Y = 23.5, Scale = 1.05 },
		{ Deg = 142, R = 19.0, Y = 22.0, Scale = 0.98 },
		{ Deg = 218, R = 19.0, Y = 24.0, Scale = 1.08 },
		{ Deg = 322, R = 19.0, Y = 22.5, Scale = 1.00 },
		-- Camada alta flutuando ainda mais alto (como os 2 pares centrais altos da foto!)
		{ Deg = 62, R = 15.8, Y = 31.5, Scale = 0.92 },
		{ Deg = 118, R = 15.8, Y = 33.0, Scale = 0.96 },
		{ Deg = 242, R = 15.8, Y = 32.5, Scale = 0.94 },
		{ Deg = 298, R = 15.8, Y = 30.8, Scale = 0.90 },
	}
	for idx, f in ipairs(floatingSpecs) do
		local rad = math.rad(f.Deg)
		local fPos = Vector3.new(center.X + math.cos(rad) * f.R, center.Y + f.Y, center.Z + math.sin(rad) * f.R)
		buildFloatingMonolith(plaza, fPos, idx * 17 + 3, f.Scale)
	end

	-- Luz ambiente suave no chão central (apenas brilho acolhedor, sem nenhum raio vertical!)
	local centerPad = WP.Part({
		Name = "SanctuaryCenterSeal",
		Size = Vector3.new(5.6, 0.25, 5.6),
		CFrame = CFrame.new(center.X, center.Y + topY + 0.25, center.Z),
		Color = P.StoneTrim,
		Material = Enum.Material.Marble,
		Parent = plaza,
	})
	WP.AddLight(centerPad, Color3.fromRGB(235, 240, 255), 26, 0.65)

	-- SpawnLocation invisível bem no topo do centro do Santuário
	local spawnLoc = Instance.new("SpawnLocation")
	spawnLoc.Name = "RollZoneSpawnLocation"
	spawnLoc.Size = Vector3.new(10, 0.6, 10)
	spawnLoc.CFrame = CFrame.new(center.X, center.Y + topY + 0.65, center.Z)
	spawnLoc.Anchored = true
	spawnLoc.Transparency = 1
	spawnLoc.CanCollide = false
	spawnLoc.Neutral = true
	spawnLoc.Duration = 0
	spawnLoc.Parent = plaza
	CollectionService:AddTag(spawnLoc, "RollZoneSpawn")
end

return SpawnSanctuary
