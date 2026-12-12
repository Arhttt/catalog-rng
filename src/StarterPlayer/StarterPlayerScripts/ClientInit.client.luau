--!strict
-- ClientInit.client.luau
-- Ponto de entrada do Cliente com WaitForChild seguro contra race conditions de replicação.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UIFolder = script.Parent:WaitForChild("UI")
local LoadingScreen = require(UIFolder:WaitForChild("LoadingScreen"))
LoadingScreen.Show()

local Utility = ReplicatedStorage:WaitForChild("Utility")
local VFXHelper = require(Utility:WaitForChild("VFXHelper"))
local CombatFeel = Utility:WaitForChild("CombatFeel")
local CombatVFXBridge = require(CombatFeel:WaitForChild("CombatVFXBridge"))
local CombatSFXBridge = require(CombatFeel:WaitForChild("CombatSFXBridge"))
local DamageNumberController = require(UIFolder:WaitForChild("DamageNumberController"))

local Controllers = script.Parent:WaitForChild("Controllers")
local ZoneController = require(Controllers:WaitForChild("ZoneController"))
local RollController = require(Controllers:WaitForChild("RollController"))
local LocomotionController = require(Controllers:WaitForChild("LocomotionController"))
local UIController = require(Controllers:WaitForChild("UIController"))
local WorldAnimator = require(Controllers:WaitForChild("WorldAnimator"))
local AdminController = require(Controllers:WaitForChild("AdminController"))
local WaterfallController = require(Controllers:WaitForChild("WaterfallController"))
local WaterfallAudioController = require(Controllers:WaitForChild("WaterfallAudioController"))

local camera = workspace.CurrentCamera
if camera then VFXHelper.InitCameraShaker(camera) end

CombatVFXBridge.Init()
CombatSFXBridge.Init()
DamageNumberController.Init()

ZoneController.Init()
RollController.Init()
LocomotionController.Init()
UIController.Init()
WorldAnimator.Init()
AdminController.Init()
WaterfallController.Init()
WaterfallAudioController.Init()

print("[CatalogRNG] Cliente inicializado com sucesso!")
