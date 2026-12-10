--!strict
-- BattleHUD.luau
-- HUD moderno estilo The Strongest Battlegrounds (TSB):
--   • Barra de Vida (HP) com barra fantasma de dano, texto numérico e flash ao sofrer golpe
--   • Barra de Stamina animada sincronizada com o Servidor (gasto em Skills/Dash/Bloqueio)
--   • Hotbar de Combate com card da Gear equipada, Skill 1 [E], Skill 2 [R], Bloqueio [F] e Dash/Evasive [Q]
--   • Cooldown curtain e contador numérico em tempo real via workspace:GetServerTimeNow()

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = ReplicatedStorage:WaitForChild("Config")
local Rarities = require(Config:WaitForChild("Rarities"))
local WeaponsData = require(Config:WaitForChild("WeaponsData"))
local PvpConfig = require(Config:WaitForChild("PvpConfig"))
local UITheme = require(script.Parent.UITheme)
local JuicyUI = require(script.Parent.JuicyUI)

export type BattleHUDCallbacks = {
	OnExitArena: () -> (),
	OnTriggerSkill: (slot: number) -> (),
	OnAttack: (() -> ())?,
	OnHeavy: (() -> ())?,
	OnDash: (() -> ())?,
	OnBlockChanged: ((holding: boolean) -> ())?,
	OnToggleLock: (() -> boolean?)?,
	OnToggleSprint: (() -> boolean?)?,
	IsSprinting: (() -> boolean)?,
	IsShiftLocked: (() -> boolean)?,
}

export type BattleHUDHandle = {
	SetZone: (inBattle: boolean) -> (),
	SetMenuOpen: (open: boolean) -> (),
	UpdateInventory: (inv: any) -> (),
	FlashStaminaDenied: () -> (),
	FlashGuardBreak: () -> (),
	Destroy: () -> (),
}

local BattleHUD = {}

type CooldownSlotUI = {
	Frame: Frame,
	Stroke: UIStroke,
	Curtain: Frame,
	CdLabel: TextLabel,
	SubLabel: TextLabel,
	NameLabel: TextLabel,
	KeyBadge: TextLabel,
}

local function bindInstantCombatButton(btn: GuiButton, cb: () -> ())
	local lastFiredAt = 0
	btn.InputBegan:Connect(function(input: InputObject)
		if
			input.UserInputType == Enum.UserInputType.Touch
			or input.UserInputType == Enum.UserInputType.MouseButton1
		then
			local now = os.clock()
			if now - lastFiredAt < 0.08 then return end
			lastFiredAt = now
			cb()
		end
	end)
end

local function makeSlot(
	parent: Instance,
	name: string,
	keyText: string,
	titleText: string,
	subText: string,
	accent: Color3,
	width: number,
	layoutOrder: number,
	onClick: (() -> ())?
): CooldownSlotUI
	local card = Instance.new("Frame")
	card.Name = name
	card.Size = UDim2.fromOffset(width, 62)
	card.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
	card.BackgroundTransparency = 0.08
	card.BorderSizePixel = 0
	card.ClipsDescendants = true
	card.LayoutOrder = layoutOrder
	UITheme.Corner(card, 10)
	local stroke = UITheme.Stroke(card, accent, 2.4, 0.15)
	card.Parent = parent

	local curtain = Instance.new("Frame")
	curtain.Name = "CooldownCurtain"
	curtain.Size = UDim2.fromScale(1, 0)
	curtain.Position = UDim2.fromScale(0, 1)
	curtain.AnchorPoint = Vector2.new(0, 1)
	curtain.BackgroundColor3 = Color3.fromRGB(6, 7, 11)
	curtain.BackgroundTransparency = 0.22
	curtain.BorderSizePixel = 0
	curtain.ZIndex = 4
	curtain.Visible = false
	curtain.Parent = card

	local keyBadge = Instance.new("TextLabel")
	keyBadge.Name = "KeyBadge"
	keyBadge.Size = UDim2.fromOffset(22, 18)
	keyBadge.Position = UDim2.fromOffset(6, 5)
	keyBadge.BackgroundColor3 = Color3.fromRGB(28, 32, 46)
	keyBadge.Font = Enum.Font.GothamBlack
	keyBadge.Text = keyText
	keyBadge.TextColor3 = accent
	keyBadge.TextSize = 11
	keyBadge.ZIndex = 3
	UITheme.Corner(keyBadge, 5)
	keyBadge.Parent = card

	local subLbl = Instance.new("TextLabel")
	subLbl.Name = "SubLabel"
	subLbl.Size = UDim2.new(1, -36, 0, 16)
	subLbl.Position = UDim2.fromOffset(32, 6)
	subLbl.BackgroundTransparency = 1
	subLbl.Font = Enum.Font.GothamBold
	subLbl.Text = subText
	subLbl.TextColor3 = Color3.fromRGB(140, 195, 235)
	subLbl.TextSize = 10
	subLbl.TextXAlignment = Enum.TextXAlignment.Right
	subLbl.ZIndex = 3
	subLbl.Parent = card

	local nameLbl = Instance.new("TextLabel")
	nameLbl.Name = "TitleLabel"
	nameLbl.Size = UDim2.new(1, -12, 0, 30)
	nameLbl.Position = UDim2.fromOffset(6, 26)
	nameLbl.BackgroundTransparency = 1
	nameLbl.Font = Enum.Font.GothamBold
	nameLbl.Text = titleText
	nameLbl.TextColor3 = UITheme.Colors.TextPrimary
	nameLbl.TextSize = 11
	nameLbl.TextWrapped = true
	nameLbl.ZIndex = 3
	nameLbl.Parent = card

	local cdLbl = Instance.new("TextLabel")
	cdLbl.Name = "Countdown"
	cdLbl.Size = UDim2.fromScale(1, 1)
	cdLbl.BackgroundTransparency = 1
	cdLbl.Font = Enum.Font.FredokaOne
	cdLbl.Text = ""
	cdLbl.TextColor3 = Color3.new(1, 1, 1)
	cdLbl.TextSize = 18
	cdLbl.TextStrokeTransparency = 0.25
	cdLbl.ZIndex = 6
	cdLbl.Visible = false
	cdLbl.Parent = card

	if onClick then
		local hitBtn = Instance.new("TextButton")
		hitBtn.Size = UDim2.fromScale(1, 1)
		hitBtn.BackgroundTransparency = 1
		hitBtn.Text = ""
		hitBtn.AutoButtonColor = false
		hitBtn.ZIndex = 7
		bindInstantCombatButton(hitBtn, onClick)
		JuicyUI.AttachSmooth(card, { HoverScale = 1.06, PressScale = 0.92 })
		hitBtn.Parent = card
	end

	return {
		Frame = card,
		Stroke = stroke,
		Curtain = curtain,
		CdLabel = cdLbl,
		SubLabel = subLbl,
		NameLabel = nameLbl,
		KeyBadge = keyBadge,
	}
end

function BattleHUD.Create(screenGui: ScreenGui, cbs: BattleHUDCallbacks): BattleHUDHandle
	local localPlayer = Players.LocalPlayer
	local isTouchDevice = UserInputService.TouchEnabled
	local isTouchOnly = isTouchDevice and not UserInputService.KeyboardEnabled

	local root = Instance.new("Frame")
	root.Name = "BattleHUDRoot"
	root.Size = UDim2.fromScale(1, 1)
	root.BackgroundTransparency = 1
	root.Visible = false
	root.ZIndex = 12
	root.Parent = screenGui

	-- Botão compacto "Sair da Arena" visível apenas dentro da Arena
	local exitBtn = Instance.new("TextButton")
	exitBtn.Name = "ExitArenaBtn"
	exitBtn.Size = UDim2.fromOffset(146, 36)
	exitBtn.Position = UDim2.new(1, -18, 0, 14)
	exitBtn.AnchorPoint = Vector2.new(1, 0)
	exitBtn.BackgroundColor3 = Color3.fromRGB(32, 18, 24)
	exitBtn.BackgroundTransparency = 0.08
	exitBtn.Font = Enum.Font.GothamBlack
	exitBtn.Text = ""
	exitBtn.BorderSizePixel = 0
	exitBtn.Visible = false
	exitBtn.ZIndex = 15
	local exitFace = JuicyUI.ApplyJuicyButtonLook(exitBtn, UITheme.JuicyPalettes.Crimson, {
		CornerRadius = 10,
		OuterStroke = 3.2,
		InnerStroke = 2.6,
		LipHeight = 4,
	})
	local exitLbl = Instance.new("TextLabel")
	exitLbl.Size = UDim2.fromScale(1, 1)
	exitLbl.BackgroundTransparency = 1
	exitLbl.Font = Enum.Font.FredokaOne
	exitLbl.Text = if PvpConfig.ARENA_LEGACY_ENABLED then "↩ Sair da Arena" else "🛡 Desligar PvP"
	exitLbl.TextColor3 = Color3.new(1, 1, 1)
	exitLbl.TextSize = 14
	exitLbl.ZIndex = 5
	UITheme.AddTextOutline(exitLbl, 2.2)
	exitLbl.Parent = exitFace
	JuicyUI.AttachSmooth(exitBtn, { HoverScale = 1.07, PressScale = 0.92 })
	exitBtn.MouseButton1Click:Connect(cbs.OnExitArena)
	exitBtn.Parent = root

	-- Container inferior (centralizado na Arena; canto inferior direito compacto no Lobby)
	local dock = Instance.new("Frame")
	dock.Name = "CombatDock"
	dock.Size = UDim2.fromOffset(528, 122)
	dock.Position = UDim2.new(0.5, 0, 1, -16)
	dock.AnchorPoint = Vector2.new(0.5, 1)
	dock.BackgroundTransparency = 1
	dock.ZIndex = 14
	dock.Parent = root

	local dockScale = Instance.new("UIScale")
	dockScale.Scale = 1
	dockScale.Parent = dock

	-- ── 1. BARRA DE VIDA (HP) ─────────────────────────────────────────────────
	local hpBg = Instance.new("Frame")
	hpBg.Name = "HPTrack"
	hpBg.Size = UDim2.new(1, 0, 0, 22)
	hpBg.Position = UDim2.fromOffset(0, 0)
	hpBg.BackgroundColor3 = Color3.fromRGB(16, 17, 24)
	hpBg.BackgroundTransparency = 0.08
	hpBg.ClipsDescendants = true
	hpBg.BorderSizePixel = 0
	UITheme.Corner(hpBg, 7)
	local hpStroke = UITheme.Stroke(hpBg, Color3.fromRGB(70, 78, 98), 1.5, 0.15)
	hpBg.Parent = dock

	local hpGhost = Instance.new("Frame")
	hpGhost.Name = "HPGhost"
	hpGhost.Size = UDim2.fromScale(1, 1)
	hpGhost.BackgroundColor3 = Color3.fromRGB(255, 95, 105)
	hpGhost.BorderSizePixel = 0
	hpGhost.ZIndex = 2
	UITheme.Corner(hpGhost, 7)
	hpGhost.Parent = hpBg

	local hpFill = Instance.new("Frame")
	hpFill.Name = "HPFill"
	hpFill.Size = UDim2.fromScale(1, 1)
	hpFill.BackgroundColor3 = Color3.fromRGB(68, 222, 126)
	hpFill.BorderSizePixel = 0
	hpFill.ZIndex = 3
	UITheme.Corner(hpFill, 7)
	UITheme.ApplyGradient(hpFill, Color3.fromRGB(92, 238, 146), Color3.fromRGB(48, 182, 98), 90)
	hpFill.Parent = hpBg

	local hpText = Instance.new("TextLabel")
	hpText.Size = UDim2.fromScale(1, 1)
	hpText.BackgroundTransparency = 1
	hpText.Font = Enum.Font.GothamBlack
	hpText.Text = "HP 100 / 100"
	hpText.TextColor3 = Color3.new(1, 1, 1)
	hpText.TextSize = 12
	hpText.TextStrokeTransparency = 0.25
	hpText.ZIndex = 5
	hpText.Parent = hpBg

	-- ── 2. BARRA DE STAMINA ──────────────────────────────────────────────────
	local stamBg = Instance.new("Frame")
	stamBg.Name = "StaminaTrack"
	stamBg.Size = UDim2.new(1, 0, 0, 14)
	stamBg.Position = UDim2.fromOffset(0, 26)
	stamBg.BackgroundColor3 = Color3.fromRGB(16, 17, 24)
	stamBg.BackgroundTransparency = 0.10
	stamBg.ClipsDescendants = true
	stamBg.BorderSizePixel = 0
	UITheme.Corner(stamBg, 5)
	local stamStroke = UITheme.Stroke(stamBg, Color3.fromRGB(58, 76, 98), 1.2, 0.2)
	stamBg.Parent = dock

	local stamFill = Instance.new("Frame")
	stamFill.Name = "StaminaFill"
	stamFill.Size = UDim2.fromScale(1, 1)
	stamFill.BackgroundColor3 = Color3.fromRGB(64, 198, 255)
	stamFill.BorderSizePixel = 0
	stamFill.ZIndex = 3
	UITheme.Corner(stamFill, 5)
	UITheme.ApplyGradient(stamFill, Color3.fromRGB(98, 224, 255), Color3.fromRGB(44, 142, 235), 90)
	stamFill.Parent = stamBg

	local stamText = Instance.new("TextLabel")
	stamText.Size = UDim2.fromScale(1, 1)
	stamText.BackgroundTransparency = 1
	stamText.Font = Enum.Font.GothamBold
	stamText.Text = "STAMINA 100 / 100"
	stamText.TextColor3 = Color3.fromRGB(232, 248, 255)
	stamText.TextSize = 10
	stamText.TextStrokeTransparency = 0.35
	stamText.ZIndex = 5
	stamText.Parent = stamBg

	-- ── 3. HOTBAR DE COMBATE (Gear + Skill 1 [E] + Skill 2 [R] + Block [F] + Dash [Q]) ──
	local hotbar = Instance.new("Frame")
	hotbar.Name = "HotbarRow"
	hotbar.Size = UDim2.new(1, 0, 0, 64)
	hotbar.Position = UDim2.fromOffset(0, 48)
	hotbar.BackgroundTransparency = 1
	hotbar.Parent = dock

	local list = Instance.new("UIListLayout")
	list.FillDirection = Enum.FillDirection.Horizontal
	list.HorizontalAlignment = Enum.HorizontalAlignment.Center
	list.VerticalAlignment = Enum.VerticalAlignment.Center
	list.Padding = UDim.new(0, 7)
	list.SortOrder = Enum.SortOrder.LayoutOrder
	list.Parent = hotbar

	-- Slot 0: Card da Gear equipada
	local gearCard = Instance.new("Frame")
	gearCard.Name = "GearSlot"
	gearCard.Size = UDim2.fromOffset(124, 62)
	gearCard.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
	gearCard.BackgroundTransparency = 0.06
	gearCard.BorderSizePixel = 0
	gearCard.LayoutOrder = 1
	UITheme.Corner(gearCard, 10)
	local gearStroke = UITheme.Stroke(gearCard, UITheme.Colors.WarmGold, 1.5, 0.18)
	gearCard.Parent = hotbar

	local gearThumb = Instance.new("ImageLabel")
	gearThumb.Size = UDim2.fromOffset(40, 40)
	gearThumb.Position = UDim2.fromOffset(6, 11)
	gearThumb.BackgroundColor3 = Color3.fromRGB(24, 27, 38)
	gearThumb.ScaleType = Enum.ScaleType.Fit
	gearThumb.BorderSizePixel = 0
	UITheme.Corner(gearThumb, 7)
	gearThumb.Parent = gearCard

	local gearNameLbl = Instance.new("TextLabel")
	gearNameLbl.Size = UDim2.new(1, -54, 0, 30)
	gearNameLbl.Position = UDim2.fromOffset(50, 7)
	gearNameLbl.BackgroundTransparency = 1
	gearNameLbl.Font = Enum.Font.GothamBlack
	gearNameLbl.Text = "Sem Gear"
	gearNameLbl.TextColor3 = UITheme.Colors.TextPrimary
	gearNameLbl.TextSize = 10
	gearNameLbl.TextWrapped = true
	gearNameLbl.TextTruncate = Enum.TextTruncate.AtEnd
	gearNameLbl.TextXAlignment = Enum.TextXAlignment.Left
	gearNameLbl.Parent = gearCard

	local gearTagLbl = Instance.new("TextLabel")
	gearTagLbl.Size = UDim2.new(1, -54, 0, 16)
	gearTagLbl.Position = UDim2.fromOffset(50, 40)
	gearTagLbl.BackgroundTransparency = 1
	gearTagLbl.Font = Enum.Font.GothamBold
	gearTagLbl.Text = "M1 • M2"
	gearTagLbl.TextColor3 = UITheme.Colors.WarmGold
	gearTagLbl.TextSize = 9
	gearTagLbl.TextTruncate = Enum.TextTruncate.AtEnd
	gearTagLbl.TextXAlignment = Enum.TextXAlignment.Left
	gearTagLbl.Parent = gearCard

	local skill1Slot = makeSlot(
		hotbar,
		"Skill1Slot",
		"E",
		"Skill 1",
		"--",
		Color3.fromRGB(100, 210, 255),
		110,
		2,
		function()
			cbs.OnTriggerSkill(1)
		end
	)
	local skill2Slot = makeSlot(
		hotbar,
		"Skill2Slot",
		"R",
		"Skill 2",
		"--",
		Color3.fromRGB(255, 185, 82),
		110,
		3,
		function()
			cbs.OnTriggerSkill(2)
		end
	)
	local blockSlot =
		makeSlot(hotbar, "BlockSlot", "F", "Bloqueio", "Segurar", Color3.fromRGB(130, 195, 255), 80, 4, nil)
	local blockTouchActive = false
	local blockInputObj: InputObject? = nil
	local function releaseTouchBlock()
		if not blockTouchActive then return end
		blockTouchActive = false
		blockInputObj = nil
		if cbs.OnBlockChanged then cbs.OnBlockChanged(false) end
	end

	local globalBlockEndConn: RBXScriptConnection? = nil
	if cbs.OnBlockChanged then
		local blockHit = Instance.new("TextButton")
		blockHit.Size = UDim2.fromScale(1, 1)
		blockHit.BackgroundTransparency = 1
		blockHit.Text = ""
		blockHit.AutoButtonColor = false
		blockHit.ZIndex = 7
		blockHit.InputBegan:Connect(function(input: InputObject)
			if
				input.UserInputType == Enum.UserInputType.Touch
				or input.UserInputType == Enum.UserInputType.MouseButton1
			then
				blockTouchActive = true
				blockInputObj = input
				cbs.OnBlockChanged(true)
			end
		end)
		blockHit.InputEnded:Connect(function(input: InputObject)
			if
				input.UserInputType == Enum.UserInputType.Touch
				or input.UserInputType == Enum.UserInputType.MouseButton1
			then
				releaseTouchBlock()
			end
		end)
		blockHit.Parent = blockSlot.Frame

		globalBlockEndConn = UserInputService.InputEnded:Connect(function(input: InputObject)
			if not blockTouchActive then return end
			if input == blockInputObj or input.UserInputType == Enum.UserInputType.MouseButton1 then
				releaseTouchBlock()
			end
		end)
	end

	local dashSlot = makeSlot(
		hotbar,
		"DashSlot",
		"Q",
		"Dash",
		if isTouchOnly then "Mover" else "WASD",
		Color3.fromRGB(145, 240, 180),
		80,
		5,
		cbs.OnDash
	)

	if isTouchOnly then
		for _, slot in ipairs({ skill1Slot, skill2Slot, blockSlot, dashSlot }) do
			slot.KeyBadge.Visible = false
			slot.SubLabel.Position = UDim2.fromOffset(8, 6)
			slot.SubLabel.Size = UDim2.new(1, -16, 0, 16)
		end
	end

	-- ── 4. CONTROLES TOUCH DEDICADOS PARA MOBILE (M1, M2, Lock, Run) ───────────
	local mobileCluster: Frame? = nil
	local mobileClusterScale: UIScale? = nil
	local lockBtn: TextButton? = nil
	local lockStroke: UIStroke? = nil
	local sprintBtn: TextButton? = nil
	local sprintStroke: UIStroke? = nil
	local lockColor = Color3.fromRGB(145, 210, 255)
	local sprintColor = Color3.fromRGB(115, 240, 165)

	local function applyToggleStyle(
		btn: TextButton?,
		stroke: UIStroke?,
		accent: Color3,
		activeBg: Color3,
		active: boolean
	)
		if not btn or not stroke then return end
		if active then
			btn.BackgroundColor3 = activeBg
			btn.BackgroundTransparency = 0.04
			btn.TextColor3 = Color3.new(1, 1, 1)
			stroke.Thickness = 2.6
			stroke.Transparency = 0
		else
			btn.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
			btn.BackgroundTransparency = 0.14
			btn.TextColor3 = accent
			stroke.Thickness = 1.8
			stroke.Transparency = 0.18
		end
	end

	if isTouchDevice then
		local cluster = Instance.new("Frame")
		cluster.Name = "MobileCombatCluster"
		cluster.Size = UDim2.fromOffset(166, 166)
		cluster.Position = UDim2.new(1, -16, 1, -156)
		cluster.AnchorPoint = Vector2.new(1, 1)
		cluster.BackgroundTransparency = 1
		cluster.ZIndex = 16
		cluster.Parent = root
		mobileCluster = cluster

		local mScale = Instance.new("UIScale")
		mScale.Scale = 1
		mScale.Parent = cluster
		mobileClusterScale = mScale

		local function makeTouchBtn(
			name: string,
			label: string,
			size: number,
			pos: UDim2,
			accent: Color3,
			cb: (() -> ())?,
			instant: boolean
		): (TextButton?, UIStroke?)
			if not cb then return nil, nil end
			local btn = Instance.new("TextButton")
			btn.Name = name
			btn.Size = UDim2.fromOffset(size, size)
			btn.Position = pos
			btn.BackgroundColor3 = Color3.fromRGB(16, 18, 26)
			btn.BackgroundTransparency = 0.14
			btn.AutoButtonColor = false
			btn.Font = Enum.Font.GothamBlack
			btn.Text = label
			btn.TextColor3 = accent
			btn.TextSize = if size >= 70 then 16 else 12
			btn.BorderSizePixel = 0
			btn.ZIndex = 16
			UITheme.Corner(btn, math.floor(size / 2))
			local st = UITheme.Stroke(btn, accent, 1.8, 0.18)
			if instant then
				bindInstantCombatButton(btn, cb)
			else
				btn.MouseButton1Click:Connect(cb)
			end
			btn.Parent = cluster
			return btn, st
		end

		makeTouchBtn(
			"MobileAttackBtn",
			"M1",
			72,
			UDim2.fromOffset(88, 88),
			Color3.fromRGB(255, 118, 124),
			cbs.OnAttack,
			true
		)
		makeTouchBtn(
			"MobileHeavyBtn",
			"M2",
			56,
			UDim2.fromOffset(20, 100),
			Color3.fromRGB(255, 188, 92),
			cbs.OnHeavy,
			true
		)

		lockBtn, lockStroke = makeTouchBtn("MobileLockBtn", "LOCK", 50, UDim2.fromOffset(102, 24), lockColor, function()
			if cbs.OnToggleLock then
				local nextState = cbs.OnToggleLock()
				if type(nextState) == "boolean" then
					applyToggleStyle(lockBtn, lockStroke, lockColor, Color3.fromRGB(28, 72, 108), nextState)
				end
			end
		end, false)

		sprintBtn, sprintStroke = makeTouchBtn(
			"MobileSprintBtn",
			"RUN",
			50,
			UDim2.fromOffset(38, 36),
			sprintColor,
			function()
				if cbs.OnToggleSprint then
					local nextState = cbs.OnToggleSprint()
					if type(nextState) == "boolean" then
						applyToggleStyle(sprintBtn, sprintStroke, sprintColor, Color3.fromRGB(24, 82, 54), nextState)
					end
				end
			end,
			false
		)
	end

	local inBattleZone = false
	local isMenuOpen = false
	local lastGearVisible = false
	local lastLockVisual: boolean? = nil
	local lastSprintVisual: boolean? = nil
	local cachedInv: any = nil
	local lastHp = -1
	local trackedHum: Humanoid? = nil
	local hpConn: RBXScriptConnection? = nil

	local function updateDockPlacement(gearVisible: boolean)
		lastGearVisible = gearVisible
		local shouldShow = inBattleZone and not isMenuOpen
		root.Visible = shouldShow
		exitBtn.Visible = inBattleZone and not isMenuOpen
		if not shouldShow then releaseTouchBlock() end

		local vp = screenGui.AbsoluteSize
		local vpX = math.max(320, vp.X)
		local vpY = math.max(320, vp.Y)

		if mobileCluster and mobileClusterScale then
			if vpY < 500 then
				mobileCluster.Position = UDim2.new(1, -12, 1, -124)
				mobileClusterScale.Scale = if vpY < 420 then 0.82 else 0.90
			else
				mobileCluster.Position = UDim2.new(1, -16, 1, -156)
				mobileClusterScale.Scale = 1.0
			end
		end

		if not isTouchDevice and vpX >= 900 then
			if inBattleZone then
				dock.Position = UDim2.new(0.5, 0, 1, -16)
				dock.AnchorPoint = Vector2.new(0.5, 1)
				dockScale.Scale = 1.0
			else
				-- No Lobby fica compacto no canto inferior direito para nunca sobrepor o dock de Roll
				dock.Position = UDim2.new(1, -16, 1, -16)
				dock.AnchorPoint = Vector2.new(1, 1)
				dockScale.Scale = 0.84
			end
		else
			if inBattleZone then
				if isTouchDevice and vpX < 620 then
					dock.Position = UDim2.new(0.5, 0, 0, 58)
					dock.AnchorPoint = Vector2.new(0.5, 0)
					dockScale.Scale = math.clamp((vpX - 20) / 528, 0.60, 0.82)
				else
					local reservedSides = if isTouchDevice then 312 else 32
					local availW = math.max(280, vpX - reservedSides)
					dockScale.Scale = math.clamp(availW / 528, 0.56, 0.90)
					dock.Position = UDim2.new(0.5, if isTouchDevice then -10 else 0, 1, -10)
					dock.AnchorPoint = Vector2.new(0.5, 1)
				end
			else
				if isTouchDevice then
					dock.Position = UDim2.new(0.5, 0, 0, if vpX < 680 then 96 else 10)
					dock.AnchorPoint = Vector2.new(0.5, 0)
					dockScale.Scale = math.clamp((vpX - 220) / 528, 0.52, 0.72)
				else
					dock.Position = UDim2.new(1, -12, 1, -12)
					dock.AnchorPoint = Vector2.new(1, 1)
					dockScale.Scale = math.clamp((vpX - 420) / 528, 0.58, 0.82)
				end
			end
		end
	end

	local vpSizeConn = screenGui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		updateDockPlacement(lastGearVisible)
	end)

	local function refreshGearCards()
		local char = localPlayer.Character
		local attrId = if char then tostring(char:GetAttribute("EquippedGearId") or "") else ""
		local invGearId = if cachedInv and cachedInv.EquippedGearId then tostring(cachedInv.EquippedGearId) else ""
		local activeId = if attrId ~= "" then attrId else invGearId
		local weapon = if activeId ~= "" then WeaponsData.GetById(activeId) else nil

		if weapon then
			local r = Rarities[weapon.Rarity]
			local rCol = if r then r.Color else weapon.AccentColor
			gearThumb.Image = string.format("rbxthumb://type=Asset&id=%d&w=150&h=150", weapon.AssetModelId)
			gearNameLbl.Text = weapon.DisplayName
			gearTagLbl.Text = weapon.RoleTag .. " • " .. tostring(weapon.BaseDamage) .. " DMG"
			gearTagLbl.TextColor3 = rCol
			gearStroke.Color = rCol

			skill1Slot.NameLabel.Text = weapon.Skill1.Name
			skill1Slot.SubLabel.Text = if weapon.Skill1.StaminaCost > 0
				then (tostring(weapon.Skill1.StaminaCost) .. " STA")
				else "GRÁTIS"
			skill1Slot.Stroke.Color = weapon.AccentColor
			skill1Slot.KeyBadge.TextColor3 = weapon.AccentColor

			skill2Slot.NameLabel.Text = weapon.Skill2.Name
			skill2Slot.SubLabel.Text = if weapon.Skill2.StaminaCost > 0
				then (tostring(weapon.Skill2.StaminaCost) .. " STA")
				else "GRÁTIS"
			skill2Slot.Stroke.Color = weapon.SecondaryColor
			skill2Slot.KeyBadge.TextColor3 = weapon.SecondaryColor
		else
			gearThumb.Image = ""
			gearNameLbl.Text = "Punhos (TSB)"
			gearTagLbl.Text = "M1 • M2 • Wall"
			gearTagLbl.TextColor3 = UITheme.Colors.WarmGold
			gearStroke.Color = UITheme.Colors.Border

			skill1Slot.NameLabel.Text = "Sem Skill"
			skill1Slot.SubLabel.Text = "--"
			skill2Slot.NameLabel.Text = "Sem Skill"
			skill2Slot.SubLabel.Text = "--"
		end

		local gearVis = char ~= nil and char:GetAttribute("GearVisible") == true
		updateDockPlacement(gearVis)
	end

	local function updateHpBar(hum: Humanoid)
		local hp = math.max(0, hum.Health)
		local maxHp = math.max(1, hum.MaxHealth)
		local frac = math.clamp(hp / maxHp, 0, 1)

		hpText.Text = string.format("HP %d / %d", math.floor(hp + 0.5), math.floor(maxHp + 0.5))
		local barCol = if frac > 0.55
			then Color3.fromRGB(68, 222, 126)
			elseif frac > 0.25 then Color3.fromRGB(245, 198, 66)
			else Color3.fromRGB(235, 68, 82)
		hpFill.BackgroundColor3 = barCol
		TweenService:Create(hpFill, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = UDim2.fromScale(frac, 1),
		}):Play()
		TweenService:Create(hpGhost, TweenInfo.new(0.45, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = UDim2.fromScale(frac, 1),
		}):Play()

		if lastHp >= 0 and hp < lastHp - 0.5 then
			hpStroke.Color = Color3.fromRGB(255, 70, 86)
			TweenService:Create(hpStroke, TweenInfo.new(0.32), { Color = Color3.fromRGB(70, 78, 98) }):Play()
		end
		lastHp = hp
	end

	local function bindCharacter(char: Model?)
		if hpConn then
			hpConn:Disconnect()
			hpConn = nil
		end
		trackedHum = nil
		lastHp = -1
		if not char then
			refreshGearCards()
			return
		end
		local hum = char:FindFirstChildOfClass("Humanoid") or char:WaitForChild("Humanoid", 4)
		if hum and hum:IsA("Humanoid") then
			trackedHum = hum
			lastHp = hum.Health
			updateHpBar(hum)
			hpConn = hum.HealthChanged:Connect(function()
				if trackedHum == hum then updateHpBar(hum) end
			end)
		end
		char:GetAttributeChangedSignal("GearVisible"):Connect(refreshGearCards)
		char:GetAttributeChangedSignal("EquippedGearId"):Connect(refreshGearCards)
		refreshGearCards()
	end

	local function updateSlotCooldown(slot: CooldownSlotUI, cdEnd: number, cdDur: number, nowServer: number)
		local rem = cdEnd - nowServer
		if rem > 0.05 and cdDur > 0.05 then
			local ratio = math.clamp(rem / cdDur, 0, 1)
			slot.Curtain.Visible = true
			slot.Curtain.Size = UDim2.fromScale(1, ratio)
			slot.CdLabel.Visible = true
			slot.CdLabel.Text = if rem >= 10 then string.format("%ds", math.ceil(rem)) else string.format("%.1fs", rem)
		else
			slot.Curtain.Visible = false
			slot.CdLabel.Visible = false
		end
	end

	local renderConn = RunService.RenderStepped:Connect(function()
		if not root.Visible then return end
		local char = localPlayer.Character
		if not char then return end

		local stam = tonumber(char:GetAttribute("CombatStamina")) or 100
		local maxStam = math.max(1, tonumber(char:GetAttribute("CombatMaxStamina")) or 100)
		local stamFrac = math.clamp(stam / maxStam, 0, 1)
		stamFill.Size = UDim2.fromScale(stamFrac, 1)
		stamText.Text = string.format("STAMINA %d / %d", math.floor(stam + 0.5), math.floor(maxStam + 0.5))

		local serverNow = workspace:GetServerTimeNow()
		updateSlotCooldown(
			skill1Slot,
			tonumber(char:GetAttribute("Skill1CdEnd")) or 0,
			tonumber(char:GetAttribute("Skill1CdDur")) or 1,
			serverNow
		)
		updateSlotCooldown(
			skill2Slot,
			tonumber(char:GetAttribute("Skill2CdEnd")) or 0,
			tonumber(char:GetAttribute("Skill2CdDur")) or 1,
			serverNow
		)

		local isRag = char:GetAttribute("CombatRagdolled") == true
		if isRag then
			dashSlot.NameLabel.Text = "EVASIVE"
			dashSlot.KeyBadge.TextColor3 = UITheme.Colors.Gold
			dashSlot.Stroke.Color = UITheme.Colors.Gold
			updateSlotCooldown(
				dashSlot,
				tonumber(char:GetAttribute("EvasiveCdEnd")) or 0,
				tonumber(char:GetAttribute("EvasiveCdDur")) or 25,
				serverNow
			)
		else
			dashSlot.NameLabel.Text = "Dash"
			dashSlot.KeyBadge.TextColor3 = Color3.fromRGB(145, 240, 180)
			dashSlot.Stroke.Color = Color3.fromRGB(145, 240, 180)
			updateSlotCooldown(
				dashSlot,
				tonumber(char:GetAttribute("DashCdEnd")) or 0,
				tonumber(char:GetAttribute("DashCdDur")) or 1.8,
				serverNow
			)
		end

		local isBlocking = char:GetAttribute("CombatBlocking") == true
		blockSlot.Frame.BackgroundColor3 = if isBlocking then Color3.fromRGB(28, 52, 86) else Color3.fromRGB(16, 18, 26)
		blockSlot.Stroke.Thickness = if isBlocking then 2.2 else 1.5

		if lockBtn and cbs.IsShiftLocked then
			local locked = cbs.IsShiftLocked()
			if locked ~= lastLockVisual then
				lastLockVisual = locked
				applyToggleStyle(lockBtn, lockStroke, lockColor, Color3.fromRGB(28, 72, 108), locked)
			end
		end
		if sprintBtn and cbs.IsSprinting then
			local sprinting = cbs.IsSprinting()
			if sprinting ~= lastSprintVisual then
				lastSprintVisual = sprinting
				applyToggleStyle(sprintBtn, sprintStroke, sprintColor, Color3.fromRGB(24, 82, 54), sprinting)
			end
		end
	end)

	local charAddedConn = localPlayer.CharacterAdded:Connect(function(ch)
		task.defer(function()
			bindCharacter(ch)
		end)
	end)
	if localPlayer.Character then bindCharacter(localPlayer.Character) end

	return {
		SetZone = function(inBattle: boolean)
			inBattleZone = inBattle
			refreshGearCards()
		end,
		SetMenuOpen = function(open: boolean)
			isMenuOpen = open
			refreshGearCards()
		end,
		UpdateInventory = function(inv: any)
			cachedInv = inv
			refreshGearCards()
		end,
		FlashStaminaDenied = function()
			stamStroke.Color = UITheme.Colors.DangerRed
			stamFill.BackgroundColor3 = UITheme.Colors.DangerRed
			TweenService:Create(stamStroke, TweenInfo.new(0.35), { Color = Color3.fromRGB(58, 76, 98) }):Play()
			TweenService:Create(stamFill, TweenInfo.new(0.35), { BackgroundColor3 = Color3.fromRGB(64, 198, 255) })
				:Play()
		end,
		FlashGuardBreak = function()
			blockSlot.Stroke.Color = UITheme.Colors.DangerRed
			TweenService:Create(blockSlot.Stroke, TweenInfo.new(0.55), { Color = Color3.fromRGB(130, 195, 255) }):Play()
		end,
		Destroy = function()
			if hpConn then hpConn:Disconnect() end
			if globalBlockEndConn then globalBlockEndConn:Disconnect() end
			vpSizeConn:Disconnect()
			renderConn:Disconnect()
			charAddedConn:Disconnect()
			if root.Parent then root:Destroy() end
		end,
	}
end

return BattleHUD
