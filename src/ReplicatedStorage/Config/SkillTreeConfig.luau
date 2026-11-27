--!strict
-- SkillTreeConfig.luau
-- Configuração compartilhada da Árvore de Habilidades (Velocidade de Giro, Sorte Permanente e Multi-Giro).
-- Usada por Servidor (RollService / ProfileDataService) e Cliente (SkillTreeView / MiniHUDBuilder / RollView).

export type SkillBranchId = "RollSpeed" | "Luck" | "MultiRoll"

export type SkillTier = {
	Level: number,
	Name: string,
	Description: string,
	Cost: number,
	StatLabel: string,
	SpinDuration: number?,
	Cooldown: number?,
	AutoCloseDelay: number?,
	AutoGap: number?,
	LuckBonus: number?,
	RollCount: number?,
}

export type SkillBranchDef = {
	Id: SkillBranchId,
	DisplayName: string,
	Subtitle: string,
	Color: Color3,
	BaseStatLabel: string,
	GamePassOnly: boolean?,
	GamePassName: string?,
	GamePassId: number?,
	Tiers: { SkillTier },
}

export type SkillTreeState = {
	RollSpeed: number,
	Luck: number,
	MultiRoll: number,
}

local SkillTreeConfig = {}

local BASE_SPIN_DURATION = 3.25
local BASE_COOLDOWN = 0.4
local BASE_AUTO_CLOSE = 1.1
local BASE_AUTO_GAP = 0.45

SkillTreeConfig.Branches = {
	{
		Id = "RollSpeed",
		DisplayName = "Velocidade de Giro",
		Subtitle = "Acelera a roleta e reduz o tempo entre giros",
		Color = Color3.fromRGB(70, 210, 255),
		BaseStatLabel = "3.25s",
		GamePassOnly = false, -- Defina GamePassOnly = true e GamePassId > 0 quando publicar a Gamepass
		GamePassName = "Fast Roll",
		GamePassId = 0,
		Tiers = {
			{
				Level = 1,
				Name = "Giros Ágeis",
				Description = "Spin em 2.65s • Auto Roll mais ágil",
				Cost = 3,
				StatLabel = "2.65s",
				SpinDuration = 2.65,
				Cooldown = 0.32,
				AutoCloseDelay = 0.90,
				AutoGap = 0.35,
			},
			{
				Level = 2,
				Name = "Roleta Turbo",
				Description = "Spin em 2.10s • Cooldown 0.25s",
				Cost = 8,
				StatLabel = "2.10s",
				SpinDuration = 2.10,
				Cooldown = 0.25,
				AutoCloseDelay = 0.72,
				AutoGap = 0.26,
			},
			{
				Level = 3,
				Name = "Pulso Supersônico",
				Description = "Spin em 1.60s • Cooldown 0.19s",
				Cost = 18,
				StatLabel = "1.60s",
				SpinDuration = 1.60,
				Cooldown = 0.19,
				AutoCloseDelay = 0.56,
				AutoGap = 0.18,
			},
			{
				Level = 4,
				Name = "Dobra Temporal",
				Description = "Spin em 1.15s • Cooldown 0.14s",
				Cost = 36,
				StatLabel = "1.15s",
				SpinDuration = 1.15,
				Cooldown = 0.14,
				AutoCloseDelay = 0.42,
				AutoGap = 0.12,
			},
			{
				Level = 5,
				Name = "Velocidade da Luz",
				Description = "Spin ultra-rápido em 0.75s",
				Cost = 75,
				StatLabel = "0.75s",
				SpinDuration = 0.75,
				Cooldown = 0.10,
				AutoCloseDelay = 0.30,
				AutoGap = 0.08,
			},
		},
	},
	{
		Id = "Luck",
		DisplayName = "Sorte Permanente",
		Subtitle = "Bônus fixo somado à sua sorte e multiplicado por poções",
		Color = Color3.fromRGB(95, 240, 130),
		BaseStatLabel = "+0.0x",
		Tiers = {
			{
				Level = 1,
				Name = "Trevo Inicial",
				Description = "+0.5x Sorte base permanente",
				Cost = 4,
				StatLabel = "+0.5x",
				LuckBonus = 0.5,
			},
			{
				Level = 2,
				Name = "Aura da Fortuna",
				Description = "+1.2x Sorte base permanente",
				Cost = 10,
				StatLabel = "+1.2x",
				LuckBonus = 1.2,
			},
			{
				Level = 3,
				Name = "Estrela Guia",
				Description = "+2.5x Sorte base permanente",
				Cost = 24,
				StatLabel = "+2.5x",
				LuckBonus = 2.5,
			},
			{
				Level = 4,
				Name = "Destino Dourado",
				Description = "+4.5x Sorte base permanente",
				Cost = 50,
				StatLabel = "+4.5x",
				LuckBonus = 4.5,
			},
			{
				Level = 5,
				Name = "Bênção Absoluta",
				Description = "+8.0x Sorte base permanente",
				Cost = 100,
				StatLabel = "+8.0x",
				LuckBonus = 8.0,
			},
		},
	},
	{
		Id = "MultiRoll",
		DisplayName = "Quantidade de Giros",
		Subtitle = "Abre múltiplos itens ao mesmo tempo por rodada",
		Color = Color3.fromRGB(255, 195, 60),
		BaseStatLabel = "1x Giro",
		GamePassOnly = false, -- Defina GamePassOnly = true e GamePassId > 0 quando publicar a Gamepass
		GamePassName = "2x Giros",
		GamePassId = 0,
		Tiers = {
			{
				Level = 1,
				Name = "Giro Duplo",
				Description = "Sortea 2 itens simultâneos",
				Cost = 12,
				StatLabel = "2x Giros",
				RollCount = 2,
			},
			{
				Level = 2,
				Name = "Giro Triplo",
				Description = "Sortea 3 itens simultâneos",
				Cost = 32,
				StatLabel = "3x Giros",
				RollCount = 3,
			},
			{
				Level = 3,
				Name = "Giro Quádruplo",
				Description = "Sortea 4 itens simultâneos",
				Cost = 75,
				StatLabel = "4x Giros",
				RollCount = 4,
			},
			{
				Level = 4,
				Name = "Giro Quíntuplo",
				Description = "Sortea 5 itens simultâneos",
				Cost = 160,
				StatLabel = "5x Giros",
				RollCount = 5,
			},
		},
	},
} :: { SkillBranchDef }

SkillTreeConfig.ById = {} :: { [string]: SkillBranchDef }
for _, branch in ipairs(SkillTreeConfig.Branches) do
	SkillTreeConfig.ById[branch.Id] = branch
end

local warnedInvalidPass: { [string]: boolean } = {}

function SkillTreeConfig.RequiresGamePass(branchId: SkillBranchId): (boolean, number)
	local branch = SkillTreeConfig.ById[branchId]
	if not branch or branch.GamePassOnly ~= true then return false, 0 end
	local passId = branch.GamePassId
	if type(passId) ~= "number" or passId <= 0 or passId ~= passId then
		if not warnedInvalidPass[branchId] then
			warnedInvalidPass[branchId] = true
			warn("[SkillTreeConfig] GamePassOnly=true com GamePassId invalido para branch:", branchId)
		end
		return false, 0
	end
	return true, math.floor(passId)
end

function SkillTreeConfig.GetLevel(skills: any?, branchId: SkillBranchId): number
	local branch = SkillTreeConfig.ById[branchId]
	if not branch or type(skills) ~= "table" then return 0 end
	local raw = skills[branchId]
	if type(raw) ~= "number" or raw ~= raw then return 0 end
	return math.clamp(math.floor(raw), 0, #branch.Tiers)
end

function SkillTreeConfig.GetMaxLevel(branchId: SkillBranchId): number
	local branch = SkillTreeConfig.ById[branchId]
	return if branch then #branch.Tiers else 0
end

function SkillTreeConfig.GetNextTier(skills: any?, branchId: SkillBranchId): SkillTier?
	local branch = SkillTreeConfig.ById[branchId]
	if not branch then return nil end
	local lv = SkillTreeConfig.GetLevel(skills, branchId)
	return branch.Tiers[lv + 1]
end

function SkillTreeConfig.GetCurrentTier(skills: any?, branchId: SkillBranchId): SkillTier?
	local branch = SkillTreeConfig.ById[branchId]
	if not branch then return nil end
	local lv = SkillTreeConfig.GetLevel(skills, branchId)
	if lv <= 0 then return nil end
	return branch.Tiers[lv]
end

function SkillTreeConfig.GetSpinDuration(skills: any?): number
	local tier = SkillTreeConfig.GetCurrentTier(skills, "RollSpeed")
	return if tier and tier.SpinDuration then tier.SpinDuration else BASE_SPIN_DURATION
end

function SkillTreeConfig.GetRollCooldown(skills: any?): number
	local tier = SkillTreeConfig.GetCurrentTier(skills, "RollSpeed")
	return if tier and tier.Cooldown then tier.Cooldown else BASE_COOLDOWN
end

function SkillTreeConfig.GetAutoDelays(skills: any?): (number, number)
	local tier = SkillTreeConfig.GetCurrentTier(skills, "RollSpeed")
	if tier and tier.AutoCloseDelay and tier.AutoGap then return tier.AutoCloseDelay, tier.AutoGap end
	return BASE_AUTO_CLOSE, BASE_AUTO_GAP
end

function SkillTreeConfig.GetLuckBonus(skills: any?): number
	local tier = SkillTreeConfig.GetCurrentTier(skills, "Luck")
	return if tier and tier.LuckBonus then tier.LuckBonus else 0
end

function SkillTreeConfig.GetRollCount(skills: any?): number
	local tier = SkillTreeConfig.GetCurrentTier(skills, "MultiRoll")
	return if tier and tier.RollCount then tier.RollCount else 1
end

return SkillTreeConfig
