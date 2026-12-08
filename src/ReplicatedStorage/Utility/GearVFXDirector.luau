--!strict
-- GearVFXDirector.luau
-- Roteador O(1) por WeaponId + Slot (1 = [E], 2 = [R]) delegando aos 5 submódulos temáticos.
-- Preserva todos os attachments reais (MuzzlePoint, StaffTip, BladeTip, ShieldFace) e zero vazamentos.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local WeaponsData = require(Config:WaitForChild("WeaponsData"))

local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXHelper = require(Utility:WaitForChild("VFXHelper"))
local VFXPrimitives = require(Utility:WaitForChild("VFXPrimitives"))
local CombatVFXBridge = require(Utility:WaitForChild("CombatFeel"):WaitForChild("CombatVFXBridge"))

local GearVFXFolder = Utility:WaitForChild("GearVFX")
local SwordsVFX = require(GearVFXFolder:WaitForChild("SwordsVFX"))
local HeavyAndShieldVFX = require(GearVFXFolder:WaitForChild("HeavyAndShieldVFX"))
local DaggersAndCoilsVFX = require(GearVFXFolder:WaitForChild("DaggersAndCoilsVFX"))
local RangedAndStaffsVFX = require(GearVFXFolder:WaitForChild("RangedAndStaffsVFX"))
local PotionsVFX = require(GearVFXFolder:WaitForChild("PotionsVFX"))

local GearVFXDirector = {}

export type GearVFXHandler = {
	PlayAttack: (
		char: Model,
		root: BasePart,
		kind: string,
		step: number,
		variant: string?,
		rangeVal: number,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlaySkill1: (
		char: Model,
		root: BasePart,
		rangeVal: number,
		startPos: Vector3,
		targetPos: Vector3?,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlaySkill2: (
		char: Model,
		root: BasePart,
		rangeVal: number,
		startPos: Vector3,
		targetPos: Vector3?,
		accent: Color3,
		secondary: Color3
	) -> (),
	PlayHit: ((
		target: Model?,
		pos: Vector3,
		isFinisher: boolean,
		variant: string?,
		attacker: Model?,
		accent: Color3,
		secondary: Color3
	) -> ())?,
}

local HANDLERS: { [string]: GearVFXHandler } = {}
local vfxGroups: { { [string]: any } } =
	{ SwordsVFX, HeavyAndShieldVFX, DaggersAndCoilsVFX, RangedAndStaffsVFX, PotionsVFX }
for _, group in ipairs(vfxGroups) do
	for id, handler in pairs(group) do
		HANDLERS[id] = handler :: GearVFXHandler
	end
end

function GearVFXDirector.GetWeaponOrigin(char: Model, preferredAtt: string, useOffhand: boolean?): Vector3
	return VFXPrimitives.GetWeaponOrigin(char, preferredAtt, useOffhand)
end

function GearVFXDirector.TriggerImpactFrame(
	rarityTint: Color3?,
	doubleInvert: boolean?,
	showSpeedlines: boolean?,
	sourceChar: Model?
)
	VFXPrimitives.TriggerAnimeImpactFrame(rarityTint, doubleInvert, showSpeedlines, sourceChar)
end

function GearVFXDirector.AttachPassiveGearAura(char: Model?, weaponId: string?)
	VFXPrimitives.AttachPassiveGearAura(char, weaponId)
end

function GearVFXDirector.ClearPassiveGearAura(char: Model?)
	VFXPrimitives.ClearPassiveGearAura(char)
end

function GearVFXDirector.PlayAttackVFX(
	char: Model,
	weaponId: string?,
	kind: string,
	step: number,
	variant: string?,
	rangeVal: number?
)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end

	local weapon = if weaponId then WeaponsData.GetById(weaponId) else nil
	local accent = if weapon then weapon.AccentColor else Color3.fromRGB(220, 235, 255)
	local secondary = if weapon then weapon.SecondaryColor else Color3.new(1, 1, 1)
	local rVal = rangeVal or (if weapon then weapon.Range else 8)

	local handler = if weaponId then HANDLERS[weaponId] else nil
	if handler then
		handler.PlayAttack(char, root, kind, step, variant, rVal, accent, secondary)
	else
		VFXPrimitives.SpawnAnimeSlash({
			CenterCF = root.CFrame
				* CFrame.new(0, 0.25, -2.5)
				* CFrame.Angles(0, 0, math.rad(if step % 2 == 1 then -24 else 24)),
			Radius = 3.2,
			Width = 1.45,
			Accent = accent,
			Secondary = secondary,
			Duration = 0.20,
		})
	end
	CombatVFXBridge.PlayAttack(char, weaponId, kind, step, variant, rVal)
end

-- Roteador O(1) por WeaponId + Slot (1 = [E], 2 = [R])
function GearVFXDirector.PlaySkillVFX(
	char: Model,
	weaponId: string?,
	slotOrKind: any,
	skillKindOrRange: any,
	rangeOrTarget: any,
	startPosArg: Vector3?,
	targetPosArg: Vector3?
)
	local root = char:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then return end

	local slot: number = 1
	local rangeVal: number = 14
	local startPos: Vector3 = root.Position
	local targetPos: Vector3? = nil

	if type(slotOrKind) == "number" then
		slot = slotOrKind
		rangeVal = if type(rangeOrTarget) == "number" then rangeOrTarget else 14
		startPos = startPosArg or root.Position
		targetPos = targetPosArg
	else
		-- Compatibilidade com chamadas legadas (char, weaponId, skillKind, rangeVal, targetPos)
		local weaponCheck = if weaponId then WeaponsData.GetById(weaponId) else nil
		if weaponCheck and weaponCheck.Skill2 and weaponCheck.Skill2.Kind == tostring(slotOrKind) then
			slot = 2
		else
			slot = 1
		end
		rangeVal = if type(skillKindOrRange) == "number" then skillKindOrRange else 14
		targetPos = if typeof(rangeOrTarget) == "Vector3" then rangeOrTarget else nil
	end

	local weapon = if weaponId then WeaponsData.GetById(weaponId) else nil
	local accent = if weapon then weapon.AccentColor else Color3.fromRGB(115, 205, 255)
	local secondary = if weapon then weapon.SecondaryColor else Color3.new(1, 1, 1)
	local rVal = math.clamp(rangeVal or (if weapon then weapon.Range else 14), 8, 95)

	local handler = if weaponId then HANDLERS[weaponId] else nil
	if handler then
		if slot == 2 then
			handler.PlaySkill2(char, root, rVal, startPos, targetPos, accent, secondary)
		else
			handler.PlaySkill1(char, root, rVal, startPos, targetPos, accent, secondary)
		end
	else
		VFXPrimitives.SpawnShockRing(root.Position, accent, 10, 0.34)
	end
	local resolvedSkillKind = if type(slotOrKind) == "number"
		then tostring(skillKindOrRange or "Nova")
		else tostring(slotOrKind or "Nova")
	CombatVFXBridge.PlaySkill(char, weaponId, slot, resolvedSkillKind, rVal, startPos, targetPos)
end

function GearVFXDirector.PlayHitVFX(
	target: Model?,
	weaponId: string?,
	pos: Vector3,
	isFinisher: boolean,
	variant: string?,
	attacker: Model?,
	isCrit: boolean?,
	critReason: string?
)
	local weapon = if weaponId then WeaponsData.GetById(weaponId) else nil
	local accent = if weapon then weapon.AccentColor else Color3.fromRGB(255, 225, 130)
	local secondary = if weapon then weapon.SecondaryColor else Color3.new(1, 1, 1)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and (target == lpChar or attacker == lpChar)

	VFXHelper.ImpactFlash(target, accent, if isFinisher or isCrit then 0.24 else 0.14)
	VFXHelper.PlayHitSpark(pos, accent)

	local handler = if weaponId then HANDLERS[weaponId] else nil
	if handler and handler.PlayHit then
		handler.PlayHit(target, pos, isFinisher, variant, attacker, accent, secondary)
	end

	if variant == "Downslam" then
		VFXPrimitives.SpawnCraterDebris(pos, 3.6, 8, 4, accent, false)
		VFXPrimitives.SpawnShockRing(pos, accent, 12, 0.36)
		if isLocalInvolved then VFXPrimitives.TriggerAnimeImpactFrame(accent, true, false) end
	elseif variant == "Uppercut" or isFinisher or isCrit then
		VFXPrimitives.SpawnShockRing(pos, accent, 10, 0.32)
		if isLocalInvolved and (isFinisher or isCrit) then
			VFXPrimitives.TriggerAnimeImpactFrame(accent, false, false)
		end
	end

	CombatVFXBridge.PlayHit(target, weaponId, pos, isFinisher, isCrit == true, critReason, variant, attacker)
end

function GearVFXDirector.PlayParryVFX(target: Model?, attacker: Model?, pos: Vector3, weaponId: string?)
	local parryColor = Color3.fromRGB(90, 245, 255)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and (target == lpChar or attacker == lpChar)
	VFXHelper.ImpactFlash(target, parryColor, 0.22)
	VFXHelper.PlayHitSpark(pos, parryColor)
	VFXPrimitives.SpawnShockRing(pos, parryColor, 11, 0.30)
	if isLocalInvolved then VFXPrimitives.TriggerAnimeImpactFrame(parryColor, false, false) end
	CombatVFXBridge.PlayParry(target, attacker, pos, weaponId)
end

function GearVFXDirector.PlayGuardBreakVFX(target: Model?, pos: Vector3, weaponId: string?, attacker: Model?)
	local lpChar = Players.LocalPlayer.Character
	local isLocalInvolved = lpChar ~= nil and (target == lpChar or attacker == lpChar)
	VFXHelper.ImpactFlash(target, Color3.fromRGB(255, 65, 80), 0.28)
	VFXHelper.PlayHitSpark(pos, Color3.fromRGB(255, 65, 80))
	VFXPrimitives.SpawnShockRing(pos, Color3.fromRGB(255, 65, 80), 12, 0.36)
	if isLocalInvolved then VFXPrimitives.TriggerAnimeImpactFrame(Color3.fromRGB(255, 75, 90), true, false) end
	CombatVFXBridge.PlayGuardBreak(target, pos, weaponId, attacker)
end

return GearVFXDirector
