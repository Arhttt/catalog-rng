--!strict
-- RangedAndStaffsVFX.luau
-- VFX exclusivos para Armas à Distância e Cajados:
-- paintball_gun, bamboo_blowgun, hyperlaser_gun, rocket_launcher,
-- red_hyperlaser, subspace_tripmine, ice_staff, crimson_staff.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))
local P = require(Utility:WaitForChild("VFXPrimitives"))

local SwordsVFX = require(script.Parent:WaitForChild("SwordsVFX"))
type GearVFXHandler = SwordsVFX.GearVFXHandler

local RangedAndStaffsVFX: { [string]: GearVFXHandler } = {}

local function resolveAimPos(root: BasePart, _origin: Vector3, rangeVal: number, targetPos: Vector3?): Vector3
	if targetPos then return targetPos end
	local dist = math.clamp(rangeVal, 16, 65)
	return (root.CFrame * CFrame.new(0, 0.3, -dist)).Position
end

-- 18. paintball_gun (Common)
RangedAndStaffsVFX.paintball_gun = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnProjectile3D(muzzle, dest, "Paintball", accent, secondary, 0.16, 0.8, function(hitPos)
			P.SpawnShockRing(hitPos, accent, 5.5, 0.24)
			P.SpawnTextureBurst(hitPos, VFXTextures.SoftGlow, secondary, 9, 1.3, 12, 0.32)
		end)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, _accent, _secondary)
		-- Rajada Tripla: 3 disparos rápidos ciano / azul / amarelo
		local cols = { Color3.fromRGB(60, 235, 255), Color3.fromRGB(70, 115, 255), Color3.fromRGB(255, 220, 60) }
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local baseEnd = resolveAimPos(root, muzzle, rangeVal, targetPos)
		for i, col in ipairs(cols) do
			task.delay((i - 1) * 0.08, function()
				local spread = Vector3.new((i - 2) * 1.4, (math.random() - 0.5) * 0.6, 0)
				P.SpawnProjectile3D(
					muzzle,
					baseEnd + spread,
					"Paintball",
					col,
					Color3.new(1, 1, 1),
					0.15,
					0.5,
					function(hp)
						P.SpawnShockRing(hp, col, 6.2, 0.24)
						P.SpawnTextureBurst(hp, VFXTextures.SoftGlow, col, 8, 1.4, 14, 0.32)
					end
				)
			end)
		end
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Bomba de Tinta: projétil parabólico grande -> poça/splash 3D + gotas voando em arco
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnProjectile3D(muzzle, dest, "Paintball", accent, secondary, 0.22, 4.5, function(hp)
			P.SpawnGroundSigil(hp, VFXTextures.SoftGlow, accent, secondary, 7.5, 1.05, 25)
			P.SpawnShockRing(hp, secondary, 13, 0.38)
			P.SpawnCraterDebris(hp, 3.8, 4, 7, accent, false)
		end)
	end,
}

-- 19. bamboo_blowgun (Uncommon)
RangedAndStaffsVFX.bamboo_blowgun = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnShockRing(muzzle, secondary, 2.8, 0.16)
		P.SpawnProjectile3D(muzzle, dest, "Dart", accent, secondary, 0.14, 0, function(hp)
			P.SpawnSmokePuff(hp, accent, secondary, 6, 1.8, 10, 0.36)
		end)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, _secondary)
		-- Dardo Paralisante: dardo longo envolto em espiral verde-elétrica + mini-raios no alvo
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnProjectile3D(muzzle, dest, "Dart", Color3.fromRGB(135, 255, 90), accent, 0.16, 0, function(hp)
			P.SpawnLightningWeb(
				hp + Vector3.new(0, 2.5, 0),
				hp - Vector3.new(0, 0.8, 0),
				Color3.fromRGB(145, 255, 95),
				accent,
				3,
				0.30,
				9
			)
			P.SpawnShockRing(hp, accent, 7.5, 0.28)
		end)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Chuva de Dardos: leque de 5 dardos simultâneos + nuvem de esporos
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local centerEnd = resolveAimPos(root, muzzle, rangeVal, targetPos)
		local dir = (centerEnd - muzzle)
		local dist = math.max(12, dir.Magnitude)
		local baseCF = CFrame.lookAt(muzzle, centerEnd)
		for i = -2, 2 do
			local spreadDir = (baseCF * CFrame.Angles(0, math.rad(i * 6.5), 0)).LookVector
			local dest = muzzle + spreadDir * dist
			P.SpawnProjectile3D(muzzle, dest, "Dart", accent, secondary, 0.16, 0, function(hp)
				P.SpawnSmokePuff(hp, accent, secondary, 5, 2.0, 10, 0.45, Vector3.new(0, 3, 0))
			end)
		end
	end,
}

-- 20. hyperlaser_gun (Rare)
RangedAndStaffsVFX.hyperlaser_gun = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnShockRing(muzzle, secondary, 4.0, 0.18)
		P.SpawnLightningWeb(muzzle, dest, accent, secondary, 1, 0.40, 7)
		P.SpawnTextureBurst(dest, VFXTextures.StarFlare, accent, 8, 1.35, 11, 0.26)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Disparo de Pulso: orbe de plasma ciano -> pulso EMP com LightningBeams
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnProjectile3D(muzzle, dest, "PlasmaOrb", accent, secondary, 0.17, 0, function(hp)
			P.SpawnShockRing(hp, accent, 12.5, 0.36)
			P.SpawnLightningWeb(
				hp + Vector3.new(0, 3.5, 0),
				hp + Vector3.new(3, 0, 2),
				accent,
				Color3.new(1, 1, 1),
				3,
				0.42,
				7
			)
		end)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Raio Hiperlaser: carga breve 0.14s no MuzzlePoint -> feixe ciano-branco + dupla hélice LightningBeams
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnShockRing(muzzle, secondary, 6.2, 0.14)
		task.delay(0.14, function()
			local curMuzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
			P.SpawnLightningWeb(curMuzzle, dest, Color3.new(1, 1, 1), accent, 4, 0.72, 6)
			P.SpawnShockRing(curMuzzle, accent, 7.5, 0.28)
			P.SpawnTextureBurst(dest, VFXTextures.ImpactSpike, accent, 16, 2.0, 22, 0.38)
		end)
	end,
}

-- 21. rocket_launcher (Epic)
RangedAndStaffsVFX.rocket_launcher = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnSmokePuff(
			(root.CFrame * CFrame.new(0.4, 1.0, 1.6)).Position,
			Color3.fromRGB(190, 190, 200),
			Color3.fromRGB(140, 140, 150),
			7,
			2.2,
			12,
			0.42
		)
		P.SpawnProjectile3D(muzzle, dest, "Rocket", accent, secondary, 0.22, 0.5, function(hp)
			P.SpawnShockRing(hp, accent, 13.5, 0.38)
			P.SpawnFlameBurst(hp, accent, secondary, 5, 2.4, 12, 0.42)
			P.SpawnSmokePuff(hp, secondary, Color3.fromRGB(150, 140, 135), 9, 2.8, 14, 0.52)
		end)
	end,
	PlaySkill1 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Salto de Foguete: detonação sob os pés + anéis propulsores no voo
		local gPos = root.Position - Vector3.new(0, 2.2, 0)
		P.SpawnShockRing(gPos, accent, math.clamp(rangeVal, 10, 16) * 1.4, 0.40, Vector3.yAxis)
		P.SpawnSmokePuff(gPos, Color3.fromRGB(205, 195, 180), Color3.fromRGB(145, 135, 130), 10, 2.8, 16, 0.55)
		for i = 1, 3 do
			task.delay(i * 0.08, function()
				if root.Parent then P.SpawnShockRing(root.Position - Vector3.new(0, 1.8, 0), secondary, 6.5, 0.26) end
			end)
		end
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Míssil Termobárico: ogiva maior + chamas contínuas + 2 ondas anti-N64 + cratera + ImpactFrame
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnProjectile3D(muzzle, dest, "Rocket", accent, Color3.fromRGB(255, 235, 130), 0.18, 1.2, function(hp)
			local fireBall =
				P.MakePart(Vector3.new(4, 4, 4), CFrame.new(hp), accent, Enum.Material.Neon, Enum.PartType.Ball, 0.12)
			TweenService:Create(fireBall, TweenInfo.new(0.32, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				Size = Vector3.new(18, 18, 18),
				Transparency = 1,
			}):Play()
			P.ScheduleDestroy(fireBall, 0.36)
			P.SpawnShockRing(hp, accent, 20, 0.45)
			P.SpawnShockRing(hp, secondary, 14, 0.36)
			P.SpawnFlameBurst(hp, accent, Color3.fromRGB(255, 240, 165), 8, 3.2, 16, 0.58)
			P.SpawnSmokePuff(hp, Color3.fromRGB(140, 125, 120), Color3.fromRGB(95, 85, 85), 14, 3.6, 18, 0.70)
			P.SpawnCraterDebris(hp, 5.0, 10, 6, accent, false)
			P.TriggerAnimeImpactFrame(accent, false, true, char)
		end)
	end,
}

-- 22. red_hyperlaser (Mythic) — Regra do Vermelho segura: faíscas estelares âmbar-brancas + FlameBurst contínuo
RangedAndStaffsVFX.red_hyperlaser = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, _secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnShockRing(muzzle, accent, 5.0, 0.18)
		P.SpawnLightningWeb(muzzle, dest, accent, Color3.new(1, 1, 1), 2, 0.55, 7)
		P.SpawnTextureBurst(
			dest,
			VFXTextures.StarFlare,
			Color3.fromRGB(255, 220, 140),
			10,
			1.5,
			16,
			0.28,
			nil,
			Color3.new(1, 1, 1)
		)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Sobrecarga Carmesim: feixe grosso carmesim-branco + chamas contínuas + faíscas estelares seguras
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, targetPos)
		P.SpawnShockRing(muzzle, Color3.new(1, 1, 1), 7.2, 0.26)
		P.SpawnLightningWeb(muzzle, dest, accent, secondary, 4, 0.78, 6)
		P.SpawnFlameBurst(dest, accent, Color3.fromRGB(255, 230, 150), 6, 2.4, 14, 0.42)
		P.SpawnTextureBurst(
			dest,
			VFXTextures.StarFlare,
			Color3.fromRGB(255, 225, 145),
			14,
			2.0,
			22,
			0.38,
			nil,
			Color3.new(1, 1, 1)
		)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Canhão Orbital: sigilo/mira tática pulsante no chão -> pilar orbital colossal do céu + 3 anéis + ImpactFrame duplo
		local dest = resolveAimPos(root, root.Position, rangeVal, targetPos)
		P.SpawnOrbitalBeam(dest, accent, secondary, 4.4, 0.20, 0.72)
		task.delay(0.20, function()
			P.TriggerAnimeImpactFrame(accent, true, true, char)
		end)
	end,
}

-- 23. subspace_tripmine (Legendary)
RangedAndStaffsVFX.subspace_tripmine = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = resolveAimPos(root, muzzle, rangeVal, nil)
		P.SpawnProjectile3D(muzzle, dest, "GlitchCube", accent, secondary, 0.16, 1.5, function(hp)
			P.SpawnShockRing(hp, accent, 8.5, 0.28)
			P.SpawnTextureBurst(hp, VFXTextures.StarFlare, secondary, 10, 1.3, 14, 0.30)
		end)
	end,
	PlaySkill1 = function(char, root, _rangeVal, _startPos, targetPos, accent, secondary)
		-- Mina Subespacial: cubo wireframe magenta arremessado -> pousa -> pulsa 2x -> detona glitch
		local muzzle = P.GetWeaponOrigin(char, "MuzzlePoint")
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -5.0)).Position
		P.SpawnProjectile3D(muzzle, dest, "GlitchCube", accent, secondary, 0.16, 2.2, function(hp)
			local mine = P.MakePart(
				Vector3.new(2.0, 2.0, 2.0),
				CFrame.new(hp + Vector3.new(0, 0.8, 0)),
				accent,
				Enum.Material.ForceField,
				Enum.PartType.Block,
				0.1
			)
			P.SpawnShockRing(hp, accent, 5.0, 0.12)
			task.delay(0.11, function()
				if mine.Parent then
					mine.Size = Vector3.new(2.6, 2.6, 2.6)
					P.SpawnShockRing(hp, secondary, 6.5, 0.14)
				end
			end)
			task.delay(0.20, function()
				if mine.Parent then mine:Destroy() end
				P.SpawnShockRing(hp, accent, 16, 0.42)
				P.SpawnCraterDebris(hp, 4.2, 4, 8, accent, false)
				P.SpawnTextureBurst(hp, VFXTextures.StarFlare, secondary, 18, 2.0, 22, 0.42)
			end)
			P.ScheduleDestroy(mine, 0.25)
		end)
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Implosão Subespacial: 0.15s sucção -> explosão de cubos neon magenta-rosa + anéis warp + ImpactFrame magenta
		local rad = math.clamp(rangeVal, 12, 20)
		local center = root.Position
		local pullOrb = P.MakePart(
			Vector3.new(9, 9, 9),
			CFrame.new(center),
			accent,
			Enum.Material.ForceField,
			Enum.PartType.Ball,
			0.45
		)
		TweenService:Create(pullOrb, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			Size = Vector3.new(0.4, 0.4, 0.4),
			Transparency = 0.05,
		}):Play()
		P.ScheduleDestroy(pullOrb, 0.17)
		task.delay(0.15, function()
			if not root.Parent then return end
			P.SpawnGroundSigil(center, VFXTextures.GalaxyVortex, accent, secondary, rad * 0.9, 1.05, 160)
			P.SpawnShockRing(center, accent, rad * 1.75, 0.46)
			P.SpawnShockRing(center, secondary, rad * 1.25, 0.36)
			P.SpawnCraterDebris(center, rad * 0.42, 6, 9, accent, true)
			P.SpawnTextureBurst(center, VFXTextures.StarFlare, secondary, 22, 2.2, 24, 0.46)
			P.TriggerAnimeImpactFrame(accent, true, true, char)
		end)
	end,
}

-- 24. ice_staff (Rare)
RangedAndStaffsVFX.ice_staff = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local staffTip = P.GetWeaponOrigin(char, "StaffTip")
		local dest = resolveAimPos(root, staffTip, rangeVal, nil)
		P.SpawnTextureBurst(staffTip, VFXTextures.RuneCircle, secondary, 2, 2.6, 1, 0.28)
		P.SpawnProjectile3D(staffTip, dest, "PlasmaOrb", accent, secondary, 0.20, 0, function(hp)
			P.SpawnShockRing(hp, accent, 8.0, 0.30)
			P.SpawnCrystalLotus(hp - Vector3.new(0, 1.4, 0), accent, secondary, 6, 0.65, false)
		end)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Lança Glacial: círculo mágico gira no StaffTip -> dispara lança de gelo 3D esculpida
		local staffTip = P.GetWeaponOrigin(char, "StaffTip")
		local dest = resolveAimPos(root, staffTip, rangeVal, targetPos)
		P.SpawnShockRing(staffTip, accent, 5.2, 0.24)
		P.SpawnProjectile3D(staffTip, dest, "IceLance", accent, secondary, 0.18, 0, function(hp)
			P.SpawnCrystalLotus(hp - Vector3.new(0, 1.2, 0), accent, secondary, 6, 0.85, false)
			P.SpawnShockRing(hp, secondary, 11, 0.34)
		end)
	end,
	PlaySkill2 = function(_char, root, rangeVal, _startPos, _targetPos, accent, secondary)
		-- Tempestade Polar: sigilo de gelo giratório + redemoinho de névoa cel-shaded + lótus dupla 3D
		local rad = math.clamp(rangeVal, 11, 18)
		P.SpawnGroundSigil(root.Position, VFXTextures.RuneCircle, accent, secondary, rad * 0.9, 1.25, 100)
		P.SpawnCrystalLotus(root.Position - Vector3.new(0, 2.2, 0), accent, secondary, 7, 1.25, true)
		P.SpawnSmokePuff(
			root.Position + Vector3.new(0, 1.5, 0),
			Color3.fromRGB(215, 250, 255),
			accent,
			14,
			3.4,
			16,
			0.75
		)
	end,
}

-- 25. crimson_staff (Legendary) — Regra do Vermelho segura: línguas contínuas de chama + fumaça escura
RangedAndStaffsVFX.crimson_staff = {
	PlayAttack = function(char, root, _kind, _step, _variant, rangeVal, accent, secondary)
		local staffTip = P.GetWeaponOrigin(char, "StaffTip")
		local dest = resolveAimPos(root, staffTip, rangeVal, nil)
		P.SpawnTextureBurst(staffTip, VFXTextures.RuneCircle, accent, 2, 2.8, 1, 0.28)
		P.SpawnProjectile3D(staffTip, dest, "ChaosOrb", accent, Color3.fromRGB(25, 10, 15), 0.20, 0, function(hp)
			P.SpawnShockRing(hp, accent, 8.5, 0.30)
			P.SpawnFlameBurst(hp, accent, Color3.fromRGB(255, 225, 130), 5, 2.2, 14, 0.38)
			P.SpawnTextureBurst(
				hp,
				VFXTextures.StarFlare,
				Color3.fromRGB(255, 220, 120),
				8,
				1.4,
				15,
				0.30,
				nil,
				secondary
			)
		end)
	end,
	PlaySkill1 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Chamas do Caos: jato cônico volumoso de chamas carmesim contínuas + fumaça cel-shaded + runas
		local staffTip = P.GetWeaponOrigin(char, "StaffTip")
		local dest = resolveAimPos(root, staffTip, rangeVal, targetPos)
		P.SpawnTextureBurst(staffTip, VFXTextures.RuneCircle, accent, 2, 3.6, 1, 0.34)
		for i = 1, 4 do
			local p = staffTip:Lerp(dest, i / 4.2)
			task.delay((i - 1) * 0.04, function()
				P.SpawnSmokePuff(
					p,
					Color3.fromRGB(32, 12, 16),
					accent,
					5,
					2.6 + i * 0.45,
					12,
					0.48,
					Vector3.new(0, 7, 0)
				)
				P.SpawnFlameBurst(p, accent, secondary, 5, 2.2 + i * 0.4, 14, 0.44)
			end)
		end
	end,
	PlaySkill2 = function(char, root, rangeVal, _startPos, targetPos, accent, secondary)
		-- Meteoro Carmesim: portal rúnico de caos no céu -> meteoro 3D flamejante despenca -> cratera + pilares infernais + ImpactFrame
		local dest = targetPos or (root.CFrame * CFrame.new(0, 0, -8.0)).Position
		local gRay = P.RaycastGround(dest, 24)
		local gPos = if gRay then gRay.Position else dest
		local portalPos = gPos + Vector3.new(0, 28, 0)
		local rad = math.clamp(rangeVal, 12, 20)

		P.SpawnGroundSigil(gPos, VFXTextures.RuneCircle, accent, Color3.fromRGB(20, 8, 12), rad * 0.8, 1.15, 120)
		local skyPortal = P.MakePart(
			Vector3.new(12, 0.2, 12),
			CFrame.new(portalPos),
			accent,
			Enum.Material.Neon,
			Enum.PartType.Block,
			1
		)
		local sg = Instance.new("SurfaceGui")
		sg.Face = Enum.NormalId.Bottom
		sg.LightInfluence = 0
		sg.Parent = skyPortal
		local img = Instance.new("ImageLabel")
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Image = VFXTextures.RuneCircle
		img.ImageColor3 = accent
		img.Parent = sg
		P.ScheduleDestroy(skyPortal, 0.65)

		P.SpawnFallingMeteor(portalPos, gPos, accent, secondary, 3.8, 0.36, function(hitPos)
			P.SpawnCraterDebris(hitPos, rad * 0.52, 12, 7, accent, false)
			P.SpawnEnergyPillar(hitPos, accent, secondary, 3.6, 36, 0.62, 3)
			P.TriggerAnimeImpactFrame(accent, true, true, char)
		end)
	end,
}

return RangedAndStaffsVFX
