--!strict
-- VFXHelper.luau
-- Gerenciador utilitário de câmera shake, punch de FOV, Parry e faíscas base.

local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")

local Packages = ReplicatedStorage:WaitForChild("Packages")
local spr = require(Packages:WaitForChild("spr"))
local CameraShaker = require(Packages:WaitForChild("CameraShaker"))
local CameraShakePresets = require(Packages:WaitForChild("CameraShaker"):WaitForChild("CameraShakePresets"))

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
	local part = Instance.new("Part")
	part.Size = Vector3.new(0.2, 0.2, 0.2)
	part.Position = position
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.CastShadow = false
	part.Transparency = 1
	part.Parent = workspace

	local attachment = Instance.new("Attachment")
	attachment.Parent = part

	local particles = Instance.new("ParticleEmitter")
	particles.Color = ColorSequence.new(color or Color3.fromRGB(255, 200, 80))
	particles.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.8),
		NumberSequenceKeypoint.new(1, 0),
	})
	particles.Speed = NumberRange.new(12, 22)
	particles.SpreadAngle = Vector2.new(180, 180)
	particles.Lifetime = NumberRange.new(0.15, 0.3)
	particles.Rate = 0
	particles.Parent = attachment

	particles:Emit(25)
	Debris:AddItem(part, 0.5)
end

return VFXHelper
