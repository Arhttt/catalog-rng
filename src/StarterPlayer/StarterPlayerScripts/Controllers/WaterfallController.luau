--!strict
-- WaterfallController.luau
-- Cachoeira voxel do MapV2 no Cliente (visual puro, zero lógica de gameplay):
-- • Lâmina (WF_Sheet) em camadas: textura base + ondulação + filetes, cada uma numa velocidade
--   e com balanço lateral próprio, para a água não deslizar como uma cortina rígida.
-- • Pool de blocos voxel locais descendo os 6 segmentos, cada bloco com velocidade própria.
-- • LOD: só anima perto da câmera; orçamento reduzido e 30 Hz em mobile/low-end.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local WaterfallConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WaterfallConfig"))
local VFXPrimitives = require(ReplicatedStorage:WaitForChild("Utility"):WaitForChild("VFXPrimitives"))

type Segment = WaterfallConfig.Segment

type Block = {
	Part: BasePart,
	Seg: Segment,
	Col: number,
	S0: number,
	Depth: number,
	Mul: number,
}

type Layer = {
	Tex: Texture,
	Speed: number,
	Sign: number,
	SwayAmp: number,
	SwayFreq: number,
	Phase: number,
}

local WaterfallController = {}

local HIDDEN_CF = CFrame.new(0, -10000, 0)
local RIGHT = Vector3.new(1, 0, 0)

local started = false
local blocks: { Block } = {}
local layers: { Layer } = {}
local partsList: { BasePart } = {}
local cfList: { CFrame } = {}

local function findFolder(): Instance?
	local node: Instance = workspace
	for _, name in ipairs(WaterfallConfig.FolderPath) do
		local child = node:WaitForChild(name, 60)
		if not child then return nil end
		node = child
	end
	return node
end

local function blockCFrame(b: Block, t: number): CFrame
	local seg = b.Seg
	local s = (b.S0 + t * WaterfallConfig.Speed * seg.SpeedMul * b.Mul) % seg.Length
	if seg.SpreadEvery > 0 then
		local extra = math.min(seg.SpreadMax, math.floor(s / seg.SpreadEvery))
		if b.Col < -extra or b.Col >= seg.Cols + extra then return HIDDEN_CF end
	end
	local out = seg.BaseOut + seg.Slope * s + b.Depth * 0.5
	local pos = seg.Origin + RIGHT * (b.Col + 0.5) + seg.V * s + seg.N * out
	return CFrame.new(pos)
end

local function buildBlocks(container: Instance, budget: number)
	local rng = Random.new(61)
	local weights, total = {}, 0
	for i, seg in ipairs(WaterfallConfig.Segments) do
		weights[i] = (seg.Cols + seg.SpreadMax * 2) * seg.Length * seg.Density
		total += weights[i]
	end
	local colors = WaterfallConfig.BlockColors
	for i, seg in ipairs(WaterfallConfig.Segments) do
		local count = math.max(1, math.floor(budget * weights[i] / total + 0.5))
		for _ = 1, count do
			local depth = if seg.Depth >= 1 and rng:NextNumber() < 0.35 then 2 * seg.Depth else seg.Depth
			local part = Instance.new("Part")
			part.Name = "WF_Voxel"
			part.Anchored = true
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			part.CastShadow = false
			part.Material = Enum.Material.SmoothPlastic
			part.Color = colors[rng:NextInteger(1, #colors)]
			local thick = Vector3.new(math.abs(seg.N.X), math.abs(seg.N.Y), math.abs(seg.N.Z)) * depth
			local flat = (Vector3.one - Vector3.new(math.abs(seg.N.X), math.abs(seg.N.Y), math.abs(seg.N.Z))) * 0.9
			part.Size = thick + flat
			part.CFrame = HIDDEN_CF
			part.Parent = container
			local b: Block = {
				Part = part,
				Seg = seg,
				Col = rng:NextInteger(-seg.SpreadMax, seg.Cols + seg.SpreadMax - 1),
				S0 = rng:NextNumber(0, seg.Length),
				Depth = depth,
				Mul = rng:NextNumber(WaterfallConfig.BlockSpeedMin, WaterfallConfig.BlockSpeedMax),
			}
			table.insert(blocks, b)
			table.insert(partsList, part)
		end
	end
end

-- Usa a Texture do place como camada base e cria as demais localmente na mesma face.
local function buildLayers(sheet: Instance, lowEnd: boolean)
	local bases: { Texture } = {}
	for _, d in ipairs(sheet:GetChildren()) do
		if d:IsA("Texture") then table.insert(bases, d) end
	end
	-- Laterais sem Texture no place: cria a base local copiando a imagem da primeira face.
	local template = bases[1]
	if template then
		for _, face in ipairs(WaterfallConfig.SideFaces) do
			local side = Instance.new("Texture")
			side.Name = "WF_Flow_" .. face.Name
			side.Face = face
			side.Texture = template.Texture
			side:SetAttribute("FlowSign", WaterfallConfig.SideFlowSign)
			side.Parent = sheet
			table.insert(bases, side)
		end
	end
	local rng = Random.new(17)
	for _, base in ipairs(bases) do
		local faceSpeed = WaterfallConfig.FaceSpeed[base.Face.Name]
			or (base:GetAttribute("FlowSpeed") :: number?)
			or WaterfallConfig.Speed
		local sign = (base:GetAttribute("FlowSign") :: number?) or 1
		for i, cfg in ipairs(WaterfallConfig.TextureLayers) do
			if lowEnd and not cfg.LowEnd then continue end
			local tex = base
			if i > 1 then
				tex = Instance.new("Texture")
				tex.Name = base.Name .. "_" .. cfg.Name
				tex.Face = base.Face
				tex.Texture = cfg.Image or base.Texture
				tex.ZIndex = base.ZIndex + i - 1
				tex.Parent = sheet
			end
			tex.StudsPerTileU = cfg.Tile.X
			tex.StudsPerTileV = cfg.Tile.Y
			tex.Transparency = cfg.Transparency
			tex.Color3 = cfg.Color
			table.insert(layers, {
				Tex = tex,
				Speed = faceSpeed * cfg.Speed,
				Sign = sign,
				SwayAmp = cfg.SwayAmp,
				SwayFreq = cfg.SwayFreq,
				Phase = rng:NextNumber(0, math.pi * 2),
			})
		end
	end
end

local function setup(folder: Instance)
	local lowEnd = VFXPrimitives.IsLowEndVFXBudget()
	local sheet = folder:WaitForChild(WaterfallConfig.SheetName, 30)
	if sheet then buildLayers(sheet, lowEnd) end
	if lowEnd then
		for _, d in ipairs(folder:GetDescendants()) do
			if d:IsA("ParticleEmitter") then
				d.Rate *= 0.5
			end
		end
	end

	local container = Instance.new("Folder")
	container.Name = "WF_VoxelBlocks_Local"
	buildBlocks(container, if lowEnd then WaterfallConfig.LowEndBlockBudget else WaterfallConfig.BlockBudget)
	container.Parent = folder

	local center = if sheet and sheet:IsA("BasePart") then sheet.Position else WaterfallConfig.Segments[1].Origin
	local step = if lowEnd then WaterfallConfig.LowEndStep else 0
	local acc, elapsed, active = 0, 0, true

	RunService.RenderStepped:Connect(function(dt: number)
		-- Tempo contínuo (sem wrap): cada segmento faz o próprio módulo, evitando saltos no fim do loop.
		elapsed += dt
		acc += dt
		if acc < step then return end
		acc = 0

		local cam = workspace.CurrentCamera
		local near = cam ~= nil and (cam.CFrame.Position - center).Magnitude < WaterfallConfig.ActiveDistance
		if near ~= active then
			active = near
			container.Parent = if near then folder else nil
		end
		if not active then return end

		local t = elapsed
		for _, l in ipairs(layers) do
			local tex = l.Tex
			tex.OffsetStudsV = (l.Sign * t * l.Speed) % tex.StudsPerTileV
			if l.SwayAmp > 0 then tex.OffsetStudsU = l.SwayAmp * math.sin(t * l.SwayFreq * math.pi * 2 + l.Phase) end
		end
		for i, b in ipairs(blocks) do
			cfList[i] = blockCFrame(b, t)
		end
		workspace:BulkMoveTo(partsList, cfList, Enum.BulkMoveMode.FireCFrameChanged)
	end)
end

function WaterfallController.Init()
	if started then return end
	started = true
	task.spawn(function()
		local folder = findFolder()
		if folder then setup(folder) end
	end)
end

return WaterfallController
