--!strict
-- VFXHelper.luau
-- Gerenciador utilitário de câmera shake, punch de FOV, Parry e faíscas base.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local CameraShaker = require(Packages:WaitForChild("CameraShaker"))
local CameraShakePresets = require(Packages:WaitForChild("CameraShaker"):WaitForChild("CameraShakePresets"))
local spr = require(Packages:WaitForChild("spr"))

local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXPrimitives = require(Utility:WaitForChild("VFXPrimitives"))
local VFXTextures = require(Utility:WaitForChild("VFXTextures"))

-- Nota: InitCameraShaker é mantido apenas para compatibilidade legada; o feedback padrão ativo usa PunchFOV.

local VFXHelper = {}

local shakerInstance: any = nil
local trackedCamera: Camera? = nil
local baseFOV = 70

function VFXHelper.InitCameraShaker(camera: Camera)
	trackedCamera = camera
	if shakerInstance then return end
	shakerInstance = CameraShaker.new(Enum.RenderPriority.Camera.Value, function(shakeCFrame: CFrame)
		camera.CFrame = camera.CFrame * shakeCFrame
	end)
	shakerInstance:Start()
end

function VFXHelper.Shake(preset: "Bump" | "Explosion" | "Vibration" | "RoughDriving")
	if not shakerInstance then return end
	if preset == "Bump" then
		shakerInstance:Shake(CameraShakePresets.Bump)
	elseif preset == "Explosion" then
		shakerInstance:Shake(CameraShakePresets.Explosion)
	elseif preset == "Vibration" then
		shakerInstance:Shake(CameraShakePresets.Vibration)
	elseif preset == "RoughDriving" then
		shakerInstance:Shake(CameraShakePresets.RoughDriving)
	end
end

function VFXHelper.SetBaseFOV(fov: number)
	baseFOV = math.clamp(fov, 60, 88)
	local cam = trackedCamera or workspace.CurrentCamera
	if not cam then return end
	spr.target(cam, 0.85, 14, {
		FieldOfView = baseFOV,
	})
end

function VFXHelper.PunchFOV(delta: number, duration: number?)
	local cam = trackedCamera or workspace.CurrentCamera
	if not cam then return end
	local d = duration or 0.18
	spr.target(cam, 0.72, 18, {
		FieldOfView = math.clamp(baseFOV + delta, 54, 92),
	})
	task.delay(d * 0.38, function()
		if cam.Parent then spr.target(cam, 0.85, 14, {
			FieldOfView = baseFOV,
		}) end
	end)
end

function VFXHelper.PlayParryEffect(character: Model)
	VFXHelper.Shake("Bump")
	local highlight = Instance.new("Highlight")
	highlight.FillColor = Color3.fromRGB(255, 255, 255)
	highlight.OutlineColor = Color3.fromRGB(255, 220, 50)
	highlight.FillTransparency = 0.2
	highlight.OutlineTransparency = 0
	highlight.Parent = character

	local tween = TweenService:Create(highlight, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		FillTransparency = 1,
		OutlineTransparency = 1,
	})
	tween:Play()
	tween.Completed:Connect(function()
		highlight:Destroy()
	end)
end

function VFXHelper.ImpactFlash(character: Model?, color: Color3?, duration: number?)
	if not character or not character.Parent then return end
	local highlight = Instance.new("Highlight")
	highlight.FillColor = color or Color3.new(1, 1, 1)
	highlight.OutlineColor = Color3.new(1, 1, 1)
	highlight.FillTransparency = 0.25
	highlight.OutlineTransparency = 0.1
	highlight.Parent = character

	local tween = TweenService:Create(
		highlight,
		TweenInfo.new(duration or 0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{
			FillTransparency = 1,
			OutlineTransparency = 1,
		}
	)
	tween:Play()
	tween.Completed:Connect(function()
		highlight:Destroy()
	end)
end

function VFXHelper.PlayHitSpark(position: Vector3, color: Color3?)
	local count = if VFXPrimitives.IsLowEndVFXBudget() then 12 else 20
	local sparkCol = color or Color3.fromRGB(255, 200, 80)
	VFXPrimitives.SpawnFourLayerFlipbook({
		OriginCF = CFrame.new(position),
		Textures = VFXPrimitives.ImpactTextures,
		AccentColor = sparkCol,
		SecondaryColor = Color3.new(1, 1, 1),
		DarkRimColor = sparkCol:Lerp(Color3.fromRGB(18, 20, 30), 0.75),
		Size = 3.2,
		Duration = 0.22,
		Orientation = Enum.ParticleOrientation.FacingCamera,
	})
	VFXPrimitives.SpawnTextureBurst(
		position,
		VFXTextures.StarFlare,
		sparkCol,
		count,
		0.95,
		18,
		0.28,
		nil,
		Color3.new(1, 1, 1)
	)
end

return VFXHelper
