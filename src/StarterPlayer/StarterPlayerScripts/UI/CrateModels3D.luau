--!strict
-- CrateModels3D.luau
-- Renderiza no ViewportFrame da UI de seleção de caixas exatamente os mesmos modelos 3D
-- detalhados do mapa (ReplicatedStorage.CrateTemplates) com VFX multicamada de alta qualidade:
-- • Duplo anel rúnico 3D orbital contrarrotativo sob a base do baú
-- • Aura volumétrica pulsante + 3 feixes de luz suaves oscilantes atrás da abertura
-- • Orbes bokeh, estrelas cintilantes de 4 pontas e filetes verticais de energia subindo a 60 FPS.

local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local EconomyConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("EconomyConfig"))

local CrateModels3D = {}

type CrateVFXTheme = {
	Main: Color3,
	Alt: Color3,
}

local VFX_THEMES: { [string]: CrateVFXTheme } = {
	Cosmetics = { Main = Color3.fromRGB(92, 182, 255), Alt = Color3.fromRGB(212, 238, 255) },
	Gears     = { Main = Color3.fromRGB(168, 66, 255), Alt = Color3.fromRGB(236, 110, 255) },
	Special   = { Main = Color3.fromRGB(32, 234, 112), Alt = Color3.fromRGB(255, 212, 74) },
}

local ORB_TEX = "rbxasset://textures/particles/fire_sparks_main.dds"
local STAR_TEX = "rbxasset://textures/particles/sparkles_main.dds"

type UIParticle = {
	Img: ImageLabel,
	Kind: "Star" | "Orb" | "Streak",
	Age: number,
	Life: number,
	StartX: number,
	StartY: number,
	Rise: number,
	SwayAmp: number,
	SwayFreq: number,
	Phase: number,
	MaxW: number,
	MaxH: number,
	RotSpeed: number,
	BaseAlpha: number,
}

type RayEntry = {
	Frame: Frame,
	BaseRot: number,
	Phase: number,
}

-- Remove elementos que não renderizam no ViewportFrame
local function sanitizeClone(root: Instance)
	for _, desc in ipairs(root:GetDescendants()) do
		if
			desc:IsA("BaseScript")
			or desc:IsA("Light")
			or desc:IsA("ProximityPrompt")
			or desc:IsA("BillboardGui")
			or desc:IsA("ParticleEmitter")
			or desc:IsA("Beam")
			or string.sub(desc.Name, 1, 11) == "PixelSpark_"
		then
			desc:Destroy()
		end
	end
end

-- Constrói um anel 3D fino e suave para a base do baú no ViewportFrame
local function buildOrbitalRing(world: WorldModel, name: string, radius: number, thickness: number, color: Color3, trans: number, dashed: boolean): Model
	local ring = Instance.new("Model")
	ring.Name = name
	local pivot = Instance.new("Part")
	pivot.Size = Vector3.new(0.1, 0.1, 0.1)
	pivot.Transparency = 1
	pivot.Anchored = true
	pivot.CanCollide = false
	pivot.Parent = ring
	ring.PrimaryPart = pivot

	local segs = 28
	local segLen = (2 * math.pi * radius / segs) * (if dashed then 0.58 else 1.06)
	for i = 0, segs - 1 do
		if not dashed or (i % 2 == 0) then
			local ang = (i / segs) * math.pi * 2
			local seg = Instance.new("Part")
			seg.Name = "Seg_" .. tostring(i)
			seg.Size = Vector3.new(thickness, thickness * 0.65, segLen)
			seg.CFrame = CFrame.Angles(0, ang, 0) * CFrame.new(radius, 0, 0)
			seg.Color = color
			seg.Material = Enum.Material.Neon
			seg.Transparency = trans
			seg.Anchored = true
			seg.CanCollide = false
			seg.Parent = ring
		end
	end

	ring.Parent = world
	return ring
end

-- Cria aura volumétrica, feixes suaves de luz, orbes bokeh, estrelas 4 pontas e filetes de energia
local function createUIVFXOverlay(parent: Instance, theme: CrateVFXTheme): (ImageLabel, ImageLabel, { RayEntry }, { UIParticle })
	local outerAura = Instance.new("ImageLabel")
	outerAura.Name = "VFX_OuterAura"
	outerAura.AnchorPoint = Vector2.new(0.5, 0.5)
	outerAura.Position = UDim2.fromScale(0.5, 0.48)
	outerAura.Size = UDim2.fromScale(1.12, 1.12)
	outerAura.BackgroundTransparency = 1
	outerAura.Image = ORB_TEX
	outerAura.ImageColor3 = theme.Main
	outerAura.ImageTransparency = 0.24
	outerAura.ScaleType = Enum.ScaleType.Fit
	outerAura.ZIndex = 2
	outerAura.Parent = parent

	local innerAura = Instance.new("ImageLabel")
	innerAura.Name = "VFX_InnerAura"
	innerAura.AnchorPoint = Vector2.new(0.5, 0.5)
	innerAura.Position = UDim2.fromScale(0.5, 0.42)
	innerAura.Size = UDim2.fromScale(0.72, 0.72)
	innerAura.BackgroundTransparency = 1
	innerAura.Image = ORB_TEX
	innerAura.ImageColor3 = theme.Alt
	innerAura.ImageTransparency = 0.38
	innerAura.ScaleType = Enum.ScaleType.Fit
	innerAura.ZIndex = 2
	innerAura.Parent = parent

	-- 3 feixes volumétricos suaves saindo da abertura do baú
	local rays: { RayEntry } = {}
	for idx, spec in ipairs({
		{ X = 0.42, Rot = -14, W = 0.22, Col = theme.Main },
		{ X = 0.50, Rot = 0,   W = 0.28, Col = Color3.fromRGB(255, 255, 255) },
		{ X = 0.58, Rot = 14,  W = 0.22, Col = theme.Alt },
	}) do
		local ray = Instance.new("Frame")
		ray.Name = "VFX_LightRay_" .. tostring(idx)
		ray.AnchorPoint = Vector2.new(0.5, 1)
		ray.Position = UDim2.fromScale(spec.X, 0.56)
		ray.Size = UDim2.fromScale(spec.W, 0.54)
		ray.Rotation = spec.Rot
		ray.BackgroundColor3 = spec.Col
		ray.BackgroundTransparency = 0.78
		ray.BorderSizePixel = 0
		ray.ZIndex = 2

		local grad = Instance.new("UIGradient")
		grad.Rotation = -90
		grad.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.22, 0.42),
			NumberSequenceKeypoint.new(0.68, 0.84),
			NumberSequenceKeypoint.new(1, 1),
		})
		grad.Parent = ray
		ray.Parent = parent
		table.insert(rays, { Frame = ray, BaseRot = spec.Rot, Phase = idx * 1.9 })
	end

	local particles: { UIParticle } = {}
	local total = 24
	for i = 1, total do
		local kind: "Star" | "Orb" | "Streak" = if i % 4 == 0 then "Streak" elseif i % 2 == 0 then "Star" else "Orb"
		local img = Instance.new("ImageLabel")
		img.Name = "VFX_" .. kind .. "_" .. tostring(i)
		img.AnchorPoint = Vector2.new(0.5, 0.5)
		img.BackgroundTransparency = 1
		img.Image = if kind == "Star" then STAR_TEX else ORB_TEX
		img.ImageColor3 = if i % 3 == 0 then Color3.fromRGB(255, 255, 255) elseif i % 2 == 0 then theme.Alt else theme.Main
		img.ImageTransparency = 1
		img.ScaleType = if kind == "Streak" then Enum.ScaleType.Stretch else Enum.ScaleType.Fit
		img.ZIndex = if kind == "Streak" or (i % 3 ~= 1) then 4 else 2
		img.Parent = parent

		local life = if kind == "Streak" then (0.95 + math.random() * 0.6) elseif kind == "Star" then (1.4 + math.random() * 1.1) else (2.1 + math.random() * 1.4)
		local sz = if kind == "Star" then (32 + math.random() * 30) elseif kind == "Orb" then (22 + math.random() * 26) else (10 + math.random() * 8)
		table.insert(particles, {
			Img = img,
			Kind = kind,
			Age = math.random() * life,
			Life = life,
			StartX = 0.22 + math.random() * 0.56,
			StartY = 0.48 + math.random() * 0.16,
			Rise = if kind == "Streak" then (0.38 + math.random() * 0.22) else (0.28 + math.random() * 0.24),
			SwayAmp = if kind == "Streak" then 0.008 else (0.025 + math.random() * 0.04),
			SwayFreq = 1.6 + math.random() * 1.8,
			Phase = math.random() * math.pi * 2,
			MaxW = sz,
			MaxH = if kind == "Streak" then (sz * 3.4) else sz,
			RotSpeed = if kind == "Star" then ((math.random() - 0.5) * 120) else 0,
			BaseAlpha = if kind == "Star" then 0.0 elseif kind == "Streak" then 0.12 else 0.16,
		})
	end

	return outerAura, innerAura, rays, particles
end

function CrateModels3D.Create(parent: Instance, machineId: EconomyConfig.MachineId): ViewportFrame
	local theme = VFX_THEMES[machineId] or VFX_THEMES.Cosmetics
	local outerAura, innerAura, rays, particles = createUIVFXOverlay(parent, theme)

	local vp = Instance.new("ViewportFrame")
	vp.Name = "Crate3D_" .. machineId
	vp.Size = UDim2.fromScale(0.95, 0.95)
	vp.Position = UDim2.fromScale(0.5, 0.47)
	vp.AnchorPoint = Vector2.new(0.5, 0.5)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(214, 220, 236)
	vp.LightColor = Color3.fromRGB(255, 255, 255)
	vp.LightDirection = Vector3.new(-0.55, -1.0, -0.95)
	vp.ZIndex = 3

	local world = Instance.new("WorldModel")
	world.Parent = vp

	local cam = Instance.new("Camera")
	cam.FieldOfView = 38
	cam.CFrame = CFrame.lookAt(Vector3.new(0, 4.15, 12.6), Vector3.new(0, 1.45, 0))
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Parent = parent

	-- Duplo anel rúnico orbital contrarrotativo sob o baú
	local outerRing = buildOrbitalRing(world, "OuterHaloRing", 3.35, 0.08, theme.Main, 0.20, false)
	local innerRing = buildOrbitalRing(world, "InnerRuneRing", 2.95, 0.06, theme.Alt, 0.32, true)

	task.spawn(function()
		local templates = ReplicatedStorage:WaitForChild("CrateTemplates", 10)
		if not templates or not vp.Parent then
			return
		end
		local template = templates:WaitForChild(machineId, 10)
		if not template or not template:IsA("Model") or not vp.Parent then
			return
		end

		local templateBaseCF = template:GetPivot()

		local rig = template:Clone()
		sanitizeClone(rig)
		rig:PivotTo(CFrame.new(0, 0, 0))
		rig.Parent = world

		local childConn = template.ChildAdded:Connect(function(child: Instance)
			if not vp.Parent or not rig.Parent then
				return
			end
			if rig:FindFirstChild(child.Name) or string.sub(child.Name, 1, 11) == "PixelSpark_" then
				return
			end
			local cloned = child:Clone()
			sanitizeClone(cloned)
			if cloned:IsA("Model") and child:IsA("Model") then
				local rel = templateBaseCF:ToObjectSpace(child:GetPivot())
				cloned:PivotTo(rig:GetPivot() * rel)
			elseif cloned:IsA("BasePart") and child:IsA("BasePart") then
				local rel = templateBaseCF:ToObjectSpace(child.CFrame)
				cloned.CFrame = rig:GetPivot() * rel
			end
			cloned.Parent = rig
		end)

		local t = math.random() * 6.28
		local renderConn: RBXScriptConnection
		renderConn = RunService.RenderStepped:Connect(function(dt: number)
			if not vp.Parent then
				renderConn:Disconnect()
				childConn:Disconnect()
				return
			end
			t += dt
			local bobY = math.sin(t * 2.0) * 0.2
			local yaw = math.sin(t * 0.65) * 0.34
			rig:PivotTo(CFrame.new(0, bobY, 0) * CFrame.Angles(math.rad(6), yaw, 0))
			outerRing:PivotTo(CFrame.new(0, -1.12 + bobY * 0.35, 0) * CFrame.Angles(math.rad(6), t * 0.45, 0))
			innerRing:PivotTo(CFrame.new(0, -1.04 + bobY * 0.45, 0) * CFrame.Angles(math.rad(6), -t * 0.72, 0))

			-- Pulso suave das auras e feixes volumétricos
			local pulse = 0.5 + 0.5 * math.sin(t * 2.1)
			outerAura.ImageTransparency = 0.22 + pulse * 0.14
			local outerScale = 1.06 + pulse * 0.10
			outerAura.Size = UDim2.fromScale(outerScale, outerScale)
			innerAura.ImageTransparency = 0.36 + (1 - pulse) * 0.16

			for _, r in ipairs(rays) do
				local wave = math.sin(t * 1.4 + r.Phase)
				r.Frame.Rotation = r.BaseRot + wave * 3.5
				r.Frame.BackgroundTransparency = 0.76 + (0.5 + 0.5 * wave) * 0.12
			end

			-- Partículas 2D multicamada (bokeh + estrelas 4 pontas + filetes de energia)
			for _, p in ipairs(particles) do
				p.Age += dt
				if p.Age >= p.Life then
					p.Age = 0
					p.StartX = 0.22 + math.random() * 0.56
					p.StartY = 0.48 + math.random() * 0.16
				end
				local u = p.Age / p.Life
				local env = math.sin(u * math.pi)
				local px = p.StartX + math.sin(t * p.SwayFreq + p.Phase) * p.SwayAmp
				local py = p.StartY - u * p.Rise

				p.Img.Position = UDim2.fromScale(px, py)
				p.Img.Size = UDim2.fromOffset(math.max(2, p.MaxW * env), math.max(2, p.MaxH * env))
				p.Img.ImageTransparency = math.clamp(1 - (1 - p.BaseAlpha) * env, 0, 1)
				if p.RotSpeed ~= 0 then
					p.Img.Rotation = (p.Img.Rotation + p.RotSpeed * dt) % 360
				end
			end
		end)
	end)

	return vp
end

return CrateModels3D
