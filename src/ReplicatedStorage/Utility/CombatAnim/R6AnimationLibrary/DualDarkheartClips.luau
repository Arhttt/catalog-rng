--!strict

--[=[
	DualDarkheartClips — As 14 fichas `DualDarkheart_*` em 60 FPS (GDD 08 §4).
	Empunhadura R6: Dual-Wield (`Right Arm` + `Left Arm`), postura ágil de assassino.
]=]

local isRoblox = typeof(game) == "Instance"
local M = if isRoblox then require(script.Parent:WaitForChild("R6PoseMath")) else require("./R6PoseMath")
local P = M.Pose
local K = M.Key
local Mk = M.Mk

local idlePoseA = {
	["Right Arm"] = P("Right Arm", 26, -8, 10, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 22, 8, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local idlePoseB = {
	["Right Arm"] = P("Right Arm", 30, -8, 11, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 26, 8, -11, 0, 0, 0, "CubicV2", "InOut"),
}

local idleReturnFull = {
	["Torso"] = P("Torso", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Head"] = P("Head", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Right Arm"] = P("Right Arm", 26, -8, 10, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 22, 8, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local blockPose = {
	["Right Arm"] = P("Right Arm", 82, 30, -18, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 82, -30, 18, 0, 0, 0, "CubicV2", "InOut"),
}

local DualDarkheartClips: { [string]: M.ClipSpec } = {
	DualDarkheart_Idle = M.Clip({
		Name = "DualDarkheart_Idle",
		TotalFrames = 54,
		Loop = true,
		Priority = "Idle",
		Keyframes = {
			K(0, idlePoseA),
			K(27, idlePoseB),
			K(54, idlePoseA),
		},
		Markers = {},
	}),

	DualDarkheart_Block = M.Clip({
		Name = "DualDarkheart_Block",
		TotalFrames = 20,
		Loop = true,
		Priority = "Action",
		Keyframes = {
			K(0, blockPose),
			K(10, {
				["Right Arm"] = P("Right Arm", 85, 32, -20, 0, 0, 0, "CubicV2", "InOut"),
				["Left Arm"] = P("Left Arm", 85, -32, 20, 0, 0, 0, "CubicV2", "InOut"),
			}),
			K(20, blockPose),
		},
		Markers = {},
	}),

	DualDarkheart_BlockHit = M.Clip({
		Name = "DualDarkheart_BlockHit",
		TotalFrames = 9,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, blockPose),
			K(3, {
				["Torso"] = P("Torso", 6, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 10, 0, 0),
				["Right Arm"] = P("Right Arm", 72, 24, -14),
				["Left Arm"] = P("Left Arm", 72, -24, 14),
			}),
			K(9, {
				["Torso"] = P("Torso", 0, 0, 0),
				["Head"] = P("Head", 0, 0, 0),
				["Right Arm"] = P("Right Arm", 82, 30, -18),
				["Left Arm"] = P("Left Arm", 82, -30, 18),
			}),
		},
		Markers = {
			Mk(1, "Deflect", ""),
			Mk(1, "VFX", "CrimsonSpark"),
			Mk(1, "SFX", "MetalClang"),
		},
	}),

	DualDarkheart_M1 = M.Clip({
		Name = "DualDarkheart_M1",
		TotalFrames = 15,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(4, {
				["Torso"] = P("Torso", -4, -28, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 4, 20, 0),
				["Right Arm"] = P("Right Arm", 84, -48, 36),
				["Left Arm"] = P("Left Arm", 14, 12, -14),
			}),
			K(7, {
				["Torso"] = P("Torso", -8, 34, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 6, -24, 0),
				["Right Arm"] = P("Right Arm", 86, 36, -24),
				["Left Arm"] = P("Left Arm", 10, 16, -18),
			}),
			K(15, idleReturnFull),
		},
		Markers = {
			Mk(1, "Lunge", "2.8"),
			Mk(4, "TrailOn", ""),
			Mk(4, "SFX", "QuickSlash"),
			Mk(6, "HitboxOn", "M1"),
			Mk(6, "Hit", "1"),
			Mk(8, "HitboxOff", "M1"),
			Mk(8, "TrailOff", ""),
			Mk(8, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	DualDarkheart_M2 = M.Clip({
		Name = "DualDarkheart_M2",
		TotalFrames = 15,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(4, {
				["Torso"] = P("Torso", -4, 28, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 4, -20, 0),
				["Right Arm"] = P("Right Arm", 14, -14, 14),
				["Left Arm"] = P("Left Arm", 40, 40, -26),
			}),
			K(7, {
				["Torso"] = P("Torso", -8, -32, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 6, 24, 0),
				["Right Arm"] = P("Right Arm", 10, -10, 16),
				["Left Arm"] = P("Left Arm", 108, -24, 18),
			}),
			K(11, {
				["Torso"] = P("Torso", -4, -16, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 58, 0, -4),
			}),
			K(15, idleReturnFull),
		},
		Markers = {
			Mk(1, "Lunge", "2.8"),
			Mk(4, "TrailOn", ""),
			Mk(4, "SFX", "QuickSlash"),
			Mk(6, "HitboxOn", "M2"),
			Mk(6, "Hit", "2"),
			Mk(8, "HitboxOff", "M2"),
			Mk(8, "TrailOff", ""),
			Mk(8, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	DualDarkheart_M3 = M.Clip({
		Name = "DualDarkheart_M3",
		TotalFrames = 18,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(3, {
				["Torso"] = P("Torso", 4, -4, 0, 0, 0, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 78, -36, 24),
				["Left Arm"] = P("Left Arm", 52, 36, -24),
			}),
			K(5, {
				["Torso"] = P("Torso", 6, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -4, 0, 0),
				["Right Arm"] = P("Right Arm", 98, -56, 32),
				["Left Arm"] = P("Left Arm", 98, 56, -32),
			}),
			K(8, {
				["Torso"] = P("Torso", -12, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 10, 0, 0),
				["Right Arm"] = P("Right Arm", 82, 38, -28),
				["Left Arm"] = P("Left Arm", 82, -38, 28),
			}),
			K(18, idleReturnFull),
		},
		Markers = {
			Mk(2, "Lunge", "3.2"),
			Mk(5, "TrailOn", ""),
			Mk(5, "SFX", "DoubleSlash"),
			Mk(7, "HitboxOn", "M3"),
			Mk(7, "Hit", "3"),
			Mk(10, "HitboxOff", "M3"),
			Mk(10, "TrailOff", ""),
			Mk(10, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	DualDarkheart_M4 = M.Clip({
		Name = "DualDarkheart_M4",
		TotalFrames = 29,
		Loop = false,
		Priority = "Action2",
		NoTrail = true,
		Keyframes = {
			K(0, idleReturnFull),
			K(3, {
				["Torso"] = P("Torso", -6, -45, 0, 0, 0, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 72, -30, 30),
				["Left Arm"] = P("Left Arm", 42, 30, -30),
			}),
			K(6, {
				["Torso"] = P("Torso", -6, -80, 0, 0, 0, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 86, -46, 44),
				["Left Arm"] = P("Left Arm", 86, 46, -44),
			}),
			K(10, {
				["Torso"] = P("Torso", -14, 15, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 10, -10, 0),
				["Right Arm"] = P("Right Arm", 90, 42, -34),
				["Left Arm"] = P("Left Arm", 90, -42, 34),
			}),
			K(19, {
				["Torso"] = P("Torso", -8, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 42, -10, 6),
			}),
			K(29, idleReturnFull),
		},
		Markers = {
			Mk(3, "Lunge", "4.5"),
			Mk(7, "SFX", "HeavyCut"),
			Mk(9, "HitboxOn", "M4"),
			Mk(9, "Hit", "heavy"),
			Mk(9, "VFX", "DarkBurst"),
			Mk(13, "HitboxOff", "M4"),
		},
	}),

	DualDarkheart_Uppercut = M.Clip({
		Name = "DualDarkheart_Uppercut",
		TotalFrames = 26,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -20, 0, 0, 0, -0.45, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 25, 22, -25),
				["Left Arm"] = P("Left Arm", 25, -22, 25),
				["Right Leg"] = P("Right Leg", 40, 0, 0),
				["Left Leg"] = P("Left Leg", -40, 0, 0),
			}),
			K(9, {
				["Torso"] = P("Torso", 14, 0, 0, 0, 0.15, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -18, 0, 0),
				["Right Arm"] = P("Right Arm", 132, 24, -18),
				["Left Arm"] = P("Left Arm", 132, -24, 18),
				["Right Leg"] = P("Right Leg", -16, 0, 6),
				["Left Leg"] = P("Left Leg", 12, 0, -6),
			}),
			K(18, {
				["Torso"] = P("Torso", 0, -8, 0, 0, -0.04, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 52, 0, -4),
			}),
			K(26, idlePoseA),
		},
		Markers = {
			Mk(2, "Lunge", "2.0"),
			Mk(7, "TrailOn", ""),
			Mk(7, "SFX", "UpwardSlash"),
			Mk(9, "HitboxOn", "Uppercut"),
			Mk(9, "VFX", "UpLaunch"),
			Mk(13, "HitboxOff", "Uppercut"),
			Mk(13, "TrailOff", ""),
		},
	}),

	DualDarkheart_Downslam = M.Clip({
		Name = "DualDarkheart_Downslam",
		TotalFrames = 24,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 30, 0, 0, 0, 0.2, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 120, 0, 20),
				["Left Arm"] = P("Left Arm", 120, 0, -20),
			}),
			K(4, {
				["Torso"] = P("Torso", -60, 0, 0, 0, 0.3, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 110, 0, 15),
				["Left Arm"] = P("Left Arm", 110, 0, -15),
			}),
			K(8, {
				["Torso"] = P("Torso", -36, 0, 0, 0, -0.35, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 22, 0, 0),
				["Right Arm"] = P("Right Arm", 52, 20, -16),
				["Left Arm"] = P("Left Arm", 52, -20, 16),
				["Right Leg"] = P("Right Leg", 38, 0, 8),
				["Left Leg"] = P("Left Leg", -38, 0, -8),
			}),
			K(24, idlePoseA),
		},
		Markers = {
			Mk(1, "SFX", "AirSpin"),
			Mk(8, "HitboxOn", "Downslam"),
			Mk(8, "Impact", "void"),
			Mk(8, "VFX", "DarkSlam"),
			Mk(11, "HitboxOff", "Downslam"),
		},
	}),

	DualDarkheart_Skill1 = M.Clip({
		Name = "DualDarkheart_Skill1",
		TotalFrames = 26,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -26, -24, 0, 0, -0.25, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", -38, -20, 18),
				["Left Arm"] = P("Left Arm", -38, 20, -18),
			}),
			K(4, {
				["Torso"] = P("Torso", -22, 8, 0, 0, -0.24, 0, "CubicV2", "InOut"),
				["Right Arm"] = P("Right Arm", 28, 12, -4),
				["Left Arm"] = P("Left Arm", 20, -8, 2),
			}),
			K(8, {
				["Torso"] = P("Torso", -20, 38, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 92, 42, -26),
				["Left Arm"] = P("Left Arm", 75, -35, 22),
			}),
			K(14, {
				["Torso"] = P("Torso", -16, -45, 0, 0, -0.20, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 88, -45, 28),
				["Left Arm"] = P("Left Arm", 92, 40, -28),
			}),
			K(26, idlePoseA),
		},
		Markers = {
			Mk(1, "DashStart", "18.0"),
			Mk(7, "SFX", "BlinkSlash"),
			Mk(8, "HitboxOn", "Skill1_A"),
			Mk(11, "HitboxOff", "Skill1_A"),
			Mk(14, "HitboxOn", "Skill1_B"),
			Mk(14, "Hit", "dash"),
			Mk(17, "HitboxOff", "Skill1_B"),
		},
	}),

	DualDarkheart_Skill2 = M.Clip({
		Name = "DualDarkheart_Skill2",
		TotalFrames = 35,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -18, 0, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 65, -45, 20),
				["Left Arm"] = P("Left Arm", 65, 45, -20),
			}),
			K(7, {
				["Torso"] = P("Torso", -20, 28, 0, 0, -0.24, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 90, 32, -22),
				["Left Arm"] = P("Left Arm", 35, 38, -18),
			}),
			K(12, {
				["Torso"] = P("Torso", -20, -28, 0, 0, -0.24, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 35, -38, 18),
				["Left Arm"] = P("Left Arm", 90, -32, 22),
			}),
			K(17, {
				["Torso"] = P("Torso", -22, 32, 0, 0, -0.24, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 92, 36, -24),
				["Left Arm"] = P("Left Arm", 40, 22, -12),
			}),
			K(22, {
				["Torso"] = P("Torso", -22, -32, 0, 0, -0.24, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 35, -36, 16),
				["Left Arm"] = P("Left Arm", 92, -32, 22),
			}),
			K(28, {
				["Torso"] = P("Torso", -17, -24, 0, 0, -0.21, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 34, -8, 0),
			}),
			K(35, idlePoseA),
		},
		Markers = {
			Mk(6, "TrailOn", ""),
			Mk(7, "HitboxOn", "Skill2_Tick"),
			Mk(7, "Hit", "1"),
			Mk(7, "SFX", "Stab"),
			Mk(12, "HitboxOn", "Skill2_Tick"),
			Mk(12, "Hit", "1"),
			Mk(12, "SFX", "Stab"),
			Mk(17, "HitboxOn", "Skill2_Tick"),
			Mk(17, "Hit", "1"),
			Mk(17, "SFX", "Stab"),
			Mk(22, "HitboxOn", "Skill2_Tick"),
			Mk(22, "Hit", "1"),
			Mk(22, "SFX", "Stab"),
			Mk(26, "HitboxOff", "Skill2_Tick"),
			Mk(26, "TrailOff", ""),
		},
	}),

	DualDarkheart_Skill3 = M.Clip({
		Name = "DualDarkheart_Skill3",
		TotalFrames = 26,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, idlePoseA),
			K(7, {
				["Torso"] = P("Torso", 12, 0, 0, 0, -0.15, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 75, 42, -36),
				["Left Arm"] = P("Left Arm", 75, -42, 36),
			}),
			K(10, {
				["Torso"] = P("Torso", -20, 0, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 88, -58, 38),
				["Left Arm"] = P("Left Arm", 88, 58, -38),
			}),
			K(26, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "DarkCharge"),
			Mk(9, "SFX", "AbyssalWave"),
			Mk(10, "SpawnProjectile", "DualDarkheart_Skill3"),
		},
	}),

	DualDarkheart_Skill4 = M.Clip({
		Name = "DualDarkheart_Skill4",
		TotalFrames = 51,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -22, 0, 0, 0, -0.28, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", -35, -18, 22),
				["Left Arm"] = P("Left Arm", -35, 18, -22),
			}),
			K(12, {
				["Torso"] = P("Torso", -36, 0, 0, 0, -0.35, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", -58, -12, 24),
				["Left Arm"] = P("Left Arm", -58, 12, -24),
			}),
			K(25, {
				["Torso"] = P("Torso", -10, 80, 0, 0, -0.18, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 35, -35, 32),
				["Left Arm"] = P("Left Arm", 35, 35, -32),
			}),
			K(37, {
				["Torso"] = P("Torso", -4, 155, 0, 0, -0.14, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 22, -55, 65),
				["Left Arm"] = P("Left Arm", 22, 55, -65),
			}),
			K(44, {
				["Torso"] = P("Torso", -8, 70, 0, 0, -0.16, 0, "CubicV2", "Out"),
			}),
			K(51, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "CrimsonAura"),
			Mk(11, "DashStart", "22.0"),
			Mk(11, "IFramesOn", ""),
			Mk(11, "HitboxOn", "Skill4_Dash"),
			Mk(19, "IFramesOff", ""),
			Mk(19, "HitboxOff", "Skill4_Dash"),
			Mk(37, "SFX", "Snap"),
			Mk(37, "VFX", "EclipseBurst"),
		},
	}),

	DualDarkheart_Ultimate = M.Clip({
		Name = "DualDarkheart_Ultimate",
		TotalFrames = 80,
		Loop = false,
		Priority = "Action4",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -20, 0, 0, 0, -0.25, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 55, -38, 22),
				["Left Arm"] = P("Left Arm", 55, 38, -22),
			}),
			K(12, {
				["Torso"] = P("Torso", -30, 0, 0, 0, -0.28, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 92, 10, 0),
				["Left Arm"] = P("Left Arm", 92, -10, 0),
			}),
			K(26, {
				["Torso"] = P("Torso", -16, 48, 0, 0, -0.20, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 96, 46, -34),
				["Left Arm"] = P("Left Arm", 40, 42, -20),
			}),
			K(32, {
				["Torso"] = P("Torso", -16, 0, 0, 0, -0.20, 0, "CubicV2", "InOut"),
				["Right Arm"] = P("Right Arm", 68, 2, -6),
				["Left Arm"] = P("Left Arm", 68, -2, 6),
			}),
			K(38, {
				["Torso"] = P("Torso", -16, -48, 0, 0, -0.20, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 40, -42, 20),
				["Left Arm"] = P("Left Arm", 96, -46, 34),
			}),
			K(50, {
				["Torso"] = P("Torso", 12, 0, 0, 0, -0.14, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 112, -52, 34),
				["Left Arm"] = P("Left Arm", 112, 52, -34),
			}),
			K(53, {
				["Torso"] = P("Torso", -8, 0, 0, 0, -0.22, 0, "CubicV2", "InOut"),
				["Right Arm"] = P("Right Arm", 100, 0, 0),
				["Left Arm"] = P("Left Arm", 100, 0, 0),
			}),
			K(56, {
				["Torso"] = P("Torso", -26, 0, 0, 0, -0.28, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 88, 52, -38),
				["Left Arm"] = P("Left Arm", 88, -52, 38),
				["Right Leg"] = P("Right Leg", 30, 0, 10),
				["Left Leg"] = P("Left Leg", -34, 0, -10),
			}),
			K(68, {
				["Torso"] = P("Torso", -18, -8, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 30, -14, 4),
			}),
			K(80, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "UltAura"),
			Mk(12, "GrabCheck", ""),
			Mk(20, "IFramesOn", ""),
			Mk(24, "HitboxOn", "Ult_Cut"),
			Mk(24, "SFX", "RapidSlash"),
			Mk(36, "SFX", "RapidSlash"),
			Mk(48, "SFX", "RapidSlash"),
			Mk(56, "HitboxOn", "Ult_Final"),
			Mk(56, "Hit", "heavy"),
			Mk(56, "GrabRelease", ""),
			Mk(62, "IFramesOff", ""),
		},
	}),
}

return table.freeze(DualDarkheartClips)
