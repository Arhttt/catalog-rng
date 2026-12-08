--!strict
-- DaggersAndCoilsVFX.luau
-- VFX exclusivos para Adagas, Coils e Golden Boombox:
-- ice_dagger, dual_darkhearts, speed_coil, gravity_coil, golden_boombox.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))
local P = require(Utility:WaitForChild("VFXPrimitives"))

local SwordsVFX = require(script.Parent:WaitForChild("SwordsVFX"))
type GearVFXHandler = SwordsVFX.GearVFXHandler

local DaggersAndCoilsVFX: { [string]: GearVFXHandler } = {}

-- 13. ice_dagger (Epic)
DaggersAndCoilsVFX.ice_dagger = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		local roll = if step == 1 then -26 elseif step == 2 then 26 else 0
		local cf = root.CFrame * CFrame.new(0, 0.25, -2.6) * CFrame.Angles(0, 0, math.rad(roll))
		local darkRim = Color3.fromRGB(16, 40, 62)
		P.SpawnFourLayerFlipbook({
			OriginCF = cf,
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = darkRim,
			Size = 5.6,
			Duration = 0.18,
			RotationDeg = if step == 2 then 166 else 148,
		})
		if step >= 3 or kind == "M2" then
			P.SpawnFourLayerFlipbook({
				OriginCF = root.CFrame * CFrame.new(0, 0.25, -2.6) * CFrame.Angles(0, 0, math.rad(-32)),
				Textures = P.SlashTextures,
				AccentColor = secondary,
				SecondaryColor = accent,
				DarkRimColor = darkRim,
				Size = 6.0,
				Duration = 0.19,
				RotationDeg = 160,
			})
		end
		P.SpawnTextureBurst(P.GetWeaponOrigin(char, "BladeTip"), VFXTextures.ImpactSpike, secondary, 8, 1.0, 14, 0.26)
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Passo Congelante: trilha de gelo e cristais + X-slash duplo 4 camadas
		local baseCF = root.CFrame * CFrame.new(0, 0.25, -2.4)
		local darkRim = Color3.fromRGB(16, 40, 62)
		P.SpawnFourLayerFlipbook({
			OriginCF = baseCF * CFrame.Angles(0, 0, math.rad(32)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = darkRim,
			Size = 7.2,
			Duration = 0.21,
			RotationDeg = 96,
		})
		P.SpawnFourLayerFlipbook({
			OriginCF = baseCF * CFrame.Angles(0, 0, math.rad(-32)),
			Textures = P.SlashTextures,
			AccentColor = secondary,
			SecondaryColor = accent,
			DarkRimColor = darkRim,
			Size = 7.2,
			Duration = 0.21,
			RotationDeg = 115,
		})
		for i = 0, 2 do
			task.delay(0.05 * i, function()
				if not root.Parent then return end
				P.SpawnCrystalLotus(root.Position - Vector3.new(0, 2.2, 0), accent, secondary, 4, 0.55, false)
			end)
		end
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Zero Absoluto: anel hexagonal gélido + lótus dupla de 12 espinhos de gelo 3D + névoa criogênica cel-shaded
		local rad = math.clamp(rangeVal, 10, 16)
		P.SpawnGroundSigil(root.Position, VFXTextures.RuneCircle, accent, secondary, rad * 0.9, 1.15, 75)
		P.SpawnCrystalLotus(root.Position - Vector3.new(0, 2.2, 0), accent, secondary, 6, 1.15, true)
		P.SpawnSmokePuff(root.Position, Color3.fromRGB(205, 248, 255), accent, 12, 3.2, 15, 0.68)
		P.TriggerAnimeImpactFrame(accent, false, true, char)
	end,
}

-- 14. dual_darkhearts (Legendary)
DaggersAndCoilsVFX.dual_darkhearts = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, accent, secondary)
		local darkRim = Color3.fromRGB(38, 10, 28)
		P.SpawnFourLayerFlipbook({
			OriginCF = root.CFrame
				* CFrame.new(0, 0.25, -2.7)
				* CFrame.Angles(0, 0, math.rad(if step == 1 then -28 else 28)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = darkRim,
			Size = 6.2,
			Duration = 0.20,
			RotationDeg = if step == 2 then 166 else 148,
		})
		if step == 2 or step >= 3 or kind == "M2" then
			P.SpawnFourLayerFlipbook({
				OriginCF = root.CFrame * CFrame.new(0, 0.25, -2.7) * CFrame.Angles(0, 0, math.rad(-28)),
				Textures = P.SlashTextures,
				AccentColor = secondary,
				SecondaryColor = accent,
				DarkRimColor = darkRim,
				Size = 6.4,
				Duration = 0.20,
				RotationDeg = 160,
			})
		end
	end,
	PlaySkill1 = function(char, root, _rangeVal, startPos, targetPos, accent, secondary)
		-- Corte Sanguinário: blink em X com 2 afterimages sombrias
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -18)).Position
		local baseRot = root.CFrame - root.CFrame.Position
		for i = 0, 1 do
			P.SpawnAfterimage(
				char,
				Color3.fromRGB(30, 8, 18),
				Enum.Material.Neon,
				0.34,
				CFrame.new(startPos:Lerp(dest, i * 0.6)) * baseRot
			)
		end
		task.delay(0.09, function()
			local cf = CFrame.new(dest + Vector3.new(0, 0.3, 0)) * baseRot
			local darkRim = Color3.fromRGB(38, 10, 28)
			P.SpawnFourLayerFlipbook({
				OriginCF = cf * CFrame.Angles(0, 0, math.rad(35)),
				Textures = P.SlashTextures,
				AccentColor = accent,
				SecondaryColor = secondary,
				DarkRimColor = darkRim,
				Size = 7.8,
				Duration = 0.22,
				RotationDeg = 96,
			})
			P.SpawnFourLayerFlipbook({
				OriginCF = cf * CFrame.Angles(0, 0, math.rad(-35)),
				Textures = P.SlashTextures,
				AccentColor = secondary,
				SecondaryColor = accent,
				DarkRimColor = darkRim,
				Size = 7.8,
				Duration = 0.22,
				RotationDeg = 115,
			})
		end)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Eclipse Sombrio: disco de eclipse negro com coroa vermelha + ciclone de 6 cortes duplos cruzados
		local rad = math.clamp(rangeVal, 10, 16)
		local discPos = root.Position + Vector3.new(0, 7.5, 0)
		local corona = P.MakePart(
			Vector3.new(0.25, 7.8, 7.8),
			CFrame.new(discPos) * CFrame.Angles(0, 0, math.rad(90)),
			accent,
			Enum.Material.Neon,
			Enum.PartType.Cylinder,
			0.12
		)
		local umbra = P.MakePart(
			Vector3.new(0.35, 6.2, 6.2),
			CFrame.new(discPos) * CFrame.Angles(0, 0, math.rad(90)),
			Color3.fromRGB(8, 5, 10),
			Enum.Material.SmoothPlastic,
			Enum.PartType.Cylinder,
			0
		)
		P.ScheduleDestroy(corona, 0.95)
		P.ScheduleDestroy(umbra, 0.95)
		P.SpawnGroundSigil(
			root.Position,
			VFXTextures.GalaxyVortex,
			accent,
			Color3.fromRGB(16, 8, 18),
			rad * 0.85,
			1.05,
			150
		)
		for i = 0, 5 do
			task.delay(i * 0.08, function()
				if not root.Parent then return end
				local cf = root.CFrame * CFrame.Angles(0, math.rad(i * 60), math.rad(if i % 2 == 0 then 30 else -30))
				P.SpawnFourLayerFlipbook({
					OriginCF = cf,
					Textures = P.SlashTextures,
					AccentColor = accent,
					SecondaryColor = secondary,
					DarkRimColor = Color3.fromRGB(38, 10, 28),
					Size = 8.4,
					Duration = 0.22,
					RotationDeg = 96,
				})
			end)
		end
		P.TriggerAnimeImpactFrame(accent, true, true, char)
	end,
	PlayHit = function(_target, pos, _isFinisher, _variant, attacker, accent, _secondary)
		-- Lifesteal: partículas carmesim voando do alvo de volta para o atacante!
		if attacker and attacker.Parent then
			local aRoot = attacker:FindFirstChild("HumanoidRootPart")
			if aRoot and aRoot:IsA("BasePart") then
				P.SpawnProjectile3D(pos, aRoot.Position, "PlasmaOrb", Color3.fromRGB(255, 45, 75), accent, 0.24, 1.8)
			end
		end
	end,
}

-- 15. speed_coil (Uncommon)
DaggersAndCoilsVFX.speed_coil = {
	PlayAttack = function(char, root, kind, _step, _variant, _rangeVal, accent, secondary)
		local frontPos = (root.CFrame * CFrame.new(0, 0.25, -2.4)).Position
		P.SpawnShockRing(frontPos, accent, if kind == "M2" then 8.5 else 6.0, 0.22)
		P.SpawnLightningWeb(
			P.GetWeaponOrigin(char, "GripPoint"),
			(root.CFrame * CFrame.new(0, 0.3, -4.0)).Position,
			accent,
			secondary,
			1,
			0.28,
			9
		)
	end,
	PlaySkill1 = function(char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Corrida Sônica: cone de Mach branco-laranja + 4 afterimages + LightningBeams no rastro
		for i = 0, 3 do
			task.delay(0.04 * i, function()
				if not root.Parent then return end
				P.SpawnAfterimage(char, if i % 2 == 0 then accent else secondary, Enum.Material.Neon, 0.28)
				P.SpawnShockRing((root.CFrame * CFrame.new(0, 0.2, -1.8)).Position, Color3.new(1, 1, 1), 8.2, 0.22)
				P.SpawnLightningWeb(
					root.Position,
					(root.CFrame * CFrame.new(0, 0.3, -4.5)).Position,
					accent,
					Color3.new(1, 1, 1),
					1,
					0.32,
					9
				)
			end)
		end
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Furacão Relâmpago: tornado espiral laranja com anéis de vento e relâmpagos orbitando
		local rad = math.clamp(rangeVal, 10, 15)
		P.SpawnGroundSigil(root.Position, VFXTextures.EnergySwirl, accent, secondary, rad * 0.9, 0.95, 220)
		for i = 0, 3 do
			task.delay(i * 0.12, function()
				if not root.Parent then return end
				P.SpawnShockRing(
					root.Position + Vector3.new(0, (i - 1) * 1.1, 0),
					accent,
					rad * 1.35,
					0.30,
					Vector3.yAxis
				)
				local a = math.rad(i * 90)
				local p0 = root.Position + Vector3.new(math.cos(a) * 4.5, -1, math.sin(a) * 4.5)
				local p1 = root.Position + Vector3.new(-math.cos(a) * 4.5, 5, -math.sin(a) * 4.5)
				P.SpawnLightningWeb(p0, p1, accent, secondary, 2, 0.34, 8)
			end)
		end
	end,
}

-- 16. gravity_coil (Rare)
DaggersAndCoilsVFX.gravity_coil = {
	PlayAttack = function(_char, root, kind, _step, _variant, _rangeVal, accent, secondary)
		local p = (root.CFrame * CFrame.new(0, 0.25, -2.4)).Position
		P.SpawnShockRing(p, accent, if kind == "M2" then 9.0 else 6.2, 0.26)
		P.SpawnTextureBurst(p, VFXTextures.SoftGlow, secondary, 8, 1.15, 9, 0.34, Vector3.new(0, 9, 0))
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Impulso Gravitacional: onda antigravidade azul fazendo pedregulhos 3D flutuarem
		local gPos = (root.CFrame * CFrame.new(0, -1.8, -3.4)).Position
		P.SpawnGroundSigil(gPos, VFXTextures.RuneCircle, accent, secondary, 7.0, 0.95, -110)
		P.SpawnCraterDebris(gPos, 3.8, 6, 5, accent, true)
		P.SpawnShockRing(gPos + Vector3.new(0, 1.5, 0), accent, 10, 0.35, Vector3.yAxis)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Queda Meteórica: ascensão em anéis orbitais -> mergulho comprimindo anéis + cratera antigravidade
		local rad = math.clamp(rangeVal, 11, 18)
		P.SpawnArmillaryRings(root.Position + Vector3.new(0, 2, 0), accent, secondary, 5.5, 0.42)
		task.delay(0.34, function()
			if not root.Parent then return end
			local gPos = root.Position - Vector3.new(0, 2.2, 0)
			P.SpawnShockRing(gPos + Vector3.new(0, 0.2, 0), accent, rad * 1.8, 0.48, Vector3.yAxis)
			P.SpawnCraterDebris(gPos, rad * 0.48, 10, 6, secondary, true)
			P.TriggerAnimeImpactFrame(accent, false, true, char)
		end)
	end,
}

-- 17. golden_boombox (Epic)
DaggersAndCoilsVFX.golden_boombox = {
	PlayAttack = function(char, _root, kind, _step, _variant, _rangeVal, accent, secondary)
		local ori = P.GetWeaponOrigin(char, "GripPoint")
		P.SpawnShockRing(ori, accent, if kind == "M2" then 10.5 else 7.2, 0.30)
		P.SpawnTextureBurst(ori, VFXTextures.StarFlare, secondary, 9, 1.15, 11, 0.36, Vector3.new(0, 5, 0))
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Soltar o Som: ondas circulares douradas concêntricas + estrelas 360°
		local ori = P.GetWeaponOrigin(char, "GripPoint")
		local rad = math.clamp(rangeVal, 9, 14)
		for i = 1, 3 do
			task.delay((i - 1) * 0.08, function()
				P.SpawnShockRing(ori, if i % 2 == 1 then accent else secondary, rad * (0.8 + i * 0.35), 0.34)
			end)
		end
		P.SpawnTextureBurst(
			root.Position,
			VFXTextures.StarFlare,
			accent,
			18,
			1.5,
			18,
			0.48,
			Vector3.new(0, 4, 0),
			secondary
		)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Grave Dourado: 3 pulsos crescentes de equalizador circular no solo -> Bass Drop + domo dourado + chuva de estrelas
		local rad = math.clamp(rangeVal, 10, 15)
		local gPos = root.Position - Vector3.new(0, 2.2, 0)
		for i = 0, 2 do
			task.delay(i * 0.13, function()
				if not root.Parent then return end
				P.SpawnGroundSigil(
					gPos,
					VFXTextures.ShockRing,
					if i % 2 == 0 then accent else secondary,
					Color3.new(1, 1, 1),
					rad * (0.45 + i * 0.28),
					0.48,
					120
				)
			end)
		end
		task.delay(0.28, function()
			if not root.Parent then return end
			local dome = P.MakePart(
				Vector3.new(3, 3, 3),
				CFrame.new(root.Position),
				accent,
				Enum.Material.ForceField,
				Enum.PartType.Ball,
				0.25
			)
			TweenService:Create(dome, TweenInfo.new(0.42, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				Size = Vector3.new(rad * 1.75, rad * 1.75, rad * 1.75),
				Transparency = 0.92,
			}):Play()
			P.ScheduleDestroy(dome, 0.48)
			P.SpawnTextureBurst(
				root.Position + Vector3.new(0, 8, 0),
				VFXTextures.StarFlare,
				secondary,
				22,
				1.6,
				16,
				0.85,
				Vector3.new(0, -10, 0),
				accent
			)
			P.TriggerAnimeImpactFrame(accent, false, true, char)
		end)
	end,
}

return DaggersAndCoilsVFX
