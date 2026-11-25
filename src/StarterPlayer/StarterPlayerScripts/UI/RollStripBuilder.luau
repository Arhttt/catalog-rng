--!strict
-- RollStripBuilder.luau
-- Constrói a faixa horizontal cinematográfica sem bordas:
-- apenas o blur/aura suave da raridade atrás de cada item, o thumbnail limpo, o nome e a raridade.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local LootPoolBuilder = require(Config:WaitForChild("LootPoolBuilder"))

local UITheme = require(script.Parent.UITheme)
local ViewportPreview = require(script.Parent.ViewportPreview)

export type StripItem = {
	DisplayName: string,
	AssetId: number,
	Rarity: string,
}

local RollStripBuilder = {}

RollStripBuilder.TOTAL_SLOTS = 38
RollStripBuilder.WINNER_INDEX = 32
RollStripBuilder.CARD_WIDTH = 178
RollStripBuilder.CARD_GAP = 22
RollStripBuilder.CARD_STEP = 200
RollStripBuilder.CARD_HEIGHT = 236

-- Cria blur radial ultra-suave (8 camadas super sutis sem nenhum degrau/anel visível!)
local function createRarityBlur(parent: Instance, color: Color3)
	for i = 1, 8 do
		local ratio = i / 8
		local diameter = math.floor(68 + ratio * 158)
		local halo = Instance.new("Frame")
		halo.Name = "RarityBlur_" .. tostring(i)
		halo.Size = UDim2.fromOffset(diameter, diameter)
		halo.Position = UDim2.new(0.5, 0, 0, 88)
		halo.AnchorPoint = Vector2.new(0.5, 0.5)
		halo.BackgroundColor3 = color
		halo.BackgroundTransparency = 0.935 + ratio * 0.042
		halo.BorderSizePixel = 0
		halo.ZIndex = 92
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(1, 0)
		corner.Parent = halo
		halo.Parent = parent
	end
end

local function createBorderlessSlot(parent: Instance, item: StripItem, index: number): Frame
	local rarity = Rarities[item.Rarity]
	local rColor = if rarity then rarity.Color else UITheme.Colors.TextSecondary
	local rName = if rarity then rarity.DisplayName else item.Rarity

	local slot = Instance.new("Frame")
	slot.Name = "Slot_" .. tostring(index)
	slot.Size = UDim2.fromOffset(RollStripBuilder.CARD_WIDTH, RollStripBuilder.CARD_HEIGHT)
	slot.AnchorPoint = Vector2.new(0.5, 0.5)
	slot.Position = UDim2.fromOffset((index - 1) * RollStripBuilder.CARD_STEP + RollStripBuilder.CARD_WIDTH * 0.5, RollStripBuilder.CARD_HEIGHT * 0.5)
	slot.BackgroundTransparency = 1
	slot.BorderSizePixel = 0
	slot.ClipsDescendants = false
	slot.ZIndex = 92

	-- Blur circular suave da raridade atrás do item (zero borda, zero caixa!)
	createRarityBlur(slot, rColor)

	local thumb = ViewportPreview.CreateAssetThumbnail(slot, item.AssetId, false)
	thumb.Size = UDim2.fromOffset(122, 122)
	thumb.Position = UDim2.new(0.5, 0, 0, 88)
	thumb.AnchorPoint = Vector2.new(0.5, 0.5)
	thumb.ZIndex = 94

	local nameLbl = Instance.new("TextLabel")
	nameLbl.Name = "ItemName"
	nameLbl.Size = UDim2.new(1, 16, 0, 24)
	nameLbl.Position = UDim2.new(0.5, 0, 0, 168)
	nameLbl.AnchorPoint = Vector2.new(0.5, 0)
	nameLbl.BackgroundTransparency = 1
	nameLbl.Font = Enum.Font.GothamBold
	nameLbl.Text = item.DisplayName
	nameLbl.TextColor3 = Color3.fromRGB(246, 248, 255)
	nameLbl.TextSize = 16
	nameLbl.TextStrokeTransparency = 0.65
	nameLbl.TextTruncate = Enum.TextTruncate.AtEnd
	nameLbl.ZIndex = 95
	nameLbl.Parent = slot

	local rarLbl = Instance.new("TextLabel")
	rarLbl.Name = "ItemRarity"
	rarLbl.Size = UDim2.new(1, 12, 0, 20)
	rarLbl.Position = UDim2.new(0.5, 0, 0, 194)
	rarLbl.AnchorPoint = Vector2.new(0.5, 0)
	rarLbl.BackgroundTransparency = 1
	rarLbl.Font = Enum.Font.GothamMedium
	rarLbl.Text = rName
	rarLbl.TextColor3 = rColor
	rarLbl.TextSize = 13
	rarLbl.TextStrokeTransparency = 0.7
	rarLbl.TextTruncate = Enum.TextTruncate.AtEnd
	rarLbl.ZIndex = 95
	rarLbl.Parent = slot

	slot.Parent = parent
	return slot
end

function RollStripBuilder.Populate(
	strip: Frame,
	machineId: EconomyConfig.MachineId,
	winner: StripItem
): (Frame?, { Frame })
	local pool = LootPoolBuilder.BuildPool(machineId)
	local winnerCard: Frame? = nil
	local allCards: { Frame } = {}

	for i = 1, RollStripBuilder.TOTAL_SLOTS do
		local chosen: StripItem
		if i == RollStripBuilder.WINNER_INDEX then
			chosen = winner
		elseif #pool > 0 then
			local picked = pool[math.random(1, #pool)]
			chosen = { DisplayName = picked.DisplayName, AssetId = picked.AssetId, Rarity = picked.Rarity }
		else
			chosen = winner
		end
		local card = createBorderlessSlot(strip, chosen, i)
		table.insert(allCards, card)
		if i == RollStripBuilder.WINNER_INDEX then
			winnerCard = card
		end
	end

	return winnerCard, allCards
end

return RollStripBuilder
