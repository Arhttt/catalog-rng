--!strict
-- DamageNumberController.luau
-- Números de dano acumulativos estilo TSB e indicadores táticos para o Catalog RNG.
-- Acumula hits por alvo durante 1.35s (ou retorno ao neutro via CombatStunned / CombatBlocking / MoveDirection),
-- com suporte a crítico (#F59E0B "CRIT! X"), finisher (#FF9141), guard break (#38BDF8 "GUARD BREAK!")
-- e labels táticos via ShowLabel ("PARRY!", "WALL COMBO!").

local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local DamageNumberController = {}

type EntryKind = "HP" | "Guard" | "Label"

type DamageEntry = {
	Key: any,
	Target: Model?,
	Adornee: Instance,
	TempAttachment: Attachment?,
	Kind: EntryKind,
	TotalAmount: number,
	LastHitAt: number,
	PopEndsAt: number,
	CritFlashEndsAt: number,
	IdleTimeout: number,
	IsCrit: boolean,
	IsFinisher: boolean,
	SawStunned: boolean,
	BaseScale: number,
	Scale: number,
	Color: Color3,
	LabelText: string,
	BaseOffsetY: number,
	Fading: boolean,
	FadeStartedAt: number,
	FloatOffsetStuds: number,
	Alpha: number,
	Billboard: BillboardGui?,
	TextLabel: TextLabel?,
	Stroke: UIStroke?,
	UIScale: UIScale?,
}

local COLOR_NORMAL = Color3.fromRGB(255, 255, 255) -- #FFFFFF
local COLOR_FINISHER = Color3.fromRGB(255, 145, 65) -- #FF9141
local COLOR_CRIT = Color3.fromRGB(245, 158, 11) -- #F59E0B
local COLOR_GUARD = Color3.fromRGB(56, 189, 248) -- #38BDF8
local COLOR_STROKE = Color3.fromRGB(10, 10, 14)

local POP_DURATION = 0.10
local CRIT_FLASH_DURATION = 0.35
local HP_IDLE_TIMEOUT = 1.35
local GUARD_IDLE_TIMEOUT = 0.95
local LABEL_IDLE_TIMEOUT = 0.70
local FADE_DURATION = 0.35
local FADE_RISE_STUDS = 1.5
local NEUTRAL_GRACE_AFTER_HIT = 0.20

local MAX_LABELS = 24
local MAX_TEMP_ENTRIES = 24

local initialized = false
local renderConn: RBXScriptConnection? = nil
local hpEntries: { [any]: DamageEntry } = {}
local guardEntries: { [any]: DamageEntry } = {}
local labelEntries: { DamageEntry } = {}
local tempEntryQueue: { any } = {}
local expiredHpBuffer: { any } = {}
local expiredGuardBuffer: { any } = {}

local function getGuiContainer(fallback: Instance): Instance
	local lp = Players.LocalPlayer
	if lp then
		local pg = lp:FindFirstChild("PlayerGui")
		if pg then return pg end
	end
	return fallback
end

local function createTempAttachment(pos: Vector3): Attachment
	local att = Instance.new("Attachment")
	att.Name = "DamageNumberAnchor"
	att.WorldPosition = pos
	att.Parent = Workspace.Terrain
	Debris:AddItem(att, 2.0)
	return att
end

local function resolveTargetAdornee(target: Model?): Instance?
	if not target or not target:IsA("Model") then return nil end
	local head = target:FindFirstChild("Head")
	if head and head:IsA("BasePart") then return head end
	local root = target:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then return root end
	if target.PrimaryPart then return target.PrimaryPart end
	return target:FindFirstChildWhichIsA("BasePart")
end

local function resolveAnyAdornee(targetOrPos: any): (Model?, Instance?, Attachment?)
	if typeof(targetOrPos) == "Vector3" then
		local att = createTempAttachment(targetOrPos :: Vector3)
		return nil, att, att
	elseif typeof(targetOrPos) == "Instance" then
		local inst = targetOrPos :: Instance
		if inst:IsA("Model") then
			local adornee = resolveTargetAdornee(inst)
			if adornee then return inst, adornee, nil end
		elseif inst:IsA("BasePart") or inst:IsA("Attachment") then
			return nil, inst, nil
		end
	end
	return nil, nil, nil
end

local function createVisual(entry: DamageEntry)
	local bb = Instance.new("BillboardGui")
	bb.Name = if entry.Kind == "Guard"
		then "GuardDamageBillboard"
		elseif entry.Kind == "Label" then "CombatLabelBillboard"
		else "HpDamageBillboard"
	bb.Adornee = entry.Adornee
	bb.MaxDistance = 120
	bb.AlwaysOnTop = false
	bb.LightInfluence = 0
	bb.ResetOnSpawn = false
	bb.Size = if entry.Kind == "Label" then UDim2.fromOffset(220, 56) else UDim2.fromOffset(195, 56)
	bb.StudsOffsetWorldSpace = Vector3.new(0, entry.BaseOffsetY, 0)

	local label = Instance.new("TextLabel")
	label.Name = "AmountLabel"
	label.BackgroundTransparency = 1
	label.Size = UDim2.fromScale(1, 1)
	label.Font = Enum.Font.GothamBlack
	label.TextScaled = true
	label.TextColor3 = entry.Color
	label.Text = entry.LabelText
	label.Parent = bb

	local stroke = Instance.new("UIStroke")
	stroke.Color = COLOR_STROKE
	stroke.Thickness = 2.5
	stroke.Parent = label

	local uiScale = Instance.new("UIScale")
	uiScale.Name = "PopScale"
	uiScale.Scale = entry.Scale
	uiScale.Parent = label

	bb.Parent = getGuiContainer(entry.Adornee)
	entry.Billboard = bb
	entry.TextLabel = label
	entry.Stroke = stroke
	entry.UIScale = uiScale
end

local function updateVisual(entry: DamageEntry)
	local bb = entry.Billboard
	if not bb or not bb.Parent then return end
	bb.StudsOffsetWorldSpace = Vector3.new(0, entry.BaseOffsetY + entry.FloatOffsetStuds, 0)

	local label = entry.TextLabel
	if label then
		label.Text = entry.LabelText
		label.TextColor3 = entry.Color
		label.TextTransparency = 1 - entry.Alpha
	end
	local stroke = entry.Stroke
	if stroke then stroke.Transparency = 1 - entry.Alpha end
	local uiScale = entry.UIScale
	if uiScale then uiScale.Scale = entry.Scale end
end

local function destroyVisual(entry: DamageEntry)
	if entry.Billboard then
		entry.Billboard:Destroy()
		entry.Billboard = nil
	end
	entry.TextLabel = nil
	entry.Stroke = nil
	entry.UIScale = nil
	if entry.TempAttachment and entry.TempAttachment.Parent then entry.TempAttachment:Destroy() end
	entry.TempAttachment = nil
end

local function formatHpAppearance(entry: DamageEntry, now: number): (string, Color3, number)
	if now < entry.CritFlashEndsAt then
		return `CRIT! {entry.TotalAmount}`, COLOR_CRIT, 1.25
	elseif entry.IsFinisher then
		return tostring(entry.TotalAmount), COLOR_FINISHER, 1.25
	end
	return tostring(entry.TotalAmount), COLOR_NORMAL, 1.0
end

local function isTargetNeutral(entry: DamageEntry): boolean
	local target = entry.Target
	if not target or not target:IsA("Model") then return false end

	local stunnedAttr = target:GetAttribute("CombatStunned")
	if stunnedAttr == true then
		entry.SawStunned = true
		return false
	end

	local isBlocking = target:GetAttribute("CombatBlocking") == true
	local hum = target:FindFirstChildOfClass("Humanoid")
	local isMoving = if hum then hum.MoveDirection.Magnitude > 0.05 else false
	local recoveredFromStun = entry.SawStunned and stunnedAttr == false

	return isBlocking or isMoving or recoveredFromStun
end

local function stepEntry(entry: DamageEntry, now: number, checkNeutral: boolean): boolean
	local adorneeLost = not entry.Adornee.Parent or not entry.Adornee:IsDescendantOf(Workspace)
	local targetLost = entry.Target ~= nil and entry.Target.Parent == nil

	if not entry.Fading then
		if entry.Kind == "HP" then
			local labelText, color, baseScale = formatHpAppearance(entry, now)
			entry.LabelText = labelText
			entry.Color = color
			entry.BaseScale = baseScale
		end

		if now < entry.PopEndsAt then
			local popProgress = math.clamp(1 - ((entry.PopEndsAt - now) / POP_DURATION), 0, 1)
			entry.Scale = entry.BaseScale * (1.30 - 0.30 * popProgress)
		else
			entry.Scale = entry.BaseScale
		end

		local timedOut = (now - entry.LastHitAt) >= entry.IdleTimeout
		local returnedNeutral = checkNeutral
			and (now - entry.LastHitAt) >= NEUTRAL_GRACE_AFTER_HIT
			and isTargetNeutral(entry)

		if timedOut or returnedNeutral or targetLost or adorneeLost then
			entry.Fading = true
			entry.FadeStartedAt = now
		end
		updateVisual(entry)
	else
		local fadeProgress = math.clamp((now - entry.FadeStartedAt) / FADE_DURATION, 0, 1)
		entry.FloatOffsetStuds = fadeProgress * FADE_RISE_STUDS
		entry.Alpha = 1 - fadeProgress
		updateVisual(entry)
		if fadeProgress >= 1 or adorneeLost then return true end
	end

	return false
end

function DamageNumberController.UpdateFrame(_dt: number)
	local now = os.clock()

	table.clear(expiredHpBuffer)
	for key, entry in pairs(hpEntries) do
		if stepEntry(entry, now, true) then table.insert(expiredHpBuffer, key) end
	end
	for _, key in ipairs(expiredHpBuffer) do
		local entry = hpEntries[key]
		if entry then
			destroyVisual(entry)
			hpEntries[key] = nil
		end
	end

	table.clear(expiredGuardBuffer)
	for key, entry in pairs(guardEntries) do
		if stepEntry(entry, now, false) then table.insert(expiredGuardBuffer, key) end
	end
	for _, key in ipairs(expiredGuardBuffer) do
		local entry = guardEntries[key]
		if entry then
			destroyVisual(entry)
			guardEntries[key] = nil
		end
	end

	local idx = 1
	while idx <= #labelEntries do
		local entry = labelEntries[idx]
		if stepEntry(entry, now, false) then
			destroyVisual(entry)
			table.remove(labelEntries, idx)
		else
			idx += 1
		end
	end
end

function DamageNumberController.Init()
	if initialized then return end
	initialized = true

	if RunService:IsClient() then
		renderConn = RunService.RenderStepped:Connect(function(dt: number)
			DamageNumberController.UpdateFrame(dt)
		end)
	end
end

function DamageNumberController.ShowHit(
	target: Model?,
	pos: Vector3?,
	damage: number,
	isCrit: boolean?,
	isFinisher: boolean?,
	isGuardBreak: boolean?
)
	if not initialized then DamageNumberController.Init() end

	local hasDamage = type(damage) == "number" and damage > 0
	if isGuardBreak ~= true and not hasDamage then return end

	local adornee: Instance? = resolveTargetAdornee(target)
	local tempAtt: Attachment? = nil
	if not adornee then
		if pos then
			tempAtt = createTempAttachment(pos)
			adornee = tempAtt
		else
			return
		end
	end

	local now = os.clock()
	local entryKey: any = target or adornee
	if tempAtt and not target then
		table.insert(tempEntryQueue, entryKey)
		while #tempEntryQueue > MAX_TEMP_ENTRIES do
			local oldKey = table.remove(tempEntryQueue, 1)
			if oldKey then
				local oldHp = hpEntries[oldKey]
				if oldHp then
					destroyVisual(oldHp)
					hpEntries[oldKey] = nil
				end
				local oldGuard = guardEntries[oldKey]
				if oldGuard then
					destroyVisual(oldGuard)
					guardEntries[oldKey] = nil
				end
			end
		end
	end

	if isGuardBreak == true then
		local existingGuard = guardEntries[entryKey]
		if existingGuard and existingGuard.Fading then
			destroyVisual(existingGuard)
			guardEntries[entryKey] = nil
			existingGuard = nil
		end

		if not existingGuard then
			local guardEntry: DamageEntry = {
				Key = entryKey,
				Target = target,
				Adornee = adornee :: Instance,
				TempAttachment = if not hasDamage then tempAtt else nil,
				Kind = "Guard",
				TotalAmount = 0,
				LastHitAt = now,
				PopEndsAt = now + POP_DURATION,
				CritFlashEndsAt = 0,
				IdleTimeout = GUARD_IDLE_TIMEOUT,
				IsCrit = false,
				IsFinisher = false,
				SawStunned = false,
				BaseScale = 1.25,
				Scale = 1.25 * 1.30,
				Color = COLOR_GUARD,
				LabelText = "GUARD BREAK!",
				BaseOffsetY = 3.3,
				Fading = false,
				FadeStartedAt = 0,
				FloatOffsetStuds = 0,
				Alpha = 1,
				Billboard = nil,
				TextLabel = nil,
				Stroke = nil,
				UIScale = nil,
			}
			createVisual(guardEntry)
			guardEntries[entryKey] = guardEntry
			updateVisual(guardEntry)
		else
			existingGuard.LastHitAt = now
			existingGuard.PopEndsAt = now + POP_DURATION
			existingGuard.BaseScale = 1.25
			existingGuard.Scale = 1.25 * 1.30
			existingGuard.Color = COLOR_GUARD
			existingGuard.LabelText = "GUARD BREAK!"
			updateVisual(existingGuard)
		end

		if not hasDamage then return end
	end

	if not hasDamage then return end

	local dmgRounded = math.max(1, math.floor(damage + 0.5))
	local existing = hpEntries[entryKey]
	if existing and existing.Fading then
		destroyVisual(existing)
		hpEntries[entryKey] = nil
		existing = nil
	end

	if not existing then
		local entry: DamageEntry = {
			Key = entryKey,
			Target = target,
			Adornee = adornee :: Instance,
			TempAttachment = tempAtt,
			Kind = "HP",
			TotalAmount = dmgRounded,
			LastHitAt = now,
			PopEndsAt = now + POP_DURATION,
			CritFlashEndsAt = if isCrit == true then now + CRIT_FLASH_DURATION else 0,
			IdleTimeout = HP_IDLE_TIMEOUT,
			IsCrit = isCrit == true,
			IsFinisher = isFinisher == true,
			SawStunned = target ~= nil and target:GetAttribute("CombatStunned") == true,
			BaseScale = 1.0,
			Scale = 1.30,
			Color = COLOR_NORMAL,
			LabelText = tostring(dmgRounded),
			BaseOffsetY = 2.2,
			Fading = false,
			FadeStartedAt = 0,
			FloatOffsetStuds = 0,
			Alpha = 1,
			Billboard = nil,
			TextLabel = nil,
			Stroke = nil,
			UIScale = nil,
		}
		local labelText, color, baseScale = formatHpAppearance(entry, now)
		entry.LabelText = labelText
		entry.Color = color
		entry.BaseScale = baseScale
		entry.Scale = baseScale * 1.30
		createVisual(entry)
		hpEntries[entryKey] = entry
		updateVisual(entry)
	else
		existing.TotalAmount += dmgRounded
		existing.LastHitAt = now
		existing.PopEndsAt = now + POP_DURATION
		if isFinisher == true then existing.IsFinisher = true end
		if isCrit == true then
			existing.IsCrit = true
			existing.CritFlashEndsAt = now + CRIT_FLASH_DURATION
		end
		if target and target:GetAttribute("CombatStunned") == true then existing.SawStunned = true end
		local labelText, color, baseScale = formatHpAppearance(existing, now)
		existing.LabelText = labelText
		existing.Color = color
		existing.BaseScale = baseScale
		existing.Scale = baseScale * 1.30
		updateVisual(existing)
	end
end

function DamageNumberController.ShowLabel(targetOrPos: any, text: string, color: Color3)
	if not initialized then DamageNumberController.Init() end
	if type(text) ~= "string" or text == "" then return end

	local targetModel, adornee, tempAtt = resolveAnyAdornee(targetOrPos)
	if not adornee then return end

	local now = os.clock()
	local entry: DamageEntry = {
		Key = adornee,
		Target = targetModel,
		Adornee = adornee,
		TempAttachment = tempAtt,
		Kind = "Label",
		TotalAmount = 0,
		LastHitAt = now,
		PopEndsAt = now + POP_DURATION,
		CritFlashEndsAt = 0,
		IdleTimeout = LABEL_IDLE_TIMEOUT,
		IsCrit = false,
		IsFinisher = false,
		SawStunned = false,
		BaseScale = 1.20,
		Scale = 1.20 * 1.30,
		Color = color,
		LabelText = text,
		BaseOffsetY = 3.6,
		Fading = false,
		FadeStartedAt = 0,
		FloatOffsetStuds = 0,
		Alpha = 1,
		Billboard = nil,
		TextLabel = nil,
		Stroke = nil,
		UIScale = nil,
	}
	while #labelEntries >= MAX_LABELS do
		local oldest = table.remove(labelEntries, 1)
		if oldest then destroyVisual(oldest) end
	end
	createVisual(entry)
	if entry.Billboard then Debris:AddItem(entry.Billboard, 2.0) end
	table.insert(labelEntries, entry)
	updateVisual(entry)
end

function DamageNumberController.Reset()
	table.clear(tempEntryQueue)
	table.clear(expiredHpBuffer)
	table.clear(expiredGuardBuffer)
	for key, entry in pairs(hpEntries) do
		destroyVisual(entry)
		hpEntries[key] = nil
	end
	for key, entry in pairs(guardEntries) do
		destroyVisual(entry)
		guardEntries[key] = nil
	end
	for _, entry in ipairs(labelEntries) do
		destroyVisual(entry)
	end
	table.clear(labelEntries)
	if renderConn then
		renderConn:Disconnect()
		renderConn = nil
	end
	initialized = false
end

return DamageNumberController
