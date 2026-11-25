--!strict
-- ViewportPreview.luau
-- Previews para os cards e Provador de Skins:
-- 1. Miniaturas oficiais do Catálogo do Roblox (rbxthumb)
-- 2. Mini-modelos 3D em ViewportFrame para Caixas e Poções
-- 3. Mannequin R15 de corpo inteiro com auto-enquadramento por BoundingBox + rotação 360° arrastando o mouse.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local CatalogItems = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("CatalogItems"))

export type SkinPreviewData = {
	HairId: number?,
	HatIds: { number },
	FaceId: number?,
	SkinToneId: string?,
	ShirtId: number?,
	PantsId: number?,
	AccessoryIds: { number },
}

local ViewportPreview = {}

function ViewportPreview.CreateAssetThumbnail(parent: Instance, assetId: number, locked: boolean?): ImageLabel
	local img = Instance.new("ImageLabel")
	img.Name = "AssetThumb"
	img.Size = UDim2.fromScale(0.76, 0.56)
	img.Position = UDim2.fromScale(0.5, 0.42)
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.BackgroundTransparency = 1
	img.ScaleType = Enum.ScaleType.Fit
	img.Image = "rbxthumb://type=Asset&id=" .. tostring(assetId) .. "&w=150&h=150"
	img.ImageColor3 = if locked then Color3.fromRGB(12, 12, 18) else Color3.fromRGB(255, 255, 255)
	img.ImageTransparency = if locked then 0.25 else 0
	img.ZIndex = 3
	img.Parent = parent
	return img
end

function ViewportPreview.Create3DIcon(parent: Instance, kind: "Crate" | "Potion", accentColor: Color3): ViewportFrame
	local vp = Instance.new("ViewportFrame")
	vp.Name = "Preview3D"
	vp.Size = UDim2.fromScale(0.78, 0.54)
	vp.Position = UDim2.fromScale(0.5, 0.41)
	vp.AnchorPoint = Vector2.new(0.5, 0.5)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(175, 180, 205)
	vp.LightColor = Color3.fromRGB(255, 255, 255)
	vp.LightDirection = Vector3.new(-1, -1, -1)
	vp.ZIndex = 3

	local world = Instance.new("WorldModel")
	world.Parent = vp

	if kind == "Crate" then
		local box = Instance.new("Part")
		box.Size = Vector3.new(2.2, 2.2, 2.2)
		box.CFrame = CFrame.Angles(math.rad(18), math.rad(36), math.rad(-10))
		box.Color = Color3.fromRGB(28, 28, 40)
		box.Material = Enum.Material.SmoothPlastic
		box.Anchored = true
		box.Parent = world

		for _, dims in ipairs({ Vector3.new(2.32, 0.42, 2.32), Vector3.new(0.42, 2.32, 2.32) }) do
			local band = Instance.new("Part")
			band.Size = dims
			band.CFrame = box.CFrame
			band.Color = accentColor
			band.Material = Enum.Material.Neon
			band.Anchored = true
			band.Parent = world
		end
	else
		local flask = Instance.new("Part")
		flask.Shape = Enum.PartType.Ball
		flask.Size = Vector3.new(2.0, 2.0, 2.0)
		flask.CFrame = CFrame.new(0, -0.35, 0)
		flask.Color = accentColor
		flask.Material = Enum.Material.Neon
		flask.Anchored = true
		flask.Parent = world

		local neck = Instance.new("Part")
		neck.Shape = Enum.PartType.Cylinder
		neck.Size = Vector3.new(1.1, 0.75, 0.75)
		neck.CFrame = CFrame.new(0, 0.9, 0) * CFrame.Angles(0, 0, math.rad(90))
		neck.Color = Color3.fromRGB(210, 220, 240)
		neck.Material = Enum.Material.Glass
		neck.Transparency = 0.25
		neck.Anchored = true
		neck.Parent = world
	end

	local cam = Instance.new("Camera")
	cam.FieldOfView = 45
	cam.CFrame = CFrame.lookAt(Vector3.new(0, 0.8, 5.2), Vector3.new(0, 0, 0))
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Parent = parent
	return vp
end

local function joinAssetList(ids: { number }): string
	local t: { string } = {}
	for _, id in ipairs(ids) do
		if id > 0 then table.insert(t, tostring(math.floor(id))) end
	end
	return table.concat(t, ",")
end

-- Calcula a distância ideal da câmera para enquadrar o corpo inteiro (altura + largura com braços/asas)
local function computeFitDistance(size: Vector3, fovDeg: number, vpSize: Vector2): number
	local halfV = math.rad(fovDeg * 0.5)
	local tanV = math.tan(halfV)
	local aspect = if vpSize.Y > 1 then math.clamp(vpSize.X / vpSize.Y, 0.38, 2.0) else 0.65
	local tanH = tanV * aspect

	local fitHeight = (math.max(size.Y, 5.6) * 0.5) / tanV
	local fitWidth = (math.max(size.X, size.Z, 4.4) * 0.5) / tanH
	return math.max(fitHeight, fitWidth) * 1.28 + (size.Z * 0.35)
end

-- Preview 3D de corpo inteiro R15 com auto-enquadramento + arrastar para girar 360°
function ViewportPreview.CreateAvatarPreview(parent: Instance, skin: SkinPreviewData): ViewportFrame
	local vp = Instance.new("ViewportFrame")
	vp.Name = "AvatarPreview3D"
	vp.Size = UDim2.fromScale(1, 1)
	vp.BackgroundTransparency = 1
	vp.Ambient = Color3.fromRGB(190, 195, 218)
	vp.LightColor = Color3.fromRGB(255, 255, 255)
	vp.LightDirection = Vector3.new(-1, -1, 1.5)
	vp.ZIndex = 3

	local world = Instance.new("WorldModel")
	world.Parent = vp

	local cam = Instance.new("Camera")
	cam.FieldOfView = 42
	cam.Parent = vp
	vp.CurrentCamera = cam
	vp.Parent = parent

	task.spawn(function()
		local desc = Instance.new("HumanoidDescription")
		local skinCol = CatalogItems.GetSkinToneColor(skin.SkinToneId)
		desc.HeadColor = skinCol
		desc.LeftArmColor = skinCol
		desc.RightArmColor = skinCol
		if
			skin.SkinToneId
			and skin.SkinToneId ~= "ClassicNeutral"
			and CatalogItems.IsValidSkinTone(skin.SkinToneId)
		then
			desc.TorsoColor = skinCol
			desc.LeftLegColor = skinCol
			desc.RightLegColor = skinCol
		else
			desc.TorsoColor = Color3.fromRGB(165, 165, 175)
			desc.LeftLegColor = Color3.fromRGB(120, 120, 135)
			desc.RightLegColor = Color3.fromRGB(120, 120, 135)
		end
		if skin.HairId then desc.HairAccessory = tostring(skin.HairId) end
		if #skin.HatIds > 0 then desc.HatAccessory = joinAssetList(skin.HatIds) end
		if skin.FaceId then desc.Face = skin.FaceId end
		if skin.ShirtId then desc.Shirt = skin.ShirtId end
		if skin.PantsId then desc.Pants = skin.PantsId end
		if #skin.AccessoryIds > 0 then desc.BackAccessory = joinAssetList(skin.AccessoryIds) end

		local ok, rig = pcall(function()
			return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)
		end)
		if not ok or not rig or not vp.Parent then return end

		rig:PivotTo(CFrame.new(0, 0, 0))
		rig.Parent = world

		-- Pedestal discreto sob os pés
		local bbCF, bbSize = rig:GetBoundingBox()
		local feetY = bbCF.Position.Y - bbSize.Y * 0.5
		local pad = Instance.new("Part")
		pad.Shape = Enum.PartType.Cylinder
		pad.Size = Vector3.new(0.22, 3.8, 3.8)
		pad.CFrame = CFrame.new(bbCF.Position.X, feetY - 0.12, bbCF.Position.Z) * CFrame.Angles(0, 0, math.rad(90))
		pad.Color = Color3.fromRGB(38, 40, 50)
		pad.Material = Enum.Material.SmoothPlastic
		pad.Anchored = true
		pad.Parent = world

		local focus = Vector3.new(bbCF.Position.X, bbCF.Position.Y + 0.15, bbCF.Position.Z)
		local yaw = math.rad(165) -- frente voltada para a câmera com leve ângulo heroico
		local dragging = false
		local lastMouseX = 0

		local function updateCamera()
			local dist = computeFitDistance(bbSize, cam.FieldOfView, vp.AbsoluteSize)
			local offset = CFrame.Angles(0, yaw, 0) * Vector3.new(0, 0.6, dist)
			cam.CFrame = CFrame.lookAt(focus + offset, focus)
		end

		updateCamera()

		local sizeConn = vp:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateCamera)
		local beganConn = vp.InputBegan:Connect(function(input: InputObject)
			if
				input.UserInputType == Enum.UserInputType.MouseButton1
				or input.UserInputType == Enum.UserInputType.Touch
			then
				dragging = true
				lastMouseX = input.Position.X
			end
		end)
		local endedConn = UserInputService.InputEnded:Connect(function(input: InputObject)
			if
				input.UserInputType == Enum.UserInputType.MouseButton1
				or input.UserInputType == Enum.UserInputType.Touch
			then
				dragging = false
			end
		end)
		local renderConn: RBXScriptConnection
		renderConn = RunService.RenderStepped:Connect(function(dt: number)
			if not vp.Parent then
				renderConn:Disconnect()
				sizeConn:Disconnect()
				beganConn:Disconnect()
				endedConn:Disconnect()
				return
			end
			if dragging then
				local curX = UserInputService:GetMouseLocation().X
				yaw -= (curX - lastMouseX) * 0.015
				lastMouseX = curX
			else
				yaw += dt * 0.35 -- rotação suave contínua para mostrar frente, costas e asas
			end
			updateCamera()
		end)
	end)

	return vp
end

return ViewportPreview
