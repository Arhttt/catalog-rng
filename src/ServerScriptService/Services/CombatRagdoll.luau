--!strict
-- CombatRagdoll.luau
-- Sistema de Ragdoll R6/R15 portado do Roblox_TSBG_Combat.rbxl (RagdollModule):
-- substitui Motor6Ds por BallSocketConstraints temporariamente e restaura limpo ao levantar ou via Evasive.

local CombatRagdoll = {}

type RagdollEntry = {
	Generation: number,
	EndTime: number,
	Motors: { Motor6D },
	Sockets: { BallSocketConstraint },
	Attachments: { Attachment },
	CleanupConn: RBXScriptConnection?,
	DiedConn: RBXScriptConnection?,
}

local activeRagdolls: { [Model]: RagdollEntry } = {}

local function cleanupTracking(character: Model)
	local entry = activeRagdolls[character]
	if not entry then return end
	if entry.CleanupConn then entry.CleanupConn:Disconnect() end
	if entry.DiedConn then entry.DiedConn:Disconnect() end
	activeRagdolls[character] = nil
end

function CombatRagdoll.IsRagdolled(character: Model?): boolean
	if not character then return false end
	local entry = activeRagdolls[character]
	if entry and os.clock() < entry.EndTime then
		return true
	end
	return character:GetAttribute("CombatRagdolled") == true
end

function CombatRagdoll.Rebuild(character: Model?)
	if not character then return end
	local entry = activeRagdolls[character]
	if entry then
		entry.Generation += 1
		for _, m in ipairs(entry.Motors) do
			if m.Parent then m.Enabled = true end
		end
		for _, s in ipairs(entry.Sockets) do
			if s.Parent then s:Destroy() end
		end
		for _, a in ipairs(entry.Attachments) do
			if a.Parent then a:Destroy() end
		end
		cleanupTracking(character)
	else
		for _, d in ipairs(character:GetDescendants()) do
			if d:IsA("Motor6D") then
				d.Enabled = true
			elseif d:IsA("BallSocketConstraint") and d.Name == "TSBG_RagdollSocket" then
				d:Destroy()
			end
		end
	end

	local hum = character:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 then
		hum.PlatformStand = false
		hum.AutoRotate = true
		hum:ChangeState(Enum.HumanoidStateType.GettingUp)
	end
	character:SetAttribute("CombatRagdolled", false)
end

function CombatRagdoll.Apply(character: Model?, duration: number)
	if not character or not character.Parent or duration <= 0 then return end
	local hum = character:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 then return end

	local now = os.clock()
	local endTime = now + duration
	local existing = activeRagdolls[character]
	if existing then
		existing.Generation += 1
		existing.EndTime = math.max(existing.EndTime, endTime)
		local gen = existing.Generation
		task.delay(duration, function()
			local cur = activeRagdolls[character]
			if cur and cur.Generation == gen then
				CombatRagdoll.Rebuild(character)
			end
		end)
		return
	end

	local motors: { Motor6D } = {}
	local sockets: { BallSocketConstraint } = {}
	local attachments: { Attachment } = {}

	for _, v in ipairs(character:GetDescendants()) do
		if v:IsA("Motor6D") and v.Name ~= "RootJoint" and v.Name ~= "Root" and v.Name ~= "Root Hip" then
			local p0 = v.Part0
			local p1 = v.Part1
			if p0 and p1 then
				local att0 = Instance.new("Attachment")
				att0.Name = "TSBG_RagdollAtt0"
				att0.CFrame = v.C0
				att0.Parent = p0

				local att1 = Instance.new("Attachment")
				att1.Name = "TSBG_RagdollAtt1"
				att1.CFrame = v.C1
				att1.Parent = p1

				local socket = Instance.new("BallSocketConstraint")
				socket.Name = "TSBG_RagdollSocket"
				socket.Attachment0 = att0
				socket.Attachment1 = att1
				socket.LimitsEnabled = true
				socket.UpperAngle = 60
				socket.TwistLimitsEnabled = true
				socket.TwistLowerAngle = -45
				socket.TwistUpperAngle = 45
				socket.Parent = v.Parent

				v.Enabled = false
				table.insert(motors, v)
				table.insert(sockets, socket)
				table.insert(attachments, att0)
				table.insert(attachments, att1)
			end
		end
	end

	hum.WalkSpeed = 0
	hum.PlatformStand = true
	hum.AutoRotate = false
	hum:ChangeState(Enum.HumanoidStateType.Physics)
	character:SetAttribute("CombatRagdolled", true)

	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		root.AssemblyAngularVelocity = Vector3.new(math.random(-6, 6), math.random(-4, 4), math.random(-6, 6))
	end

	local gen = 1
	local entry: RagdollEntry = {
		Generation = gen,
		EndTime = endTime,
		Motors = motors,
		Sockets = sockets,
		Attachments = attachments,
		CleanupConn = nil,
		DiedConn = nil,
	}

	entry.CleanupConn = character.AncestryChanged:Connect(function(_, newParent)
		if not newParent then
			cleanupTracking(character)
		end
	end)
	entry.DiedConn = hum.Died:Connect(function()
		cleanupTracking(character)
		character:SetAttribute("CombatRagdolled", false)
	end)

	activeRagdolls[character] = entry

	task.delay(duration, function()
		local cur = activeRagdolls[character]
		if cur and cur.Generation == gen then
			CombatRagdoll.Rebuild(character)
		end
	end)
end

return CombatRagdoll
