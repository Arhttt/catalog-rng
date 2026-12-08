--!strict

--[=[
	GlobalClips — As 15 fichas `Global_*` em 60 FPS (GDD 08 §3).
]=]

local isRoblox = typeof(game) == "Instance"
local M = if isRoblox then require(script.Parent:WaitForChild("R6PoseMath")) else require("./R6PoseMath")
local P = M.Pose
local K = M.Key
local Mk = M.Mk

local function mirrorLeftRight(poseFn: { [string]: any }): { [string]: any }
	return poseFn
end
local _ = mirrorLeftRight

local restRig = {
	["Torso"] = P("Torso", 0, 0, 0),
	["Head"] = P("Head", 0, 0, 0),
	["Right Arm"] = P("Right Arm", 0, 0, 0),
	["Left Arm"] = P("Left Arm", 0, 0, 0),
	["Right Leg"] = P("Right Leg", 0, 0, 0),
	["Left Leg"] = P("Left Leg", 0, 0, 0),
}

local ragdollGroundPose = {
	["Torso"] = P("Torso", 78, 0, 8, 0, -2.1, 0),
	["Head"] = P("Head", -18, 12, 0),
	["Right Arm"] = P("Right Arm", 25, 0, 35),
	["Left Arm"] = P("Left Arm", 18, 0, -40),
	["Right Leg"] = P("Right Leg", -12, 0, 12),
	["Left Leg"] = P("Left Leg", -8, 0, -14),
}

local GlobalClips: { [string]: M.ClipSpec } = {
	Global_Holster = M.Clip({
		Name = "Global_Holster",
		TotalFrames = 8,
		Loop = false,
		Priority = "Action",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 0, 10, 0, 0, 0, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 25, -10, 10, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 25, 10, -10, 0, 0, 0, "CubicV2", "Out"),
			}),
			K(5, {
				["Torso"] = P("Torso", -6, 0, 0, 0, -0.05, 0, "CubicV2", "InOut"),
				["Right Arm"] = P("Right Arm", -55, -25, -25, 0, 0, 0, "CubicV2", "InOut"),
				["Left Arm"] = P("Left Arm", -55, 25, 25, 0, 0, 0, "CubicV2", "InOut"),
			}),
			K(8, restRig),
		},
		Markers = {
			Mk(6, "HolsterSwap", "Back"),
			Mk(6, "SFX", "Sheathe"),
		},
	}),

	Global_DashFront = M.Clip({
		Name = "Global_DashFront",
		TotalFrames = 27,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -18, 0, 0, 0, -0.25, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 15, 0, 0),
				["Right Arm"] = P("Right Arm", -35, 0, 14),
				["Left Arm"] = P("Left Arm", -35, 0, -14),
				["Right Leg"] = P("Right Leg", -28, 0, 0),
				["Left Leg"] = P("Left Leg", 32, 0, 0),
			}),
			K(6, {
				["Torso"] = P("Torso", -35, 0, 0, 0, -0.35, 0, "Linear", "InOut"),
				["Head"] = P("Head", 28, 0, 0),
				["Right Arm"] = P("Right Arm", -52, 0, 16),
				["Left Arm"] = P("Left Arm", -52, 0, -16),
				["Right Leg"] = P("Right Leg", -40, 0, 0),
				["Left Leg"] = P("Left Leg", 42, 0, 0),
			}),
			K(22, {
				["Torso"] = P("Torso", -26, -18, 0, 0, -0.2, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 18, 12, 0),
				["Right Arm"] = P("Right Arm", 68, 10, 0),
				["Left Arm"] = P("Left Arm", -38, 0, -15),
				["Right Leg"] = P("Right Leg", 36, 0, 0),
				["Left Leg"] = P("Left Leg", -32, 0, 0),
			}),
			K(27, restRig),
		},
		Markers = {
			Mk(1, "DashStart", "28.0"),
			Mk(1, "SFX", "Dash"),
			Mk(24, "HitboxOn", "DashHit"),
			Mk(26, "HitboxOff", "DashHit"),
		},
	}),

	Global_DashBack = M.Clip({
		Name = "Global_DashBack",
		TotalFrames = 23,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 12, 0, 0, 0, -0.2, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 38, 0, 18),
				["Left Arm"] = P("Left Arm", 38, 0, -18),
				["Right Leg"] = P("Right Leg", 40, 0, 0),
				["Left Leg"] = P("Left Leg", 20, 0, 0),
			}),
			K(8, {
				["Torso"] = P("Torso", 22, 0, 0, 0, 0.15, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", -12, 0, 0),
				["Right Arm"] = P("Right Arm", 58, 0, 22),
				["Left Arm"] = P("Left Arm", 58, 0, -22),
				["Right Leg"] = P("Right Leg", 52, 0, 0),
				["Left Leg"] = P("Left Leg", 12, 0, 0),
			}),
			K(18, {
				["Torso"] = P("Torso", 8, 0, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 25, 0, 12),
				["Left Arm"] = P("Left Arm", 25, 0, -12),
				["Right Leg"] = P("Right Leg", 18, 0, 0),
				["Left Leg"] = P("Left Leg", -15, 0, 0),
			}),
			K(23, restRig),
		},
		Markers = {
			Mk(1, "IFramesOn", ""),
			Mk(1, "SFX", "Dash"),
			Mk(1, "VFX", "Poeira"),
			Mk(6, "IFramesOff", ""),
		},
	}),

	Global_DashLeft = M.Clip({
		Name = "Global_DashLeft",
		TotalFrames = 14,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -8, 12, 16, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 18, 0, 14),
				["Left Arm"] = P("Left Arm", 22, 0, -18),
				["Right Leg"] = P("Right Leg", -12, 0, 22),
				["Left Leg"] = P("Left Leg", 14, 0, -24),
			}),
			K(6, {
				["Torso"] = P("Torso", -12, 16, 22, 0, -0.28, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 8, -10, -12),
				["Right Arm"] = P("Right Arm", 24, 0, 10),
				["Left Arm"] = P("Left Arm", 26, 0, -25),
				["Right Leg"] = P("Right Leg", -18, 0, 28),
				["Left Leg"] = P("Left Leg", 18, 0, -30),
			}),
			K(14, restRig),
		},
		Markers = {
			Mk(1, "SFX", "Dash"),
			Mk(1, "DashStart", "16.0"),
			Mk(3, "IFramesOn", ""),
			Mk(10, "IFramesOff", ""),
		},
	}),

	Global_DashRight = M.Clip({
		Name = "Global_DashRight",
		TotalFrames = 14,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -8, -12, -16, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 22, 0, 18),
				["Left Arm"] = P("Left Arm", 18, 0, -14),
				["Right Leg"] = P("Right Leg", 14, 0, 24),
				["Left Leg"] = P("Left Leg", -12, 0, -22),
			}),
			K(6, {
				["Torso"] = P("Torso", -12, -16, -22, 0, -0.28, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 8, 10, 12),
				["Right Arm"] = P("Right Arm", 26, 0, 25),
				["Left Arm"] = P("Left Arm", 24, 0, -10),
				["Right Leg"] = P("Right Leg", 18, 0, 30),
				["Left Leg"] = P("Left Leg", -18, 0, -28),
			}),
			K(14, restRig),
		},
		Markers = {
			Mk(1, "SFX", "Dash"),
			Mk(1, "DashStart", "16.0"),
			Mk(3, "IFramesOn", ""),
			Mk(10, "IFramesOff", ""),
		},
	}),

	Global_Evasive = M.Clip({
		Name = "Global_Evasive",
		TotalFrames = 18,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 30, 0, 0, 0, -0.2, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 65, 0, 30),
				["Left Arm"] = P("Left Arm", 65, 0, -30),
				["Right Leg"] = P("Right Leg", 60, 0, 0),
				["Left Leg"] = P("Left Leg", 60, 0, 0),
			}),
			K(5, {
				["Torso"] = P("Torso", 120, 0, 0, 0, 0.35, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 80, 0, 40),
				["Left Arm"] = P("Left Arm", 80, 0, -40),
				["Right Leg"] = P("Right Leg", 70, 0, 0),
				["Left Leg"] = P("Left Leg", 70, 0, 0),
			}),
			K(10, {
				["Torso"] = P("Torso", 210, 0, 0, 0, 0.30, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 60, 0, 25),
				["Left Arm"] = P("Left Arm", 60, 0, -25),
				["Right Leg"] = P("Right Leg", 45, 0, 0),
				["Left Leg"] = P("Left Leg", 45, 0, 0),
			}),
			K(14, {
				["Torso"] = P("Torso", 300, 0, 0, 0, -0.10, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 30, 0, 15),
				["Left Arm"] = P("Left Arm", 30, 0, -15),
				["Right Leg"] = P("Right Leg", 20, 0, 0),
				["Left Leg"] = P("Left Leg", 20, 0, 0),
			}),
			K(18, restRig),
		},
		Markers = {
			Mk(1, "IFramesOn", ""),
			Mk(1, "VFX", "Shockwave"),
			Mk(1, "SFX", "Evasive"),
			Mk(18, "IFramesOff", ""),
		},
	}),

	Global_ParrySuccess = M.Clip({
		Name = "Global_ParrySuccess",
		TotalFrames = 16,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 0, -16, 0, 0, -0.08, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 85, -35, 25),
				["Left Arm"] = P("Left Arm", 85, 35, -25),
			}),
			K(5, {
				["Torso"] = P("Torso", -5, -28, -8, 0, -0.05, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 0, 22, 0),
				["Right Arm"] = P("Right Arm", 95, -62, 42),
				["Left Arm"] = P("Left Arm", 70, 52, -38),
			}),
			K(16, restRig),
		},
		Markers = {
			Mk(1, "Deflect", ""),
			Mk(1, "VFX", "GoldFlash"),
			Mk(1, "SFX", "ParryClang"),
			Mk(6, "CancelWindowOpen", "M1,Skill"),
		},
	}),

	Global_GuardBreak = M.Clip({
		Name = "Global_GuardBreak",
		TotalFrames = 28,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 8, 0, 0, 0, -0.05, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 65, -25, 20),
				["Left Arm"] = P("Left Arm", 65, 25, -20),
			}),
			K(8, {
				["Torso"] = P("Torso", 28, 0, 0, 0, -0.15, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 30, 0, 0),
				["Right Arm"] = P("Right Arm", 35, -55, 65),
				["Left Arm"] = P("Left Arm", 35, 55, -65),
				["Right Leg"] = P("Right Leg", 14, 0, 10),
				["Left Leg"] = P("Left Leg", -18, 0, -10),
			}),
			K(20, {
				["Torso"] = P("Torso", 18, 0, 0, 0, -0.12, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 18, 0, 0),
				["Right Arm"] = P("Right Arm", 15, -25, 35),
				["Left Arm"] = P("Left Arm", 15, 25, -35),
			}),
			K(28, restRig),
		},
		Markers = {
			Mk(1, "VFX", "ShieldBreak"),
			Mk(1, "SFX", "GlassBreak"),
		},
	}),

	Global_HitLightLeft = M.Clip({
		Name = "Global_HitLightLeft",
		TotalFrames = 14,
		Loop = false,
		Priority = "Action",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 8, -18, -10, 0, -0.06, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 14, -22, -12),
				["Right Arm"] = P("Right Arm", 18, -12, 22),
				["Left Arm"] = P("Left Arm", 12, 10, -14),
			}),
			K(5, {
				["Torso"] = P("Torso", 12, -26, -12, 0, -0.08, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 16, -28, -14),
			}),
			K(14, restRig),
		},
		Markers = {
			Mk(1, "SFX", "HitFlesh"),
		},
	}),

	Global_HitLightRight = M.Clip({
		Name = "Global_HitLightRight",
		TotalFrames = 14,
		Loop = false,
		Priority = "Action",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 8, 18, 10, 0, -0.06, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 14, 22, 12),
				["Right Arm"] = P("Right Arm", 12, -10, 14),
				["Left Arm"] = P("Left Arm", 18, 12, -22),
			}),
			K(5, {
				["Torso"] = P("Torso", 12, 26, 12, 0, -0.08, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 16, 28, 14),
			}),
			K(14, restRig),
		},
		Markers = {
			Mk(1, "SFX", "HitFlesh"),
		},
	}),

	Global_HitHeavy = M.Clip({
		Name = "Global_HitHeavy",
		TotalFrames = 22,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 24, 0, 0, 0, -0.15, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 28, 0, 0),
				["Right Arm"] = P("Right Arm", -25, 0, 28),
				["Left Arm"] = P("Left Arm", -25, 0, -28),
				["Right Leg"] = P("Right Leg", 24, 0, 8),
				["Left Leg"] = P("Left Leg", -32, 0, -8),
			}),
			K(8, {
				["Torso"] = P("Torso", 34, 12, 0, 0, -0.25, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 34, 0, 0),
				["Right Arm"] = P("Right Arm", -35, 0, 35),
				["Left Arm"] = P("Left Arm", -35, 0, -35),
				["Right Leg"] = P("Right Leg", 30, 0, 10),
				["Left Leg"] = P("Left Leg", -40, 0, -10),
			}),
			K(22, restRig),
		},
		Markers = {
			Mk(1, "VFX", "HeavyImpact"),
			Mk(1, "SFX", "Thud"),
		},
	}),

	Global_RagdollFall = M.Clip({
		Name = "Global_RagdollFall",
		TotalFrames = 20,
		Loop = false,
		Priority = "Action4",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 28, 10, 0, 0, 0, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 18, 0, 0),
				["Right Arm"] = P("Right Arm", 110, 0, 35),
				["Left Arm"] = P("Left Arm", 95, 0, -40),
				["Right Leg"] = P("Right Leg", 35, 0, 14),
				["Left Leg"] = P("Left Leg", -20, 0, -16),
			}),
			K(20, ragdollGroundPose),
		},
		Markers = {
			Mk(1, "VFX", "AirTrail"),
		},
	}),

	Global_RagdollGround = M.Clip({
		Name = "Global_RagdollGround",
		TotalFrames = 30,
		Loop = true,
		Priority = "Action4",
		Keyframes = {
			K(0, ragdollGroundPose),
			K(15, {
				["Torso"] = P("Torso", 75, 0, 8, 0, -2.05, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", -14, 10, 0),
				["Right Arm"] = P("Right Arm", 28, 0, 38),
				["Left Arm"] = P("Left Arm", 20, 0, -42),
				["Right Leg"] = P("Right Leg", -10, 0, 12),
				["Left Leg"] = P("Left Leg", -6, 0, -14),
			}),
			K(30, ragdollGroundPose),
		},
		Markers = {},
	}),

	Global_GetUp = M.Clip({
		Name = "Global_GetUp",
		TotalFrames = 21,
		Loop = false,
		Priority = "Action",
		Keyframes = {
			K(0, ragdollGroundPose),
			K(8, {
				["Torso"] = P("Torso", -24, 0, 0, 0, -0.75, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 18, 0, 0),
				["Right Arm"] = P("Right Arm", 75, 0, 15),
				["Left Arm"] = P("Left Arm", 45, 0, -18),
				["Right Leg"] = P("Right Leg", 55, 0, 8),
				["Left Leg"] = P("Left Leg", -25, 0, -8),
			}),
			K(15, {
				["Torso"] = P("Torso", -12, 0, 0, 0, -0.25, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 10, 0, 0),
				["Right Arm"] = P("Right Arm", 35, 0, 10),
				["Left Arm"] = P("Left Arm", 35, 0, -10),
				["Right Leg"] = P("Right Leg", 20, 0, 0),
				["Left Leg"] = P("Left Leg", -10, 0, 0),
			}),
			K(21, restRig),
		},
		Markers = {
			Mk(1, "IFramesOn", ""),
			Mk(1, "SFX", "Cloth"),
			Mk(21, "IFramesOff", ""),
		},
	}),

	Global_Death = M.Clip({
		Name = "Global_Death",
		TotalFrames = 45,
		Loop = false,
		Priority = "Action4",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 15, 0, 0, 0, -0.1, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 18, 0, 0),
				["Right Arm"] = P("Right Arm", -10, 0, 20),
				["Left Arm"] = P("Left Arm", -10, 0, -20),
				["Right Leg"] = P("Right Leg", 20, 0, 0),
				["Left Leg"] = P("Left Leg", 20, 0, 0),
			}),
			K(15, {
				["Torso"] = P("Torso", -22, 0, 0, 0, -0.95, 0, "CubicV2", "In"),
				["Head"] = P("Head", -25, 0, 0),
				["Right Arm"] = P("Right Arm", 25, 0, 28),
				["Left Arm"] = P("Left Arm", 25, 0, -28),
				["Right Leg"] = P("Right Leg", -55, 0, 8),
				["Left Leg"] = P("Left Leg", -55, 0, -8),
			}),
			K(30, {
				["Torso"] = P("Torso", -82, 0, 5, 0, -2.15, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -12, 18, 0),
				["Right Arm"] = P("Right Arm", 15, 0, 42),
				["Left Arm"] = P("Left Arm", 15, 0, -42),
				["Right Leg"] = P("Right Leg", -10, 0, 10),
				["Left Leg"] = P("Left Leg", -10, 0, -10),
			}),
			K(45, {
				["Torso"] = P("Torso", -86, 0, 6, 0, -2.2, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -10, 20, 0),
				["Right Arm"] = P("Right Arm", 12, 0, 46),
				["Left Arm"] = P("Left Arm", 12, 0, -46),
				["Right Leg"] = P("Right Leg", -6, 0, 12),
				["Left Leg"] = P("Left Leg", -6, 0, -12),
			}),
		},
		Markers = {
			Mk(1, "SFX", "Death"),
			Mk(25, "VFX", "Dust"),
		},
	}),
}

return table.freeze(GlobalClips)
