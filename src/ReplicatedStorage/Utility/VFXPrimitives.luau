--!strict
-- VFXPrimitives.luau
-- Biblioteca de blocos anime 60 FPS para todas as 29 Gears & 58 Skills de Catalog RNG.
-- 100% pooled via ObjectCache, animada com TweenService/RunService + Trove,
-- zero colisão/raycast interference e timeout máximo garantido em todos os efeitos.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local ObjectCache = require(Packages:WaitForChild("ObjectCache"))
local Trove = require(Packages:WaitForChild("Trove"))
local LightningBolt = require(Packages:WaitForChild("LightningBeams"))

local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))

local VFXPrimitives = {}

export type SlashOpts = {
	CenterCF: CFrame,
	Radius: number,
	Width: number,
	Accent: Color3,
	Secondary: Color3,
	Duration: number,
	SpinDeg: number?,
	Rainbow: boolean?,
	ThinCore: boolean?,
	SparkColor: Color3?,
}

export type ProjectileStyle =
	| "Paintball"
	| "Dart"
	| "PlasmaOrb"
	| "Rocket"
	| "GlitchCube"
	| "IceLance"
	| "ChaosOrb"
	| "Bottle"
	| "Can"
	| "Shuriken"

export type FourLayerTextures = {
	Glow: string,
	Rim: string,
	Body: string,
	HotCore: string,
}

export type FourLayerFlipbookOpts = {
	OriginCF: CFrame,
	Textures: FourLayerTextures,
	AccentColor: Color3,
	SecondaryColor: Color3,
	DarkRimColor: Color3?,
	Size: number,
	Duration: number,
	FlipbookFramerate: number?,
	RotationDeg: number?,
	Orientation: Enum.ParticleOrientation?,
	ForceAllLayers: boolean?,
}

local MAX_PARTICLES_PER_BURST = 36
local MOBILE_MAX_PARTICLES_PER_BURST = 18
local MAX_EFFECT_LIFETIME = 3.5

VFXPrimitives.SlashTextures = {
	Glow = VFXTextures.SlashGlow4x4,
	Rim = VFXTextures.SlashRim4x4,
	Body = VFXTextures.SlashBody4x4,
	HotCore = VFXTextures.SlashCore4x4,
} :: FourLayerTextures

VFXPrimitives.ImpactTextures = {
	Glow = VFXTextures.ImpactGlow4x4,
	Rim = VFXTextures.ImpactRim4x4,
	Body = VFXTextures.ImpactBody4x4,
	HotCore = VFXTextures.ImpactCore4x4,
} :: FourLayerTextures

local activeFolder: Folder? = nil
local poolCache: any = nil
local activeImpactTrove: any = nil

local function getActiveFolder(): Folder
	if activeFolder and activeFolder.Parent then return activeFolder end
	local existing = workspace:FindFirstChild("CatalogRNG_ActiveVFX")
	if existing and existing:IsA("Folder") then
		activeFolder = existing
		return existing
	end
	local f = Instance.new("Folder")
	f.Name = "CatalogRNG_ActiveVFX"
	f.Parent = workspace
	activeFolder = f
	return f
end

local function getPool(): any
	if poolCache then return poolCache end
	local template = Instance.new("Part")
	template.Name = "PooledVFXNode"
	template.Size = Vector3.new(0.25, 0.25, 0.25)
	template.Anchored = true
	template.CanCollide = false
	template.CanQuery = false
	template.CanTouch = false
	template.CastShadow = false
	template.Transparency = 1

	local poolFolder = workspace:FindFirstChild("CatalogRNG_VFXPool")
	if not (poolFolder and poolFolder:IsA("Folder")) then
		local nf = Instance.new("Folder")
		nf.Name = "CatalogRNG_VFXPool"
		nf.Parent = workspace
		poolFolder = nf
	end

	poolCache = ObjectCache.new(template, 96, poolFolder)
	template:Destroy()
	return poolCache
end

local function connectStep(fn: (dt: number) -> ()): RBXScriptConnection
	if RunService:IsClient() and RunService:IsRunning() then return RunService.RenderStepped:Connect(fn) end
	return RunService.Heartbeat:Connect(fn)
end

local function safePart(inst: BasePart)
	inst.Anchored = true
	inst.CanCollide = false
	inst.CanQuery = false
	inst.CanTouch = false
	inst.CastShadow = false
end

function VFXPrimitives.MakePart(
	size: Vector3,
	cf: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	transparency: number?,
	parentInst: Instance?
): Part
	local p = Instance.new("Part")
	p.Name = "CatalogRNG_VFX"
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.Neon
	p.Shape = shape or Enum.PartType.Block
	p.Transparency = transparency or 0.2
	safePart(p)
	p.Parent = parentInst or getActiveFolder()
	return p
end

function VFXPrimitives.MakeWedge(
	size: Vector3,
	cf: CFrame,
	color: Color3,
	material: Enum.Material?,
	transparency: number?,
	parentInst: Instance?
): WedgePart
	local w = Instance.new("WedgePart")
	w.Name = "CatalogRNG_VFXWedge"
	w.Size = size
	w.CFrame = cf
	w.Color = color
	w.Material = material or Enum.Material.Neon
	w.Transparency = transparency or 0.15
	safePart(w)
	w.Parent = parentInst or getActiveFolder()
	return w
end

function VFXPrimitives.ScheduleDestroy(inst: Instance, delaySec: number)
	local safeDelay = math.clamp(delaySec, 0.05, MAX_EFFECT_LIFETIME)
	task.delay(safeDelay, function()
		if inst.Parent then inst:Destroy() end
	end)
end

function VFXPrimitives.GetWeaponOrigin(char: Model, preferredAtt: string, useOffhand: boolean?): Vector3
	local visName = if useOffhand then "EquippedGearVisual_Left" else "EquippedGearVisual"
	local vis = char:FindFirstChild(visName) or char:FindFirstChild("EquippedGearVisual")
	if vis then
		local handle = vis:FindFirstChild("Handle")
		if handle and handle:IsA("BasePart") then
			local att = handle:FindFirstChild(preferredAtt)
				or handle:FindFirstChild("BladeTip")
				or handle:FindFirstChild("MuzzlePoint")
			if att and att:IsA("Attachment") then return att.WorldPosition end
			return handle.Position
		end
	end
	local root = char:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then return (root.CFrame * CFrame.new(0, 0.4, -2.2)).Position end
	return Vector3.zero
end

function VFXPrimitives.RaycastGround(origin: Vector3, maxDist: number?, extraExclude: { Instance }?): RaycastResult?
	local exclude: { Instance } = { getActiveFolder() }
	local poolFolder = workspace:FindFirstChild("CatalogRNG_VFXPool")
	if poolFolder then table.insert(exclude, poolFolder) end
	for _, p in ipairs(Players:GetPlayers()) do
		if p.Character then table.insert(exclude, p.Character) end
	end
	for _, c in ipairs(workspace:GetChildren()) do
		if c:IsA("Model") and c:FindFirstChildOfClass("Humanoid") then table.insert(exclude, c) end
	end
	if extraExclude then
		for _, item in ipairs(extraExclude) do
			table.insert(exclude, item)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = exclude
	return workspace:Raycast(origin + Vector3.new(0, 4.5, 0), Vector3.new(0, -(maxDist or 24), 0), params)
end

function VFXPrimitives.EmitPooled(pos: Vector3, configure: (Attachment) -> (), duration: number)
	local cache = getPool()
	local part = cache:GetPart(CFrame.new(pos)) :: BasePart
	safePart(part)
	local att = Instance.new("Attachment")
	att.Parent = part
	configure(att)
	local safeDur = math.clamp(duration, 0.1, MAX_EFFECT_LIFETIME - 0.1)
	task.delay(safeDur, function()
		if att.Parent then att:Destroy() end
		if part.Parent then cache:ReturnPart(part) end
	end)
end

function VFXPrimitives.IsLowEndVFXBudget(): boolean
	if UserInputService.TouchEnabled then return true end
	local ok, qualityVal = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	if ok and type(qualityVal) == "number" and qualityVal > 0 and qualityVal <= 3 then return true end
	return false
end

function VFXPrimitives.SpawnTextureBurst(
	pos: Vector3,
	tex: string,
	color: Color3,
	count: number,
	size: number,
	speed: number,
	dur: number,
	gravity: Vector3?,
	endColor: Color3?,
	spreadX: number?,
	spreadY: number?
)
	local burstCap = if VFXPrimitives.IsLowEndVFXBudget()
		then MOBILE_MAX_PARTICLES_PER_BURST
		else MAX_PARTICLES_PER_BURST
	local clampedCount = math.clamp(math.floor(count + 0.5), 1, burstCap)
	local safeDur = math.clamp(dur, 0.1, 2.2)
	VFXPrimitives.EmitPooled(pos, function(att: Attachment)
		local pe = Instance.new("ParticleEmitter")
		pe.Texture = tex
		pe.Color = if endColor then ColorSequence.new(color, endColor) else ColorSequence.new(color)
		pe.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.55),
			NumberSequenceKeypoint.new(0.25, size),
			NumberSequenceKeypoint.new(1, size * 0.08),
		})
		pe.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.05),
			NumberSequenceKeypoint.new(0.7, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		pe.Speed = NumberRange.new(speed * 0.55, speed * 1.2)
		pe.SpreadAngle = Vector2.new(spreadX or 180, spreadY or 180)
		pe.Lifetime = NumberRange.new(safeDur * 0.65, safeDur)
		pe.RotSpeed = NumberRange.new(-180, 180)
		pe.Drag = 4.2
		pe.LightEmission = 0.85
		pe.Acceleration = gravity or Vector3.zero
		pe.Rate = 0
		pe.Parent = att
		pe:Emit(clampedCount)
	end, safeDur + 0.2)
end

function VFXPrimitives.SpawnShockRing(pos: Vector3, color: Color3, maxSize: number, dur: number, normal: Vector3?)
	local safeDur = math.clamp(dur, 0.14, 1.4)
	local originCF = if normal
		then CFrame.lookAt(pos, pos + normal) * CFrame.Angles(math.rad(-90), 0, 0)
		else CFrame.new(pos)
	local orient = if normal
		then Enum.ParticleOrientation.VelocityPerpendicular
		else Enum.ParticleOrientation.FacingCamera
	VFXPrimitives.SpawnFourLayerFlipbook({
		OriginCF = originCF,
		Textures = VFXPrimitives.ImpactTextures,
		AccentColor = color,
		SecondaryColor = Color3.new(1, 1, 1),
		DarkRimColor = color:Lerp(Color3.fromRGB(16, 18, 28), 0.72),
		Size = math.max(2.2, maxSize * 0.74),
		Duration = safeDur,
		Orientation = orient,
	})
end

-- 4-Layer Cel-Shaded Anime Slash (DarkUnder + Saturated Aura/Rainbow + White Core + Wind/Star Sparks)
function VFXPrimitives.SpawnAnimeSlash(opts: SlashOpts)
	local dur = math.clamp(opts.Duration, 0.12, 1.0)
	local radius = math.max(1.2, opts.Radius)
	local width = math.max(0.4, opts.Width)
	local spinTotal = math.rad(opts.SpinDeg or 68)

	local holder = VFXPrimitives.MakePart(
		Vector3.new(0.2, 0.2, 0.2),
		opts.CenterCF,
		opts.Accent,
		Enum.Material.Neon,
		Enum.PartType.Block,
		1
	)

	local a0 = Instance.new("Attachment")
	a0.CFrame = CFrame.fromMatrix(Vector3.new(radius, 0, 0), Vector3.new(0, 0, -1), Vector3.new(1, 0, 0))
	a0.Parent = holder

	local a1 = Instance.new("Attachment")
	a1.CFrame = CFrame.fromMatrix(Vector3.new(-radius, 0, 0), Vector3.new(0, 0, 1), Vector3.new(-1, 0, 0))
	a1.Parent = holder

	local curve = radius * 1.3333

	local function makeBeam(
		tex: string,
		colorSeq: ColorSequence,
		w0: number,
		w1: number,
		lightEm: number,
		bright: number,
		zOff: number
	): Beam
		local b = Instance.new("Beam")
		b.Attachment0 = a0
		b.Attachment1 = a1
		b.CurveSize0 = curve
		b.CurveSize1 = curve
		b.Texture = tex
		b.TextureMode = Enum.TextureMode.Stretch
		b.TextureSpeed = 2.6
		b.Color = colorSeq
		b.Width0 = w0
		b.Width1 = w1
		b.LightEmission = lightEm
		b.Brightness = bright
		b.ZOffset = zOff
		b.FaceCamera = false
		b.Transparency = NumberSequence.new(0.1)
		b.Parent = holder
		return b
	end

	local darkSeq = ColorSequence.new(Color3.fromRGB(10, 10, 16))
	local auraSeq = if opts.Rainbow
		then ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 65, 95)),
			ColorSequenceKeypoint.new(0.25, Color3.fromRGB(255, 220, 60)),
			ColorSequenceKeypoint.new(0.5, Color3.fromRGB(60, 255, 160)),
			ColorSequenceKeypoint.new(0.75, Color3.fromRGB(60, 225, 255)),
			ColorSequenceKeypoint.new(1, Color3.fromRGB(220, 90, 255)),
		})
		else ColorSequence.new(opts.Accent, opts.Secondary)
	local coreSeq = ColorSequence.new(Color3.new(1, 1, 1), opts.Secondary)
	local coreMult = if opts.ThinCore then 0.28 else 0.42

	local bDark = makeBeam(VFXTextures.AnimeSlash, darkSeq, width * 1.18, width * 0.95, 0, 1, -0.05)
	local bAura = makeBeam(VFXTextures.AnimeSlash, auraSeq, width * 1.0, width * 0.80, 1, 3.2, 0)
	local bCore = makeBeam(VFXTextures.WindRibbon, coreSeq, width * coreMult, width * (coreMult * 0.55), 1, 4.6, 0.04)

	-- Filamento 4a camada + faíscas StarFlare na borda externa do arco
	local edgeSparkPos = (opts.CenterCF * CFrame.new(0, 0, -radius * 0.95)).Position
	VFXPrimitives.SpawnTextureBurst(
		edgeSparkPos,
		VFXTextures.StarFlare,
		opts.SparkColor or opts.Secondary,
		6,
		0.95,
		12,
		dur * 1.1
	)

	local clean = Trove.new()
	clean:Add(holder)
	local startTime = os.clock()
	local baseW0 = { bDark.Width0, bAura.Width0, bCore.Width0 }
	local baseW1 = { bDark.Width1, bAura.Width1, bCore.Width1 }

	clean:Add(connectStep(function()
		if not holder.Parent then
			clean:Destroy()
			return
		end
		local elapsed = os.clock() - startTime
		local p = math.clamp(elapsed / dur, 0, 1)
		local eased = 1 - (1 - p) ^ 3
		holder.CFrame = opts.CenterCF * CFrame.Angles(0, spinTotal * eased, 0)

		local alpha = if p < 0.35 then 0.06 else math.clamp(0.06 + 0.94 * ((p - 0.35) / 0.65) ^ 1.3, 0.06, 1)
		local scaleW = 1.0 - 0.55 * p
		local beams = { bDark, bAura, bCore }
		for idx, bm in ipairs(beams) do
			if bm.Parent then
				bm.Width0 = baseW0[idx] * scaleW
				bm.Width1 = baseW1[idx] * scaleW
				bm.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, alpha),
					NumberSequenceKeypoint.new(0.75, math.min(1, alpha + 0.2)),
					NumberSequenceKeypoint.new(1, 1),
				})
			end
		end

		if p >= 1 then clean:Destroy() end
	end))

	task.delay(dur + 0.08, function()
		clean:Destroy()
	end)
end

-- Clones fantasmagóricos dos membros R6 para Dash/BlinkStrike/Iaijutsu
function VFXPrimitives.SpawnAfterimage(
	char: Model,
	color: Color3,
	material: Enum.Material?,
	duration: number?,
	atCFrame: CFrame?
)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end
	local dur = math.clamp(duration or 0.32, 0.14, 0.9)
	local mat = material or Enum.Material.Neon
	local rootCF = root.CFrame
	local targetBaseCF = atCFrame or rootCF

	local limbNames = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }
	local ghostModel = Instance.new("Model")
	ghostModel.Name = "CatalogRNG_Afterimage"
	local clones: { BasePart } = {}

	for _, name in ipairs(limbNames) do
		local limb = char:FindFirstChild(name)
		if limb and limb:IsA("BasePart") then
			local relCF = rootCF:ToObjectSpace(limb.CFrame)
			local g = Instance.new("Part")
			g.Name = name
			g.Size = limb.Size
			g.CFrame = targetBaseCF * relCF
			g.Color = color
			g.Material = mat
			g.Transparency = if mat == Enum.Material.ForceField then 0.35 else 0.52
			safePart(g)
			g.Parent = ghostModel
			table.insert(clones, g)
		end
	end

	ghostModel.Parent = getActiveFolder()
	for _, g in ipairs(clones) do
		TweenService:Create(g, TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Transparency = 1,
		}):Play()
	end
	VFXPrimitives.ScheduleDestroy(ghostModel, dur + 0.05)
end

-- Círculo mágico / vórtice rúnico alinhado à normal do solo via Raycast
function VFXPrimitives.SpawnGroundSigil(
	pos: Vector3,
	tex: string,
	color: Color3,
	secondary: Color3?,
	radius: number,
	duration: number,
	rotSpeed: number?
)
	local dur = math.clamp(duration, 0.25, 2.8)
	local ray = VFXPrimitives.RaycastGround(pos, 26)
	local groundPos = if ray then (ray.Position + ray.Normal * 0.06) else (pos + Vector3.new(0, 0.06, 0))
	local normal = if ray then ray.Normal else Vector3.yAxis
	local right = if math.abs(normal:Dot(Vector3.zAxis)) > 0.98 then Vector3.xAxis else normal:Cross(Vector3.zAxis).Unit
	local back = right:Cross(normal).Unit
	local baseCF = CFrame.fromMatrix(groundPos, right, normal, back)

	local pad = VFXPrimitives.MakePart(
		Vector3.new(radius * 0.25, 0.06, radius * 0.25),
		baseCF,
		color,
		Enum.Material.Neon,
		Enum.PartType.Block,
		1
	)

	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Top
	sg.LightInfluence = 0
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = 24
	sg.Parent = pad

	local img = Instance.new("ImageLabel")
	img.Size = UDim2.fromScale(1, 1)
	img.BackgroundTransparency = 1
	img.Image = tex
	img.ImageColor3 = color
	img.ImageTransparency = 0.08
	img.Parent = sg

	local img2: ImageLabel? = nil
	if secondary then
		local inner = Instance.new("ImageLabel")
		inner.Size = UDim2.fromScale(0.72, 0.72)
		inner.Position = UDim2.fromScale(0.5, 0.5)
		inner.AnchorPoint = Vector2.new(0.5, 0.5)
		inner.BackgroundTransparency = 1
		inner.Image = VFXTextures.ShockRing
		inner.ImageColor3 = secondary
		inner.ImageTransparency = 0.18
		inner.Parent = sg
		img2 = inner
	end

	TweenService
		:Create(pad, TweenInfo.new(math.min(0.24, dur * 0.35), Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
			Size = Vector3.new(radius * 2, 0.06, radius * 2),
		})
		:Play()

	local clean = Trove.new()
	clean:Add(pad)
	local startTime = os.clock()
	local rSpd = rotSpeed or 75
	clean:Add(connectStep(function()
		if not pad.Parent then
			clean:Destroy()
			return
		end
		local elapsed = os.clock() - startTime
		local p = math.clamp(elapsed / dur, 0, 1)
		pad.CFrame = baseCF * CFrame.Angles(0, math.rad(elapsed * rSpd), 0)
		if p > 0.65 then
			local fade = (p - 0.65) / 0.35
			img.ImageTransparency = 0.08 + 0.92 * fade
			if img2 then img2.ImageTransparency = 0.18 + 0.82 * fade end
		end
		if p >= 1 then clean:Destroy() end
	end))

	task.delay(dur + 0.08, function()
		clean:Destroy()
	end)
end

-- Crateras 3D que saltam em arco / cravam / levitam (Gravity Coil)
function VFXPrimitives.SpawnCraterDebris(
	centerPos: Vector3,
	radius: number,
	rimCount: number?,
	flyingCount: number?,
	accentColor: Color3?,
	liftFloat: boolean?
)
	local rCount = math.clamp(rimCount or 10, 4, 16)
	local fCount = math.clamp(flyingCount or 5, 0, 10)
	local baseRay = VFXPrimitives.RaycastGround(centerPos, 24)
	local baseGroundY = if baseRay then baseRay.Position.Y else centerPos.Y

	for i = 1, rCount do
		local ang = (i / rCount) * math.pi * 2 + (math.random() - 0.5) * 0.25
		local radDist = radius * (0.85 + math.random() * 0.35)
		local offset = Vector3.new(math.cos(ang) * radDist, 0, math.sin(ang) * radDist)
		local rHit =
			VFXPrimitives.RaycastGround(Vector3.new(centerPos.X + offset.X, baseGroundY, centerPos.Z + offset.Z), 18)
		local gY = if rHit then rHit.Position.Y else baseGroundY
		local gMat = if rHit and rHit.Instance then rHit.Instance.Material else Enum.Material.Slate
		local gCol = if rHit and rHit.Instance
			then rHit.Instance.Color
			else (accentColor or Color3.fromRGB(115, 118, 125))

		local sz = Vector3.new(math.random(12, 24) / 10, math.random(9, 17) / 10, math.random(12, 22) / 10)
		local finalPos = Vector3.new(centerPos.X + offset.X, gY + sz.Y * 0.22, centerPos.Z + offset.Z)
		local finalCF = CFrame.lookAt(finalPos, Vector3.new(centerPos.X, gY, centerPos.Z))
			* CFrame.Angles(math.rad(-26), 0, 0)
		local startCF = finalCF * CFrame.new(0, -sz.Y * 0.85, 0)
		local rock = VFXPrimitives.MakePart(sz, startCF, gCol, gMat, Enum.PartType.Block, 0)

		if liftFloat then
			TweenService:Create(rock, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
				CFrame = finalCF
					* CFrame.new(0, 2.2 + math.random() * 2.4, 0)
					* CFrame.Angles(math.rad(35), math.rad(40), 0),
			}):Play()
		else
			TweenService:Create(rock, TweenInfo.new(0.14, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				CFrame = finalCF,
			}):Play()
		end

		task.delay(1.85, function()
			if rock.Parent then
				TweenService:Create(rock, TweenInfo.new(0.65, Enum.EasingStyle.Sine, Enum.EasingDirection.In), {
					Position = rock.Position - Vector3.new(0, sz.Y + 0.6, 0),
					Transparency = 1,
				}):Play()
			end
		end)
		VFXPrimitives.ScheduleDestroy(rock, 2.6)
	end

	for i = 1, fCount do
		local ang = math.random() * math.pi * 2
		local outDist = radius * (0.9 + math.random() * 1.1)
		local peakH = if liftFloat then (5.5 + math.random() * 4.0) else (2.8 + math.random() * 3.2)
		local col = if accentColor and i % 2 == 0
			then accentColor
			elseif baseRay and baseRay.Instance then baseRay.Instance.Color
			else Color3.fromRGB(115, 118, 125)
		local mat = if accentColor and i % 2 == 0 then Enum.Material.Neon else Enum.Material.Slate
		local chunk = VFXPrimitives.MakePart(
			Vector3.new(0.65, 0.55, 0.7),
			CFrame.new(centerPos.X, baseGroundY + 0.4, centerPos.Z),
			col,
			mat,
			Enum.PartType.Block,
			0.05
		)
		local flyDur = if liftFloat then 1.35 else 0.72
		local clean = Trove.new()
		clean:Add(chunk)
		local t0 = os.clock()
		local spinX = math.random(-360, 360)
		local spinY = math.random(-360, 360)
		clean:Add(connectStep(function()
			if not chunk.Parent then
				clean:Destroy()
				return
			end
			local p = math.clamp((os.clock() - t0) / flyDur, 0, 1)
			local arcY = if liftFloat then math.sin(p * math.pi * 0.75) * peakH else (4 * p * (1 - p) * peakH)
			local pos = Vector3.new(
				centerPos.X + math.cos(ang) * outDist * p,
				baseGroundY + 0.4 + arcY,
				centerPos.Z + math.sin(ang) * outDist * p
			)
			chunk.CFrame = CFrame.new(pos) * CFrame.Angles(math.rad(spinX * p), math.rad(spinY * p), 0)
			if p > 0.65 then chunk.Transparency = 0.05 + 0.95 * ((p - 0.65) / 0.35) end
			if p >= 1 then clean:Destroy() end
		end))
		task.delay(flyDur + 0.06, function()
			clean:Destroy()
		end)
	end
end

-- Pilar vertical de energia com núcleo branco, anéis concêntricos e PointLight breve
function VFXPrimitives.SpawnEnergyPillar(
	pos: Vector3,
	color: Color3,
	secondary: Color3,
	radius: number,
	height: number,
	duration: number,
	ringCount: number?
)
	local dur = math.clamp(duration, 0.25, 1.8)
	local ray = VFXPrimitives.RaycastGround(pos, 26)
	local groundPos = if ray then ray.Position else pos

	local shell = VFXPrimitives.MakePart(
		Vector3.new(height, radius * 0.3, radius * 0.3),
		CFrame.new(groundPos + Vector3.new(0, height * 0.5, 0)) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		Enum.Material.Neon,
		Enum.PartType.Cylinder,
		0.48
	)
	local core = VFXPrimitives.MakePart(
		Vector3.new(height, radius * 0.15, radius * 0.15),
		shell.CFrame,
		Color3.new(1, 1, 1),
		Enum.Material.Neon,
		Enum.PartType.Cylinder,
		0.18
	)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = math.clamp(radius * 4.5, 14, 40)
	light.Brightness = 3.2
	light.Parent = core

	TweenService:Create(shell, TweenInfo.new(dur * 0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(height, radius * 1.75, radius * 1.75),
	}):Play()
	TweenService:Create(core, TweenInfo.new(dur * 0.22, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(height, radius * 0.72, radius * 0.72),
	}):Play()

	task.delay(dur * 0.35, function()
		if shell.Parent then
			TweenService:Create(shell, TweenInfo.new(dur * 0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
				Size = Vector3.new(height, radius * 0.15, radius * 0.15),
				Transparency = 1,
			}):Play()
		end
		if core.Parent then
			TweenService:Create(core, TweenInfo.new(dur * 0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
				Size = Vector3.new(height, 0.05, 0.05),
				Transparency = 1,
			}):Play()
		end
		if light.Parent then TweenService:Create(light, TweenInfo.new(dur * 0.45), { Brightness = 0 }):Play() end
	end)

	local rings = math.clamp(ringCount or 3, 1, 5)
	for i = 1, rings do
		task.delay((i - 1) * (dur * 0.12), function()
			VFXPrimitives.SpawnShockRing(
				groundPos + Vector3.new(0, 0.2, 0),
				if i % 2 == 1 then color else secondary,
				radius * (2.6 + i * 0.8),
				dur * 0.75,
				Vector3.yAxis
			)
		end)
	end

	VFXPrimitives.SpawnTextureBurst(
		groundPos + Vector3.new(0, 2.5, 0),
		VFXTextures.RisingPillar,
		secondary,
		8,
		radius * 1.1,
		18,
		dur,
		Vector3.new(0, 22, 0)
	)
	VFXPrimitives.ScheduleDestroy(shell, dur + 0.08)
	VFXPrimitives.ScheduleDestroy(core, dur + 0.08)
end

-- Canhão Orbital: mira tática pulsante -> descarga vertical colossal
function VFXPrimitives.SpawnOrbitalBeam(
	targetPos: Vector3,
	color: Color3,
	secondary: Color3,
	radius: number,
	telegraphDur: number,
	beamDur: number
)
	local tDur = math.clamp(telegraphDur, 0.08, 0.45)
	local bDur = math.clamp(beamDur, 0.3, 1.4)
	VFXPrimitives.SpawnGroundSigil(targetPos, VFXTextures.RuneCircle, color, secondary, radius * 1.35, tDur + bDur, 160)
	VFXPrimitives.SpawnShockRing(targetPos + Vector3.new(0, 0.15, 0), secondary, radius * 1.9, tDur, Vector3.yAxis)

	task.delay(tDur, function()
		VFXPrimitives.SpawnEnergyPillar(targetPos, color, secondary, radius, 68, bDur, 3)
		VFXPrimitives.SpawnLightningWeb(targetPos + Vector3.new(0, 52, 0), targetPos, color, secondary, 3, 0.65, 6)
		VFXPrimitives.SpawnCraterDebris(targetPos, math.clamp(radius * 0.7, 3.5, 7.5), 10, 6, color, false)
	end)
end

-- Espadas espectrais 3D flutuantes (modo "Rain" ou "Orbit")
function VFXPrimitives.SpawnFloatingBlades(
	centerPos: Vector3,
	count: number,
	color: Color3,
	secondary: Color3,
	mode: "Rain" | "Orbit",
	radius: number,
	duration: number
)
	local n = math.clamp(count, 2, 10)
	local dur = math.clamp(duration, 0.35, 1.6)
	local clean = Trove.new()
	local blades: { { Root: Part, BaseAngle: number, DropPos: Vector3, Tip: WedgePart?, Impacted: boolean? } } = {}

	local function buildBladeModel(cf: CFrame): Part
		return VFXPrimitives.MakePart(
			Vector3.new(0.24, 3.6, 0.62),
			cf,
			color,
			Enum.Material.Neon,
			Enum.PartType.Block,
			0.12
		)
	end

	for i = 1, n do
		local ang = (i / n) * math.pi * 2
		local dropPos = centerPos + Vector3.new(math.cos(ang) * radius, 0, math.sin(ang) * radius)
		local startCF = if mode == "Rain"
			then CFrame.new(dropPos + Vector3.new(0, 22 + (i % 2) * 3, 0)) * CFrame.Angles(math.rad(180), ang, 0)
			else CFrame.new(dropPos + Vector3.new(0, 3.2, 0)) * CFrame.Angles(math.rad(90), ang, 0)
		local bPart = buildBladeModel(startCF)
		clean:Add(bPart)

		-- Ponta emissiva compacta via Decal/Attachment não precisa weld; usamos WedgePart extra ancorada para silhouette 3D afiada
		local tipPart = VFXPrimitives.MakeWedge(
			Vector3.new(0.24, 1.15, 0.62),
			startCF * CFrame.new(0, 2.35, 0),
			secondary,
			Enum.Material.Neon,
			0.08
		)
		clean:Add(tipPart)
		table.insert(blades, { Root = bPart, BaseAngle = ang, DropPos = dropPos, Tip = tipPart })

		-- Anexa tip como referência no atributo? Guarda em tabela paralela:
		bPart:SetAttribute("TipIdx", i)
	end

	local t0 = os.clock()
	clean:Add(connectStep(function()
		local p = math.clamp((os.clock() - t0) / dur, 0, 1)
		for _, item in ipairs(blades) do
			local b = item.Root
			local tip = (item :: any).Tip :: BasePart?
			if not b.Parent then continue end

			local cf: CFrame
			if mode == "Rain" then
				local fallP = math.clamp(p / 0.55, 0, 1)
				local eased = fallP ^ 2.2
				local y = 22 * (1 - eased) + 1.4
				cf = CFrame.new(item.DropPos + Vector3.new(0, y, 0)) * CFrame.Angles(math.rad(180), item.BaseAngle, 0)
				if fallP >= 1 and not (item :: any).Impacted then
					(item :: any).Impacted = true
					VFXPrimitives.SpawnShockRing(
						item.DropPos + Vector3.new(0, 0.15, 0),
						color,
						6.2,
						0.35,
						Vector3.yAxis
					)
				end
			else
				local curAng = item.BaseAngle + p * math.pi * 3.5
				local r = radius * (0.8 + 0.35 * math.sin(p * math.pi))
				local pos = centerPos
					+ Vector3.new(math.cos(curAng) * r, 2.4 + math.sin(curAng * 2) * 0.8, math.sin(curAng) * r)
				cf = CFrame.lookAt(pos, pos + Vector3.new(-math.sin(curAng), 0, math.cos(curAng)))
					* CFrame.Angles(math.rad(-90), 0, 0)
			end
			b.CFrame = cf
			if tip and tip.Parent then
				tip.CFrame = cf * CFrame.new(0, 2.35, 0)
				if p > 0.72 then
					local fade = (p - 0.72) / 0.28
					b.Transparency = 0.12 + 0.88 * fade
					tip.Transparency = 0.08 + 0.92 * fade
				end
			end
		end
		if p >= 1 then clean:Destroy() end
	end))

	task.delay(dur + 0.08, function()
		clean:Destroy()
	end)
end

-- Meteoro 3D flamejante caindo do portal até o chão
function VFXPrimitives.SpawnFallingMeteor(
	startPos: Vector3,
	targetPos: Vector3,
	color: Color3,
	secondary: Color3,
	radius: number,
	fallDur: number,
	onImpact: ((Vector3) -> ())?
)
	local dur = math.clamp(fallDur, 0.22, 1.0)
	local core = VFXPrimitives.MakePart(
		Vector3.new(radius * 0.95, radius * 0.95, radius * 0.95),
		CFrame.new(startPos),
		secondary,
		Enum.Material.Neon,
		Enum.PartType.Ball,
		0.08
	)
	local shell = VFXPrimitives.MakePart(
		Vector3.new(radius * 1.15, radius * 1.05, radius * 1.15),
		CFrame.new(startPos),
		Color3.fromRGB(48, 12, 16),
		Enum.Material.Slate,
		Enum.PartType.Block,
		0.12
	)
	local auraRing = VFXPrimitives.MakePart(
		Vector3.new(0.25, radius * 2.4, radius * 2.4),
		CFrame.new(startPos) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		Enum.Material.Neon,
		Enum.PartType.Cylinder,
		0.35
	)

	local att = Instance.new("Attachment")
	att.Parent = core
	local trailPE = Instance.new("ParticleEmitter")
	trailPE.Texture = VFXTextures.StylizedSmoke
	trailPE.Color = ColorSequence.new(secondary, color)
	trailPE.Size = NumberSequence.new(radius * 0.85, 0.2)
	trailPE.Transparency = NumberSequence.new(0.15, 1)
	trailPE.Lifetime = NumberRange.new(0.25, 0.45)
	trailPE.Speed = NumberRange.new(2, 6)
	trailPE.Rate = 28
	trailPE.LightEmission = 0.75
	trailPE.Parent = att

	local clean = Trove.new()
	clean:Add(core)
	clean:Add(shell)
	clean:Add(auraRing)

	local t0 = os.clock()
	local impacted = false
	clean:Add(connectStep(function()
		local p = math.clamp((os.clock() - t0) / dur, 0, 1)
		local eased = p ^ 1.85
		local cur = startPos:Lerp(targetPos, eased)
		local rot = CFrame.Angles(p * 8, p * 6, p * 4)
		if core.Parent then core.CFrame = CFrame.new(cur) * rot end
		if shell.Parent then shell.CFrame = CFrame.new(cur) * rot end
		if auraRing.Parent then auraRing.CFrame = CFrame.new(cur) * CFrame.Angles(0, p * 10, math.rad(90)) end

		if p >= 1 then
			if not impacted then
				impacted = true
				if onImpact then onImpact(targetPos) end
			end
			clean:Destroy()
		end
	end))

	task.delay(dur + 0.1, function()
		clean:Destroy()
	end)
end

-- Projéteis 3D compostos com silhueta distinta por arma
function VFXPrimitives.SpawnProjectile3D(
	startPos: Vector3,
	targetPos: Vector3,
	style: ProjectileStyle,
	color: Color3,
	secondary: Color3,
	travelDur: number,
	arcHeight: number?,
	onHit: ((Vector3) -> ())?
)
	local dur = math.clamp(travelDur, 0.08, 0.85)
	local dir = targetPos - startPos
	local lookCF = if dir.Magnitude > 0.05 then CFrame.lookAt(startPos, targetPos) else CFrame.new(startPos)

	local body: BasePart
	local tip: BasePart? = nil
	if style == "Paintball" then
		body = VFXPrimitives.MakePart(
			Vector3.new(0.55, 0.55, 0.55),
			lookCF,
			color,
			Enum.Material.SmoothPlastic,
			Enum.PartType.Ball,
			0
		)
	elseif style == "Dart" then
		body = VFXPrimitives.MakePart(
			Vector3.new(0.18, 0.18, 1.35),
			lookCF,
			color,
			Enum.Material.Neon,
			Enum.PartType.Block,
			0.05
		)
	elseif style == "Rocket" then
		body = VFXPrimitives.MakePart(
			Vector3.new(0.58, 0.58, 1.85),
			lookCF,
			Color3.fromRGB(48, 52, 62),
			Enum.Material.Metal,
			Enum.PartType.Block,
			0
		)
		tip = VFXPrimitives.MakeWedge(
			Vector3.new(0.58, 0.72, 0.58),
			lookCF * CFrame.new(0, 0, -1.2),
			color,
			Enum.Material.Neon,
			0.05
		)
	elseif style == "GlitchCube" then
		body = VFXPrimitives.MakePart(
			Vector3.new(1.35, 1.35, 1.35),
			lookCF,
			color,
			Enum.Material.ForceField,
			Enum.PartType.Block,
			0.12
		)
		tip = VFXPrimitives.MakePart(
			Vector3.new(0.75, 0.75, 0.75),
			lookCF,
			secondary,
			Enum.Material.Neon,
			Enum.PartType.Block,
			0.2
		)
	elseif style == "IceLance" then
		body = VFXPrimitives.MakePart(
			Vector3.new(0.45, 0.45, 2.8),
			lookCF,
			color,
			Enum.Material.Ice,
			Enum.PartType.Block,
			0.12
		)
		tip = VFXPrimitives.MakeWedge(
			Vector3.new(0.45, 0.9, 0.45),
			lookCF * CFrame.new(0, 0, -1.75) * CFrame.Angles(math.rad(-90), 0, 0),
			secondary,
			Enum.Material.Neon,
			0.08
		)
	elseif style == "Bottle" or style == "Can" then
		body = VFXPrimitives.MakePart(
			if style == "Can" then Vector3.new(0.55, 0.8, 0.55) else Vector3.new(0.65, 0.9, 0.65),
			lookCF,
			color,
			if style == "Can" then Enum.Material.Metal else Enum.Material.Glass,
			Enum.PartType.Cylinder,
			0.1
		)
	elseif style == "Shuriken" then
		body = VFXPrimitives.MakePart(
			Vector3.new(1.4, 0.12, 0.35),
			lookCF,
			color,
			Enum.Material.Neon,
			Enum.PartType.Block,
			0.05
		)
		tip = VFXPrimitives.MakePart(
			Vector3.new(0.35, 0.12, 1.4),
			lookCF,
			secondary,
			Enum.Material.Neon,
			Enum.PartType.Block,
			0.05
		)
	else
		-- PlasmaOrb / ChaosOrb
		body = VFXPrimitives.MakePart(
			Vector3.new(0.95, 0.95, 0.95),
			lookCF,
			color,
			Enum.Material.Neon,
			Enum.PartType.Ball,
			0.08
		)
		tip = VFXPrimitives.MakePart(
			Vector3.new(0.48, 0.48, 0.48),
			lookCF,
			secondary,
			Enum.Material.Neon,
			Enum.PartType.Ball,
			0
		)
	end

	local att0 = Instance.new("Attachment")
	att0.Position = Vector3.new(0, 0.18, 0)
	att0.Parent = body
	local att1 = Instance.new("Attachment")
	att1.Position = Vector3.new(0, -0.18, 0)
	att1.Parent = body
	local tr = Instance.new("Trail")
	tr.Attachment0 = att0
	tr.Attachment1 = att1
	tr.Color = ColorSequence.new(color, secondary)
	tr.Transparency = NumberSequence.new(0.12, 1)
	tr.Lifetime = 0.18
	tr.LightEmission = 0.9
	tr.FaceCamera = true
	tr.Parent = body

	local clean = Trove.new()
	clean:Add(body)
	if tip then clean:Add(tip) end

	local t0 = os.clock()
	local arc = arcHeight or 0
	local hitCalled = false
	clean:Add(connectStep(function()
		if not body.Parent then
			clean:Destroy()
			return
		end
		local p = math.clamp((os.clock() - t0) / dur, 0, 1)
		local pos = startPos:Lerp(targetPos, p) + Vector3.new(0, 4 * p * (1 - p) * arc, 0)
		local nextPos = startPos:Lerp(targetPos, math.min(1, p + 0.05))
			+ Vector3.new(0, 4 * math.min(1, p + 0.05) * (1 - math.min(1, p + 0.05)) * arc, 0)
		local cf = if (nextPos - pos).Magnitude > 0.01 then CFrame.lookAt(pos, nextPos) else CFrame.new(pos)
		if style == "GlitchCube" or style == "Bottle" or style == "Can" then
			cf = cf * CFrame.Angles(p * 12, p * 9, 0)
		elseif style == "Shuriken" then
			cf = cf * CFrame.Angles(0, p * 22, 0)
		end
		body.CFrame = cf
		if tip and tip.Parent then
			if style == "Rocket" then
				tip.CFrame = cf * CFrame.new(0, 0, -1.2)
			elseif style == "IceLance" then
				tip.CFrame = cf * CFrame.new(0, 0, -1.75) * CFrame.Angles(math.rad(-90), 0, 0)
			else
				tip.CFrame = cf
			end
		end

		if p >= 1 then
			if not hitCalled then
				hitCalled = true
				if onHit then onHit(targetPos) end
			end
			clean:Destroy()
		end
	end))

	task.delay(dur + 0.08, function()
		clean:Destroy()
	end)
end

-- Lótus de gelo 3D em WedgeParts (1 ou 2 ondas concêntricas)
function VFXPrimitives.SpawnCrystalLotus(
	centerPos: Vector3,
	color: Color3,
	secondary: Color3?,
	spikes: number,
	scaleMult: number,
	doubleWave: boolean?
)
	local ray = VFXPrimitives.RaycastGround(centerPos, 24)
	local gPos = if ray then ray.Position else centerPos

	local function spawnRing(n: number, radOffset: number, sMult: number, delaySec: number, c: Color3)
		task.delay(delaySec, function()
			for i = 1, n do
				local ang = (i / n) * math.pi * 2
				local p = gPos + Vector3.new(math.cos(ang) * radOffset, 0, math.sin(ang) * radOffset)
				local cf = CFrame.new(p) * CFrame.Angles(0, -ang, math.rad(-25))
				local w = VFXPrimitives.MakeWedge(
					Vector3.new(0.55 * sMult, 0.3, 0.65 * sMult),
					cf,
					c,
					Enum.Material.Ice,
					0.16
				)
				w.Reflectance = 0.28
				TweenService:Create(w, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
					Size = Vector3.new(0.75 * sMult, 3.2 * sMult, 0.85 * sMult),
					CFrame = cf * CFrame.new(0, 1.3 * sMult, 0),
				}):Play()
				task.delay(0.58, function()
					if w.Parent then
						TweenService:Create(w, TweenInfo.new(0.24, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
							Transparency = 1,
							Size = Vector3.new(0.15, 0.15, 0.15),
						}):Play()
					end
				end)
				VFXPrimitives.ScheduleDestroy(w, 0.88)
			end
		end)
	end

	spawnRing(math.clamp(spikes, 4, 10), 1.6 * scaleMult, scaleMult, 0, color)
	if doubleWave then
		spawnRing(math.clamp(spikes + 2, 6, 12), 4.2 * scaleMult, scaleMult * 1.18, 0.10, secondary or color)
	end
end

-- Anéis armilares / orbitais inclinados girando em X/Y/Z
function VFXPrimitives.SpawnArmillaryRings(
	centerPos: Vector3,
	color: Color3,
	secondary: Color3,
	radius: number,
	duration: number
)
	local dur = math.clamp(duration, 0.3, 1.5)
	local clean = Trove.new()
	local rings: { { Part: Part, Axis: CFrame, Speed: number, Img: ImageLabel } } = {}

	local tilts = {
		CFrame.Angles(math.rad(22), 0, math.rad(15)),
		CFrame.Angles(math.rad(-35), math.rad(45), 0),
		CFrame.Angles(math.rad(68), math.rad(-30), math.rad(25)),
	}
	for i, tilt in ipairs(tilts) do
		local c = if i % 2 == 1 then color else secondary
		local rPart = VFXPrimitives.MakePart(
			Vector3.new(0.2, radius * 2, radius * 2),
			CFrame.new(centerPos) * tilt * CFrame.Angles(0, 0, math.rad(90)),
			c,
			Enum.Material.Neon,
			Enum.PartType.Cylinder,
			1
		)
		local sgTop = Instance.new("SurfaceGui")
		sgTop.Face = Enum.NormalId.Right
		sgTop.LightInfluence = 0
		sgTop.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sgTop.PixelsPerStud = 20
		sgTop.Parent = rPart
		local img = Instance.new("ImageLabel")
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Image = VFXTextures.ShockRing
		img.ImageColor3 = c
		img.ImageTransparency = 0.12
		img.Parent = sgTop
		clean:Add(rPart)
		table.insert(
			rings,
			{
				Part = rPart,
				Axis = tilt,
				Speed = (if i % 2 == 0 then -1 else 1) * (140 + i * 45),
				Img = img,
			} :: any
		)
	end

	local t0 = os.clock()
	clean:Add(connectStep(function()
		local elapsed = os.clock() - t0
		local p = math.clamp(elapsed / dur, 0, 1)
		for _, item in ipairs(rings) do
			local pt = item.Part
			if pt.Parent then
				local tilt = (item :: any).Axis :: CFrame
				pt.CFrame = CFrame.new(centerPos)
					* tilt
					* CFrame.Angles(0, math.rad(elapsed * item.Speed), math.rad(90))
				local im = (item :: any).Img :: ImageLabel
				if p > 0.65 then im.ImageTransparency = 0.12 + 0.88 * ((p - 0.65) / 0.35) end
			end
		end
		if p >= 1 then clean:Destroy() end
	end))

	task.delay(dur + 0.08, function()
		clean:Destroy()
	end)
end

-- Wrapper seguro para múltiplos arcos LightningBeams
function VFXPrimitives.SpawnLightningWeb(
	origin: Vector3,
	target: Vector3,
	color: Color3,
	secondary: Color3?,
	arcCount: number,
	thickness: number,
	speed: number
)
	local n = math.clamp(arcCount, 1, 5)
	local diff = target - origin
	local axis = if diff.Magnitude > 0.02 then diff.Unit else Vector3.new(0, 0, -1)
	for i = 1, n do
		local jitter0 = if i == 1
			then Vector3.zero
			else Vector3.new((math.random() - 0.5) * 0.8, (math.random() - 0.5) * 0.8, (math.random() - 0.5) * 0.8)
		local jitter1 = if i == 1
			then Vector3.zero
			else Vector3.new((math.random() - 0.5) * 1.4, (math.random() - 0.5) * 1.4, (math.random() - 0.5) * 1.4)
		local a0 = { WorldPosition = origin + jitter0, WorldAxis = axis }
		local a1 = { WorldPosition = target + jitter1, WorldAxis = -axis }
		local bolt = LightningBolt.new(a0, a1, 20)
		bolt.Color = if i % 2 == 1 then color else (secondary or color)
		bolt.Thickness = thickness * (if i == 1 then 1.0 else 0.62)
		bolt.MinRadius = 0.15
		bolt.MaxRadius = 1.65
		bolt.PulseSpeed = speed + (i - 1) * 1.2
		bolt.PulseLength = 0.72
		bolt.FadeLength = 0.22
	end
end

-- Selo holográfico giratório "BANNED!" exclusivo do Ban Hammer
function VFXPrimitives.SpawnBanSeal(pos: Vector3)
	VFXPrimitives.SpawnGroundSigil(
		pos,
		VFXTextures.RuneCircle,
		Color3.fromRGB(255, 55, 70),
		Color3.fromRGB(255, 205, 65),
		11.5,
		1.05,
		180
	)
	local anchor = VFXPrimitives.MakePart(
		Vector3.new(0.2, 0.2, 0.2),
		CFrame.new(pos + Vector3.new(0, 2.2, 0)),
		Color3.new(1, 1, 1),
		Enum.Material.SmoothPlastic,
		Enum.PartType.Block,
		1
	)
	local bb = Instance.new("BillboardGui")
	bb.Size = UDim2.fromOffset(190, 62)
	bb.AlwaysOnTop = true
	bb.Parent = anchor

	local lbl = Instance.new("TextLabel")
	lbl.Size = UDim2.fromScale(1, 1)
	lbl.BackgroundColor3 = Color3.fromRGB(28, 6, 12)
	lbl.BackgroundTransparency = 0.2
	lbl.Font = Enum.Font.GothamBlack
	lbl.Text = "BANNED!"
	lbl.TextScaled = true
	lbl.TextColor3 = Color3.fromRGB(255, 70, 85)
	lbl.TextStrokeTransparency = 0.08
	lbl.Parent = bb

	local stroke = Instance.new("UIStroke")
	stroke.Color = Color3.fromRGB(255, 210, 80)
	stroke.Thickness = 2.8
	stroke.Parent = lbl

	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 10)
	corner.Parent = lbl

	TweenService:Create(anchor, TweenInfo.new(0.72, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Position = anchor.Position + Vector3.new(0, 3.0, 0),
	}):Play()
	task.delay(0.75, function()
		if lbl.Parent then
			TweenService:Create(lbl, TweenInfo.new(0.22), {
				TextTransparency = 1,
				BackgroundTransparency = 1,
			}):Play()
		end
	end)
	VFXPrimitives.ScheduleDestroy(anchor, 1.0)
end

-- Impact Frame + Speedlines 2D sutis no cliente local para Ultimates [R] Epic+ (Trove-guarded <= 0.18s)
function VFXPrimitives.TriggerAnimeImpactFrame(
	rarityTint: Color3?,
	doubleInvert: boolean?,
	showSpeedlines: boolean?,
	sourceChar: Model?
)
	if sourceChar ~= nil then
		local lp = Players.LocalPlayer
		local lpChar = if lp then lp.Character else nil
		if not (lpChar and sourceChar == lpChar) then return end
	end
	if activeImpactTrove then
		activeImpactTrove:Destroy()
		activeImpactTrove = nil
	end
	for _, d in ipairs(Lighting:GetChildren()) do
		if d.Name == "CatalogRNG_ImpactFrame" then d:Destroy() end
	end

	local clean = Trove.new()
	activeImpactTrove = clean

	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "CatalogRNG_ImpactFrame"
	cc.Saturation = -1
	cc.Contrast = 0.90
	cc.Brightness = 0.14
	cc.Parent = Lighting
	clean:Add(cc)

	if showSpeedlines and RunService:IsClient() and RunService:IsRunning() then
		local lp = Players.LocalPlayer
		local pg = if lp then lp:FindFirstChildOfClass("PlayerGui") else nil
		if pg then
			local gui = Instance.new("ScreenGui")
			gui.Name = "CatalogRNG_Speedlines"
			gui.IgnoreGuiInset = true
			gui.DisplayOrder = 40
			gui.ResetOnSpawn = false
			for i = 1, 14 do
				local ang = (i / 14) * math.pi * 2
				local line = Instance.new("Frame")
				line.Size = UDim2.fromOffset(3, 180)
				line.AnchorPoint = Vector2.new(0.5, 0.5)
				line.Position = UDim2.fromScale(0.5 + math.cos(ang) * 0.44, 0.5 + math.sin(ang) * 0.44)
				line.Rotation = math.deg(ang) + 90
				line.BackgroundColor3 = rarityTint or Color3.new(1, 1, 1)
				line.BackgroundTransparency = 0.52
				line.BorderSizePixel = 0
				line.Parent = gui
			end
			gui.Parent = pg
			clean:Add(gui)
		end
	end

	clean:Add(task.delay(0.035, function()
		if not cc.Parent then return end
		if doubleInvert then
			cc.Contrast = -1.75
			cc.TintColor = rarityTint or Color3.fromRGB(255, 225, 160)
			task.wait(0.028)
		end
		clean:Destroy()
		if activeImpactTrove == clean then activeImpactTrove = nil end
	end))

	-- Failsafe absoluto: nunca ultrapassa 0.18s
	clean:Add(task.delay(0.18, function()
		clean:Destroy()
		if activeImpactTrove == clean then activeImpactTrove = nil end
	end))
end

-- Aura passiva leve acoplada aos attachments reais da arma equipada
function VFXPrimitives.ClearPassiveGearAura(char: Model?)
	if not char then return end
	for _, d in ipairs(char:GetDescendants()) do
		if d.Name == "CatalogRNG_PassiveAura" then d:Destroy() end
	end
end

function VFXPrimitives.AttachPassiveGearAura(char: Model?, weaponId: string?)
	if not char or not char.Parent then return end
	VFXPrimitives.ClearPassiveGearAura(char)
	if not weaponId or weaponId == "" then return end

	local vis = char:FindFirstChild("EquippedGearVisual")
	local handle = if vis then vis:FindFirstChild("Handle") else nil
	if not (handle and handle:IsA("BasePart")) then return end

	local parentAtt = handle:FindFirstChild("BladeTip")
		or handle:FindFirstChild("StaffTip")
		or handle:FindFirstChild("MuzzlePoint")
		or handle:FindFirstChild("GripPoint")
		or handle

	local auraSpec: { Tex: string, Col: Color3, Col2: Color3?, Rate: number, Size: number, Speed: number, Accel: Vector3 }? =
		nil
	if weaponId == "firebrand" or weaponId == "epicsauce" or weaponId == "crimson_staff" then
		auraSpec = {
			Tex = VFXTextures.SoftGlow,
			Col = Color3.fromRGB(255, 120, 35),
			Col2 = Color3.fromRGB(255, 45, 25),
			Rate = 7,
			Size = 0.55,
			Speed = 2.4,
			Accel = Vector3.new(0, 7, 0),
		}
	elseif weaponId == "ice_dagger" or weaponId == "ice_staff" or weaponId == "korblox_shield" then
		auraSpec = {
			Tex = VFXTextures.StylizedSmoke,
			Col = Color3.fromRGB(145, 235, 255),
			Col2 = Color3.fromRGB(210, 250, 255),
			Rate = 6,
			Size = 0.75,
			Speed = 1.4,
			Accel = Vector3.new(0, -1.5, 0),
		}
	elseif weaponId == "darkheart" or weaponId == "dual_darkhearts" then
		auraSpec = {
			Tex = VFXTextures.StylizedSmoke,
			Col = Color3.fromRGB(130, 35, 210),
			Col2 = Color3.fromRGB(15, 10, 25),
			Rate = 8,
			Size = 0.80,
			Speed = 1.6,
			Accel = Vector3.new(0, 3.5, 0),
		}
	elseif weaponId == "venomshank" or weaponId == "bamboo_blowgun" then
		auraSpec = {
			Tex = VFXTextures.SoftGlow,
			Col = Color3.fromRGB(95, 235, 65),
			Col2 = Color3.fromRGB(35, 145, 40),
			Rate = 5,
			Size = 0.45,
			Speed = 1.2,
			Accel = Vector3.new(0, -4, 0),
		}
	elseif weaponId == "illumina" or weaponId == "ivory_periastron" then
		auraSpec = {
			Tex = VFXTextures.StarFlare,
			Col = Color3.fromRGB(255, 240, 175),
			Col2 = Color3.new(1, 1, 1),
			Rate = 7,
			Size = 0.65,
			Speed = 1.8,
			Accel = Vector3.new(0, 2, 0),
		}
	elseif weaponId == "azure_periastron" then
		auraSpec = {
			Tex = VFXTextures.StarFlare,
			Col = Color3.fromRGB(70, 175, 255),
			Col2 = Color3.fromRGB(215, 110, 255),
			Rate = 8,
			Size = 0.65,
			Speed = 2.0,
			Accel = Vector3.new(0, 2.5, 0),
		}
	elseif weaponId == "rainbow_periastron" then
		auraSpec = {
			Tex = VFXTextures.StarFlare,
			Col = Color3.fromRGB(255, 80, 140),
			Col2 = Color3.fromRGB(80, 245, 255),
			Rate = 9,
			Size = 0.72,
			Speed = 2.2,
			Accel = Vector3.new(0, 3, 0),
		}
	elseif weaponId == "speed_coil" or weaponId == "gravity_coil" then
		auraSpec = {
			Tex = VFXTextures.ShockRing,
			Col = if weaponId == "speed_coil" then Color3.fromRGB(255, 95, 40) else Color3.fromRGB(85, 145, 255),
			Col2 = nil,
			Rate = 4,
			Size = 1.35,
			Speed = 0.4,
			Accel = Vector3.zero,
		}
	elseif weaponId == "golden_boombox" then
		auraSpec = {
			Tex = VFXTextures.ShockRing,
			Col = Color3.fromRGB(255, 208, 65),
			Col2 = Color3.fromRGB(255, 240, 150),
			Rate = 4,
			Size = 1.5,
			Speed = 0.8,
			Accel = Vector3.new(0, 2, 0),
		}
	elseif weaponId == "subspace_tripmine" or weaponId == "red_hyperlaser" or weaponId == "hyperlaser_gun" then
		auraSpec = {
			Tex = VFXTextures.StarFlare,
			Col = if weaponId == "hyperlaser_gun"
				then Color3.fromRGB(65, 225, 255)
				elseif weaponId == "red_hyperlaser" then Color3.fromRGB(255, 55, 75)
				else Color3.fromRGB(245, 75, 255),
			Col2 = nil,
			Rate = 5,
			Size = 0.50,
			Speed = 1.1,
			Accel = Vector3.zero,
		}
	elseif weaponId == "ronin_katana" then
		auraSpec = {
			Tex = VFXTextures.StarFlare,
			Col = Color3.fromRGB(255, 185, 220),
			Col2 = Color3.new(1, 1, 1),
			Rate = 4,
			Size = 0.42,
			Speed = 1.2,
			Accel = Vector3.new(0, -2.5, 0),
		}
	elseif weaponId == "ban_hammer" then
		auraSpec = {
			Tex = VFXTextures.SoftGlow,
			Col = Color3.fromRGB(255, 55, 75),
			Col2 = Color3.fromRGB(255, 200, 65),
			Rate = 6,
			Size = 0.70,
			Speed = 1.8,
			Accel = Vector3.new(0, 3, 0),
		}
	end

	if not auraSpec then return end

	local pe = Instance.new("ParticleEmitter")
	pe.Name = "CatalogRNG_PassiveAura"
	pe.Texture = auraSpec.Tex
	pe.Color = if auraSpec.Col2 then ColorSequence.new(auraSpec.Col, auraSpec.Col2) else ColorSequence.new(auraSpec.Col)
	pe.Size = NumberSequence.new(auraSpec.Size, 0.08)
	pe.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	pe.Lifetime = NumberRange.new(0.45, 0.85)
	pe.Speed = NumberRange.new(auraSpec.Speed * 0.5, auraSpec.Speed)
	pe.SpreadAngle = Vector2.new(35, 35)
	pe.Acceleration = auraSpec.Accel
	pe.LightEmission = 0.85
	pe.Rate = auraSpec.Rate
	pe.Parent = parentAtt
end

local function isValidAssetUri(uri: string?): boolean
	return type(uri) == "string" and string.sub(uri, 1, 13) == "rbxassetid://"
end

local function emitFlipbookLayer(
	parentAtt: Attachment,
	textureId: string,
	color: ColorSequence,
	sizeScale: number,
	lightEmission: number,
	brightness: number,
	zOffset: number,
	duration: number,
	fps: number,
	rotationDeg: number,
	orientation: Enum.ParticleOrientation
)
	local pe = Instance.new("ParticleEmitter")
	pe.Texture = textureId
	pe.Color = color
	pe.Size = NumberSequence.new(sizeScale)
	pe.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.04),
		NumberSequenceKeypoint.new(0.82, 0.22),
		NumberSequenceKeypoint.new(1, 1),
	})
	pe.Lifetime = NumberRange.new(duration)
	pe.Speed = NumberRange.new(0.01)
	pe.SpreadAngle = Vector2.zero
	pe.EmissionDirection = Enum.NormalId.Top
	pe.Orientation = orientation
	pe.Rotation = NumberRange.new(rotationDeg)
	pe.Rate = 0
	pe.LockedToPart = true
	pe.LightEmission = lightEmission
	pe.Brightness = brightness
	pe.ZOffset = zOffset
	pe.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
	pe.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
	pe.FlipbookStartRandom = false
	pe.FlipbookFramerate = NumberRange.new(fps)
	pe.Parent = parentAtt
	pe:Emit(1)
end

-- Empilha até 4 camadas brancas de Flipbook 4x4 (Glow, Rim, Body, Hot Core) com LOD mobile (<= 2 camadas)
function VFXPrimitives.SpawnFourLayerFlipbook(opts: FourLayerFlipbookOpts)
	if not (isValidAssetUri(opts.Textures.Body) and isValidAssetUri(opts.Textures.HotCore)) then return end

	local safeDur = math.clamp(opts.Duration, 0.14, MAX_EFFECT_LIFETIME - 0.25)
	local fps = opts.FlipbookFramerate or math.clamp(math.floor(16 / safeDur + 0.5), 16, 60)
	local rotDeg = opts.RotationDeg or 0
	local orient = opts.Orientation or Enum.ParticleOrientation.VelocityPerpendicular
	local lowEnd = VFXPrimitives.IsLowEndVFXBudget() and not opts.ForceAllLayers

	local cache = getPool()
	local part = cache:GetPart(opts.OriginCF) :: BasePart
	safePart(part)

	local att = Instance.new("Attachment")
	att.CFrame = CFrame.identity
	att.Parent = part

	local clean = Trove.new()
	clean:Add(att)

	if not lowEnd then
		if isValidAssetUri(opts.Textures.Glow) then
			emitFlipbookLayer(
				att,
				opts.Textures.Glow,
				ColorSequence.new(opts.AccentColor),
				opts.Size * 1.16,
				0.85,
				2.0,
				-0.14,
				safeDur,
				fps,
				rotDeg,
				orient
			)
		end
		if isValidAssetUri(opts.Textures.Rim) then
			local rimCol = opts.DarkRimColor or opts.AccentColor
			local rimLight = if opts.DarkRimColor then 0 else 0.45
			local rimBright = if opts.DarkRimColor then 1.0 else 1.6
			emitFlipbookLayer(
				att,
				opts.Textures.Rim,
				ColorSequence.new(rimCol),
				opts.Size * 1.05,
				rimLight,
				rimBright,
				-0.05,
				safeDur,
				fps,
				rotDeg,
				orient
			)
		end
	end

	emitFlipbookLayer(
		att,
		opts.Textures.Body,
		ColorSequence.new(opts.AccentColor, opts.SecondaryColor),
		opts.Size,
		0.85,
		2.8,
		0,
		safeDur,
		fps,
		rotDeg,
		orient
	)
	emitFlipbookLayer(
		att,
		opts.Textures.HotCore,
		ColorSequence.new(Color3.new(1, 1, 1), opts.SecondaryColor),
		opts.Size * 0.90,
		1.0,
		4.0,
		0.08,
		safeDur,
		fps,
		rotDeg,
		orient
	)

	task.delay(safeDur + 0.15, function()
		clean:Destroy()
		if part.Parent then cache:ReturnPart(part) end
	end)
end

-- Emite rajada de flipbook 4x4 (fogo/fumaça estilizada) via ObjectCache pool com teto mobile
function VFXPrimitives.SpawnFlipbookPuff(
	pos: Vector3,
	tex: string,
	color: Color3,
	count: number,
	size: number,
	speed: number,
	dur: number,
	gravity: Vector3?,
	endColor: Color3?,
	lightEmission: number?
)
	if not isValidAssetUri(tex) then return end
	local lowEnd = VFXPrimitives.IsLowEndVFXBudget()
	local maxCount = if lowEnd then 10 else 18
	local clampedCount = math.clamp(math.floor(count + 0.5), 1, maxCount)
	local safeDur = math.clamp(dur, 0.18, MAX_EFFECT_LIFETIME - 0.35)
	local fps = math.clamp(math.floor(16 / safeDur + 0.5), 14, 48)

	VFXPrimitives.EmitPooled(pos, function(att: Attachment)
		local pe = Instance.new("ParticleEmitter")
		pe.Texture = tex
		pe.Color = if endColor then ColorSequence.new(color, endColor) else ColorSequence.new(color)
		pe.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.65),
			NumberSequenceKeypoint.new(0.35, size * 1.1),
			NumberSequenceKeypoint.new(1, size * 1.35),
		})
		pe.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.08),
			NumberSequenceKeypoint.new(0.72, 0.38),
			NumberSequenceKeypoint.new(1, 1),
		})
		pe.Speed = NumberRange.new(speed * 0.45, speed * 1.15)
		pe.SpreadAngle = Vector2.new(140, 140)
		pe.Lifetime = NumberRange.new(safeDur * 0.78, safeDur)
		pe.Rotation = NumberRange.new(-28, 28)
		pe.RotSpeed = NumberRange.new(-45, 45)
		pe.Drag = 3.2
		pe.LightEmission = lightEmission or 0.35
		pe.Brightness = if (lightEmission or 0.35) > 0.6 then 2.2 else 1.2
		pe.Acceleration = gravity or Vector3.new(0, 6, 0)
		pe.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		pe.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		pe.FlipbookStartRandom = false
		pe.FlipbookFramerate = NumberRange.new(fps)
		pe.Rate = 0
		pe.Parent = att
		pe:Emit(clampedCount)
	end, safeDur + 0.25)
end

-- Chama contínua segura (Regra do Vermelho: zero gotículas, apenas línguas de fogo em pool)
function VFXPrimitives.SpawnFlameBurst(
	pos: Vector3,
	accent: Color3,
	coreColor: Color3?,
	count: number,
	size: number,
	speed: number,
	dur: number
)
	local lowEnd = VFXPrimitives.IsLowEndVFXBudget()
	local coreCol = coreColor or Color3.fromRGB(255, 238, 165)
	if not lowEnd then
		VFXPrimitives.SpawnFlipbookPuff(
			pos,
			VFXTextures.FlameGlow4x4,
			accent,
			math.max(1, math.floor(count * 0.5)),
			size * 1.18,
			speed * 0.75,
			dur,
			Vector3.new(0, 10, 0),
			nil,
			0.75
		)
	end
	VFXPrimitives.SpawnFlipbookPuff(
		pos,
		VFXTextures.FlameBody4x4,
		accent,
		count,
		size,
		speed,
		dur,
		Vector3.new(0, 12, 0),
		nil,
		0.85
	)
	VFXPrimitives.SpawnFlipbookPuff(
		pos,
		VFXTextures.FlameCore4x4,
		coreCol,
		math.max(1, math.floor(count * 0.75)),
		size * 0.72,
		speed * 0.9,
		dur * 0.92,
		Vector3.new(0, 13, 0),
		Color3.new(1, 1, 1),
		1.0
	)
end

-- Nuvem de fumaça/névoa cel-shaded 4x4 via ObjectCache pool
function VFXPrimitives.SpawnSmokePuff(
	pos: Vector3,
	color: Color3,
	endColor: Color3?,
	count: number,
	size: number,
	speed: number,
	dur: number,
	gravity: Vector3?
)
	VFXPrimitives.SpawnFlipbookPuff(
		pos,
		VFXTextures.SmokeBillow4x4,
		color,
		count,
		size,
		speed,
		dur,
		gravity or Vector3.new(0, 4, 0),
		endColor,
		0.20
	)
end

return VFXPrimitives
