--!strict
-- WaterfallConfig.luau
-- Dados da cachoeira voxel do MapV2 (portados do Blender: GN_WF3_FlowingVoxels, 1 stud = 1.1 m).
-- Cada segmento é uma faixa reta: Origin = canto da coluna 0, V = direção do fluxo, N = normal para fora.

export type Segment = {
	Name: string,
	Origin: Vector3,
	V: Vector3,
	N: Vector3,
	Length: number, -- studs ao longo de V
	Cols: number, -- colunas base (1 stud cada, ao longo de +X)
	SpreadEvery: number, -- a cada N studs caídos a lâmina abre +1 coluna de cada lado (0 = nunca)
	SpreadMax: number,
	BaseOut: number, -- afastamento da superfície ao longo de N
	Slope: number, -- afastamento extra por stud percorrido
	Density: number, -- 0..1, peso relativo de blocos
	Depth: number, -- espessura máxima do bloco (studs) ao longo de N
	SpeedMul: number, -- quedas correm mais rápido que os tiers planos
}

export type TextureLayer = {
	Name: string,
	Image: string?, -- nil = reaproveita a imagem da Texture base da lâmina
	Tile: Vector2, -- StudsPerTile U/V
	Speed: number, -- multiplicador da velocidade da face
	Transparency: number,
	Color: Color3,
	SwayAmp: number, -- balanço lateral (studs) para quebrar o efeito "cortina"
	SwayFreq: number,
	LowEnd: boolean, -- mantém a camada em mobile/low-end
}

local WaterfallConfig = {}

WaterfallConfig.FolderPath = { "MapV2", "Waterfall" }
WaterfallConfig.SheetName = "WF_Sheet"

-- Velocidade base dos blocos (Blender: 0.294 m/frame @30fps); quedas usam SpeedMul.
WaterfallConfig.Speed = 8.0
WaterfallConfig.LoopSeconds = 2.0

-- Orçamento de blocos voxel (PC / mobile-low-end) e distância de LOD.
WaterfallConfig.BlockBudget = 320
WaterfallConfig.LowEndBlockBudget = 140
WaterfallConfig.ActiveDistance = 450
WaterfallConfig.LowEndStep = 1 / 30

WaterfallConfig.BlockColors = {
	Color3.fromRGB(188, 236, 255),
	Color3.fromRGB(188, 236, 255),
	Color3.fromRGB(249, 254, 255),
	Color3.fromRGB(124, 206, 254),
}

-- Velocidade base por face da lâmina (Top = tiers planos, Back = quedas verticais).
WaterfallConfig.FaceSpeed = {
	Top = 8.0,
	Back = 13.0,
	Left = 13.0,
	Right = 13.0,
} :: { [string]: number }

-- Laterais da lâmina: recebem a mesma pilha de camadas, criada no cliente, fluindo para baixo.
WaterfallConfig.SideFaces = { Enum.NormalId.Left, Enum.NormalId.Right } :: { Enum.NormalId }
WaterfallConfig.SideFlowSign = -1

-- Camadas sobrepostas em velocidades diferentes: a interferência entre elas faz a água
-- "ferver" em vez de deslizar como um bloco rígido.
local STREAKS = "rbxassetid://90840943964788"
WaterfallConfig.TextureLayers = {
	{
		Name = "Base",
		Tile = Vector2.new(8, 8),
		Speed = 1.0,
		Transparency = 0,
		Color = Color3.fromRGB(205, 232, 255),
		SwayAmp = 0,
		SwayFreq = 0,
		LowEnd = true,
	},
	{
		Name = "Ripple",
		Tile = Vector2.new(13, 13),
		Speed = 1.55,
		Transparency = 0.6,
		Color = Color3.fromRGB(255, 255, 255),
		SwayAmp = 0.6,
		SwayFreq = 0.7,
		LowEnd = false,
	},
	{
		Name = "StreakFine",
		Image = STREAKS,
		Tile = Vector2.new(6, 24),
		Speed = 2.1,
		Transparency = 0.1,
		Color = Color3.fromRGB(255, 255, 255),
		SwayAmp = 0.25,
		SwayFreq = 1.3,
		LowEnd = true,
	},
	{
		Name = "StreakWide",
		Image = STREAKS,
		Tile = Vector2.new(11, 44),
		Speed = 1.3,
		Transparency = 0.35,
		Color = Color3.fromRGB(225, 245, 255),
		SwayAmp = 0.4,
		SwayFreq = 0.5,
		LowEnd = false,
	},
} :: { TextureLayer }

-- Variação individual de velocidade dos blocos voxel (ultrapassam uns aos outros).
WaterfallConfig.BlockSpeedMin = 0.75
WaterfallConfig.BlockSpeedMax = 1.35

local DOWN = Vector3.new(0, -1, 0)
local UP = Vector3.new(0, 1, 0)
local FLOW = Vector3.new(0, 0, -1)
local OUT = Vector3.new(0, 0, -1)
local X0 = -1194.773

local function tier(name: string, y: number, z: number, length: number, density: number): Segment
	return {
		Name = name,
		Origin = Vector3.new(X0, y, z),
		V = FLOW,
		N = UP,
		Length = length,
		Cols = 32,
		SpreadEvery = 0,
		SpreadMax = 0,
		BaseOut = 0,
		Slope = 0,
		Density = density,
		Depth = 0.5,
		SpeedMul = 1,
	}
end

local function fall(name: string, y: number, z: number, length: number, baseOut: number): Segment
	return {
		Name = name,
		Origin = Vector3.new(X0, y, z),
		V = DOWN,
		N = OUT,
		Length = length,
		Cols = 32,
		SpreadEvery = 0,
		SpreadMax = 0,
		BaseOut = baseOut,
		Slope = 0,
		Density = 0.6,
		Depth = 1,
		SpeedMul = 1.6,
	}
end

local mainFall = fall("Fall_Main", 64.636, 454.318, 55.545, 2)
mainFall.Slope = 0.1
mainFall.SpreadEvery = 13
mainFall.SpreadMax = 3

-- ── Som ambiente (WaterfallAudioController) ──
-- Loops calmos gerados por assets/sfx/gen_waterfall_ambience.py (síntese própria, -1.0 dBTP, 48 kHz mono).
-- SoundId vazio = camada desligada. Âncora: ponto do segmento `Segment`
-- a `Along` (0..1 do comprimento), afastado `Out` studs ao longo da normal do segmento.
-- AudioEmitter InverseTapered: volume ~ MinDistance / distância, zerando em MaxDistance (bem baixinho:
-- só se ouve chegando perto da cachoeira).
export type AudioLayer = {
	Name: string,
	SoundId: string,
	File: string,
	Volume: number,
	MinDistance: number,
	MaxDistance: number,
	Segment: string,
	Along: number,
	Out: number,
	LowEnd: boolean, -- mantém a camada em mobile/low-end
}

WaterfallConfig.AudioLayers = {
	{
		Name = "Fall",
		SoundId = "rbxassetid://135966620644009",
		File = "assets/sfx/exported_ogg/amb_waterfall_fall_calm_loop.ogg",
		Volume = 0.22,
		MinDistance = 15,
		MaxDistance = 110,
		Segment = "Fall_Main",
		Along = 0.6,
		Out = 1,
		LowEnd = true,
	},
	{
		Name = "Pool",
		SoundId = "rbxassetid://74752460765709",
		File = "assets/sfx/exported_ogg/amb_waterfall_pool_calm_loop.ogg",
		Volume = 0.18,
		MinDistance = 8,
		MaxDistance = 70,
		Segment = "Fall_Main",
		Along = 1,
		Out = 4,
		LowEnd = false,
	},
} :: { AudioLayer }

-- Toca só com a câmera a menos desta distância do centro da queda (economiza vozes).
WaterfallConfig.AudioActiveDistance = 150
WaterfallConfig.AudioFadeSeconds = 1.5
WaterfallConfig.AudioCheckInterval = 0.5

WaterfallConfig.Segments = {
	tier("Tier_A", 84.636, 622.318, 77, 0.3),
	fall("Fall_A", 84.636, 545.318, 10, 1),
	tier("Tier_B", 74.636, 541.318, 36, 0.38),
	fall("Fall_B", 74.636, 505.318, 10, 1),
	tier("Tier_C", 64.636, 501.318, 47, 0.38),
	mainFall,
} :: { Segment }

return WaterfallConfig
