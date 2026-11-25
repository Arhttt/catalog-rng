--!strict
-- VoxelVolcano.luau
-- Vulcão monumental em colunas voxel escalonadas (fiel à referência):
-- • Cone côncavo de colunas de basalto/obsidiana com relevo orgânico irregular e borda de cratera serrilhada
-- • Transição natural de blocos de terra/tufo marrom na saia inferior
-- • Caldeira de magma incandescente com fumaça vulcânica e brasas
-- • Rio principal de lava em zigue-zague descendo degrau por degrau pela fenda frontal até o lago de lava
-- • 2 fissuras secundárias de lava brilhando nas encostas laterais.

local WP = require(script.Parent.WorldPrimitives)

local VoxelVolcano = {}

local BASALT_SHADES = {
	Color3.fromRGB(24, 24, 30),
	Color3.fromRGB(32, 31, 38),
	Color3.fromRGB(40, 38, 46),
	Color3.fromRGB(28, 28, 34),
}

local EARTH_SHADES = {
	Color3.fromRGB(108, 72, 46),
	Color3.fromRGB(92, 60, 40),
	Color3.fromRGB(124, 84, 54),
}

local LAVA_HOT = Color3.fromRGB(255, 198, 52)
local LAVA_CORE = Color3.fromRGB(255, 102, 22)

local function wrapAngleDiff(a: number, b: number): number
	local d = (a - b + math.pi) % (math.pi * 2) - math.pi
	return math.abs(d)
end

-- Constrói o Vulcão Voxel em `center` com a face principal da cascata de lava apontada para `frontAngleRad`
function VoxelVolcano.Build(parent: Instance, center: Vector3, frontAngleRad: number)
	local model = Instance.new("Model")
	model.Name = "VoxelVolcano"
	model.Parent = parent

	local cell = 5.4
	local maxGrid = 11
	local maxHeight = 102
	local sideFissureAng = frontAngleRad + 0.92
	local sideFissure2Ang = frontAngleRad - 1.08

	for gx = -maxGrid, maxGrid do
		for gz = -maxGrid, maxGrid do
			local r = math.sqrt(gx * gx + gz * gz)
			local ang = math.atan2(gz, gx)
			local hash = math.abs((gx * 37 + gz * 59 + gx * gz * 11) % 100)

			-- Raio externo irregular monumental (~118 studs de diâmetro, ~102 studs de altura!)
			local maxR = 10.3 + math.sin(ang * 3 + 0.6) * 0.72 + math.cos(ang * 5 - 0.4) * 0.52
			if r <= maxR then
				local wx = center.X + gx * cell
				local wz = center.Z + gz * cell

				-- Caldeira central funda com magma incandescente (r < 2.35, sem sobreposição)
				if r < 2.35 then
					local calMicro = ((hash % 5) - 2) * 0.03
					WP.Part({
						Name = "CalderaLava",
						Size = Vector3.new(cell - 0.01, 4.5, cell - 0.01),
						CFrame = CFrame.new(wx, center.Y + maxHeight - 12.0 + calMicro, wz),
						Color = if r < 1.3 then LAVA_HOT else LAVA_CORE,
						Material = Enum.Material.Neon,
						CanCollide = false,
						Parent = model,
					})
				else
					-- Perfil côncavo monumental de vulcão (micro-offset de altura garante ZERO Z-fighting!)
					local t = math.clamp((r - 2.3) / (maxR - 2.3), 0, 1)
					local smoothH = maxHeight * math.pow(1 - t, 1.38)
					local jitter = ((hash % 4) - 1.5) * 2.4
					local microH = ((hash % 9) - 4) * 0.035
					local colH = math.max(3.5, math.floor((smoothH + jitter) / 4.2) * 4.2 + 3.5) + microH

					-- Sinuosidade do rio principal de lava + fenda na borda da cratera
					local mainRiverAng = frontAngleRad + math.sin(r * 0.92) * 0.19
					local mainAngularWidth = 0.25 / math.max(0.55, r * 0.22)
					local onMainRiver = wrapAngleDiff(ang, mainRiverAng) < mainAngularWidth

					-- Fissuras secundárias estreitas nas laterais
					local side1Ang = sideFissureAng + math.sin(r * 1.15) * 0.14
					local onSide1 = (r > 2.8 and r < maxR - 0.5)
						and wrapAngleDiff(ang, side1Ang) < (0.14 / math.max(0.6, r * 0.24))
					local side2Ang = sideFissure2Ang + math.cos(r * 1.05) * 0.12
					local onSide2 = (r > 3.6 and r < maxR - 0.7)
						and wrapAngleDiff(ang, side2Ang) < (0.12 / math.max(0.6, r * 0.26))

					if onMainRiver then
						-- Canal de lava principal contínuo em cascata degrau por degrau (sem sobreposição coplanar!)
						local riverH = math.max(2.0, colH - 4.4)
						local flowH = math.min(riverH + 2.8, 12.5)
						local bedH = math.max(1.2, riverH - 3.6)
						WP.Part({
							Name = "LavaBed",
							Size = Vector3.new(cell - 0.02, bedH, cell - 0.02),
							CFrame = CFrame.new(wx, center.Y + bedH * 0.5, wz),
							Color = BASALT_SHADES[1],
							Material = Enum.Material.Basalt,
							Parent = model,
						})
						WP.Part({
							Name = "LavaFlow",
							Size = Vector3.new(cell - 0.06, flowH, cell - 0.06),
							CFrame = CFrame.new(wx, center.Y + riverH + 1.8 - flowH * 0.42, wz),
							Color = if hash % 4 == 0 then LAVA_HOT else LAVA_CORE,
							Material = Enum.Material.Neon,
							CanCollide = false,
							Parent = model,
						})
						WP.Part({
							Name = "LavaStreak",
							Size = Vector3.new(cell * 0.46, flowH + 0.5, cell * 0.46),
							CFrame = CFrame.new(wx, center.Y + riverH + 2.0 - flowH * 0.42, wz),
							Color = LAVA_HOT,
							Material = Enum.Material.Neon,
							CanCollide = false,
							Parent = model,
						})
					elseif onSide1 or onSide2 then
						-- Fissura incandescente correndo pela encosta
						local fissH = math.max(2.2, colH - 2.2)
						WP.Part({
							Name = "FissureRock",
							Size = Vector3.new(cell - 0.02, fissH, cell - 0.02),
							CFrame = CFrame.new(wx, center.Y + fissH * 0.5, wz),
							Color = BASALT_SHADES[2],
							Material = Enum.Material.Basalt,
							Parent = model,
						})
						WP.Part({
							Name = "FissureLava",
							Size = Vector3.new(cell * 0.62, 5.4, cell * 0.62),
							CFrame = CFrame.new(wx, center.Y + fissH - 0.8, wz),
							Color = LAVA_CORE,
							Material = Enum.Material.Neon,
							CanCollide = false,
							Parent = model,
						})
					else
						-- Coluna voxel de basalto escuro (largura exata cell - 0.01 = zero Z-fighting!)
						local isEarthSkirt = (colH <= 14.5 and (hash % 3 ~= 0) and r > maxR - 2.6)
						local col = if isEarthSkirt
							then EARTH_SHADES[(hash % #EARTH_SHADES) + 1]
							else BASALT_SHADES[(hash % #BASALT_SHADES) + 1]
						local mat = if isEarthSkirt then Enum.Material.Slate else Enum.Material.Basalt

						WP.Part({
							Name = "VolcCol",
							Size = Vector3.new(cell - 0.01, colH, cell - 0.01),
							CFrame = CFrame.new(wx, center.Y + colH * 0.5, wz),
							Color = col,
							Material = mat,
							Parent = model,
						})
					end
				end
			end
		end
	end

	-- Delta de lava se espalhando na base frontal do vulcão gigante
	local dirX, dirZ = math.cos(frontAngleRad), math.sin(frontAngleRad)
	for step = 0, 5 do
		local dist = 54 + step * 5.2
		local wiggle = math.sin(step * 1.3) * 3.2
		local px = center.X + dirX * dist - dirZ * wiggle
		local pz = center.Z + dirZ * dist + dirX * wiggle
		local w = 8.4 - step * 0.9
		WP.Part({
			Name = "LavaDelta_" .. tostring(step),
			Size = Vector3.new(w, 0.75, w),
			CFrame = CFrame.new(px, center.Y + 0.36 + step * 0.03, pz),
			Color = if step <= 1 then LAVA_HOT else LAVA_CORE,
			Material = Enum.Material.Neon,
			CanCollide = false,
			Parent = model,
		})
	end

	-- Emissor de fumaça vulcânica monumental + brasas subindo da caldeira
	local vent = WP.Part({
		Name = "CalderaVent",
		Size = Vector3.new(18, 1, 18),
		CFrame = CFrame.new(center.X, center.Y + maxHeight - 7.0, center.Z),
		Color = LAVA_CORE,
		Transparency = 1,
		CanCollide = false,
		Parent = model,
	})
	WP.AddLight(vent, LAVA_CORE, 75, 2.5)

	local smoke = Instance.new("ParticleEmitter")
	smoke.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 132, 64)),
		ColorSequenceKeypoint.new(0.45, Color3.fromRGB(162, 118, 104)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(128, 128, 136)),
	})
	smoke.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 6.5),
		NumberSequenceKeypoint.new(0.6, 14.0),
		NumberSequenceKeypoint.new(1, 22.0),
	})
	smoke.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.42),
		NumberSequenceKeypoint.new(0.5, 0.60),
		NumberSequenceKeypoint.new(1, 1.0),
	})
	smoke.Speed = NumberRange.new(7, 15)
	smoke.Lifetime = NumberRange.new(3.5, 5.5)
	smoke.Rate = 20
	smoke.SpreadAngle = Vector2.new(20, 20)
	smoke.Parent = vent

	local embers = Instance.new("ParticleEmitter")
	embers.Color = ColorSequence.new(LAVA_HOT, LAVA_CORE)
	embers.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.05), NumberSequenceKeypoint.new(1, 0) })
	embers.Speed = NumberRange.new(12, 26)
	embers.Lifetime = NumberRange.new(1.8, 3.4)
	embers.Rate = 30
	embers.SpreadAngle = Vector2.new(28, 28)
	embers.Parent = vent
end

return VoxelVolcano
