--!strict
-- GachaCrateModels.luau
-- Orquestrador enxuto dos 3 baús 3D de alta qualidade (cada um com silhueta, materiais e VFX próprios):
-- • Cosmetics: Cápsula/Maleta Boutique Cyber-UGC (titânio pérola, veludo, vidro fosco, pistões cromados)
-- • Gears: Cofre Tático Blindado OG (DiamondPlate, rebites, células cilíndricas de plasma em vidro)
-- • Special: Relicário Real Imperial (mármore obsidiana, veludo esmeralda, ouro 24K, tampa abobadada)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CosmeticsCrate = require(script.Parent.Crates.CosmeticsCrate)
local GearsCrate = require(script.Parent.Crates.GearsCrate)
local SpecialCrate = require(script.Parent.Crates.SpecialCrate)

local GachaCrateModels = {}

export type CrateKind = "Cosmetics" | "Gears" | "Special"

local function getTemplatesFolder(): Folder
	local existing = ReplicatedStorage:FindFirstChild("CrateTemplates")
	if existing and existing:IsA("Folder") then return existing end
	local folder = Instance.new("Folder")
	folder.Name = "CrateTemplates"
	folder.Parent = ReplicatedStorage
	return folder
end

local function buildByKind(parent: Instance, cf: CFrame, kind: CrateKind, templateParent: Model?): Part
	if kind == "Cosmetics" then
		return CosmeticsCrate.Build(parent, cf, templateParent)
	elseif kind == "Gears" then
		return GearsCrate.Build(parent, cf, templateParent)
	else
		return SpecialCrate.Build(parent, cf, templateParent)
	end
end

function GachaCrateModels.Build(parent: Instance, cf: CFrame, kind: CrateKind): Part
	local templatesFolder = getTemplatesFolder()
	local oldTemplate = templatesFolder:FindFirstChild(kind)
	if oldTemplate then oldTemplate:Destroy() end

	local templateModel = Instance.new("Model")
	templateModel.Name = kind
	local tplBody = buildByKind(templateModel, CFrame.new(), kind, nil)
	templateModel.PrimaryPart = tplBody
	templateModel.Parent = templatesFolder

	return buildByKind(parent, cf, kind, templateModel)
end

local CRATE_PREFIXES = {
	"Crate",
	"Chest",
	"CornerArmor",
	"NeonCorner",
	"LipCap",
	"Interior",
	"LidNeonEdge",
	"UGCBadge",
	"Roblox",
	"Limited",
	"Domino",
	"Pip",
	"CatalogProp_",
}

local function isCrateChild(name: string): boolean
	for _, prefix in ipairs(CRATE_PREFIXES) do
		if string.sub(name, 1, #prefix) == prefix then return true end
	end
	return false
end

-- Garante que ReplicatedStorage.CrateTemplates exista mesmo quando o mapa já está salvo no place
function GachaCrateModels.EnsureTemplates()
	local templatesFolder = getTemplatesFolder()
	local rollZone = workspace:FindFirstChild("RollZone")
	local hub = if rollZone then rollZone:FindFirstChild("Hub") else nil
	local altar = if hub then hub:FindFirstChild("GachaAltar") else nil

	for _, kind in ipairs({ "Cosmetics", "Gears", "Special" } :: { CrateKind }) do
		if templatesFolder:FindFirstChild(kind) then continue end

		local shrine = if altar then altar:FindFirstChild(kind .. "Shrine") else nil
		local anchor = if shrine then shrine:FindFirstChild("ChestBodyAnchor") else nil

		if shrine and anchor and anchor:IsA("BasePart") then
			local tpl = Instance.new("Model")
			tpl.Name = kind
			local anchorClone: BasePart? = nil

			for _, child in ipairs(shrine:GetChildren()) do
				if isCrateChild(child.Name) then
					local copy = child:Clone()
					for _, desc in ipairs(copy:GetDescendants()) do
						if
							desc:IsA("ProximityPrompt")
							or desc:IsA("BillboardGui")
							or desc:IsA("Light")
							or desc:IsA("BaseScript")
						then
							desc:Destroy()
						end
					end
					if child == anchor and copy:IsA("BasePart") then anchorClone = copy end
					copy.Parent = tpl
				end
			end

			if anchorClone then
				tpl.PrimaryPart = anchorClone
				tpl:PivotTo(CFrame.new(0, 0, 0))
			end
			tpl.Parent = templatesFolder
		else
			local tpl = Instance.new("Model")
			tpl.Name = kind
			local tplBody = buildByKind(tpl, CFrame.new(), kind, tpl)
			tpl.PrimaryPart = tplBody
			tpl.Parent = templatesFolder
		end
	end
end

return GachaCrateModels
