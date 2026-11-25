--!strict
-- SkinRating.luau
-- Avalia o Overall de qualquer skin (F- até S+) somando a raridade de todos os itens equipados + bônus de conjunto.

local Config = script.Parent
local CatalogItems = require(Config:WaitForChild("CatalogItems"))

export type SkinRatingResult = {
	Grade: string,
	Score: number,
	ItemCount: number,
	Color: Color3,
	NextGrade: string?,
	NextScore: number?,
	Progress: number,
}

local RARITY_POINTS: { [string]: number } = {
	Common = 12,
	Uncommon = 28,
	Rare = 60,
	Epic = 130,
	Legendary = 280,
	Mythic = 550,
	Godly = 1000,
	Impossible = 2000,
}

type GradeTier = {
	Grade: string,
	MinScore: number,
	Color: Color3,
}

local GRADE_TIERS: { GradeTier } = {
	{ Grade = "F-", MinScore = 0,    Color = Color3.fromRGB(130, 134, 146) },
	{ Grade = "F",  MinScore = 15,   Color = Color3.fromRGB(148, 152, 166) },
	{ Grade = "F+", MinScore = 35,   Color = Color3.fromRGB(165, 170, 184) },
	{ Grade = "D-", MinScore = 60,   Color = Color3.fromRGB(115, 200, 125) },
	{ Grade = "D",  MinScore = 95,   Color = Color3.fromRGB(100, 220, 115) },
	{ Grade = "D+", MinScore = 135,  Color = Color3.fromRGB(80, 235, 140) },
	{ Grade = "C-", MinScore = 185,  Color = Color3.fromRGB(95, 175, 255) },
	{ Grade = "C",  MinScore = 245,  Color = Color3.fromRGB(70, 150, 255) },
	{ Grade = "C+", MinScore = 320,  Color = Color3.fromRGB(85, 210, 255) },
	{ Grade = "B-", MinScore = 420,  Color = Color3.fromRGB(165, 95, 255) },
	{ Grade = "B",  MinScore = 540,  Color = Color3.fromRGB(185, 75, 255) },
	{ Grade = "B+", MinScore = 700,  Color = Color3.fromRGB(220, 85, 255) },
	{ Grade = "A-", MinScore = 920,  Color = Color3.fromRGB(255, 170, 45) },
	{ Grade = "A",  MinScore = 1200, Color = Color3.fromRGB(255, 198, 40) },
	{ Grade = "A+", MinScore = 1580, Color = Color3.fromRGB(255, 228, 75) },
	{ Grade = "S-", MinScore = 2100, Color = Color3.fromRGB(255, 75, 105) },
	{ Grade = "S",  MinScore = 2900, Color = Color3.fromRGB(0, 245, 240) },
	{ Grade = "S+", MinScore = 4000, Color = Color3.fromRGB(255, 40, 140) },
}

local assetIdToRarity: { [number]: string } = {}
for _, item in ipairs(CatalogItems.GetAllItems()) do
	assetIdToRarity[item.AssetId] = item.Rarity
end

local function scoreAsset(assetId: unknown): number
	if type(assetId) ~= "number" or assetId <= 0 then
		return 0
	end
	local rarity = assetIdToRarity[assetId]
	if not rarity then
		return 0
	end
	return RARITY_POINTS[rarity] or 0
end

local SkinRating = {}

function SkinRating.Evaluate(skinData: any?): SkinRatingResult
	if type(skinData) ~= "table" then
		local nextTier = GRADE_TIERS[2]
		return {
			Grade = "F-",
			Score = 0,
			ItemCount = 0,
			Color = GRADE_TIERS[1].Color,
			NextGrade = nextTier.Grade,
			NextScore = nextTier.MinScore,
			Progress = 0,
		}
	end

	local score = 0
	local itemCount = 0
	local categoriesUsed = 0

	local function addSingle(id: unknown)
		local pts = scoreAsset(id)
		if pts > 0 then
			score += pts
			itemCount += 1
			categoriesUsed += 1
		end
	end

	addSingle(skinData.HairId)
	addSingle(skinData.FaceId)
	addSingle(skinData.ShirtId)
	addSingle(skinData.PantsId)

	local seenAssets: { [number]: boolean } = {}
	if type(skinData.HatIds) == "table" then
		local hatsUsed = 0
		for _, id in ipairs(skinData.HatIds) do
			if type(id) == "number" and not seenAssets[id] then
				seenAssets[id] = true
				local pts = scoreAsset(id)
				if pts > 0 then
					score += pts
					itemCount += 1
					hatsUsed += 1
				end
			end
		end
		if hatsUsed > 0 then
			categoriesUsed += 1
		end
	end

	if type(skinData.AccessoryIds) == "table" then
		local accUsed = 0
		for _, id in ipairs(skinData.AccessoryIds) do
			if type(id) == "number" and not seenAssets[id] then
				seenAssets[id] = true
				local pts = scoreAsset(id)
				if pts > 0 then
					score += pts
					itemCount += 1
					accUsed += 1
				end
			end
		end
		if accUsed > 0 then
			categoriesUsed += 1
		end
	end

	-- Bônus por conjunto completo (+10 pts por categoria preenchida, até +60)
	score += categoriesUsed * 10

	local tierIdx = 1
	for i = #GRADE_TIERS, 1, -1 do
		if score >= GRADE_TIERS[i].MinScore then
			tierIdx = i
			break
		end
	end

	local cur = GRADE_TIERS[tierIdx]
	local nxt = GRADE_TIERS[tierIdx + 1]
	local progress = 1
	if nxt then
		local span = math.max(1, nxt.MinScore - cur.MinScore)
		progress = math.clamp((score - cur.MinScore) / span, 0, 1)
	end

	return {
		Grade = cur.Grade,
		Score = score,
		ItemCount = itemCount,
		Color = cur.Color,
		NextGrade = if nxt then nxt.Grade else nil,
		NextScore = if nxt then nxt.MinScore else nil,
		Progress = progress,
	}
end

return SkinRating
