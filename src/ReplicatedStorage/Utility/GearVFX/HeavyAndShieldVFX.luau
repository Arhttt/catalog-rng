--!strict
-- HeavyAndShieldVFX.luau
-- VFX exclusivos para Greatswords, Martelos e Escudo:
-- darkheart, rainbow_periastron, ivory_periastron, sledge_hammer, ban_hammer, korblox_shield.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))
local P = require(Utility:WaitForChild("VFXPrimitives"))

local SwordsVFX = require(script.Parent:WaitForChild("SwordsVFX"))
type GearVFXHandler = SwordsVFX.GearVFXHandler

local HeavyAndShieldVFX: { [string]: GearVFXHandler } = {}

local function playHeavyFlipbookSlash(
	root: BasePart,
	kind: string,
	step: number,
	accent: Color3,
	secondary: Color3,
	darkRim: Color3,
	sizeNormal: number,
	sizeHeavy: number,
	durSec: number
)
	local isHeavy = kind == "M2" or step == 4
	local rollDeg = if isHeavy then 88 elseif step == 1 then -34 elseif step == 2 then 34 else 72
	local cf = root.CFrame * CFrame.new(0, 0.35, -3.3) * CFrame.Angles(0, 0, math.rad(rollDeg))
	local rotDeg = if step == 2 then 166 elseif step == 4 then 140 else 148
	P.SpawnFourLayerFlipbook({
		OriginCF = cf,
		Textures = P.SlashTextures,
		AccentColor = accent,
		SecondaryColor = secondary,
		DarkRimColor = darkRim,
		Size = if isHeavy then sizeHeavy else sizeNormal,
		Duration = durSec,
		RotationDeg = rotDeg,
	})
end

-- 7. darkheart (Legendary)
HeavyAndShieldVFX.darkheart = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		playHeavyFlipbookSlash(root, kind, step, accent, secondary, Color3.fromRGB(28, 10, 48), 8.8, 10.2, 0.27)
		P.SpawnSmokePuff(
			P.GetWeaponOrigin(char, "BladeTip"),
			Color3.fromRGB(28, 14, 44),
			accent,
			6,
			1.9,
			9,
			0.45,
			Vector3.new(0, 4, 0)
		)
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Fenda Abissal: rasgo dimensional negro-roxo no ar
		task.delay(0.16, function()
			if not root.Parent then return end
			local riftCF = root.CFrame * CFrame.new(0, 2.2, -5.0) * CFrame.Angles(0, 0, math.rad(16))
			local outer = P.MakePart(
				Vector3.new(0.4, 0.6, 0.4),
				riftCF,
				Color3.fromRGB(10, 6, 18),
				Enum.Material.Neon,
				Enum.PartType.Block,
				0
			)
			local inner =
				P.MakePart(Vector3.new(0.2, 0.4, 0.55), riftCF, accent, Enum.Material.Neon, Enum.PartType.Block, 0.1)
			TweenService:Create(outer, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				Size = Vector3.new(1.1, 10.5, 0.45),
			}):Play()
			TweenService:Create(inner, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				Size = Vector3.new(0.45, 9.2, 0.6),
			}):Play()
			P.SpawnTextureBurst(riftCF.Position, VFXTextures.EnergySwirl, accent, 12, 2.0, 12, 0.50, nil, secondary)
			task.delay(0.35, function()
				if outer.Parent then
					TweenService
						:Create(outer, TweenInfo.new(0.28), { Size = Vector3.new(0.05, 10.5, 0.1), Transparency = 1 })
						:Play()
				end
				if inner.Parent then
					TweenService
						:Create(inner, TweenInfo.new(0.28), { Size = Vector3.new(0.02, 9.2, 0.1), Transparency = 1 })
						:Play()
				end
			end)
			P.ScheduleDestroy(outer, 0.7)
			P.ScheduleDestroy(inner, 0.7)
		end)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Vórtice Sombrio: ciclone abissal + GalaxyVortex + orbes orbitando + ImpactFrame
		local rad = math.clamp(rangeVal, 11, 18)
		P.SpawnGroundSigil(
			root.Position,
			VFXTextures.GalaxyVortex,
			accent,
			Color3.fromRGB(18, 10, 30),
			rad * 0.9,
			1.15,
			-140
		)
		for i = 0, 3 do
			task.delay(0.11 * i, function()
				if not root.Parent then return end
				P.SpawnFourLayerFlipbook({
					OriginCF = root.CFrame
						* CFrame.Angles(0, math.rad(i * 90), math.rad(if i % 2 == 0 then 20 else -20)),
					Textures = P.SlashTextures,
					AccentColor = accent,
					SecondaryColor = secondary,
					DarkRimColor = Color3.fromRGB(24, 10, 42),
					Size = 10.6,
					Duration = 0.26,
					RotationDeg = 96,
				})
			end)
		end
		P.SpawnFloatingBlades(root.Position, 6, accent, Color3.fromRGB(25, 10, 42), "Orbit", rad * 0.45, 0.85)
		P.TriggerAnimeImpactFrame(accent, true, true, char)
	end,
}

-- 8. rainbow_periastron (Godly)
HeavyAndShieldVFX.rainbow_periastron = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, _accent, _secondary)
		local prismAcc = {
			Color3.fromRGB(255, 75, 130),
			Color3.fromRGB(65, 230, 255),
			Color3.fromRGB(255, 215, 70),
			Color3.fromRGB(175, 95, 255),
		}
		local cIdx = ((step - 1) % #prismAcc) + 1
		local cNext = (cIdx % #prismAcc) + 1
		playHeavyFlipbookSlash(
			root,
			kind,
			step,
			prismAcc[cIdx],
			prismAcc[cNext],
			Color3.fromRGB(24, 22, 46),
			9.0,
			10.6,
			0.27
		)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, _accent, _secondary)
		-- Feixe Prismático: 3 anéis prismáticos rotativos -> feixe arco-íris multi-camada + estilhaços
		local startPos = P.GetWeaponOrigin(char, "BladeTip")
		local len = math.clamp(rangeVal, 24, 58)
		local endPos = targetPos or (root.CFrame * CFrame.new(0, 0.3, -len)).Position
		local prismCols = { Color3.fromRGB(255, 70, 95), Color3.fromRGB(70, 255, 185), Color3.fromRGB(115, 145, 255) }
		for i, col in ipairs(prismCols) do
			P.SpawnShockRing(startPos:Lerp(endPos, 0.06 * i), col, 5.5 + i * 1.4, 0.38)
		end
		P.SpawnLightningWeb(startPos, endPos, prismCols[1], prismCols[3], 4, 0.62, 7)
		P.SpawnTextureBurst(endPos, VFXTextures.StarFlare, prismCols[2], 18, 2.0, 22, 0.42, nil, prismCols[1])
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, _accent, _secondary)
		-- Supernova Periastron: implosão 0.15s -> explosão arco-íris + 8 pilares espectrais + ImpactFrame
		local rad = math.clamp(rangeVal, 12, 22)
		local center = root.Position
		local orb = P.MakePart(
			Vector3.new(6.5, 6.5, 6.5),
			CFrame.new(center + Vector3.new(0, 3, 0)),
			Color3.new(1, 1, 1),
			Enum.Material.Neon,
			Enum.PartType.Ball,
			0.15
		)
		TweenService:Create(orb, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			Size = Vector3.new(0.4, 0.4, 0.4),
		}):Play()
		P.ScheduleDestroy(orb, 0.18)

		task.delay(0.15, function()
			if not root.Parent then return end
			local hues = {
				Color3.fromRGB(255, 70, 95),
				Color3.fromRGB(255, 185, 55),
				Color3.fromRGB(95, 255, 130),
				Color3.fromRGB(70, 230, 255),
				Color3.fromRGB(145, 105, 255),
				Color3.fromRGB(255, 85, 215),
				Color3.fromRGB(255, 240, 110),
				Color3.fromRGB(95, 255, 225),
			}
			P.SpawnGroundSigil(center, VFXTextures.GalaxyVortex, hues[4], hues[6], rad * 0.95, 1.15, 140)
			P.SpawnArmillaryRings(center + Vector3.new(0, 2.5, 0), hues[1], hues[4], rad * 0.45, 0.85)
			for i, col in ipairs(hues) do
				local ang = (i / #hues) * math.pi * 2
				local pPos = center + Vector3.new(math.cos(ang) * (rad * 0.5), 0, math.sin(ang) * (rad * 0.5))
				P.SpawnEnergyPillar(pPos, col, Color3.new(1, 1, 1), 1.65, 26, 0.55, 1)
			end
			P.TriggerAnimeImpactFrame(hues[6], true, true, char)
		end)
	end,
}

-- 9. ivory_periastron (Impossible)
HeavyAndShieldVFX.ivory_periastron = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, accent, secondary)
		playHeavyFlipbookSlash(root, kind, step, accent, secondary, Color3.fromRGB(64, 50, 18), 9.2, 10.8, 0.26)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Raio Estelar: disparo massivo marfim-ouro + hélice dupla de estrelas e raios
		local startPos = P.GetWeaponOrigin(char, "BladeTip")
		local len = math.clamp(rangeVal, 26, 62)
		local endPos = targetPos or (root.CFrame * CFrame.new(0, 0.3, -len)).Position
		P.SpawnLightningWeb(startPos, endPos, Color3.new(1, 1, 1), secondary, 4, 0.72, 6)
		P.SpawnShockRing(startPos, accent, 8.5, 0.34)
		for i = 1, 4 do
			P.SpawnTextureBurst(
				startPos:Lerp(endPos, i * 0.22),
				VFXTextures.StarFlare,
				if i % 2 == 0 then secondary else accent,
				6,
				1.5,
				12,
				0.35
			)
		end
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, _accent, secondary)
		-- Supernova de Marfim: esfera armilar de anéis dourados + pilar supernova vertical + chuva de StarFlare + ImpactFrame duplo
		local rad = math.clamp(rangeVal, 12, 24)
		local center = root.Position
		P.SpawnGroundSigil(
			center,
			VFXTextures.RuneCircle,
			Color3.fromRGB(255, 235, 165),
			secondary,
			rad * 0.95,
			1.35,
			105
		)
		P.SpawnArmillaryRings(center + Vector3.new(0, 4.2, 0), Color3.fromRGB(255, 230, 140), secondary, 9.5, 1.05)
		task.delay(0.14, function()
			if not root.Parent then return end
			P.SpawnEnergyPillar(center, Color3.fromRGB(255, 245, 210), secondary, 3.6, 72, 0.85, 4)
			P.SpawnTextureBurst(
				center + Vector3.new(0, 14, 0),
				VFXTextures.StarFlare,
				Color3.new(1, 1, 1),
				30,
				2.2,
				24,
				1.15,
				Vector3.new(0, -14, 0),
				secondary
			)
			P.TriggerAnimeImpactFrame(Color3.fromRGB(255, 238, 175), true, true, char)
		end)
	end,
}

-- 10. sledge_hammer (Uncommon)
HeavyAndShieldVFX.sledge_hammer = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, accent, secondary)
		playHeavyFlipbookSlash(root, kind, step, accent, secondary, Color3.fromRGB(36, 36, 46), 8.2, 9.8, 0.26)
		if step == 4 or kind == "M2" then
			local gPos = (root.CFrame * CFrame.new(0, -2.2, -3.5)).Position
			P.SpawnCraterDebris(gPos, 3.4, 7, 3, accent, false)
		end
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Gancho Demolidor: uppercut esmagador + onda de choque anti-N64 + faíscas
		P.SpawnFourLayerFlipbook({
			OriginCF = root.CFrame * CFrame.new(0, 1.2, -2.2) * CFrame.Angles(0, 0, math.rad(86)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = Color3.new(1, 1, 1),
			DarkRimColor = Color3.fromRGB(36, 36, 46),
			Size = 9.4,
			Duration = 0.28,
			RotationDeg = 96,
		})
		P.SpawnShockRing((root.CFrame * CFrame.new(0, 0.5, -3.2)).Position, Color3.new(1, 1, 1), 9.5, 0.30)
		P.SpawnTextureBurst(
			(root.CFrame * CFrame.new(0, 1.6, -3.6)).Position,
			VFXTextures.ImpactSpike,
			secondary,
			14,
			1.7,
			22,
			0.34
		)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Impacto Sísmico: cratera 3D de 2 anéis + ondas sísmicas + nuvem densa de poeira cel-shaded
		task.delay(0.22, function()
			if not root.Parent then return end
			local rad = math.clamp(rangeVal, 10, 16)
			local gPos = root.Position - Vector3.new(0, 2.2, 0)
			P.SpawnCraterDebris(gPos, rad * 0.48, 12, 6, accent, false)
			P.SpawnShockRing(gPos + Vector3.new(0, 0.2, 0), accent, rad * 1.7, 0.45, Vector3.yAxis)
			P.SpawnShockRing(gPos + Vector3.new(0, 0.3, 0), secondary, rad * 1.2, 0.35, Vector3.yAxis)
			P.SpawnSmokePuff(
				gPos + Vector3.new(0, 1.0, 0),
				Color3.fromRGB(165, 160, 150),
				Color3.fromRGB(125, 120, 115),
				12,
				3.4,
				14,
				0.68
			)
		end)
	end,
}

-- 11. ban_hammer (Epic) — Regra do Vermelho segura (chamas contínuas + faíscas StarFlare douradas)
HeavyAndShieldVFX.ban_hammer = {
	PlayAttack = function(_char, root, kind, step, _variant, _rangeVal, accent, secondary)
		playHeavyFlipbookSlash(root, kind, step, accent, secondary, Color3.fromRGB(52, 12, 16), 8.6, 10.2, 0.27)
		if step == 4 or kind == "M2" then
			local gPos = (root.CFrame * CFrame.new(0, -2.3, -3.6)).Position
			P.SpawnShockRing(gPos, accent, 12, 0.36, Vector3.yAxis)
			P.SpawnCraterDebris(gPos, 3.6, 8, 4, accent, false)
		end
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Martelada do Juiz: uppercut com selo circular dourado + faíscas estelares âmbar-ouro
		P.SpawnFourLayerFlipbook({
			OriginCF = root.CFrame * CFrame.new(0, 1.2, -2.2) * CFrame.Angles(0, 0, math.rad(88)),
			Textures = P.SlashTextures,
			AccentColor = accent,
			SecondaryColor = secondary,
			DarkRimColor = Color3.fromRGB(52, 12, 16),
			Size = 9.6,
			Duration = 0.28,
			RotationDeg = 96,
		})
		P.SpawnGroundSigil(root.Position, VFXTextures.RuneCircle, secondary, accent, 7.0, 0.72, 130)
		P.SpawnTextureBurst(
			(root.CFrame * CFrame.new(0, 1.8, -3.5)).Position,
			VFXTextures.StarFlare,
			Color3.fromRGB(255, 215, 95),
			14,
			1.9,
			24,
			0.38,
			Vector3.new(0, 10, 0),
			Color3.new(1, 1, 1)
		)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- BANIMENTO!: aura fogo carmesim-ouro contínua -> cratera gigante, pilar, selo "BANNED!" + ImpactFrame
		P.SpawnFlameBurst(root.Position, accent, secondary, 7, 2.8, 12, 0.48)
		task.delay(0.34, function()
			if not root.Parent then return end
			local rad = math.clamp(rangeVal, 12, 20)
			local gPos = root.Position - Vector3.new(0, 2.3, 0)
			P.SpawnCraterDebris(gPos, rad * 0.52, 14, 8, accent, false)
			P.SpawnEnergyPillar(gPos, accent, secondary, 3.8, 38, 0.65, 3)
			P.SpawnBanSeal(gPos)
			P.TriggerAnimeImpactFrame(accent, true, true, char)
		end)
	end,
}

-- 12. korblox_shield (Epic)
HeavyAndShieldVFX.korblox_shield = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		if step == 3 then
			local shieldPos = P.GetWeaponOrigin(char, "ShieldFace", true)
			P.SpawnShockRing(shieldPos, accent, 9.5, 0.30)
			P.SpawnTextureBurst(shieldPos, VFXTextures.RuneCircle, secondary, 2, 3.8, 0.5, 0.35)
		else
			playHeavyFlipbookSlash(root, kind, step, accent, secondary, Color3.fromRGB(14, 28, 62), 6.8, 8.2, 0.22)
		end
	end,
	PlaySkill1 = function(char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Investida de Escudo: barreira curva holográfica acoplada + cone de ar
		local shieldPos = P.GetWeaponOrigin(char, "ShieldFace", true)
		local barrier = P.MakePart(
			Vector3.new(5.2, 4.6, 0.35),
			root.CFrame * CFrame.new(-0.4, 0.2, -3.2),
			accent,
			Enum.Material.ForceField,
			Enum.PartType.Block,
			0.25
		)
		TweenService:Create(barrier, TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			CFrame = root.CFrame * CFrame.new(-0.2, 0.2, -16),
			Transparency = 0.95,
		}):Play()
		P.ScheduleDestroy(barrier, 0.26)
		P.SpawnShockRing(shieldPos, secondary, 9.0, 0.28)
		P.SpawnTextureBurst(shieldPos, VFXTextures.WindRibbon, Color3.new(1, 1, 1), 10, 1.6, 18, 0.28)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Bastião Korblox: domo rúnico translúcido + anéis azuis + cristais flutuantes
		local rad = math.clamp(rangeVal, 10, 16)
		local shieldPos = P.GetWeaponOrigin(char, "ShieldFace", true)
		P.SpawnGroundSigil(root.Position, VFXTextures.RuneCircle, accent, secondary, rad * 0.9, 1.25, 85)
		local dome = P.MakePart(
			Vector3.new(3, 3, 3),
			CFrame.new(root.Position),
			accent,
			Enum.Material.ForceField,
			Enum.PartType.Ball,
			0.28
		)
		TweenService:Create(dome, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			Size = Vector3.new(rad * 1.65, rad * 1.65, rad * 1.65),
			Transparency = 0.90,
		}):Play()
		P.ScheduleDestroy(dome, 0.72)
		P.SpawnCrystalLotus(root.Position - Vector3.new(0, 2.0, 0), accent, secondary, 6, 0.9, false)
		P.SpawnShockRing(shieldPos, secondary, rad * 1.4, 0.38)
	end,
}

return HeavyAndShieldVFX
