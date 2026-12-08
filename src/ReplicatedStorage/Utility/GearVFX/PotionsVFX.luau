--!strict
-- PotionsVFX.luau
-- VFX exclusivos para as 4 Poções: bloxy_cola, healing_potion, ninja_blink_potion, epicsauce.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))
local P = require(Utility:WaitForChild("VFXPrimitives"))

local SwordsVFX = require(script.Parent:WaitForChild("SwordsVFX"))
type GearVFXHandler = SwordsVFX.GearVFXHandler

local PotionsVFX: { [string]: GearVFXHandler } = {}

-- 26. bloxy_cola (Common)
PotionsVFX.bloxy_cola = {
	PlayAttack = function(_char, root, kind, _step, _variant, _rangeVal, accent, secondary)
		local pos = (root.CFrame * CFrame.new(0, 0.3, -2.4)).Position
		P.SpawnShockRing(pos, accent, if kind == "M2" then 7.5 else 5.2, 0.24)
		P.SpawnTextureBurst(pos, VFXTextures.SoftGlow, secondary, 10, 0.95, 11, 0.35, Vector3.new(0, 8, 0))
	end,
	PlaySkill1 = function(char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Beber Bloxy Cola: espiral de bolhas dourado-âmbar + anel de velocidade nos pés
		local pos = P.GetWeaponOrigin(char, "GripPoint")
		P.SpawnShockRing(root.Position - Vector3.new(0, 2.2, 0), accent, 10, 0.42, Vector3.yAxis)
		P.SpawnTextureBurst(pos, VFXTextures.SoftGlow, secondary, 16, 1.0, 9, 0.65, Vector3.new(0, 14, 0), accent)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Explosão Gasosa: arremessa lata -> gêiser de espuma branca e bolhas laranja subindo
		local origin = P.GetWeaponOrigin(char, "GripPoint")
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -14)).Position
		P.SpawnProjectile3D(origin, dest, "Can", accent, secondary, 0.16, 3.0, function(hp)
			P.SpawnShockRing(hp, accent, math.clamp(rangeVal, 9, 16) * 1.4, 0.42)
			P.SpawnSmokePuff(
				hp,
				Color3.new(1, 1, 1),
				Color3.fromRGB(240, 240, 245),
				11,
				2.8,
				15,
				0.65,
				Vector3.new(0, 14, 0)
			)
			P.SpawnTextureBurst(hp, VFXTextures.SoftGlow, accent, 16, 1.2, 14, 0.72, Vector3.new(0, 20, 0), secondary)
		end)
	end,
}

-- 27. healing_potion (Rare)
PotionsVFX.healing_potion = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local origin = P.GetWeaponOrigin(char, "GripPoint")
		local dest = (root.CFrame * CFrame.new(0, 0.2, -math.clamp(rangeVal, 14, 34))).Position
		P.SpawnProjectile3D(origin, dest, "Bottle", accent, secondary, 0.16, 1.2, function(hp)
			P.SpawnShockRing(hp, accent, 6.5, 0.26)
			P.SpawnTextureBurst(hp, VFXTextures.SoftGlow, secondary, 10, 1.2, 10, 0.38, Vector3.new(0, 8, 0))
		end)
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Elixir Vital: pilares suaves verde-esmeralda + anéis curativos + cruzes luminosas de vida
		local gPos = root.Position - Vector3.new(0, 2.2, 0)
		P.SpawnEnergyPillar(gPos, accent, secondary, 2.4, 16, 0.55, 2)
		for i = 1, 4 do
			local ang = (i / 4) * math.pi * 2
			local cPos = root.Position + Vector3.new(math.cos(ang) * 2.1, -0.5, math.sin(ang) * 2.1)
			local hBar = P.MakePart(
				Vector3.new(0.68, 0.20, 0.18),
				CFrame.new(cPos),
				secondary,
				Enum.Material.Neon,
				Enum.PartType.Block,
				0.1
			)
			local vBar = P.MakePart(
				Vector3.new(0.20, 0.68, 0.18),
				CFrame.new(cPos),
				secondary,
				Enum.Material.Neon,
				Enum.PartType.Block,
				0.1
			)
			local ts = game:GetService("TweenService")
			ts:Create(
				hBar,
				TweenInfo.new(0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
				{ Position = cPos + Vector3.new(0, 4.5, 0), Transparency = 1 }
			):Play()
			ts:Create(
				vBar,
				TweenInfo.new(0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
				{ Position = cPos + Vector3.new(0, 4.5, 0), Transparency = 1 }
			):Play()
			P.ScheduleDestroy(hBar, 0.7)
			P.ScheduleDestroy(vBar, 0.7)
		end
	end,
	PlaySkill2 = function(char, root, _rangeVal, _startPos, targetPos, accent, secondary)
		-- Frasco Alquímico: frasco arremessado estoura em poça mágica borbulhante verde-dourada
		local origin = P.GetWeaponOrigin(char, "GripPoint")
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -14)).Position
		P.SpawnProjectile3D(origin, dest, "Bottle", accent, secondary, 0.16, 3.2, function(hp)
			P.SpawnGroundSigil(hp, VFXTextures.RuneCircle, accent, secondary, 8.0, 1.25, 65)
			P.SpawnTextureBurst(
				hp + Vector3.new(0, 0.5, 0),
				VFXTextures.SoftGlow,
				secondary,
				18,
				1.4,
				12,
				0.68,
				Vector3.new(0, 11, 0),
				accent
			)
			P.SpawnShockRing(hp, accent, 14, 0.42, Vector3.yAxis)
		end)
	end,
}

-- 28. ninja_blink_potion (Epic)
PotionsVFX.ninja_blink_potion = {
	PlayAttack = function(char, root, _kind, step, _variant, _rangeVal, accent, secondary)
		P.SpawnFourLayerFlipbook({
			OriginCF = root.CFrame
				* CFrame.new(0, 0.25, -2.0)
				* CFrame.Angles(0, 0, math.rad(if step % 2 == 1 then -28 else 28)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = Color3.fromRGB(36, 14, 58),
			Size = 6.6,
			Duration = 0.20,
			RotationDeg = if step % 2 == 0 then 116 else 96,
		})
		P.SpawnSmokePuff(P.GetWeaponOrigin(char, "GripPoint"), accent, Color3.fromRGB(45, 18, 70), 5, 1.8, 9, 0.36)
	end,
	PlaySkill1 = function(char, root, _rangeVal, startPos, targetPos, accent, secondary)
		-- Passo das Sombras: poof ninja roxo-escuro cel-shaded + 3 afterimages + shuriken neon no destino
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -20)).Position
		local baseRot = root.CFrame - root.CFrame.Position
		P.SpawnSmokePuff(startPos, Color3.fromRGB(45, 18, 70), accent, 10, 3.0, 14, 0.50)
		for i = 0, 2 do
			P.SpawnAfterimage(
				char,
				accent,
				Enum.Material.Neon,
				0.34,
				CFrame.new(startPos:Lerp(dest, i / 2.2)) * baseRot
			)
		end
		P.SpawnProjectile3D(
			startPos + Vector3.new(0, 0.5, 0),
			dest + Vector3.new(0, 0.5, 0),
			"Shuriken",
			secondary,
			accent,
			0.12,
			0,
			function(hp)
				P.SpawnShockRing(hp, accent, 10, 0.30)
				P.SpawnTextureBurst(hp, VFXTextures.StarFlare, secondary, 14, 1.5, 16, 0.35)
			end
		)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Bomba de Fumaça: nuvem roxo-preta expansiva + anel de 6 shurikens neon radiais + selo ninja
		local rad = math.clamp(rangeVal, 10, 16)
		P.SpawnGroundSigil(root.Position, VFXTextures.RuneCircle, accent, secondary, rad * 0.85, 1.05, 130)
		P.SpawnSmokePuff(root.Position + Vector3.new(0, 1.0, 0), Color3.fromRGB(35, 14, 58), accent, 14, 4.0, 16, 0.76)
		for i = 1, 6 do
			local ang = (i / 6) * math.pi * 2
			local sOrigin = root.Position + Vector3.new(0, 0.4, 0)
			local sEnd = sOrigin + Vector3.new(math.cos(ang) * rad, 0, math.sin(ang) * rad)
			P.SpawnProjectile3D(sOrigin, sEnd, "Shuriken", secondary, accent, 0.24, 0)
		end
	end,
}

-- 29. epicsauce (Legendary) — Regra do Vermelho segura: línguas contínuas de chama + fumaça
PotionsVFX.epicsauce = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, accent, secondary)
		P.SpawnFourLayerFlipbook({
			OriginCF = root.CFrame
				* CFrame.new(0, 0.3, -2.0)
				* CFrame.Angles(0, 0, math.rad(if step % 2 == 1 then -24 else 24)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = Color3.fromRGB(58, 18, 12),
			Size = if kind == "M2" then 8.2 else 7.0,
			Duration = 0.22,
			RotationDeg = if step % 2 == 0 then 116 else 96,
		})
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Fúria Picante: explosão em aura flamejante anime segura (chamas contínuas subindo)
		P.SpawnEnergyPillar(root.Position - Vector3.new(0, 2.2, 0), accent, secondary, 3.0, 20, 0.55, 2)
		P.SpawnFlameBurst(root.Position, accent, secondary, 9, 2.8, 14, 0.65)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Baforada Infernal: baforada de dragão saindo da cabeça em cone de chamas contínuas + fumaça escura
		local head = char:FindFirstChild("Head")
		local mouthPos = if head and head:IsA("BasePart")
			then (head.Position + root.CFrame.LookVector * 1.1)
			else (root.CFrame * CFrame.new(0, 1.5, -1.2)).Position
		local fwd = root.CFrame.LookVector
		local reach = math.clamp(rangeVal, 12, 22)
		for i = 1, 4 do
			local conePos = mouthPos + fwd * (i * (reach * 0.22))
			task.delay((i - 1) * 0.04, function()
				P.SpawnFlameBurst(conePos, accent, secondary, 5, 2.2 + i * 0.45, 14, 0.46)
				P.SpawnSmokePuff(
					conePos,
					Color3.fromRGB(35, 12, 12),
					accent,
					4,
					2.4 + i * 0.45,
					10,
					0.52,
					Vector3.new(0, 6, 0)
				)
			end)
		end
		P.SpawnShockRing(mouthPos + fwd * 1.5, accent, 6.5, 0.28)
		P.TriggerAnimeImpactFrame(accent, false, true, char)
	end,
}

return PotionsVFX
