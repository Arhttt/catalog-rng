--!strict
-- UIController.luau
-- Coordenador enxuto da UI Dark Obsidian: conecta MiniHUD, SidebarShell (TitleBar + 3 Cards + Keycap Footer),
-- Views modulares, RollAnimator, BattleHUD e ProximityPrompts do Lobby.

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local EconomyConfig = require(Config:WaitForChild("EconomyConfig"))
local Rarities = require(Config:WaitForChild("Rarities"))
local SkillTreeConfig = require(Config:WaitForChild("SkillTreeConfig"))
local RemotesRegistry = require(ReplicatedStorage:WaitForChild("RemotesRegistry"))
local VFXHelper = require(ReplicatedStorage:WaitForChild("Utility"):WaitForChild("VFXHelper"))

local UIFolder = script.Parent.Parent:WaitForChild("UI")
local ViewsFolder = UIFolder:WaitForChild("Views")

local UITheme = require(UIFolder:WaitForChild("UITheme"))
local MiniHUDBuilder = require(UIFolder:WaitForChild("MiniHUDBuilder"))
local BattleHUD = require(UIFolder:WaitForChild("BattleHUD"))
local SidebarShell = require(UIFolder:WaitForChild("SidebarShell"))
local RollAnimator = require(UIFolder:WaitForChild("RollAnimator"))
local LoadingScreen = require(UIFolder:WaitForChild("LoadingScreen"))
local CodesModal = require(UIFolder:WaitForChild("CodesModal"))
local PvpHUD = require(UIFolder:WaitForChild("PvpHUD"))

local ViewHelpers = require(ViewsFolder:WaitForChild("ViewHelpers"))
local RollView = require(ViewsFolder:WaitForChild("RollView"))
local SkillTreeView = require(ViewsFolder:WaitForChild("SkillTreeView"))
local ForgeView = require(ViewsFolder:WaitForChild("ForgeView"))
local InventoryViews = require(ViewsFolder:WaitForChild("InventoryViews"))
local SkinsView = require(ViewsFolder:WaitForChild("SkinsView"))
local CollectionViews = require(ViewsFolder:WaitForChild("CollectionViews"))
local ShopView = require(ViewsFolder:WaitForChild("ShopView"))

local ZoneController = require(script.Parent:WaitForChild("ZoneController"))
local RollController = require(script.Parent:WaitForChild("RollController"))

type TabId = SidebarShell.TabId

local localPlayer = Players.LocalPlayer
local cachedInventory: any = nil
local currentTab: TabId = "Cosmetics"
local isMenuOpen = false

local UIController = {}

function UIController.Init()
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	local remotes = RemotesRegistry.Get()

	local screenGui = Instance.new("ScreenGui")
	screenGui.Name = "CatalogRNG_UI"
	screenGui.DisplayOrder = 10
	screenGui.ResetOnSpawn = false
	screenGui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	screenGui.Parent = playerGui
	PvpHUD.Create(playerGui)

	local shell: SidebarShell.ShellHandle
	local miniHud: MiniHUDBuilder.MiniHUDHandle
	local battleHud: BattleHUD.BattleHUDHandle
	local codesModal: CodesModal.CodesModalHandle
	local viewCtx: ViewHelpers.ViewContext

	local function refreshContent()
		if miniHud and viewCtx then miniHud.SetQuickMachine(viewCtx.SelectedMachine) end
		shell.SetActiveTab(currentTab)
		shell.SetNavBarHidden(currentTab == "Skins" and viewCtx.EditingSkin)
		local body = shell.ContentBody
		if currentTab == "Roll" then
			RollView.Render(body, viewCtx)
		elseif currentTab == "Skills" then
			SkillTreeView.Render(body, viewCtx)
		elseif currentTab == "Forge" then
			ForgeView.Render(body, viewCtx)
		elseif currentTab == "Gears" then
			InventoryViews.RenderGears(body, viewCtx)
		elseif currentTab == "Cosmetics" then
			InventoryViews.RenderCosmetics(body, viewCtx)
		elseif currentTab == "Items" then
			InventoryViews.RenderItems(body, viewCtx)
		elseif currentTab == "Skins" then
			SkinsView.Render(body, viewCtx)
		elseif currentTab == "Index" then
			CollectionViews.RenderIndex(body, viewCtx)
		elseif currentTab == "Potions" then
			ShopView.Render(body, viewCtx)
		end
	end

	local autoRollEnabled = false
	local autoRollToken = 0
	local pityWarnAck: { [string]: string } = {}
	local activePityModal: Frame? = nil

	local function setAutoRoll(enabled: boolean)
		autoRollEnabled = enabled
		autoRollToken += 1
		if miniHud then miniHud.SetAutoRoll(enabled) end
	end

	local function getNextPityInfo(machineId: EconomyConfig.MachineId): (number, number, string)
		local cur = 0
		if cachedInventory and type(cachedInventory.PityCounters) == "table" then
			cur = tonumber(cachedInventory.PityCounters[machineId]) or 0
		end
		local tLeg = EconomyConfig.PityThresholds.Legendary
		local tMyt = EconomyConfig.PityThresholds.Mythic
		local tGod = EconomyConfig.PityThresholds.Godly
		if cur < tLeg then
			return cur, tLeg, "Lendário"
		elseif cur < tMyt then
			return cur, tMyt, "Mítico"
		else
			return cur, tGod, "Divino"
		end
	end

	local function confirmPityIfNeeded(machineId: EconomyConfig.MachineId, onProceed: () -> ())
		local cur, threshold, rarityLabel = getNextPityInfo(machineId)
		local remaining = threshold - cur
		local rollCount = SkillTreeConfig.GetRollCount(if cachedInventory then cachedInventory.SkillTree else nil)

		-- Reseta confirmação quando o Pity for zerado (longe dos últimos 10 giros)
		if remaining > 10 then
			pityWarnAck[machineId] = ""
			onProceed()
			return
		end

		local stage = if remaining <= rollCount then "next" else "ten"
		local ackKey = tostring(threshold) .. "_" .. stage
		if pityWarnAck[machineId] == ackKey then
			onProceed()
			return
		end

		-- Pausa o Auto-Roll para o jogador decidir com calma
		if autoRollEnabled then setAutoRoll(false) end
		if activePityModal and activePityModal.Parent then return end

		local machine = EconomyConfig.Machines[machineId]
		local mName = if machine then machine.DisplayName else tostring(machineId)
		local isNext = (stage == "next")

		local overlay = Instance.new("Frame")
		overlay.Name = "PityConfirmOverlay"
		overlay.Size = UDim2.fromScale(1, 1)
		overlay.BackgroundColor3 = Color3.new(0, 0, 0)
		overlay.BackgroundTransparency = 0.45
		overlay.BorderSizePixel = 0
		overlay.ZIndex = 90
		overlay.Parent = screenGui
		activePityModal = overlay

		local card = Instance.new("Frame")
		card.Name = "Card"
		card.Size = UDim2.new(0.92, 0, 0, 210)
		card.Position = UDim2.fromScale(0.5, 0.5)
		card.AnchorPoint = Vector2.new(0.5, 0.5)
		card.BackgroundColor3 = Color3.fromRGB(20, 24, 36)
		card.BorderSizePixel = 0
		card.ZIndex = 91
		UITheme.Corner(card, 14)
		UITheme.Stroke(card, if isNext then UITheme.Colors.Gold else UITheme.Colors.WarmGold, 2.0)
		local cardSizeConstraint = Instance.new("UISizeConstraint")
		cardSizeConstraint.MaxSize = Vector2.new(420, 230)
		cardSizeConstraint.MinSize = Vector2.new(280, 190)
		cardSizeConstraint.Parent = card
		card.Parent = overlay

		local titleLbl = Instance.new("TextLabel")
		titleLbl.Size = UDim2.new(1, -32, 0, 34)
		titleLbl.Position = UDim2.fromOffset(16, 18)
		titleLbl.BackgroundTransparency = 1
		titleLbl.Font = Enum.Font.FredokaOne
		titleLbl.TextSize = 22
		titleLbl.TextColor3 = UITheme.Colors.Gold
		titleLbl.Text = if isNext then "PRÓXIMO GIRO É PITY!" else "PITY CHEGANDO!"
		titleLbl.ZIndex = 92
		titleLbl.Parent = card

		local bodyLbl = Instance.new("TextLabel")
		bodyLbl.Size = UDim2.new(1, -36, 0, 74)
		bodyLbl.Position = UDim2.fromOffset(18, 58)
		bodyLbl.BackgroundTransparency = 1
		bodyLbl.Font = Enum.Font.GothamMedium
		bodyLbl.TextSize = 15
		bodyLbl.TextWrapped = true
		bodyLbl.TextColor3 = UITheme.Colors.TextPrimary
		bodyLbl.Text = if isNext
			then string.format(
				"O próximo giro vai ser o Pity %s (%d/%d) na %s!\nQuer girar agora?",
				rarityLabel,
				cur,
				threshold,
				mName
			)
			else string.format(
				"Faltam apenas %d giros para o Pity %s (%d/%d) na %s!\nQuer continuar girando?",
				remaining,
				rarityLabel,
				cur,
				threshold,
				mName
			)
		bodyLbl.ZIndex = 92
		bodyLbl.Parent = card

		local btnRow = Instance.new("Frame")
		btnRow.Size = UDim2.new(1, -36, 0, 44)
		btnRow.Position = UDim2.new(0, 18, 1, -60)
		btnRow.BackgroundTransparency = 1
		btnRow.ZIndex = 92
		btnRow.Parent = card

		local cancelBtn = Instance.new("TextButton")
		cancelBtn.Size = UDim2.fromScale(0.47, 1)
		cancelBtn.Position = UDim2.fromScale(0, 0)
		cancelBtn.BackgroundColor3 = Color3.fromRGB(44, 50, 68)
		cancelBtn.Font = Enum.Font.GothamBold
		cancelBtn.TextSize = 15
		cancelBtn.TextColor3 = UITheme.Colors.TextPrimary
		cancelBtn.Text = "Cancelar"
		cancelBtn.AutoButtonColor = true
		cancelBtn.BorderSizePixel = 0
		cancelBtn.ZIndex = 93
		UITheme.Corner(cancelBtn, 10)
		cancelBtn.Parent = btnRow

		local confirmBtn = Instance.new("TextButton")
		confirmBtn.Size = UDim2.fromScale(0.49, 1)
		confirmBtn.Position = UDim2.fromScale(0.51, 0)
		confirmBtn.BackgroundColor3 = UITheme.Colors.EquippedGreen
		confirmBtn.Font = Enum.Font.GothamBlack
		confirmBtn.TextSize = 15
		confirmBtn.TextColor3 = Color3.fromRGB(14, 24, 18)
		confirmBtn.Text = "Sim, Girar!"
		confirmBtn.AutoButtonColor = true
		confirmBtn.BorderSizePixel = 0
		confirmBtn.ZIndex = 93
		UITheme.Corner(confirmBtn, 10)
		confirmBtn.Parent = btnRow

		cancelBtn.MouseButton1Click:Connect(function()
			if activePityModal == overlay then activePityModal = nil end
			overlay:Destroy()
		end)

		confirmBtn.MouseButton1Click:Connect(function()
			pityWarnAck[machineId] = ackKey
			if activePityModal == overlay then activePityModal = nil end
			overlay:Destroy()
			onProceed()
		end)
	end

	local executeQuickRoll: (EconomyConfig.MachineId) -> ()

	local function runAutoRollLoop(myToken: number)
		task.spawn(function()
			while autoRollEnabled and autoRollToken == myToken do
				if ZoneController.IsInBattleZone() then
					setAutoRoll(false)
					return
				end

				-- Aguarda caso já esteja rolando uma animação
				while
					(RollController.IsRolling() or RollAnimator.IsPlaying())
					and autoRollEnabled
					and autoRollToken == myToken
				do
					task.wait(0.1)
				end
				if not autoRollEnabled or autoRollToken ~= myToken then return end

				local machineId: EconomyConfig.MachineId = miniHud.GetQuickMachine() :: any
				local curPity, thresholdPity = getNextPityInfo(machineId)
				local remPity = thresholdPity - curPity
				local rollCount =
					SkillTreeConfig.GetRollCount(if cachedInventory then cachedInventory.SkillTree else nil)
				if remPity <= 10 then
					local stage = if remPity <= rollCount then "next" else "ten"
					local ackKey = tostring(thresholdPity) .. "_" .. stage
					if pityWarnAck[machineId] ~= ackKey then
						confirmPityIfNeeded(machineId, function()
							setAutoRoll(true)
							runAutoRollLoop(autoRollToken)
						end)
						return
					end
				end

				local res = RollController.RequestRoll(machineId)
				if not autoRollEnabled or autoRollToken ~= myToken then return end

				if not res.Success then
					setAutoRoll(false)
					miniHud.ShowToast(
						"Auto Roll parado: " .. (res.Error or "Coins insuficientes."),
						UITheme.Colors.DangerRed
					)
					return
				end

				local autoCloseDelay, autoGap =
					SkillTreeConfig.GetAutoDelays(if cachedInventory then cachedInventory.SkillTree else nil)
				local spinDone = false
				RollAnimator.Play(screenGui, machineId, res, function()
					viewCtx.LastRollResult = res
					if isMenuOpen and not (currentTab == "Skins" and viewCtx.EditingSkin) then refreshContent() end
					spinDone = true
				end, {
					AutoCloseDelay = autoCloseDelay,
					OnStopAuto = function()
						setAutoRoll(false)
					end,
				}, function()
					executeQuickRoll(machineId)
				end)

				while not spinDone and autoRollToken == myToken do
					task.wait(0.06)
				end
				if not autoRollEnabled or autoRollToken ~= myToken then return end
				task.wait(autoGap)
			end
		end)
	end

	local function setMenuOpen(open: boolean, targetTab: TabId?)
		RollAnimator.SetHiddenForMenu(open)
		if open and codesModal then codesModal.Close() end
		if targetTab then
			currentTab = targetTab
			viewCtx.OddsMachine = nil
			viewCtx.EditingSkin = false
		end
		isMenuOpen = open
		shell.SetVisible(open)
		miniHud.SetVisible(not open)
		if battleHud then battleHud.SetMenuOpen(open) end
		if open then refreshContent() end
	end

	local function toggleArenaPortal()
		setMenuOpen(false)
		if ZoneController.IsInBattleZone() then
			ZoneController.RequestExitArena()
		else
			ZoneController.RequestEnterArena()
		end
	end

	local LocomotionController = require(script.Parent:WaitForChild("LocomotionController"))
	battleHud = BattleHUD.Create(screenGui, {
		OnExitArena = toggleArenaPortal,
		OnTriggerSkill = function(slot: number)
			if not ZoneController.IsInBattleZone() then return end
			local char = localPlayer.Character
			if not char or char:GetAttribute("GearVisible") ~= true then return end
			remotes.Combat.CombatAction:FireServer({
				Action = if slot == 1 then "Skill1" else "Skill2",
			})
		end,
		OnAttack = function()
			LocomotionController.TriggerAttack()
		end,
		OnHeavy = function()
			LocomotionController.TriggerHeavy()
		end,
		OnDash = function()
			LocomotionController.TriggerDash()
		end,
		OnBlockChanged = function(holding: boolean)
			LocomotionController.SetBlocking(holding)
		end,
		OnToggleLock = function()
			return LocomotionController.ToggleShiftLock()
		end,
		OnToggleSprint = function()
			return LocomotionController.ToggleSprint()
		end,
		IsSprinting = function()
			return LocomotionController.IsSprinting()
		end,
		IsShiftLocked = function()
			return LocomotionController.IsShiftLocked()
		end,
	})

	executeQuickRoll = function(machineId: EconomyConfig.MachineId)
		if RollController.IsRolling() then return end
		if RollAnimator.IsPlaying() and not RollAnimator.DismissIfRevealed() then return end
		confirmPityIfNeeded(machineId, function()
			if RollController.IsRolling() then return end
			if RollAnimator.IsPlaying() and not RollAnimator.DismissIfRevealed() then return end
			local res = RollController.RequestRoll(machineId)
			if not res.Success then
				miniHud.ShowToast(res.Error or "Coins insuficientes.", UITheme.Colors.DangerRed)
				return
			end
			RollAnimator.Play(
				screenGui,
				machineId,
				res,
				function()
					viewCtx.LastRollResult = res
					if isMenuOpen then refreshContent() end
				end,
				nil,
				function()
					executeQuickRoll(machineId)
				end
			)
		end)
	end

	miniHud = MiniHUDBuilder.Create(screenGui, {
		OnOpenTab = function(tabId)
			setMenuOpen(true, tabId)
		end,
		OnOpenCodes = function()
			setMenuOpen(false)
			codesModal.Open()
		end,
		OnQuickRoll = executeQuickRoll,
		OnToggleAutoRoll = function(enabled)
			if enabled then
				local total = 0
				if cachedInventory and type(cachedInventory.TotalRolls) == "table" then
					for _, c in pairs(cachedInventory.TotalRolls) do
						total += c
					end
				end
				local req = 50
				if total < req then
					setAutoRoll(false)
					miniHud.ShowToast(
						"Auto Roll libera após "
							.. tostring(req)
							.. " giros! ("
							.. tostring(total)
							.. "/"
							.. tostring(req)
							.. ")",
						UITheme.Colors.Gold
					)
					return
				end
			end
			setAutoRoll(enabled)
			if enabled then runAutoRollLoop(autoRollToken) end
		end,
		OnToggleArena = toggleArenaPortal,
	})
	codesModal = CodesModal.Create(screenGui, {
		OnRedeem = function(code: string)
			local ok, result = pcall(function()
				return remotes.Data.RedeemCode:InvokeServer(code)
			end)
			if not ok or type(result) ~= "table" then
				return { Success = false, Error = "Falha de conexão ao resgatar código." }
			end
			return result
		end,
		ShowToast = miniHud.ShowToast,
	})

	shell = SidebarShell.Create(screenGui, function(tabId: TabId)
		currentTab = tabId
		viewCtx.OddsMachine = nil
		viewCtx.EditingSkin = false
		refreshContent()
	end, function()
		if isMenuOpen then refreshContent() end
	end, function()
		setMenuOpen(false)
	end, function()
		if isMenuOpen then refreshContent() end
	end)

	viewCtx = {
		GetInventory = function()
			return cachedInventory
		end,
		GetSearchQuery = shell.GetSearchText,
		IsCompactLayout = shell.IsCompact,
		ShowToast = miniHud.ShowToast,
		SetHeaderTitle = shell.SetHeaderTitle,
		SetFooterActions = shell.SetFooterActions,
		ConfirmPityRoll = confirmPityIfNeeded,
		OpenTab = function(tabId)
			setMenuOpen(true, tabId)
		end,
		CloseMenu = function()
			miniHud.SetQuickMachine(viewCtx.SelectedMachine)
			setMenuOpen(false)
		end,
		Refresh = refreshContent,
		PlayRollAnimation = function(machineId, result, onFinish)
			RollAnimator.SetHiddenForMenu(false)
			RollAnimator.Play(
				screenGui,
				machineId,
				result,
				function()
					RollAnimator.SetHiddenForMenu(isMenuOpen)
					onFinish()
				end,
				nil,
				function()
					executeQuickRoll(machineId)
				end
			)
		end,
		CosmeticFilter = "Todos",
		GearFilter = "Todos",
		SelectedMachine = "Cosmetics",
		SelectedPotion = "SmallLuck",
		SelectedSkinSlot = nil,
		EditingSkin = false,
		OddsMachine = nil,
		LastRollResult = nil,
		DraftSkin = {
			Name = "Minha Skin",
			HairId = nil,
			HatIds = {},
			FaceId = nil,
			SkinToneId = "ClassicNeutral",
			ShirtId = nil,
			PantsId = nil,
			AccessoryIds = {},
		},
	}

	UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
		if input.KeyCode == Enum.KeyCode.Escape and codesModal.IsOpen() then
			codesModal.Close()
			return
		end
		if gameProcessed or RollAnimator.IsPlaying() then return end
		if ZoneController.IsInBattleZone() then return end
		if input.KeyCode == Enum.KeyCode.M then
			if
				not isMenuOpen
				and (currentTab == "Roll" or currentTab == "Skills" or currentTab == "Forge" or currentTab == "Index")
			then
				setMenuOpen(true, "Cosmetics")
			else
				setMenuOpen(not isMenuOpen)
			end
		end
	end)

	local function applyInventoryUpdate(inv: any)
		cachedInventory = inv
		if not inv then return end
		LoadingScreen.MarkInventoryReady()
		local totalLuck = math.max(1, inv.LuckMultiplier or 1) + SkillTreeConfig.GetLuckBonus(inv.SkillTree)
		if inv.ActivePotion and os.time() < inv.ActivePotion.ExpiresAt then
			totalLuck *= inv.ActivePotion.Multiplier
		end
		local luckBadge = if totalLuck > 1
			then (" • ×" .. (if totalLuck == math.floor(totalLuck)
				then tostring(totalLuck)
				else string.format("%.1f", totalLuck)))
			else ""
		local coinText = "$" .. tostring(inv.Coins or 0) .. " Coins" .. luckBadge
		miniHud.UpdateFromInventory(inv)
		battleHud.UpdateInventory(inv)
		codesModal.UpdateFromInventory(inv)
		shell.SetCoinsText(coinText)
		shell.SetDiamondsText("◆ " .. tostring(inv.Diamonds or 0))
		if isMenuOpen and not RollAnimator.IsPlaying() and not (currentTab == "Skins" and viewCtx.EditingSkin) then
			refreshContent()
		end
	end

	remotes.Data.InventoryUpdated.OnClientEvent:Connect(applyInventoryUpdate)
	remotes.Combat.CombatSync.OnClientEvent:Connect(function(payload: unknown)
		if type(payload) ~= "table" then return end
		local data = payload :: { [string]: any }
		if data.Type == "StaminaDenied" then
			battleHud.FlashStaminaDenied()
			miniHud.ShowToast("Stamina insuficiente!", UITheme.Colors.DangerRed)
		elseif data.Type == "GuardBreak" and data.Target == localPlayer.Character then
			battleHud.FlashGuardBreak()
		end
	end)
	task.spawn(function()
		local ok, initial = pcall(function()
			return remotes.Data.GetInventory:InvokeServer()
		end)
		if ok and initial then applyInventoryUpdate(initial) end
	end)

	ZoneController.OnZoneChanged(function(newZone, notice)
		local inBattle = (newZone == "BattleZone")
		miniHud.SetZone(inBattle)
		battleHud.SetZone(inBattle)
		VFXHelper.SetBaseFOV(if inBattle then 74 else 70)
		pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, not inBattle)
		end)
		if inBattle then
			setAutoRoll(false)
			setMenuOpen(false)
			codesModal.Close()
		end
		if notice then miniHud.ShowToast(notice, UITheme.Colors.DangerRed) end
	end)

	RollController.OnAnnouncement(function(a)
		local r = Rarities[a.Rarity]
		miniHud.ShowToast(
			"★ " .. a.PlayerName .. " tirou [" .. a.RarityDisplay .. "] " .. a.ItemName .. "!",
			if r then r.Color else UITheme.Colors.Gold
		)
	end)

	ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, player: Player)
		if player ~= localPlayer then return end
		local action = prompt:GetAttribute("PromptAction")
		if action == "OpenRoll_Cosmetics" then
			viewCtx.SelectedMachine = "Cosmetics"
			setMenuOpen(true, "Roll")
		elseif action == "OpenRoll_Gears" then
			viewCtx.SelectedMachine = "Gears"
			setMenuOpen(true, "Roll")
		elseif action == "OpenRoll_Special" then
			viewCtx.SelectedMachine = "Special"
			setMenuOpen(true, "Roll")
		elseif action == "OpenCustomizer" then
			setMenuOpen(true, "Skins")
		elseif action == "OpenIndex" then
			setMenuOpen(true, "Index")
		elseif action == "OpenShop" then
			ShopView.ResetTab()
			setMenuOpen(true, "Potions")
		elseif action == "EnterBattleZone" then
			ZoneController.RequestEnterArena()
		elseif action == "ExitBattleZone" then
			ZoneController.RequestExitArena()
		end
	end)
end

return UIController
