--!strict
-- WorldAnimator.luau
-- Animações ambientais leves no Cliente (60 FPS suaves via RenderStepped):
-- • Levitação orgânica dos pilares quebrados flutuantes do Spawn ("FloatingSpawnPillar").

local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local WorldAnimator = {}

type FloatingEntry = {
	Model: Model,
	BaseCF: CFrame,
	Amp: number,
	Speed: number,
	Phase: number,
}

local entries: { FloatingEntry } = {}
local tracked: { [Model]: boolean } = {}
local started = false

local function registerPillar(inst: Instance)
	if not inst:IsA("Model") or tracked[inst] then
		return
	end
	if not inst.PrimaryPart then
		inst:GetPropertyChangedSignal("PrimaryPart"):Wait()
	end
	if not inst.Parent or not inst.PrimaryPart then
		return
	end

	tracked[inst] = true
	table.insert(entries, {
		Model = inst,
		BaseCF = inst:GetPivot(),
		Amp = (inst:GetAttribute("FloatAmp") :: number?) or 1.4,
		Speed = (inst:GetAttribute("FloatSpeed") :: number?) or 1.0,
		Phase = (inst:GetAttribute("FloatPhase") :: number?) or 0,
	})
end

function WorldAnimator.Init()
	if started then
		return
	end
	started = true

	for _, inst in ipairs(CollectionService:GetTagged("FloatingSpawnPillar")) do
		task.spawn(registerPillar, inst)
	end
	CollectionService:GetInstanceAddedSignal("FloatingSpawnPillar"):Connect(function(inst: Instance)
		task.spawn(registerPillar, inst)
	end)

	local elapsed = 0
	RunService.RenderStepped:Connect(function(dt: number)
		elapsed += dt
		for i = #entries, 1, -1 do
			local e = entries[i]
			if not e.Model.Parent then
				tracked[e.Model] = nil
				table.remove(entries, i)
			else
				local yOff = math.sin(elapsed * e.Speed + e.Phase) * e.Amp
				local pitch = math.sin(elapsed * e.Speed * 0.55 + e.Phase) * 0.032
				local yaw = math.sin(elapsed * e.Speed * 0.4 + e.Phase * 1.3) * 0.055
				local roll = math.cos(elapsed * e.Speed * 0.48 + e.Phase) * 0.028
				e.Model:PivotTo(e.BaseCF * CFrame.new(0, yOff, 0) * CFrame.Angles(pitch, yaw, roll))
			end
		end
	end)
end

return WorldAnimator
