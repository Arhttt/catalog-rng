--!strict
-- GearVisualService.luau
-- Monta, sanitiza e calibra todas as 29 Gears de WeaponsData no rig R6 usando GearGripProfiles.
-- Remove scripts/constraints/FakeHandles legados, garante Massless/CanCollide/CanQuery=false,
-- cria attachments reais (GripPoint, BladeBase, BladeTip, MuzzlePoint, StaffTip, ShieldFace),
-- gerencia DualWield simétrico, Korblox Shield na mão esquerda e Golden Boombox 3D.

local InsertService = game:GetService("InsertService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local WeaponsData = require(ReplicatedStorage.Config.WeaponsData)
local GearGripProfiles = require(ReplicatedStorage.Config.GearGripProfiles)

local GearVisualService = {}

type CachedTemplate = {
	Model: Model,
	GripC1: CFrame,
	TipLocal: Vector3,
	BaseLocal: Vector3,
	MuzzleLocal: Vector3,
	OffhandModel: Model?,
	IsFallback: boolean,
}

local templateCache: { [string]: CachedTemplate } = {}
local inFlightLoads: { [string]: boolean } = {}
local lastLoadFailAt: { [string]: number } = {}
local LOAD_RETRY_COOLDOWN = 8
local attachTokens: { [Model]: number } = setmetatable({}, { __mode = "k" }) :: any

-- Alinhamento padrão do RightGrip em R6: palma apontando -Z frente / +Y cima
local R6_RIGHT_GRIP_C0 = CFrame.new(0, -1.0, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
local R6_LEFT_GRIP_C0 = CFrame.new(0, -1.0, 0) * CFrame.Angles(-math.pi / 2, 0, 0)

local function sanitizePart(part: BasePart)
	part.Anchored = false
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Massless = true
end

local function isIgnoredPart(name: string, ignoreList: { string }?): boolean
	if not ignoreList then return false end
	for _, n in ipairs(ignoreList) do
		if name == n then return true end
	end
	return false
end

local function buildFallbackModel(weapon: WeaponsData.WeaponEntry): (Model, CFrame)
	local model = Instance.new("Model")
	model.Name = "GearModel_" .. weapon.Id

	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Color = weapon.AccentColor
	handle.Material = Enum.Material.Metal
	sanitizePart(handle)

	if weapon.Archetype == "Greatsword" or weapon.Archetype == "Sword" then
		handle.Size = Vector3.new(0.28, 0.55, if weapon.Archetype == "Greatsword" then 5.2 else 3.8)
		local blade = Instance.new("Part")
		blade.Name = "Blade"
		blade.Size = Vector3.new(0.16, 0.42, if weapon.Archetype == "Greatsword" then 4.2 else 3.0)
		blade.Color = weapon.SecondaryColor
		blade.Material = Enum.Material.Neon
		sanitizePart(blade)
		blade.CFrame = handle.CFrame * CFrame.new(0, 0, -1.0)
		blade.Parent = model
	elseif weapon.Archetype == "Hammer" then
		handle.Size = Vector3.new(0.32, 0.32, 4.2)
		local head = Instance.new("Part")
		head.Name = "HammerHead"
		head.Size = Vector3.new(1.8, 1.2, 1.2)
		head.Color = weapon.SecondaryColor
		head.Material = Enum.Material.Metal
		sanitizePart(head)
		head.CFrame = handle.CFrame * CFrame.new(0, 0, -2.0)
		head.Parent = model
	elseif weapon.Archetype == "Shield" then
		handle.Size = Vector3.new(0.35, 0.35, 3.2)
	elseif weapon.Archetype == "Potion" then
		handle.Size = Vector3.new(0.75, 1.15, 0.75)
		handle.Material = Enum.Material.Glass
	elseif weapon.Id == "golden_boombox" then
		handle.Size = Vector3.new(2.6, 1.4, 0.9)
		handle.Color = Color3.fromRGB(255, 204, 52)
	else
		handle.Size = Vector3.new(0.45, 0.45, 2.8)
	end

	handle.Parent = model
	model.PrimaryPart = handle
	return model, CFrame.new(0, 0, 1.2)
end

local function buildCustomOffhandModel(spec: GearGripProfiles.CustomMeshSpec): Model
	local model = Instance.new("Model")
	model.Name = "GearOffhand_" .. spec.Name

	local part = Instance.new("Part")
	part.Name = "Handle"
	part.Size = spec.Size
	part.Color = spec.Color or Color3.fromRGB(90, 140, 220)
	part.Material = spec.Material or Enum.Material.Metal
	sanitizePart(part)

	local sm = Instance.new("SpecialMesh")
	sm.Name = "Mesh"
	sm.MeshType = Enum.MeshType.FileMesh
	sm.MeshId = spec.MeshId
	sm.TextureId = spec.TextureId
	sm.Scale = spec.Scale
	sm.Parent = part

	local faceAtt = Instance.new("Attachment")
	faceAtt.Name = "ShieldFace"
	faceAtt.Position = Vector3.new(0, 0.15, 0)
	faceAtt.Parent = part

	part.Parent = model
	model.PrimaryPart = part
	return model
end

-- Calcula pontos reais no espaço do braço e projeta de volta para o espaço local do Handle
local function computeHandleAttachments(
	model: Model,
	handle: BasePart,
	gripC1: CFrame,
	profile: GearGripProfiles.GearGripProfile
): (Vector3, Vector3, Vector3)
	local baseArmCF = R6_RIGHT_GRIP_C0 * profile.RightAdjustC0 * gripC1:Inverse()
	local hCF = handle.CFrame

	local minX, maxX = math.huge, -math.huge
	local minY, maxY = math.huge, -math.huge
	local minZ, maxZ = math.huge, -math.huge
	for _, desc in ipairs(model:GetDescendants()) do
		if desc:IsA("BasePart") then
			local rel = baseArmCF * hCF:ToObjectSpace(desc.CFrame)
			local half = desc.Size * 0.5
			for _, sx in ipairs({ -1, 1 }) do
				for _, sy in ipairs({ -1, 1 }) do
					for _, sz in ipairs({ -1, 1 }) do
						local pt = rel:PointToWorldSpace(Vector3.new(half.X * sx, half.Y * sy, half.Z * sz))
						if pt.X < minX then minX = pt.X end
						if pt.X > maxX then maxX = pt.X end
						if pt.Y < minY then minY = pt.Y end
						if pt.Y > maxY then maxY = pt.Y end
						if pt.Z < minZ then minZ = pt.Z end
						if pt.Z > maxZ then maxZ = pt.Z end
					end
				end
			end
		end
	end

	if minX == math.huge then return Vector3.new(0, 0, -2.5), Vector3.new(0, 0, -0.5), Vector3.new(0, 0, -2.5) end

	local midX = (minX + maxX) * 0.5
	local midY = (minY + maxY) * 0.5
	local midZ = (minZ + maxZ) * 0.5

	local tipArm: Vector3
	local baseArm: Vector3
	local muzzleArm: Vector3

	if profile.AttachmentKind == "Muzzle" then
		-- Armas de fogo estendem em Arm -Y após calibração (ao levantar +90°, -Y aponta para -Z)
		if profile.AnimFamily == "Throw" then
			muzzleArm = Vector3.new(0, midY, minZ)
		else
			muzzleArm = Vector3.new(midX, minY, midZ)
		end
		tipArm = muzzleArm
		baseArm = Vector3.new(midX, maxY * 0.4 + midY * 0.6, midZ)
	elseif profile.AttachmentKind == "Coil" then
		tipArm = Vector3.new(maxX * 0.85, -1.0, 0)
		baseArm = Vector3.new(minX * 0.85, -1.0, 0)
		muzzleArm = Vector3.new(0, -1.0, -0.6)
	else
		-- Espadas, katanas, martelos, cajados e poções estendem em Arm -Z
		tipArm = Vector3.new(midX, midY, minZ)
		baseArm = Vector3.new(midX, midY, math.min(maxZ, -0.45))
		muzzleArm = tipArm
	end

	local inv = baseArmCF:Inverse()
	return inv:PointToWorldSpace(tipArm), inv:PointToWorldSpace(baseArm), inv:PointToWorldSpace(muzzleArm)
end

local function createAttachment(parent: BasePart, name: string, pos: Vector3)
	local att = Instance.new("Attachment")
	att.Name = name
	att.Position = pos
	att.Parent = parent
	return att
end

local function buildTemplate(weapon: WeaponsData.WeaponEntry): CachedTemplate
	local cached = templateCache[weapon.Id]
	if cached then return cached end

	if inFlightLoads[weapon.Id] then
		local deadline = os.clock() + 4
		while inFlightLoads[weapon.Id] and os.clock() < deadline do
			task.wait(0.05)
		end
		cached = templateCache[weapon.Id]
		if cached then return cached end
	end

	local profile = GearGripProfiles.Get(weapon.Id)
	local rawModel: Model? = nil
	local gripC1 = CFrame.identity

	local lastFail = lastLoadFailAt[weapon.Id]
	local shouldAttemptLoad = not lastFail or (os.clock() - lastFail) >= LOAD_RETRY_COOLDOWN
	if shouldAttemptLoad then
		inFlightLoads[weapon.Id] = true
		local ok, container = pcall(function()
			return InsertService:LoadAsset(weapon.AssetModelId)
		end)
		if ok and container then
			local tool = container:FindFirstChildOfClass("Tool")
			if tool then
				gripC1 = tool.Grip
				local handle = tool:FindFirstChild("Handle")
				if handle and handle:IsA("BasePart") then
					-- Remove scripts, remotes, sounds, FakeHandles e constraints legadas antes de copiar
					for _, desc in ipairs(tool:GetDescendants()) do
						if
							desc:IsA("BaseScript")
							or desc:IsA("ModuleScript")
							or desc:IsA("RemoteEvent")
							or desc:IsA("RemoteFunction")
							or desc:IsA("ClickDetector")
							or desc:IsA("ProximityPrompt")
							or desc:IsA("Sound")
							or desc:IsA("JointInstance")
							or desc:IsA("Constraint")
							or desc:IsA("BodyMover")
							or desc:IsA("GuiBase2d")
							or desc:IsA("ForceField")
							or (desc:IsA("BasePart") and isIgnoredPart(desc.Name, profile.IgnoreParts))
						then
							desc:Destroy()
						end
					end

					local model = Instance.new("Model")
					model.Name = "GearModel_" .. weapon.Id
					local handleCF = handle.CFrame

					local parts: { BasePart } = {}
					for _, desc in ipairs(tool:GetDescendants()) do
						if desc:IsA("BasePart") then table.insert(parts, desc) end
					end

					for _, p in ipairs(parts) do
						sanitizePart(p)
						p.Parent = model
					end

					model.PrimaryPart = handle
					for _, p in ipairs(parts) do
						if p ~= handle then
							local weld = Instance.new("WeldConstraint")
							weld.Part0 = handle
							weld.Part1 = p
							weld.Parent = handle
							p.CFrame = handleCF * handleCF:ToObjectSpace(p.CFrame)
						end
					end
					rawModel = model
				else
					warn("[GearVisualService] Handle ausente em LoadAsset para", weapon.Id, weapon.AssetModelId)
				end
			else
				warn("[GearVisualService] Tool ausente em LoadAsset para", weapon.Id, weapon.AssetModelId)
			end
			container:Destroy()
		else
			warn("[GearVisualService] InsertService:LoadAsset falhou para", weapon.Id, weapon.AssetModelId, container)
		end
		inFlightLoads[weapon.Id] = nil
	end

	local usedFallback = false
	if not rawModel then
		usedFallback = true
		if shouldAttemptLoad then lastLoadFailAt[weapon.Id] = os.clock() end
		local fbModel, fbGrip = buildFallbackModel(weapon)
		rawModel = fbModel
		gripC1 = fbGrip
	else
		lastLoadFailAt[weapon.Id] = nil
	end

	local finalModel = rawModel :: Model
	local handle = finalModel.PrimaryPart :: BasePart
	for _, desc in ipairs(finalModel:GetDescendants()) do
		if desc:IsA("BasePart") then
			sanitizePart(desc)
			if desc ~= handle then
				local hasWeld = false
				for _, ch in ipairs(handle:GetChildren()) do
					if ch:IsA("WeldConstraint") and ch.Part1 == desc then
						hasWeld = true
						break
					end
				end
				if not hasWeld then
					local w = Instance.new("WeldConstraint")
					w.Part0 = handle
					w.Part1 = desc
					w.Parent = handle
				end
			end
		end
	end

	local tipLocal, baseLocal, muzzleLocal = computeHandleAttachments(finalModel, handle, gripC1, profile)

	createAttachment(handle, "GripPoint", gripC1.Position)
	local attTip = createAttachment(handle, "BladeTip", tipLocal)
	local attBase = createAttachment(handle, "BladeBase", baseLocal)
	createAttachment(handle, "MuzzlePoint", muzzleLocal)
	if profile.AttachmentKind == "Staff" then createAttachment(handle, "StaffTip", tipLocal) end

	if profile.UseTrail then
		local trail = Instance.new("Trail")
		trail.Name = "GearTrail"
		trail.Attachment0 = attTip
		trail.Attachment1 = attBase
		trail.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, weapon.AccentColor),
			ColorSequenceKeypoint.new(0.5, weapon.SecondaryColor),
			ColorSequenceKeypoint.new(1, weapon.AccentColor),
		})
		trail.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.10),
			NumberSequenceKeypoint.new(0.7, 0.55),
			NumberSequenceKeypoint.new(1, 1),
		})
		trail.Lifetime = profile.TrailLifetime or 0.24
		trail.MinLength = 0.08
		trail.LightEmission = 0.85
		trail.FaceCamera = true
		trail.Enabled = false
		trail.Parent = handle
	end

	if weapon.Id == "golden_boombox" then
		local snd = Instance.new("Sound")
		snd.Name = "BoomboxSound"
		snd.Volume = 0.78
		snd.Looped = true
		snd.RollOffMode = Enum.RollOffMode.InverseTapered
		snd.RollOffMaxDistance = 75
		snd.Parent = handle
	end

	local offhandModel: Model? = nil
	if profile.Hand == "SwordAndShield" and profile.CustomOffhandMesh then
		offhandModel = buildCustomOffhandModel(profile.CustomOffhandMesh)
	end

	local entry: CachedTemplate = {
		Model = finalModel,
		GripC1 = gripC1,
		TipLocal = tipLocal,
		BaseLocal = baseLocal,
		MuzzleLocal = muzzleLocal,
		OffhandModel = offhandModel,
		IsFallback = usedFallback,
	}
	if not usedFallback then templateCache[weapon.Id] = entry end
	return entry
end

local function disposeFallbackTemplate(template: CachedTemplate)
	if not template.IsFallback then return end
	template.Model:Destroy()
	if template.OffhandModel then template.OffhandModel:Destroy() end
end

function GearVisualService.ClearTemplateCache(gearId: string?)
	if gearId then
		local cached = templateCache[gearId]
		if cached then
			cached.Model:Destroy()
			if cached.OffhandModel then cached.OffhandModel:Destroy() end
			templateCache[gearId] = nil
		end
		lastLoadFailAt[gearId] = nil
		return
	end
	for id, cached in pairs(templateCache) do
		cached.Model:Destroy()
		if cached.OffhandModel then cached.OffhandModel:Destroy() end
		templateCache[id] = nil
	end
	table.clear(lastLoadFailAt)
end

function GearVisualService.IsTemplateCached(gearId: string): boolean
	return templateCache[gearId] ~= nil
end

local function destroyAllGearVisuals(character: Model)
	for _, child in ipairs(character:GetChildren()) do
		if child.Name == "EquippedGearVisual" or child.Name == "EquippedGearVisual_Left" then child:Destroy() end
	end
	for _, armName in ipairs({ "Right Arm", "RightHand" }) do
		local rArm = character:FindFirstChild(armName)
		if rArm then
			for _, m in ipairs(rArm:GetChildren()) do
				if m.Name == "RightGearGrip" then m:Destroy() end
			end
		end
	end
	for _, armName in ipairs({ "Left Arm", "LeftHand" }) do
		local lArm = character:FindFirstChild(armName)
		if lArm then
			for _, m in ipairs(lArm:GetChildren()) do
				if m.Name == "LeftGearGrip" then m:Destroy() end
			end
		end
	end
end

function GearVisualService.ClearCharacterGear(character: Model?)
	if not character then return end
	attachTokens[character] = (attachTokens[character] or 0) + 1
	destroyAllGearVisuals(character)
	character:SetAttribute("GearVisible", false)
	character:SetAttribute("EquippedGearId", "")
	character:SetAttribute("EquippedGearArchetype", "")
	character:SetAttribute("EquippedGearAnimFamily", "")
end

local function mountModelOnArm(
	character: Model,
	arm: BasePart,
	modelTemplate: Model,
	modelName: string,
	motorName: string,
	gripC0: CFrame,
	adjustC0: CFrame,
	gripC1: CFrame
)
	local clone = modelTemplate:Clone()
	clone.Name = modelName
	local handle = clone.PrimaryPart
	if not handle or not handle:IsA("BasePart") then
		clone:Destroy()
		return
	end

	-- Pivoteia na mão antes de parentar para nunca piscar na origem (0,0,0)
	local targetHandleCF = arm.CFrame * gripC0 * adjustC0 * gripC1:Inverse()
	clone:PivotTo(targetHandleCF)

	local motor = Instance.new("Motor6D")
	motor.Name = motorName
	motor.Part0 = arm
	motor.Part1 = handle
	motor.C0 = gripC0 * adjustC0
	motor.C1 = gripC1
	motor.Parent = arm

	clone.Parent = character
end

function GearVisualService.AttachGear(character: Model?, gearId: string?, visible: boolean)
	if not character or not character.Parent then return end
	GearVisualService.ClearCharacterGear(character)

	if not visible or not gearId or gearId == "" then return end

	local weapon = WeaponsData.GetById(gearId)
	if not weapon then return end

	local myToken = attachTokens[character]
	local template = buildTemplate(weapon)

	-- Garante que chamadas concorrentes (ex.: cliques rápidos durante InsertService:LoadAsset) nunca montem 2 armas
	if not character.Parent or attachTokens[character] ~= myToken then
		disposeFallbackTemplate(template)
		return
	end
	destroyAllGearVisuals(character)

	local rightArm = character:FindFirstChild("Right Arm") or character:FindFirstChild("RightHand")
	if not rightArm or not rightArm:IsA("BasePart") then
		disposeFallbackTemplate(template)
		return
	end

	local profile = GearGripProfiles.Get(weapon.Id)
	local rightC0 = R6_RIGHT_GRIP_C0

	mountModelOnArm(
		character,
		rightArm,
		template.Model,
		"EquippedGearVisual",
		"RightGearGrip",
		rightC0,
		profile.RightAdjustC0,
		template.GripC1
	)

	if profile.Hand == "Dual" or weapon.DualWield then
		local leftArm = character:FindFirstChild("Left Arm") or character:FindFirstChild("LeftHand")
		if leftArm and leftArm:IsA("BasePart") then
			local leftAdj = profile.LeftAdjustC0 or CFrame.identity
			mountModelOnArm(
				character,
				leftArm,
				template.Model,
				"EquippedGearVisual_Left",
				"LeftGearGrip",
				R6_LEFT_GRIP_C0,
				leftAdj,
				template.GripC1
			)
		end
	elseif profile.Hand == "SwordAndShield" and template.OffhandModel then
		local leftArm = character:FindFirstChild("Left Arm") or character:FindFirstChild("LeftHand")
		if leftArm and leftArm:IsA("BasePart") then
			local leftAdj = profile.LeftAdjustC0 or CFrame.new(-0.55, 0.30, 0)
			mountModelOnArm(
				character,
				leftArm,
				template.OffhandModel,
				"EquippedGearVisual_Left",
				"LeftGearGrip",
				R6_LEFT_GRIP_C0,
				leftAdj,
				CFrame.identity
			)
		end
	end

	character:SetAttribute("GearVisible", true)
	character:SetAttribute("EquippedGearId", weapon.Id)
	character:SetAttribute("EquippedGearArchetype", weapon.Archetype)
	character:SetAttribute("EquippedGearAnimFamily", profile.AnimFamily)
	disposeFallbackTemplate(template)
end

function GearVisualService.FindBoomboxSound(character: Model?): Sound?
	if not character then return nil end
	local vis = character:FindFirstChild("EquippedGearVisual")
	if not vis then return nil end
	local handle = vis:FindFirstChild("Handle")
	if not handle then return nil end
	local snd = handle:FindFirstChild("BoomboxSound")
	return if snd and snd:IsA("Sound") then snd else nil
end

return GearVisualService
