--!strict
-- JuicyUI.luau
-- Motor visual e de movimento estilo "Juicy Cartoon UI" fiel ao vídeo phox_dev:
-- - Anatomia visual: borda externa preta sólida (4px) + base 3D escura (lip) + face interna
--   com gradiente vívido(topo)->pastel(base) + borda interna clara 4px + Sunburst largo sob máscara.
-- - Movimento: _smooth (hover/press spring via spr + afundamento 3D no lip), _spin e _lean.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local spr = require(ReplicatedStorage:WaitForChild("Packages"):WaitForChild("spr"))

local JuicyUI = {}

export type JuicyPalette = {
	Top: Color3,
	Mid: Color3,
	Bot: Color3,
	Lip: Color3,
}

export type SmoothOpts = {
	HoverScale: number?,
	PressScale: number?,
	Damping: number?,
	Frequency: number?,
	OnPressSound: (() -> ())?,
}

export type ButtonLookOpts = {
	CornerRadius: number?,
	OuterStroke: number?,
	InnerStroke: number?,
	LipHeight: number?,
}

type SpinEntry = {
	Target: GuiObject,
	Speed: number,
}

type LeanEntry = {
	Button: GuiObject,
	Icon: GuiObject,
	MaxDeg: number,
	Hovered: boolean,
}

local OUTER_BLACK = Color3.fromRGB(8, 6, 12)
local RIM_WHITE = Color3.fromRGB(255, 248, 250)

local spinEntries: { SpinEntry } = {}
local leanEntries: { LeanEntry } = {}
local sharedConn: RBXScriptConnection? = nil

local function isEffectivelyVisible(gui: GuiObject): boolean
	local lp = Players.LocalPlayer
	local pg = if lp then lp:FindFirstChildOfClass("PlayerGui") else nil
	if not pg or not gui:IsDescendantOf(pg) then return false end
	local cur: Instance? = gui
	while cur and cur ~= pg do
		if cur:IsA("GuiObject") and not cur.Visible then return false end
		if cur:IsA("LayerCollector") and not cur.Enabled then return false end
		cur = cur.Parent
	end
	return true
end

local function stopSharedLoopIfEmpty()
	if #spinEntries == 0 and #leanEntries == 0 and sharedConn then
		sharedConn:Disconnect()
		sharedConn = nil
	end
end

local function ensureSharedLoop()
	if sharedConn then return end
	sharedConn = RunService.RenderStepped:Connect(function(dt: number)
		local i = 1
		while i <= #spinEntries do
			local entry = spinEntries[i]
			if not entry.Target.Parent then
				table.remove(spinEntries, i)
			else
				if isEffectivelyVisible(entry.Target) then
					entry.Target.Rotation = (entry.Target.Rotation + entry.Speed * dt) % 360
				end
				i += 1
			end
		end

		local mousePos = if not UserInputService.TouchEnabled then UserInputService:GetMouseLocation() else nil
		local j = 1
		while j <= #leanEntries do
			local entry = leanEntries[j]
			if not entry.Button.Parent or not entry.Icon.Parent then
				table.remove(leanEntries, j)
			else
				if entry.Hovered and mousePos and isEffectivelyVisible(entry.Button) then
					local absPos = entry.Button.AbsolutePosition
					local absSize = entry.Button.AbsoluteSize
					local cx = absPos.X + absSize.X * 0.5
					local halfW = math.max(12, absSize.X * 0.5)
					local norm = math.clamp((mousePos.X - cx) / halfW, -1, 1)
					local targetRot = norm * entry.MaxDeg
					entry.Icon.Rotation += (targetRot - entry.Icon.Rotation) * math.min(1, dt * 14)
				elseif math.abs(entry.Icon.Rotation) > 0.05 then
					entry.Icon.Rotation += (0 - entry.Icon.Rotation) * math.min(1, dt * 12)
				else
					entry.Icon.Rotation = 0
				end
				j += 1
			end
		end

		stopSharedLoopIfEmpty()
	end)
end

-- Efeito _smooth: cresce suave no hover, dá squish + afunda face 3D ao clicar (spr)
function JuicyUI.AttachSmooth(button: GuiObject, opts: SmoothOpts?): UIScale
	local existing = button:FindFirstChild("JuicyScale")
	local uiScale: UIScale
	if existing and existing:IsA("UIScale") then
		uiScale = existing
	else
		local s = Instance.new("UIScale")
		s.Name = "JuicyScale"
		s.Scale = 1
		s.Parent = button
		uiScale = s
	end

	local hoverScale = (opts and opts.HoverScale) or 1.08
	local pressScale = (opts and opts.PressScale) or 0.91
	local damping = (opts and opts.Damping) or 0.65
	local freq = (opts and opts.Frequency) or 22
	local isHovered = false
	local isPressed = false

	local function findInnerFace(): Frame?
		local direct = button:FindFirstChild("InnerFace")
		if direct and direct:IsA("Frame") then return direct end
		local card = button:FindFirstChild("JuicyCard")
		if card then
			local nested = card:FindFirstChild("InnerFace")
			if nested and nested:IsA("Frame") then return nested end
		end
		return nil
	end

	local function refreshScale()
		local target = if isPressed then pressScale elseif isHovered then hoverScale else 1
		spr.target(uiScale, damping, freq, { Scale = target })
		local face = findInnerFace()
		if face then
			spr.target(face, 0.8, 28, {
				Position = if isPressed then UDim2.fromOffset(1, 3) else UDim2.fromOffset(1, 0),
			})
		end
	end

	if not UserInputService.TouchEnabled then
		button.MouseEnter:Connect(function()
			isHovered = true
			refreshScale()
		end)
		button.MouseLeave:Connect(function()
			isHovered = false
			isPressed = false
			refreshScale()
		end)
	end

	button.InputBegan:Connect(function(input: InputObject)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			isPressed = true
			refreshScale()
			if opts and opts.OnPressSound then opts.OnPressSound() end
		end
	end)

	button.InputEnded:Connect(function(input: InputObject)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or input.UserInputType == Enum.UserInputType.Touch
		then
			isPressed = false
			refreshScale()
		end
	end)

	return uiScale
end

-- Efeito _spin: rotação contínua do Sunburst enquanto visível
function JuicyUI.AttachSpin(target: GuiObject, speedDegPerSec: number?)
	for _, e in ipairs(spinEntries) do
		if e.Target == target then return end
	end
	table.insert(spinEntries, {
		Target = target,
		Speed = speedDegPerSec or 20,
	})
	ensureSharedLoop()
end

-- Efeito _lean: ícone central inclina na direção do cursor durante o hover
function JuicyUI.AttachLean(button: GuiObject, iconTarget: GuiObject, maxDeg: number?)
	if UserInputService.TouchEnabled then return end
	for _, e in ipairs(leanEntries) do
		if e.Button == button and e.Icon == iconTarget then return end
	end
	local entry: LeanEntry = {
		Button = button,
		Icon = iconTarget,
		MaxDeg = maxDeg or 14,
		Hovered = false,
	}
	table.insert(leanEntries, entry)
	button.MouseEnter:Connect(function()
		entry.Hovered = true
	end)
	button.MouseLeave:Connect(function()
		entry.Hovered = false
	end)
	ensureSharedLoop()
end

-- Sunburst radial largo (PNG oficial 10-raios suaves sob ClipsDescendants)
function JuicyUI.CreateSunburstBackdrop(
	parent: Instance,
	sunburstAssetId: string?,
	tintColor: Color3?,
	opacity: number?
): GuiObject
	local tint = tintColor or Color3.new(1, 1, 1)
	local alpha = 1 - (opacity or 0.34)
	local asset = if sunburstAssetId and #sunburstAssetId > 0 then sunburstAssetId else "rbxassetid://122354674820472"

	local img = Instance.new("ImageLabel")
	img.Name = "Sunburst_spin"
	img.Size = UDim2.fromScale(1.65, 1.65)
	img.Position = UDim2.fromScale(0.5, 0.5)
	img.AnchorPoint = Vector2.new(0.5, 0.5)
	img.BackgroundTransparency = 1
	img.Image = asset
	img.ImageColor3 = tint
	img.ImageTransparency = alpha
	img.ZIndex = 1
	img.Parent = parent
	return img
end

-- Aplica exatamente a anatomia do vídeo phox_dev:
-- Container externo = base 3D escura (Lip) + borda externa preta sólida (4px)
-- InnerFace = gradiente vívido(topo)->pastel(base) + borda interna clara (4px) sob ClipsDescendants
-- Retorna (InnerFace, OuterStroke) para acoplar Sunburst/conteúdo dentro de InnerFace
function JuicyUI.ApplyJuicyButtonLook(
	container: GuiObject,
	palette: JuicyPalette,
	opts: ButtonLookOpts?
): (Frame, UIStroke)
	local radius = (opts and opts.CornerRadius) or 12
	local outerThickness = (opts and opts.OuterStroke) or 3.8
	local innerThickness = (opts and opts.InnerStroke) or 3.4
	local lipH = (opts and opts.LipHeight) or 6

	container.BackgroundColor3 = palette.Lip
	container.BackgroundTransparency = 0
	container.BorderSizePixel = 0
	container.ClipsDescendants = true

	local oldCorner = container:FindFirstChildOfClass("UICorner")
	if oldCorner then oldCorner:Destroy() end
	local outerCorner = Instance.new("UICorner")
	outerCorner.CornerRadius = UDim.new(0, radius)
	outerCorner.Parent = container

	local oldOuterStroke = container:FindFirstChild("JuicyOuterStroke")
	if oldOuterStroke then oldOuterStroke:Destroy() end
	local outerStroke = Instance.new("UIStroke")
	outerStroke.Name = "JuicyOuterStroke"
	outerStroke.Color = OUTER_BLACK
	outerStroke.Thickness = outerThickness
	outerStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	outerStroke.LineJoinMode = Enum.LineJoinMode.Round
	outerStroke.Parent = container

	local oldFace = container:FindFirstChild("InnerFace")
	if oldFace then oldFace:Destroy() end

	local face = Instance.new("Frame")
	face.Name = "InnerFace"
	face.Size = UDim2.new(1, -2, 1, -(lipH + 1))
	face.Position = UDim2.fromOffset(1, 0)
	face.BackgroundColor3 = Color3.new(1, 1, 1)
	face.BackgroundTransparency = 0
	face.BorderSizePixel = 0
	face.ClipsDescendants = true
	face.ZIndex = 1

	local faceCorner = Instance.new("UICorner")
	faceCorner.CornerRadius = UDim.new(0, math.max(5, radius - 2))
	faceCorner.Parent = face

	local bgGrad = Instance.new("UIGradient")
	bgGrad.Name = "JuicyFaceGrad"
	bgGrad.Rotation = 90
	bgGrad.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, palette.Top),
		ColorSequenceKeypoint.new(0.52, palette.Mid),
		ColorSequenceKeypoint.new(1, palette.Bot),
	})
	bgGrad.Parent = face

	local innerStroke = Instance.new("UIStroke")
	innerStroke.Name = "JuicyInnerRim"
	innerStroke.Color = Color3.new(1, 1, 1)
	innerStroke.Thickness = innerThickness
	innerStroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	innerStroke.LineJoinMode = Enum.LineJoinMode.Round
	innerStroke.Parent = face

	local rimGrad = Instance.new("UIGradient")
	rimGrad.Rotation = 90
	rimGrad.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, palette.Top),
		ColorSequenceKeypoint.new(0.60, palette.Bot),
		ColorSequenceKeypoint.new(1, RIM_WHITE),
	})
	rimGrad.Parent = innerStroke

	face.Parent = container
	return face, outerStroke
end

return JuicyUI
