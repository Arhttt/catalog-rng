--!strict
-- SwordsVFX.luau
-- VFX exclusivos para as 6 Espadas: classic_sword, firebrand, ronin_katana, venomshank, illumina, azure_periastron.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))
local P = require(Utility:WaitForChild("VFXPrimitives"))

export type GearVFXHandler = {
	PlayAttack: (
		char: Model,
		root: BasePart,
		kind: string,
		step: number,
		variant: string?,
		rangeVal: number,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlaySkill1: (
		char: Model,
		root: BasePart,
		rangeVal: number,
		startPos: Vector3,
		targetPos: Vector3?,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlaySkill2: (
		char: Model,
		root: BasePart,
		rangeVal: number,
		startPos: Vector3,
		targetPos: Vector3?,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlayHit: ((
		target: Model?,
		pos: Vector3,
		isFinisher: boolean,
		variant: string?,
		attacker: Model?,
		accent: Color3,
		secondary: Color3
	) -> ())?,
}

local function slashCF(root: BasePart, step: number, kind: string): CFrame
	local rollDeg = if kind == "M2"
		then 86
		elseif step == 1 then -28
		elseif step == 2 then 28
		elseif step == 3 then 78
		else 6
	return root.CFrame * CFrame.new(0, 0.25, -2.5) * CFrame.Angles(0, 0, math.rad(rollDeg))
end

local SwordsVFX: { [string]: GearVFXHandler } = {}

-- 1. classic_sword (Common)
SwordsVFX.classic_sword = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		local cf = slashCF(root, step, kind)
		local isHeavy = kind == "M2" or step == 4
		P.SpawnAnimeSlash({
			CenterCF = cf,
			Radius = if isHeavy then 3.9 else 3.2,
			Width = if isHeavy then 2.0 else 1.45,
			Accent = accent,
			Secondary = Color3.fromRGB(220, 238, 255),
			Duration = if isHeavy then 0.25 else 0.20,
			SparkColor = Color3.fromRGB(255, 220, 95),
		})
		P.SpawnTextureBurst(
			P.GetWeaponOrigin(char, "BladeTip"),
			VFXTextures.StarFlare,
			secondary,
			if isHeavy then 10 else 6,
			0.9,
			10,
			0.25
		)
	end,
	PlaySkill1 = function(char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Investida Veloz: estocada perfurante + 2 afterimages leves
		local cone = P.MakePart(
			Vector3.new(2.6, 0.4, 2.6),
			root.CFrame * CFrame.new(0, 0.2, -3.5) * CFrame.Angles(math.rad(-90), 0, 0),
			secondary,
			Enum.Material.Neon,
			Enum.PartType.Cylinder,
			0.32
		)
		cone:Destroy() -- usa ShockRings escalonados + WindRibbon ao invés de cilindro seco!
		for i = 0, 1 do
			task.delay(0.05 * i, function()
				if not root.Parent then return end
				P.SpawnAfterimage(char, Color3.fromRGB(200, 230, 255), Enum.Material.ForceField, 0.24)
			end)
		end
		P.SpawnShockRing((root.CFrame * CFrame.new(0, 0.2, -2.4)).Position, Color3.new(1, 1, 1), 6.2, 0.24)
		P.SpawnTextureBurst(
			(root.CFrame * CFrame.new(0, 0.2, -4.2)).Position,
			VFXTextures.WindRibbon,
			accent,
			12,
			1.5,
			22,
			0.30,
			nil,
			secondary
		)
	end,
	PlaySkill2 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Corte Cruzado: duplo corte X brilhante + estrela dourada
		local baseCF = root.CFrame * CFrame.new(0, 0.35, -3.0)
		P.SpawnAnimeSlash({
			CenterCF = baseCF * CFrame.Angles(0, 0, math.rad(38)),
			Radius = 4.2,
			Width = 1.9,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.24,
			SparkColor = Color3.fromRGB(255, 220, 80),
		})
		P.SpawnAnimeSlash({
			CenterCF = baseCF * CFrame.Angles(0, 0, math.rad(-38)),
			Radius = 4.2,
			Width = 1.9,
			Accent = secondary,
			Secondary = accent,
			Duration = 0.24,
			SpinDeg = -68,
			SparkColor = Color3.fromRGB(255, 220, 80),
		})
		task.delay(0.14, function()
			if root.Parent then
				P.SpawnTextureBurst(
					baseCF.Position,
					VFXTextures.StarFlare,
					Color3.fromRGB(255, 225, 95),
					14,
					1.8,
					16,
					0.34
				)
			end
		end)
	end,
}

-- 2. firebrand (Uncommon)
SwordsVFX.firebrand = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		local isHeavy = kind == "M2" or step == 4
		P.SpawnAnimeSlash({
			CenterCF = slashCF(root, step, kind),
			Radius = if isHeavy then 4.2 else 3.4,
			Width = if isHeavy then 2.1 else 1.6,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.24,
		})
		P.SpawnTextureBurst(
			P.GetWeaponOrigin(char, "BladeTip"),
			VFXTextures.SoftGlow,
			accent,
			10,
			1.3,
			12,
			0.40,
			Vector3.new(0, 12, 0),
			secondary
		)
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Corte Flamejante: avanço deixando rastro de fogo no chão + arco laranja-ouro
		P.SpawnAnimeSlash({
			CenterCF = root.CFrame * CFrame.new(0, 0.3, -2.8) * CFrame.Angles(0, 0, math.rad(-22)),
			Radius = 4.2,
			Width = 2.0,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.26,
		})
		for i = 0, 2 do
			task.delay(0.06 * i, function()
				if not root.Parent then return end
				local gPos = root.Position - Vector3.new(0, 2.2, 0)
				P.SpawnTextureBurst(
					gPos,
					VFXTextures.SoftGlow,
					accent,
					8,
					1.6,
					6,
					0.50,
					Vector3.new(0, 10, 0),
					secondary
				)
				P.SpawnShockRing(gPos, secondary, 5.5, 0.28, Vector3.yAxis)
			end)
		end
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Erupção Solar: fissuras + sigilo solar + 3 pilares de fogo giratórios + anel solar
		task.delay(0.22, function()
			if not root.Parent then return end
			local groundPos = root.Position - Vector3.new(0, 2.3, 0)
			local rad = math.clamp(rangeVal, 9, 18)
			P.SpawnGroundSigil(groundPos, VFXTextures.RuneCircle, accent, secondary, rad * 0.75, 0.95, 110)
			P.SpawnShockRing(groundPos + Vector3.new(0, 0.15, 0), secondary, rad * 1.85, 0.50, Vector3.yAxis)
			for i = 1, 3 do
				local ang = (i / 3) * math.pi * 2
				local pPos = groundPos + Vector3.new(math.cos(ang) * 5.2, 0, math.sin(ang) * 5.2)
				P.SpawnEnergyPillar(pPos, accent, secondary, 2.2, 18, 0.55, 2)
			end
			P.SpawnCraterDebris(groundPos, 4.5, 8, 4, accent, false)
		end)
	end,
}

-- 3. ronin_katana (Rare)
SwordsVFX.ronin_katana = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, _accent, secondary)
		local sakuraPink = Color3.fromRGB(255, 175, 215)
		P.SpawnAnimeSlash({
			CenterCF = slashCF(root, step, kind),
			Radius = if kind == "M2" then 4.2 else 3.7,
			Width = if kind == "M2" then 1.35 else 1.0,
			Accent = secondary,
			Secondary = sakuraPink,
			Duration = 0.17,
			ThinCore = true,
			SparkColor = sakuraPink,
		})
		P.SpawnTextureBurst(
			P.GetWeaponOrigin(char, "BladeTip"),
			VFXTextures.StarFlare,
			sakuraPink,
			9,
			0.85,
			8,
			0.60,
			Vector3.new(0, -4, 0),
			Color3.new(1, 1, 1)
		)
	end,
	PlaySkill1 = function(char, root, _rangeVal, startPos, targetPos, accent, secondary)
		-- Corte Relâmpago (Iaijutsu): 3 afterimages + traço + atraso 0.12s + 4 cortes cruzados Judgement Cut
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -18)).Position
		local sakuraPink = Color3.fromRGB(255, 180, 220)
		local fwd = root.CFrame.LookVector
		local baseRot = root.CFrame - root.CFrame.Position
		for i = 0, 2 do
			local lerpPos = startPos:Lerp(dest, i / 2.5)
			P.SpawnAfterimage(
				char,
				if i % 2 == 0 then secondary else sakuraPink,
				Enum.Material.ForceField,
				0.34,
				CFrame.new(lerpPos) * baseRot
			)
		end
		P.SpawnLightningWeb(startPos, dest, Color3.new(1, 1, 1), sakuraPink, 2, 0.28, 8)
		task.delay(0.12, function()
			local center = CFrame.lookAt(dest, dest + Vector3.new(fwd.X, 0, fwd.Z))
			for j = 1, 4 do
				local ang =
					CFrame.Angles(math.rad(math.random(-35, 35)), math.rad(j * 45), math.rad(math.random(-65, 65)))
				P.SpawnAnimeSlash({
					CenterCF = center * ang,
					Radius = 4.6,
					Width = 0.95,
					Accent = Color3.new(1, 1, 1),
					Secondary = accent,
					Duration = 0.20,
					ThinCore = true,
					SparkColor = sakuraPink,
				})
			end
			P.SpawnShockRing(dest, sakuraPink, 11, 0.35)
		end)
	end,
	PlaySkill2 = function(_char, root, _rangeVal, _startPos, _targetPos, _accent, _secondary)
		-- Lâmina das Pétalas: ciclone de 8 arcos ultrafinos + tempestade giratória de pétalas rosa-brancas
		local sakuraPink = Color3.fromRGB(255, 175, 215)
		P.SpawnGroundSigil(root.Position, VFXTextures.EnergySwirl, sakuraPink, Color3.new(1, 1, 1), 7.5, 0.85, 140)
		for i = 0, 7 do
			task.delay(i * 0.055, function()
				if not root.Parent then return end
				local cf = root.CFrame
					* CFrame.Angles(
						math.rad((i % 3 - 1) * 18),
						math.rad(i * 65),
						math.rad(if i % 2 == 0 then 28 else -28)
					)
				P.SpawnAnimeSlash({
					CenterCF = cf,
					Radius = 5.6,
					Width = 1.05,
					Accent = Color3.new(1, 1, 1),
					Secondary = sakuraPink,
					Duration = 0.19,
					ThinCore = true,
				})
			end)
		end
		P.SpawnTextureBurst(
			root.Position + Vector3.new(0, 1.5, 0),
			VFXTextures.StarFlare,
			sakuraPink,
			28,
			1.05,
			16,
			1.05,
			Vector3.new(0, -3.2, 0),
			Color3.new(1, 1, 1)
		)
	end,
}

-- 4. venomshank (Rare)
SwordsVFX.venomshank = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		P.SpawnAnimeSlash({
			CenterCF = slashCF(root, step, kind),
			Radius = if kind == "M2" then 4.0 else 3.4,
			Width = if kind == "M2" then 2.0 else 1.5,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.23,
		})
		P.SpawnTextureBurst(
			P.GetWeaponOrigin(char, "BladeTip"),
			VFXTextures.SoftGlow,
			accent,
			8,
			0.9,
			6,
			0.45,
			Vector3.new(0, -16, 0),
			secondary
		)
	end,
	PlaySkill1 = function(_char, root, _rangeVal, _startPos, _targetPos, accent, secondary)
		-- Golpe Tóxico: hélice dupla verde-ácida + respingo corrosivo
		local origin = (root.CFrame * CFrame.new(0, 0.2, -1.8)).Position
		local dest = (root.CFrame * CFrame.new(0, 0.2, -12)).Position
		P.SpawnLightningWeb(origin, dest, accent, secondary, 2, 0.42, 7)
		P.SpawnShockRing((root.CFrame * CFrame.new(0, 0.2, -4.5)).Position, accent, 8.0, 0.30)
		P.SpawnTextureBurst(
			(root.CFrame * CFrame.new(0, 0.2, -6.5)).Position,
			VFXTextures.StylizedSmoke,
			accent,
			14,
			1.8,
			14,
			0.45,
			Vector3.new(0, -8, 0),
			secondary
		)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Nuvem Venenosa: sigilo bio-tóxico + domo verde-escuro + bolhas venenosas subindo
		local rad = math.clamp(rangeVal, 9, 18)
		local gPos = root.Position - Vector3.new(0, 2.2, 0)
		P.SpawnGroundSigil(gPos, VFXTextures.RuneCircle, accent, secondary, rad * 0.85, 1.15, -90)
		local dome = P.MakePart(
			Vector3.new(3, 3, 3),
			CFrame.new(root.Position),
			secondary,
			Enum.Material.ForceField,
			Enum.PartType.Ball,
			0.35
		)
		game:GetService("TweenService")
			:Create(dome, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Size = Vector3.new(rad * 1.5, rad * 1.1, rad * 1.5),
				Transparency = 0.86,
			})
			:Play()
		P.ScheduleDestroy(dome, 0.85)
		P.SpawnTextureBurst(
			gPos + Vector3.new(0, 0.8, 0),
			VFXTextures.StylizedSmoke,
			secondary,
			18,
			2.6,
			12,
			0.78,
			Vector3.new(0, 4, 0),
			accent
		)
		P.SpawnTextureBurst(
			gPos + Vector3.new(0, 0.5, 0),
			VFXTextures.SoftGlow,
			accent,
			14,
			1.1,
			10,
			0.75,
			Vector3.new(0, 9, 0)
		)
	end,
}

-- 5. illumina (Mythic)
SwordsVFX.illumina = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, _secondary)
		P.SpawnAnimeSlash({
			CenterCF = slashCF(root, step, kind),
			Radius = if kind == "M2" then 4.3 else 3.6,
			Width = if kind == "M2" then 2.1 else 1.55,
			Accent = accent,
			Secondary = Color3.new(1, 1, 1),
			Duration = 0.22,
			SparkColor = Color3.fromRGB(255, 240, 155),
		})
		P.SpawnTextureBurst(
			P.GetWeaponOrigin(char, "BladeTip"),
			VFXTextures.StarFlare,
			Color3.new(1, 1, 1),
			10,
			1.45,
			14,
			0.30,
			nil,
			accent
		)
	end,
	PlaySkill1 = function(char, root, _rangeVal, startPos, targetPos, accent, secondary)
		-- Lampejo Celestial: dash luminoso com asas/penas de luz + estocada radiante
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -20)).Position
		local baseRot = root.CFrame - root.CFrame.Position
		for i = 0, 2 do
			P.SpawnAfterimage(
				char,
				Color3.fromRGB(255, 245, 190),
				Enum.Material.Neon,
				0.34,
				CFrame.new(startPos:Lerp(dest, i / 2.2)) * baseRot
			)
		end
		-- Asas de luz na origem
		P.SpawnTextureBurst(
			startPos + (root.CFrame.RightVector * 2.4),
			VFXTextures.StarFlare,
			Color3.new(1, 1, 1),
			8,
			1.6,
			14,
			0.42,
			Vector3.new(0, 4, 0)
		)
		P.SpawnTextureBurst(
			startPos - (root.CFrame.RightVector * 2.4),
			VFXTextures.StarFlare,
			Color3.new(1, 1, 1),
			8,
			1.6,
			14,
			0.42,
			Vector3.new(0, 4, 0)
		)
		task.delay(0.10, function()
			P.SpawnEnergyPillar(dest, accent, secondary, 3.2, 16, 0.40, 2)
			P.SpawnShockRing(dest, Color3.new(1, 1, 1), 11, 0.32)
		end)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, _secondary)
		-- Julgamento da Luz: círculo angelical no alto + 6 espadas espectrais caem em anel -> pilar divino + ImpactFrame
		local rad = math.clamp(rangeVal, 11, 18)
		local center = root.Position
		P.SpawnGroundSigil(center, VFXTextures.RuneCircle, accent, Color3.new(1, 1, 1), rad * 0.85, 1.15, 95)
		P.SpawnFloatingBlades(center, 6, accent, Color3.new(1, 1, 1), "Rain", rad * 0.52, 0.72)
		task.delay(0.28, function()
			P.SpawnEnergyPillar(center, accent, Color3.new(1, 1, 1), math.min(rad * 0.22, 4.0), 58, 0.62, 3)
			P.TriggerAnimeImpactFrame(Color3.fromRGB(255, 242, 185), false, true)
		end)
	end,
}

-- 6. azure_periastron (Impossible)
SwordsVFX.azure_periastron = {
	PlayAttack = function(char, root, kind, step, _variant, _rangeVal, accent, secondary)
		P.SpawnAnimeSlash({
			CenterCF = slashCF(root, step, kind),
			Radius = if kind == "M2" then 4.5 else 3.7,
			Width = if kind == "M2" then 2.2 else 1.65,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.23,
			SparkColor = secondary,
		})
		P.SpawnLightningWeb(
			P.GetWeaponOrigin(char, "BladeTip"),
			(root.CFrame * CFrame.new(0, 0.4, -5.4)).Position,
			accent,
			secondary,
			1,
			0.30,
			8
		)
	end,
	PlaySkill1 = function(char, root, _rangeVal, startPos, targetPos, accent, secondary)
		-- Passo Estelar: 4 afterimages constelares + raio safira + corte crescente estelar
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -22)).Position
		local baseRot = root.CFrame - root.CFrame.Position
		for i = 0, 3 do
			P.SpawnAfterimage(
				char,
				if i % 2 == 0 then accent else secondary,
				Enum.Material.ForceField,
				0.38,
				CFrame.new(startPos:Lerp(dest, i / 3)) * baseRot
			)
		end
		P.SpawnLightningWeb(startPos, dest, accent, secondary, 3, 0.45, 7)
		task.delay(0.10, function()
			if not root.Parent then return end
			P.SpawnAnimeSlash({
				CenterCF = CFrame.new(dest + Vector3.new(0, 0.3, 0)) * baseRot,
				Radius = 5.0,
				Width = 2.0,
				Accent = accent,
				Secondary = secondary,
				Duration = 0.24,
			})
			P.SpawnShockRing(dest, secondary, 12, 0.34)
		end)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Tempestade Azul: domínio GalaxyVortex + 8 espadas astrais orbitando + armilar + descarga + ImpactFrame duplo
		local rad = math.clamp(rangeVal, 11, 19)
		local center = root.Position
		P.SpawnGroundSigil(center, VFXTextures.GalaxyVortex, accent, secondary, rad * 0.95, 1.25, 130)
		P.SpawnFloatingBlades(center, 8, accent, secondary, "Orbit", rad * 0.55, 0.95)
		P.SpawnArmillaryRings(center + Vector3.new(0, 2.2, 0), accent, secondary, rad * 0.48, 0.90)
		task.delay(0.18, function()
			if not root.Parent then return end
			P.SpawnLightningWeb(center + Vector3.new(0, 22, 0), center, accent, secondary, 4, 0.55, 6)
			P.TriggerAnimeImpactFrame(accent, true, true)
		end)
	end,
}

return SwordsVFX
