--!strict
-- SkinsView.luau
-- Provador de Skins em 2 telas no estilo exato da referência "Select Save File":
-- 1) Tela de Saves: Cards verticais com Mannequin 3D R6 vivo + card "Criar Nova Skin" ([X] Deletar / [E] Equipar)
-- 2) Tela Editor: Prévia 3D R6 + seleção dos cosméticos obtidos ([X] Sem Skin / [E] Salvar & Usar).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local CatalogItems = require(Config:WaitForChild("CatalogItems"))
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local SkinRating = require(Config:WaitForChild("SkinRating"))
local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))

local UIFolder = script.Parent.Parent
local UITheme = require(UIFolder:WaitForChild("UITheme"))
local CardFactory = require(UIFolder:WaitForChild("CardFactory"))
local ViewportPreview = require(UIFolder:WaitForChild("ViewportPreview"))
local ViewHelpers = require(script.Parent.ViewHelpers)

local SkinsView = {}
local editorFilter = "Todos"
local savedEditorScrollY = 0

local function isSelected(draft: ViewHelpers.DraftSkinState, assetId: number): boolean
	return draft.HairId == assetId
		or draft.FaceId == assetId
		or draft.ShirtId == assetId
		or draft.PantsId == assetId
		or table.find(draft.HatIds, assetId) ~= nil
		or table.find(draft.AccessoryIds, assetId) ~= nil
end

local function toggleItem(draft: ViewHelpers.DraftSkinState, category: string, assetId: number)
	if category == "Hair" then
		draft.HairId = if draft.HairId == assetId then nil else assetId
	elseif category == "Face" then
		draft.FaceId = if draft.FaceId == assetId then nil else assetId
	elseif category == "Shirt" then
		draft.ShirtId = if draft.ShirtId == assetId then nil else assetId
	elseif category == "Pants" then
		draft.PantsId = if draft.PantsId == assetId then nil else assetId
	elseif category == "Hat" then
		local i = table.find(draft.HatIds, assetId)
		if i then
			table.remove(draft.HatIds, i)
		else
			table.insert(draft.HatIds, assetId)
		end
	else
		local i = table.find(draft.AccessoryIds, assetId)
		if i then
			table.remove(draft.AccessoryIds, i)
		else
			table.insert(draft.AccessoryIds, assetId)
		end
	end
end

local function renderEditor(container: Frame, ctx: ViewHelpers.ViewContext, inv: any)
	local remotes = RemotesRegistry.Get()
	local compact = ctx.IsCompactLayout()
	ctx.SetHeaderTitle(if compact then "Editor de Skin" else "Editor de Skin — Personalizar Avatar")

	local function saveNow()
		local res = remotes.Cosmetic.SaveSkin:InvokeServer(ctx.DraftSkin)
		if res and res.Success then
			ctx.ShowToast("Skin salva e equipada: " .. tostring(res.SkinName), UITheme.Colors.EquippedGreen)
			ctx.EditingSkin = false
			savedEditorScrollY = 0
			ctx.SelectedSkinSlot = res.SkinName
			ctx.Refresh()
		else
			ctx.ShowToast(if res then tostring(res.Error) else "Erro ao salvar.", UITheme.Colors.DangerRed)
		end
	end

	local function clearSkin()
		ctx.DraftSkin = {
			Name = "Minha Skin",
			HairId = nil,
			HatIds = {},
			FaceId = nil,
			SkinToneId = "ClassicNeutral",
			ShirtId = nil,
			PantsId = nil,
			AccessoryIds = {},
		}
		savedEditorScrollY = 0
		remotes.Cosmetic.ClearSkin:FireServer()
		ctx.ShowToast("Avatar voltou para Sem Skin.", UITheme.Colors.TextSecondary)
		ctx.Refresh()
	end

	local function clearDraft()
		ctx.DraftSkin.HairId = nil
		ctx.DraftSkin.HatIds = {}
		ctx.DraftSkin.FaceId = nil
		ctx.DraftSkin.SkinToneId = "ClassicNeutral"
		ctx.DraftSkin.ShirtId = nil
		ctx.DraftSkin.PantsId = nil
		ctx.DraftSkin.AccessoryIds = {}
		ctx.Refresh()
	end

	local function randomizeDraft()
		local byCat: { [string]: { number } } =
			{ Hair = {}, Hat = {}, Face = {}, Shirt = {}, Pants = {}, Accessory = {} }
		for _, bucket in pairs(inv.Cosmetics) do
			for itemId, entry in pairs(bucket) do
				local item = CatalogItems.Items[itemId]
				if item and byCat[item.Category] then table.insert(byCat[item.Category], entry.AssetId) end
			end
		end
		local function pick(list: { number }): number?
			if #list == 0 then return nil end
			return list[math.random(1, #list)]
		end
		ctx.DraftSkin.HairId = pick(byCat.Hair)
		local hat = pick(byCat.Hat)
		ctx.DraftSkin.HatIds = if hat then { hat } else {}
		ctx.DraftSkin.FaceId = pick(byCat.Face)
		local tones = CatalogItems.SkinTones
		ctx.DraftSkin.SkinToneId = tones[math.random(1, #tones)].Id
		ctx.DraftSkin.ShirtId = pick(byCat.Shirt)
		ctx.DraftSkin.PantsId = pick(byCat.Pants)
		local acc = pick(byCat.Accessory)
		ctx.DraftSkin.AccessoryIds = if acc then { acc } else {}
		ctx.ShowToast("Visual aleatório gerado!", Color3.fromRGB(110, 186, 255))
		ctx.Refresh()
	end

	ctx.SetFooterActions({
		{ Key = "X", Label = "Sem Skin", Callback = clearSkin },
		{ Key = "E", Label = "Salvar & Equipar", Callback = saveNow },
	}, function()
		ctx.EditingSkin = false
		savedEditorScrollY = 0
		ctx.Refresh()
	end)

	local vpWrap: Frame? = nil
	local slotsLbl: TextLabel? = nil
	local usingFilterBtn: TextButton? = nil
	local overallGradeLbl: TextLabel? = nil
	local overallScoreLbl: TextLabel? = nil
	local overallFill: Frame? = nil
	local overallStroke: UIStroke? = nil

	local function formatSlotSummary(): string
		local d = ctx.DraftSkin
		return string.format(
			"Cabelo: %s  •  Rosto: %s  •  Chapéus: %d/3\nCamisa: %s  •  Calça: %s  •  Costas: %d/3",
			if d.HairId then "✓" else "—",
			if d.FaceId then "✓" else "—",
			#d.HatIds,
			if d.ShirtId then "✓" else "—",
			if d.PantsId then "✓" else "—",
			#d.AccessoryIds
		)
	end

	local containerW = container.AbsoluteSize.X
	local showCompactSidePreview = compact and (containerW == 0 or containerW >= 480)
	local previewW = if not compact then 284 elseif showCompactSidePreview then 186 else 0

	if showCompactSidePreview then
		local pCard = Instance.new("Frame")
		pCard.Size = UDim2.new(0, previewW - 8, 1, -4)
		pCard.Position = UDim2.fromOffset(0, 2)
		pCard.BackgroundColor3 = UITheme.Colors.CardBg
		pCard.BorderSizePixel = 0
		UITheme.Corner(pCard, 10)
		UITheme.Stroke(pCard, Color3.fromRGB(52, 60, 78), 1.3)
		pCard.Parent = container

		-- Badge compacto do Overall no topo da prévia 3D
		local initRating = SkinRating.Evaluate(ctx.DraftSkin)
		local overallBox = Instance.new("Frame")
		overallBox.Name = "CompactSideOverall"
		overallBox.Size = UDim2.new(1, -12, 0, 28)
		overallBox.Position = UDim2.fromOffset(6, 6)
		overallBox.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
		overallBox.BorderSizePixel = 0
		overallBox.ZIndex = 6
		UITheme.Corner(overallBox, 7)
		local oSt = UITheme.Stroke(overallBox, initRating.Color, 1.3)
		overallStroke = oSt
		overallBox.Parent = pCard

		local gLbl = Instance.new("TextLabel")
		gLbl.Size = UDim2.fromOffset(34, 28)
		gLbl.Position = UDim2.fromOffset(4, 0)
		gLbl.BackgroundTransparency = 1
		gLbl.Font = Enum.Font.FredokaOne
		gLbl.Text = initRating.Grade
		gLbl.TextColor3 = initRating.Color
		gLbl.TextSize = 17
		gLbl.ZIndex = 7
		gLbl.Parent = overallBox
		overallGradeLbl = gLbl

		local sLbl = Instance.new("TextLabel")
		sLbl.Size = UDim2.new(1, -42, 1, 0)
		sLbl.Position = UDim2.fromOffset(38, 0)
		sLbl.BackgroundTransparency = 1
		sLbl.Font = Enum.Font.GothamBold
		sLbl.Text = string.format("%d pts (%d)", initRating.Score, initRating.ItemCount)
		sLbl.TextColor3 = UITheme.Colors.TextPrimary
		sLbl.TextSize = 10
		sLbl.TextXAlignment = Enum.TextXAlignment.Left
		sLbl.TextTruncate = Enum.TextTruncate.AtEnd
		sLbl.ZIndex = 7
		sLbl.Parent = overallBox
		overallScoreLbl = sLbl

		-- Prévia 3D viva do Avatar R6 no centro (arraste com o dedo para girar 360°)
		local wrap = Instance.new("Frame")
		wrap.Size = UDim2.new(1, 0, 1, -72)
		wrap.Position = UDim2.fromOffset(0, 36)
		wrap.BackgroundTransparency = 1
		wrap.Parent = pCard
		vpWrap = wrap
		ViewportPreview.CreateAvatarPreview(wrap, ctx.DraftSkin)

		-- Seletor horizontal compacto de Tom de Pele no rodapé da prévia
		local toneScroll = Instance.new("ScrollingFrame")
		toneScroll.Name = "CompactToneStrip"
		toneScroll.Size = UDim2.new(1, -12, 0, 28)
		toneScroll.Position = UDim2.new(0, 6, 1, -32)
		toneScroll.BackgroundTransparency = 1
		toneScroll.BorderSizePixel = 0
		toneScroll.ScrollBarThickness = 0
		toneScroll.AutomaticCanvasSize = Enum.AutomaticSize.X
		toneScroll.CanvasSize = UDim2.new(0, 0, 0, 0)
		toneScroll.ZIndex = 6
		toneScroll.Parent = pCard

		local tLayout = Instance.new("UIListLayout")
		tLayout.FillDirection = Enum.FillDirection.Horizontal
		tLayout.VerticalAlignment = Enum.VerticalAlignment.Center
		tLayout.SortOrder = Enum.SortOrder.LayoutOrder
		tLayout.Padding = UDim.new(0, 5)
		tLayout.Parent = toneScroll

		local tPad = Instance.new("UIPadding")
		tPad.PaddingLeft, tPad.PaddingRight = UDim.new(0, 2), UDim.new(0, 2)
		tPad.Parent = toneScroll

		local toneStrokes: { [string]: UIStroke } = {}
		local currentTone = ctx.DraftSkin.SkinToneId or "ClassicNeutral"
		for tIdx, tone in ipairs(CatalogItems.SkinTones) do
			local sw = Instance.new("TextButton")
			sw.Name = "Tone_" .. tone.Id
			sw.LayoutOrder = tIdx
			sw.Size = UDim2.fromOffset(22, 22)
			sw.BackgroundColor3 = tone.Color
			sw.Text = ""
			sw.AutoButtonColor = false
			sw.BorderSizePixel = 0
			sw.ZIndex = 7
			UITheme.Corner(sw, 6)
			local isCur = (currentTone == tone.Id)
			local st = UITheme.Stroke(
				sw,
				if isCur then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(36, 40, 52),
				if isCur then 2.0 else 1.1
			)
			toneStrokes[tone.Id] = st
			sw.MouseButton1Click:Connect(function()
				ctx.DraftSkin.SkinToneId = tone.Id
				for id, s in pairs(toneStrokes) do
					local sel = (id == tone.Id)
					s.Color = if sel then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(36, 40, 52)
					s.Thickness = if sel then 2.0 else 1.1
				end
				if vpWrap and vpWrap.Parent then
					ViewHelpers.ClearContainer(vpWrap)
					ViewportPreview.CreateAvatarPreview(vpWrap, ctx.DraftSkin)
				end
			end)
			sw.Parent = toneScroll
		end
	elseif not compact then
		local pCard = Instance.new("Frame")
		pCard.Size = UDim2.new(0, previewW - 14, 1, -10)
		pCard.Position = UDim2.fromOffset(2, 4)
		pCard.BackgroundColor3 = UITheme.Colors.CardBg
		pCard.BorderSizePixel = 0
		UITheme.Corner(pCard, 12)
		UITheme.Stroke(pCard, Color3.fromRGB(52, 60, 78), 1.4)
		pCard.Parent = container

		-- Cartão superior do Overall da Skin (F- até S+)
		local initRating = SkinRating.Evaluate(ctx.DraftSkin)
		local overallBox = Instance.new("Frame")
		overallBox.Name = "OverallBox"
		overallBox.Size = UDim2.new(1, -20, 0, 44)
		overallBox.Position = UDim2.fromOffset(10, 8)
		overallBox.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
		overallBox.BorderSizePixel = 0
		overallBox.ZIndex = 6
		UITheme.Corner(overallBox, 9)
		local oSt = UITheme.Stroke(overallBox, initRating.Color, 1.4)
		overallStroke = oSt
		overallBox.Parent = pCard

		local gLbl = Instance.new("TextLabel")
		gLbl.Size = UDim2.fromOffset(56, 44)
		gLbl.Position = UDim2.fromOffset(6, 0)
		gLbl.BackgroundTransparency = 1
		gLbl.Font = Enum.Font.FredokaOne
		gLbl.Text = initRating.Grade
		gLbl.TextColor3 = initRating.Color
		gLbl.TextSize = 24
		gLbl.ZIndex = 7
		gLbl.Parent = overallBox
		overallGradeLbl = gLbl

		local sLbl = Instance.new("TextLabel")
		sLbl.Size = UDim2.new(1, -72, 0, 20)
		sLbl.Position = UDim2.fromOffset(64, 5)
		sLbl.BackgroundTransparency = 1
		sLbl.Font = Enum.Font.GothamBold
		sLbl.Text = string.format("OVERALL • %d pts (%d itens)", initRating.Score, initRating.ItemCount)
		sLbl.TextColor3 = UITheme.Colors.TextPrimary
		sLbl.TextSize = 11
		sLbl.TextXAlignment = Enum.TextXAlignment.Left
		sLbl.TextTruncate = Enum.TextTruncate.AtEnd
		sLbl.ZIndex = 7
		sLbl.Parent = overallBox
		overallScoreLbl = sLbl

		local oBarBg = Instance.new("Frame")
		oBarBg.Size = UDim2.new(1, -74, 0, 7)
		oBarBg.Position = UDim2.fromOffset(64, 29)
		oBarBg.BackgroundColor3 = Color3.fromRGB(30, 34, 48)
		oBarBg.BorderSizePixel = 0
		oBarBg.ZIndex = 7
		UITheme.Corner(oBarBg, 4)
		oBarBg.Parent = overallBox

		local oFill = Instance.new("Frame")
		oFill.Size = UDim2.fromScale(initRating.Progress, 1)
		oFill.BackgroundColor3 = initRating.Color
		oFill.BorderSizePixel = 0
		oFill.ZIndex = 8
		UITheme.Corner(oFill, 4)
		oFill.Parent = oBarBg
		overallFill = oFill

		local wrap = Instance.new("Frame")
		wrap.Size = UDim2.new(1, 0, 1, -236)
		wrap.Position = UDim2.fromOffset(0, 52)
		wrap.BackgroundTransparency = 1
		wrap.Parent = pCard
		vpWrap = wrap
		ViewportPreview.CreateAvatarPreview(wrap, ctx.DraftSkin)

		-- Seletor de Tom de Pele (12 tons — atualiza prévia instantaneamente sem resetar scroll)
		local toneTitle = Instance.new("TextLabel")
		toneTitle.Size = UDim2.new(1, -20, 0, 14)
		toneTitle.Position = UDim2.new(0, 10, 1, -180)
		toneTitle.BackgroundTransparency = 1
		toneTitle.Font = Enum.Font.GothamBold
		toneTitle.Text = "TOM DE PELE"
		toneTitle.TextColor3 = UITheme.Colors.TextMuted
		toneTitle.TextSize = 10
		toneTitle.TextXAlignment = Enum.TextXAlignment.Left
		toneTitle.ZIndex = 5
		toneTitle.Parent = pCard

		local toneWrap = Instance.new("Frame")
		toneWrap.Size = UDim2.new(1, -20, 0, 48)
		toneWrap.Position = UDim2.new(0, 10, 1, -163)
		toneWrap.BackgroundTransparency = 1
		toneWrap.ZIndex = 5
		toneWrap.Parent = pCard

		local toneGrid = Instance.new("UIGridLayout")
		toneGrid.CellSize = UDim2.fromOffset(35, 20)
		toneGrid.CellPadding = UDim2.fromOffset(6, 6)
		toneGrid.SortOrder = Enum.SortOrder.LayoutOrder
		toneGrid.Parent = toneWrap

		local toneStrokes: { [string]: UIStroke } = {}
		local currentTone = ctx.DraftSkin.SkinToneId or "ClassicNeutral"
		for tIdx, tone in ipairs(CatalogItems.SkinTones) do
			local sw = Instance.new("TextButton")
			sw.Name = "Tone_" .. tone.Id
			sw.LayoutOrder = tIdx
			sw.BackgroundColor3 = tone.Color
			sw.Text = ""
			sw.AutoButtonColor = false
			sw.BorderSizePixel = 0
			sw.ZIndex = 6
			UITheme.Corner(sw, 6)
			local isCur = (currentTone == tone.Id)
			local st = UITheme.Stroke(
				sw,
				if isCur then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(36, 40, 52),
				if isCur then 2.2 else 1.2
			)
			toneStrokes[tone.Id] = st
			sw.MouseButton1Click:Connect(function()
				ctx.DraftSkin.SkinToneId = tone.Id
				for id, s in pairs(toneStrokes) do
					local sel = (id == tone.Id)
					s.Color = if sel then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(36, 40, 52)
					s.Thickness = if sel then 2.2 else 1.2
				end
				if vpWrap and vpWrap.Parent then
					ViewHelpers.ClearContainer(vpWrap)
					ViewportPreview.CreateAvatarPreview(vpWrap, ctx.DraftSkin)
				end
			end)
			sw.Parent = toneWrap
		end

		-- Resumo de slots equipados na prévia
		local lbl = Instance.new("TextLabel")
		lbl.Size = UDim2.new(1, -20, 0, 34)
		lbl.Position = UDim2.new(0, 10, 1, -108)
		lbl.BackgroundColor3 = Color3.fromRGB(20, 23, 32)
		lbl.Font = Enum.Font.GothamMedium
		lbl.Text = formatSlotSummary()
		lbl.TextColor3 = UITheme.Colors.TextSecondary
		lbl.TextSize = 11
		lbl.TextWrapped = true
		lbl.BorderSizePixel = 0
		lbl.ZIndex = 4
		UITheme.Corner(lbl, 8)
		lbl.Parent = pCard
		slotsLbl = lbl

		local cap = Instance.new("TextLabel")
		cap.Size = UDim2.new(1, -16, 0, 16)
		cap.Position = UDim2.new(0, 8, 1, -72)
		cap.BackgroundTransparency = 1
		cap.Font = Enum.Font.Gotham
		cap.Text = "Arraste no avatar para girar 360°"
		cap.TextColor3 = UITheme.Colors.TextMuted
		cap.TextSize = 11
		cap.ZIndex = 4
		cap.Parent = pCard

		-- Botão verde "Salvar & Equipar" no rodapé da prévia 3D
		local saveBtn = Instance.new("TextButton")
		saveBtn.Name = "SaveSkinBtn"
		saveBtn.Size = UDim2.new(1, -24, 0, 40)
		saveBtn.Position = UDim2.new(0.5, 0, 1, -12)
		saveBtn.AnchorPoint = Vector2.new(0.5, 1)
		saveBtn.BackgroundColor3 = Color3.fromRGB(46, 184, 98)
		saveBtn.Font = Enum.Font.GothamBold
		saveBtn.Text = "Salvar & Equipar"
		saveBtn.TextColor3 = UITheme.Colors.TextPrimary
		saveBtn.TextSize = 14
		saveBtn.AutoButtonColor = false
		saveBtn.BorderSizePixel = 0
		saveBtn.ZIndex = 6
		UITheme.Corner(saveBtn, 10)
		local sStroke = UITheme.Stroke(saveBtn, UITheme.Colors.EquippedGreen, 1.3)
		UITheme.HoverScale(saveBtn, sStroke, UITheme.Colors.EquippedGreen, UITheme.Colors.BorderActive)
		saveBtn.MouseButton1Click:Connect(saveNow)
		saveBtn.Parent = pCard
	end

	local right = Instance.new("Frame")
	right.Size = UDim2.new(1, -previewW, 1, -4)
	right.Position = UDim2.fromOffset(previewW, 2)
	right.BackgroundTransparency = 1
	right.Parent = container

	-- Barra superior: Nome da Skin + Botões Aleatório & Limpar
	local topRowH = if compact then 30 else 36
	local topRow = Instance.new("Frame")
	topRow.Size = UDim2.new(1, 0, 0, topRowH)
	topRow.BackgroundTransparency = 1
	topRow.Parent = right

	local randW = if compact then 66 else 96
	local clearW = if compact then 62 else 84
	local actionW = randW + clearW + 6
	local nameBox = Instance.new("TextBox")
	nameBox.Size = UDim2.new(1, -(actionW + 6), 1, 0)
	nameBox.BackgroundColor3 = Color3.fromRGB(20, 23, 32)
	nameBox.Font = Enum.Font.GothamBold
	nameBox.PlaceholderText = "Nome da Skin..."
	nameBox.PlaceholderColor3 = UITheme.Colors.TextMuted
	nameBox.Text = ctx.DraftSkin.Name
	nameBox.TextColor3 = UITheme.Colors.TextPrimary
	nameBox.TextSize = if compact then 12 else 14
	nameBox.TextXAlignment = Enum.TextXAlignment.Left
	nameBox.ClearTextOnFocus = false
	nameBox.BorderSizePixel = 0
	UITheme.Corner(nameBox, 8)
	local nameStroke = UITheme.Stroke(nameBox, Color3.fromRGB(52, 60, 78), 1.2)
	UITheme.Padding(nameBox, if compact then 6 else 10)
	nameBox.Focused:Connect(function()
		nameStroke.Color = Color3.fromRGB(88, 174, 255)
	end)
	nameBox.FocusLost:Connect(function()
		nameStroke.Color = Color3.fromRGB(52, 60, 78)
	end)
	nameBox:GetPropertyChangedSignal("Text"):Connect(function()
		ctx.DraftSkin.Name = nameBox.Text
	end)
	nameBox.Parent = topRow

	local randBtn = Instance.new("TextButton")
	randBtn.Size = UDim2.fromOffset(randW, topRowH)
	randBtn.Position = UDim2.new(1, -(clearW + 6), 0, 0)
	randBtn.AnchorPoint = Vector2.new(1, 0)
	randBtn.BackgroundColor3 = Color3.fromRGB(56, 72, 118)
	randBtn.Font = Enum.Font.GothamBold
	randBtn.Text = if compact then "Aleat." else "Aleatório"
	randBtn.TextColor3 = UITheme.Colors.TextPrimary
	randBtn.TextSize = if compact then 11 else 12
	randBtn.AutoButtonColor = false
	randBtn.BorderSizePixel = 0
	UITheme.Corner(randBtn, 8)
	randBtn.MouseButton1Click:Connect(randomizeDraft)
	randBtn.Parent = topRow

	local clearDraftBtn = Instance.new("TextButton")
	clearDraftBtn.Size = UDim2.fromOffset(clearW, topRowH)
	clearDraftBtn.Position = UDim2.fromScale(1, 0)
	clearDraftBtn.AnchorPoint = Vector2.new(1, 0)
	clearDraftBtn.BackgroundColor3 = Color3.fromRGB(36, 40, 54)
	clearDraftBtn.Font = Enum.Font.GothamBold
	clearDraftBtn.Text = "Limpar"
	clearDraftBtn.TextColor3 = UITheme.Colors.TextSecondary
	clearDraftBtn.TextSize = if compact then 11 else 12
	clearDraftBtn.AutoButtonColor = false
	clearDraftBtn.BorderSizePixel = 0
	UITheme.Corner(clearDraftBtn, 8)
	clearDraftBtn.MouseButton1Click:Connect(clearDraft)
	clearDraftBtn.Parent = topRow

	-- Contagem por categoria e itens atualmente usados
	local catCounts: { [string]: number } = { Todos = 0, Usando = 0 }
	local allOwned: { { Item: CatalogItems.CosmeticItem, AssetId: number, Equipped: boolean } } = {}
	for _, bucket in pairs(inv.Cosmetics) do
		for itemId, entry in pairs(bucket) do
			local item = CatalogItems.Items[itemId]
			if item then
				local eq = isSelected(ctx.DraftSkin, entry.AssetId)
				catCounts.Todos += 1
				catCounts[item.Category] = (catCounts[item.Category] or 0) + 1
				if eq then
					catCounts.Usando += 1
				end
				table.insert(allOwned, { Item = item, AssetId = entry.AssetId, Equipped = eq })
			end
		end
	end

	-- Ordena com itens equipados ("Usando") sempre em primeiro, depois Raridade → Nome
	table.sort(allOwned, function(a, b)
		if a.Equipped ~= b.Equipped then return a.Equipped end
		local ra = EconomyConfig.RarityOrder[a.Item.Rarity] or 1
		local rb = EconomyConfig.RarityOrder[b.Item.Rarity] or 1
		if ra ~= rb then return ra > rb end
		return a.Item.DisplayName < b.Item.DisplayName
	end)

	local compactOverallH = 0
	if compact and not showCompactSidePreview then
		compactOverallH = 30
		local initRating = SkinRating.Evaluate(ctx.DraftSkin)
		local cBar = Instance.new("Frame")
		cBar.Name = "CompactOverallBar"
		cBar.Size = UDim2.new(1, 0, 0, 26)
		cBar.Position = UDim2.fromOffset(0, topRowH + 4)
		cBar.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
		cBar.BorderSizePixel = 0
		UITheme.Corner(cBar, 8)
		local oSt = UITheme.Stroke(cBar, initRating.Color, 1.3)
		overallStroke = oSt
		cBar.Parent = right

		local gLbl = Instance.new("TextLabel")
		gLbl.Size = UDim2.fromOffset(40, 26)
		gLbl.Position = UDim2.fromOffset(6, 0)
		gLbl.BackgroundTransparency = 1
		gLbl.Font = Enum.Font.FredokaOne
		gLbl.Text = initRating.Grade
		gLbl.TextColor3 = initRating.Color
		gLbl.TextSize = 16
		gLbl.Parent = cBar
		overallGradeLbl = gLbl

		local sLbl = Instance.new("TextLabel")
		sLbl.Size = UDim2.new(1, -52, 1, 0)
		sLbl.Position = UDim2.fromOffset(46, 0)
		sLbl.BackgroundTransparency = 1
		sLbl.Font = Enum.Font.GothamBold
		sLbl.Text = string.format("OVERALL • %d pts (%d itens)", initRating.Score, initRating.ItemCount)
		sLbl.TextColor3 = UITheme.Colors.TextPrimary
		sLbl.TextSize = 11
		sLbl.TextXAlignment = Enum.TextXAlignment.Left
		sLbl.TextTruncate = Enum.TextTruncate.AtEnd
		sLbl.Parent = cBar
		overallScoreLbl = sLbl
	end

	-- Barra de filtros em pílula (Todos, Usando, Cabelos, Chapéus, Camisas, Calças, Acessórios)
	local filterH = if compact then 28 else 34
	local filterY = topRowH + (if compact then 4 else 8) + compactOverallH
	local filterBar = Instance.new("ScrollingFrame")
	filterBar.Size = UDim2.new(1, 0, 0, filterH)
	filterBar.Position = UDim2.fromOffset(0, filterY)
	filterBar.BackgroundTransparency = 1
	filterBar.BorderSizePixel = 0
	filterBar.ScrollBarThickness = 0
	filterBar.AutomaticCanvasSize = Enum.AutomaticSize.X
	filterBar.CanvasSize = UDim2.new(0, 0, 0, 0)
	filterBar.Parent = right

	local fLayout = Instance.new("UIListLayout")
	fLayout.FillDirection = Enum.FillDirection.Horizontal
	fLayout.VerticalAlignment = Enum.VerticalAlignment.Center
	fLayout.SortOrder = Enum.SortOrder.LayoutOrder
	fLayout.Padding = UDim.new(0, 6)
	fLayout.Parent = filterBar

	local fPad = Instance.new("UIPadding")
	fPad.PaddingLeft, fPad.PaddingRight = UDim.new(0, 2), UDim.new(0, 2)
	fPad.Parent = filterBar

	local filterDefs = {
		{ Key = "Todos", Label = "Todos" },
		{ Key = "Usando", Label = "Usando" },
		{ Key = "Hair", Label = "Cabelos" },
		{ Key = "Hat", Label = "Chapéus" },
		{ Key = "Face", Label = "Rostos" },
		{ Key = "Shirt", Label = "Camisas" },
		{ Key = "Pants", Label = "Calças" },
		{ Key = "Accessory", Label = "Acessórios" },
	}

	for idx, cat in ipairs(filterDefs) do
		local active = (editorFilter == cat.Key)
		local cnt = catCounts[cat.Key] or 0
		local btn = Instance.new("TextButton")
		btn.LayoutOrder = idx
		btn.Size = UDim2.fromOffset(0, if compact then 24 else 28)
		btn.AutomaticSize = Enum.AutomaticSize.X
		btn.BackgroundColor3 = if active then Color3.fromRGB(36, 48, 70) else Color3.fromRGB(20, 23, 31)
		btn.Font = if active then Enum.Font.GothamBold else Enum.Font.GothamMedium
		btn.Text = cat.Label .. " (" .. tostring(cnt) .. ")"
		btn.TextColor3 = if active then Color3.fromRGB(165, 218, 255) else UITheme.Colors.TextSecondary
		btn.TextSize = if compact then 11 else 12
		btn.AutoButtonColor = false
		btn.BorderSizePixel = 0
		UITheme.Corner(btn, 12)
		UITheme.Stroke(
			btn,
			if active then Color3.fromRGB(88, 174, 255) else Color3.fromRGB(42, 48, 62),
			if active then 1.4 else 1
		)
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft, pad.PaddingRight =
			UDim.new(0, if compact then 8 else 10), UDim.new(0, if compact then 8 else 10)
		pad.Parent = btn
		btn.MouseButton1Click:Connect(function()
			editorFilter = cat.Key
			savedEditorScrollY = 0
			ctx.Refresh()
		end)
		btn.Parent = filterBar
		if cat.Key == "Usando" then usingFilterBtn = btn end
	end

	local scrollTop = filterY + filterH + (if compact then 4 else 8)
	local scroll =
		ViewHelpers.CreateCardGrid(right, UDim2.new(1, 0, 1, -scrollTop), UDim2.fromOffset(0, scrollTop), compact)
	if showCompactSidePreview then
		local edGrid = scroll:FindFirstChildOfClass("UIGridLayout")
		if edGrid then
			edGrid.CellSize = UDim2.fromOffset(104, 118)
			edGrid.CellPadding = UDim2.fromOffset(7, 7)
		end
	end
	local query = ctx.GetSearchQuery()

	local function updatePreviewAndCounts()
		if vpWrap and vpWrap.Parent then
			ViewHelpers.ClearContainer(vpWrap)
			ViewportPreview.CreateAvatarPreview(vpWrap, ctx.DraftSkin)
		end
		if slotsLbl and slotsLbl.Parent then slotsLbl.Text = formatSlotSummary() end
		if usingFilterBtn and usingFilterBtn.Parent then
			local usedCount = 0
			for _, entry in ipairs(allOwned) do
				if isSelected(ctx.DraftSkin, entry.AssetId) then
					usedCount += 1
				end
			end
			usingFilterBtn.Text = "Usando (" .. tostring(usedCount) .. ")"
		end
		local rating = SkinRating.Evaluate(ctx.DraftSkin)
		if overallGradeLbl and overallGradeLbl.Parent then
			overallGradeLbl.Text = rating.Grade
			overallGradeLbl.TextColor3 = rating.Color
		end
		if overallScoreLbl and overallScoreLbl.Parent then
			overallScoreLbl.Text = if showCompactSidePreview
				then string.format("%d pts (%d)", rating.Score, rating.ItemCount)
				else string.format("OVERALL • %d pts (%d itens)", rating.Score, rating.ItemCount)
		end
		if overallFill and overallFill.Parent then
			overallFill.Size = UDim2.fromScale(rating.Progress, 1)
			overallFill.BackgroundColor3 = rating.Color
		end
		if overallStroke and overallStroke.Parent then overallStroke.Color = rating.Color end
	end

	type RenderedCardEntry = {
		Card: TextButton,
		Rec: { Item: CatalogItems.CosmeticItem, AssetId: number, Equipped: boolean },
		Index: number,
		Equipped: boolean,
	}
	local renderedEntries: { RenderedCardEntry } = {}

	local function createEditorCard(rEntry: RenderedCardEntry)
		local item = rEntry.Rec.Item
		local r = Rarities[item.Rarity]
		local rColor = if r then r.Color else UITheme.Colors.TextSecondary

		local card = CardFactory.CreateItemCard({
			Parent = scroll,
			Name = item.Id,
			Title = item.DisplayName,
			Subtitle = CatalogItems.GetCategoryLabel(item.Category) .. " • " .. (if r
				then r.DisplayName
				else item.Rarity),
			SubtitleColor = rColor,
			GlowColor = rColor,
			AssetId = item.AssetId,
			Equipped = rEntry.Equipped,
			EquippedText = "Usando",
			Starred = (EconomyConfig.RarityOrder[item.Rarity] or 1) >= 5,
			OnClick = function()
				toggleItem(ctx.DraftSkin, item.Category, rEntry.Rec.AssetId)

				if editorFilter == "Usando" then
					local idxInList = table.find(renderedEntries, rEntry)
					if idxInList then table.remove(renderedEntries, idxInList) end
					rEntry.Card:Destroy()
					if #renderedEntries == 0 then
						ViewHelpers.CreateEmptyState(
							right,
							"Nenhum item equipado.\nEscolha uma categoria acima para vestir sua skin."
						)
					end
					updatePreviewAndCounts()
					return
				end

				-- Atualiza apenas os cards cujo estado (Usando <-> Normal) mudou, preservando 100% o scroll
				for _, other in ipairs(renderedEntries) do
					local nowEq = isSelected(ctx.DraftSkin, other.Rec.AssetId)
					if nowEq ~= other.Equipped then
						other.Equipped = nowEq
						other.Rec.Equipped = nowEq
						if other.Card.Parent then other.Card:Destroy() end
						createEditorCard(other)
					end
				end
				updatePreviewAndCounts()
			end,
		})
		card.LayoutOrder = (if rEntry.Equipped then 0 else 100000) + rEntry.Index
		rEntry.Card = card
	end

	local shown = 0
	for _, rec in ipairs(allOwned) do
		local item = rec.Item
		if editorFilter == "Usando" and not rec.Equipped then continue end
		if editorFilter ~= "Todos" and editorFilter ~= "Usando" and item.Category ~= editorFilter then continue end
		if not ViewHelpers.MatchesSearch(item.DisplayName .. " " .. item.Rarity, query) then continue end
		shown += 1

		local entry: RenderedCardEntry = {
			Card = nil :: any,
			Rec = rec,
			Index = shown,
			Equipped = rec.Equipped,
		}
		table.insert(renderedEntries, entry)
		createEditorCard(entry)
	end

	-- Salva e restaura CanvasPosition mesmo se houver Refresh externo (ex: Aleatório / Update de inventário)
	local restoringScroll = savedEditorScrollY > 0
	scroll:GetPropertyChangedSignal("CanvasPosition"):Connect(function()
		if not restoringScroll then savedEditorScrollY = scroll.CanvasPosition.Y end
	end)

	if savedEditorScrollY > 0 and shown > 0 then
		local targetY = savedEditorScrollY
		local grid = scroll:FindFirstChildOfClass("UIGridLayout")
		local function applySavedScroll()
			if not scroll.Parent then return end
			restoringScroll = true
			if grid and grid.AbsoluteContentSize.Y > 0 then
				local maxY = math.max(0, grid.AbsoluteContentSize.Y - scroll.AbsoluteWindowSize.Y + 24)
				scroll.CanvasPosition = Vector2.new(0, math.min(targetY, maxY))
			else
				scroll.CanvasPosition = Vector2.new(0, targetY)
			end
			task.defer(function()
				restoringScroll = false
			end)
		end
		if grid then
			local absConn: RBXScriptConnection
			absConn = grid:GetPropertyChangedSignal("AbsoluteContentSize"):Connect(function()
				absConn:Disconnect()
				applySavedScroll()
			end)
		end
		task.defer(applySavedScroll)
	else
		restoringScroll = false
	end

	if shown == 0 then
		ViewHelpers.CreateEmptyState(
			right,
			if #allOwned == 0
				then "Nenhum cosmético obtido ainda.\nGire a Caixa de Cosméticos primeiro!"
				else "Nenhum item nesta categoria.\nEscolha outro filtro ou limpe a busca."
		)
	end
end

function SkinsView.Render(container: Frame, ctx: ViewHelpers.ViewContext)
	ViewHelpers.ClearContainer(container)
	local inv = ctx.GetInventory()
	if not inv then return end

	if ctx.EditingSkin then
		renderEditor(container, ctx, inv)
		return
	end

	local remotes = RemotesRegistry.Get()
	local compact = ctx.IsCompactLayout()

	local savedNames: { string } = {}
	for name in pairs(inv.SavedSkins) do
		table.insert(savedNames, name)
	end
	table.sort(savedNames)

	if ctx.SelectedSkinSlot and inv.SavedSkins[ctx.SelectedSkinSlot] == nil then ctx.SelectedSkinSlot = nil end
	if ctx.SelectedSkinSlot == nil and #savedNames > 0 then ctx.SelectedSkinSlot = savedNames[1] end

	local function openNewSkinEditor()
		ctx.DraftSkin = {
			Name = "Skin " .. tostring(#savedNames + 1),
			HairId = nil,
			HatIds = {},
			FaceId = nil,
			SkinToneId = "ClassicNeutral",
			ShirtId = nil,
			PantsId = nil,
			AccessoryIds = {},
		}
		savedEditorScrollY = 0
		ctx.EditingSkin = true
		ctx.Refresh()
	end

	-- ── ESTADO VAZIO (0 skins salvas): card compacto centralizado "Criar Nova Skin" ──
	if #savedNames == 0 then
		local createCard, createArt = UITheme.CreateShowcaseCard({
			Parent = container,
			Name = "CreateNewSkin",
			LayoutOrder = 1,
			TopTitle = "Criar Nova Skin",
			Subtitle = "0 / 5 Slots",
			SubtitleColor = UITheme.Colors.TextSecondary,
			LowerTitle = "Novo Visual",
			Description = "Monte um avatar personalizado com seus cosméticos.",
			BottomCaption = "Clique para abrir o Editor",
			LinkText = "Remover Skin Atual",
			OnLinkClick = function()
				remotes.Cosmetic.ClearSkin:FireServer()
				ctx.ShowToast("Avatar voltou para Sem Skin.", UITheme.Colors.TextSecondary)
			end,
			AccentColor = Color3.fromRGB(48, 66, 78),
			Selected = true,
			OnSelect = openNewSkinEditor,
		})
		createCard.Size = UDim2.new(0, 250, 0.94, 0)
		createCard.Position = UDim2.fromScale(0.5, 0.5)
		createCard.AnchorPoint = Vector2.new(0.5, 0.5)
		local createSizeC = Instance.new("UISizeConstraint")
		createSizeC.MaxSize = Vector2.new(260, 340)
		createSizeC.MinSize = Vector2.new(200, 170)
		createSizeC.Parent = createCard
		ViewportPreview.CreateAvatarPreview(
			createArt,
			{ HairId = nil, HatIds = {}, ShirtId = nil, PantsId = nil, AccessoryIds = {} }
		)

		ctx.SetFooterActions({
			{ Key = "E", Label = "Criar Nova Skin", Callback = openNewSkinEditor },
		})
		return
	end

	-- ── COM SKINS SALVAS: grid compacto de cards pequenos (196×276) ──────────
	local topActions = Instance.new("Frame")
	topActions.Name = "SavedSkinsHeader"
	topActions.Size = UDim2.new(1, 0, 0, 34)
	topActions.BackgroundTransparency = 1
	topActions.Parent = container

	local countLbl = Instance.new("TextLabel")
	countLbl.Size = UDim2.new(1, if compact then -190 else -224, 1, 0)
	countLbl.BackgroundTransparency = 1
	countLbl.Font = Enum.Font.GothamMedium
	countLbl.Text = "Skins Salvas (" .. tostring(#savedNames) .. " / 5)"
	countLbl.TextColor3 = UITheme.Colors.TextSecondary
	countLbl.TextSize = if compact then 12 else 13
	countLbl.TextTruncate = Enum.TextTruncate.AtEnd
	countLbl.TextXAlignment = Enum.TextXAlignment.Left
	countLbl.Parent = topActions

	local rightBtns = Instance.new("Frame")
	rightBtns.Size = UDim2.new(0, if compact then 186 else 220, 1, 0)
	rightBtns.Position = UDim2.fromScale(1, 0)
	rightBtns.AnchorPoint = Vector2.new(1, 0)
	rightBtns.BackgroundTransparency = 1
	rightBtns.Parent = topActions

	local rLayout = Instance.new("UIListLayout")
	rLayout.FillDirection = Enum.FillDirection.Horizontal
	rLayout.HorizontalAlignment = Enum.HorizontalAlignment.Right
	rLayout.VerticalAlignment = Enum.VerticalAlignment.Center
	rLayout.Padding = UDim.new(0, 6)
	rLayout.Parent = rightBtns

	local clearBtn = Instance.new("TextButton")
	clearBtn.Size = UDim2.fromOffset(if compact then 76 else 92, 28)
	clearBtn.BackgroundColor3 = UITheme.Colors.CardBg
	clearBtn.Font = Enum.Font.GothamMedium
	clearBtn.Text = "Sem Skin"
	clearBtn.TextColor3 = UITheme.Colors.TextSecondary
	clearBtn.TextSize = if compact then 11 else 12
	clearBtn.AutoButtonColor = false
	clearBtn.BorderSizePixel = 0
	UITheme.Corner(clearBtn, 8)
	local cStroke = UITheme.Stroke(clearBtn, UITheme.Colors.BorderSoft, 1.2)
	UITheme.HoverScale(clearBtn, cStroke, UITheme.Colors.BorderSoft, UITheme.Colors.DangerRed)
	clearBtn.MouseButton1Click:Connect(function()
		remotes.Cosmetic.ClearSkin:FireServer()
		ctx.ShowToast("Avatar voltou para Sem Skin.", UITheme.Colors.TextSecondary)
	end)
	clearBtn.Parent = rightBtns

	if #savedNames < 5 then
		local newBtn = Instance.new("TextButton")
		newBtn.Size = UDim2.fromOffset(if compact then 100 else 118, 28)
		newBtn.BackgroundColor3 = Color3.fromRGB(88, 174, 255)
		newBtn.Font = Enum.Font.GothamBold
		newBtn.Text = "+ Nova Skin"
		newBtn.TextColor3 = UITheme.Colors.TextDark
		newBtn.TextSize = if compact then 11 else 12
		newBtn.AutoButtonColor = false
		newBtn.BorderSizePixel = 0
		UITheme.Corner(newBtn, 8)
		local nStroke = UITheme.Stroke(newBtn, Color3.fromRGB(165, 214, 255), 1.2)
		UITheme.HoverScale(newBtn, nStroke, Color3.fromRGB(165, 214, 255), Color3.fromRGB(255, 255, 255))
		newBtn.MouseButton1Click:Connect(openNewSkinEditor)
		newBtn.Parent = rightBtns
	end

	-- Grid compacto de skins pequenas com padding para nunca cortar bordas
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = "SavedSkinsGrid"
	scroll.Size = UDim2.new(1, 0, 1, -42)
	scroll.Position = UDim2.fromOffset(0, 42)
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.ClipsDescendants = true
	scroll.ScrollBarThickness = 5
	scroll.ScrollBarImageColor3 = UITheme.Colors.BorderActive
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new(0, 0, 0, 0)
	scroll.Parent = container

	local gPad = Instance.new("UIPadding")
	gPad.PaddingTop, gPad.PaddingBottom = UDim.new(0, 6), UDim.new(0, 14)
	gPad.PaddingLeft, gPad.PaddingRight = UDim.new(0, 6), UDim.new(0, 14)
	gPad.Parent = scroll

	local grid = Instance.new("UIGridLayout")
	grid.CellSize = if compact then UDim2.fromOffset(162, 236) else UDim2.fromOffset(196, 272)
	grid.CellPadding = UDim2.fromOffset(14, 14)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = scroll

	for i, sName in ipairs(savedNames) do
		local sData = inv.SavedSkins[sName]
		local isEq = (inv.EquippedSkin == sName)
		local isSel = (ctx.SelectedSkinSlot == sName)

		local card = Instance.new("TextButton")
		card.Name = "SkinSlot_" .. sName
		card.LayoutOrder = i
		card.Text = ""
		card.AutoButtonColor = false
		card.BackgroundColor3 = UITheme.Colors.CardBg
		card.BorderSizePixel = 0
		card.ClipsDescendants = true
		UITheme.Corner(card, 12)
		local idleCol = if isEq
			then UITheme.Colors.EquippedGreen
			elseif isSel then UITheme.Colors.BorderActive
			else UITheme.Colors.Border
		local stroke = UITheme.Stroke(card, idleCol, if isEq or isSel then 2.0 else 1.3)
		UITheme.HoverScale(card, stroke, idleCol, UITheme.Colors.BorderActive)
		card.MouseButton1Click:Connect(function()
			if ctx.SelectedSkinSlot == sName then
				remotes.Cosmetic.ApplySkin:FireServer(sName)
				ctx.ShowToast("Skin equipada: " .. sName, UITheme.Colors.EquippedGreen)
			else
				ctx.SelectedSkinSlot = sName
				ctx.Refresh()
			end
		end)
		card.Parent = scroll

		-- Cabeçalho compacto (Nome + Nota Overall da Skin + status)
		local rating = SkinRating.Evaluate(sData)

		local title = Instance.new("TextLabel")
		title.Size = UDim2.new(1, -60, 0, 22)
		title.Position = UDim2.fromOffset(8, 10)
		title.BackgroundTransparency = 1
		title.Font = Enum.Font.GothamBold
		title.Text = sName
		title.TextColor3 = UITheme.Colors.TextPrimary
		title.TextSize = 15
		title.TextXAlignment = Enum.TextXAlignment.Left
		title.TextTruncate = Enum.TextTruncate.AtEnd
		title.ZIndex = 4
		title.Parent = card

		local ovPill = Instance.new("TextLabel")
		ovPill.Size = UDim2.fromOffset(42, 20)
		ovPill.Position = UDim2.new(1, -8, 0, 10)
		ovPill.AnchorPoint = Vector2.new(1, 0)
		ovPill.BackgroundColor3 = Color3.fromRGB(22, 26, 36)
		ovPill.Font = Enum.Font.FredokaOne
		ovPill.Text = rating.Grade
		ovPill.TextColor3 = rating.Color
		ovPill.TextSize = 13
		ovPill.BorderSizePixel = 0
		ovPill.ZIndex = 5
		UITheme.Corner(ovPill, 6)
		UITheme.Stroke(ovPill, rating.Color, 1.2)
		ovPill.Parent = card

		local statusLbl = Instance.new("TextLabel")
		statusLbl.Size = UDim2.new(1, -16, 0, 16)
		statusLbl.Position = UDim2.fromOffset(8, 32)
		statusLbl.BackgroundTransparency = 1
		statusLbl.Font = Enum.Font.GothamMedium
		statusLbl.Text = if isEq
			then ("Equipada ✓ • " .. tostring(rating.Score) .. " pts")
			else ("Salva • " .. tostring(rating.Score) .. " pts")
		statusLbl.TextColor3 = if isEq then UITheme.Colors.EquippedGreen else UITheme.Colors.TextMuted
		statusLbl.TextSize = if compact then 10 else 11
		statusLbl.TextTruncate = Enum.TextTruncate.AtEnd
		statusLbl.ZIndex = 4
		statusLbl.Parent = card

		-- Área 3D compacta do avatar
		local art = Instance.new("Frame")
		art.Size = UDim2.new(1, -12, 1, -98)
		art.Position = UDim2.fromOffset(6, 50)
		art.BackgroundTransparency = 1
		art.ZIndex = 2
		art.Parent = card
		ViewportPreview.CreateAvatarPreview(art, sData)

		-- Botões compactos no rodapé do card (Equipar / Editar)
		local btnRow = Instance.new("Frame")
		btnRow.Size = UDim2.new(1, -16, 0, 28)
		btnRow.Position = UDim2.new(0, 8, 1, -38)
		btnRow.BackgroundTransparency = 1
		btnRow.ZIndex = 5
		btnRow.Parent = card

		local equipBtn = Instance.new("TextButton")
		equipBtn.Size = UDim2.new(0.54, -3, 1, 0)
		equipBtn.BackgroundColor3 = if isEq then Color3.fromRGB(36, 130, 74) else Color3.fromRGB(88, 174, 255)
		equipBtn.Font = Enum.Font.GothamBold
		equipBtn.Text = if isEq then "Em Uso" else "Equipar"
		equipBtn.TextColor3 = if isEq then UITheme.Colors.TextPrimary else UITheme.Colors.TextDark
		equipBtn.TextSize = 12
		equipBtn.AutoButtonColor = false
		equipBtn.BorderSizePixel = 0
		equipBtn.ZIndex = 6
		UITheme.Corner(equipBtn, 7)
		equipBtn.MouseButton1Click:Connect(function()
			remotes.Cosmetic.ApplySkin:FireServer(sName)
			ctx.ShowToast("Skin equipada: " .. sName, UITheme.Colors.EquippedGreen)
		end)
		equipBtn.Parent = btnRow

		local editBtn = Instance.new("TextButton")
		editBtn.Size = UDim2.new(0.46, -3, 1, 0)
		editBtn.Position = UDim2.new(0.54, 3, 0, 0)
		editBtn.BackgroundColor3 = Color3.fromRGB(32, 36, 48)
		editBtn.Font = Enum.Font.GothamMedium
		editBtn.Text = "Editar"
		editBtn.TextColor3 = UITheme.Colors.TextPrimary
		editBtn.TextSize = 12
		editBtn.AutoButtonColor = false
		editBtn.BorderSizePixel = 0
		editBtn.ZIndex = 6
		UITheme.Corner(editBtn, 7)
		editBtn.MouseButton1Click:Connect(function()
			ctx.DraftSkin = {
				Name = sName,
				HairId = sData.HairId,
				HatIds = table.clone(sData.HatIds or {}),
				FaceId = sData.FaceId,
				SkinToneId = sData.SkinToneId or "ClassicNeutral",
				ShirtId = sData.ShirtId,
				PantsId = sData.PantsId,
				AccessoryIds = table.clone(sData.AccessoryIds or {}),
			}
			savedEditorScrollY = 0
			ctx.EditingSkin = true
			ctx.Refresh()
		end)
		editBtn.Parent = btnRow
	end

	-- Rodapé dinâmico: [Esc] Voltar   [X] Deletar Skin   [E] Equipar Skin
	local target = ctx.SelectedSkinSlot :: string
	ctx.SetFooterActions({
		{
			Key = "X",
			Label = "Deletar Skin",
			Callback = function()
				remotes.Cosmetic.DeleteSkin:InvokeServer(target)
				ctx.SelectedSkinSlot = nil
				ctx.ShowToast("Skin deletada: " .. target, UITheme.Colors.TextSecondary)
			end,
		},
		{
			Key = "E",
			Label = "Equipar Skin",
			Callback = function()
				remotes.Cosmetic.ApplySkin:FireServer(target)
				ctx.ShowToast("Skin equipada: " .. target, UITheme.Colors.EquippedGreen)
			end,
		},
	})
end

return SkinsView
