--!strict

--[=[
	BanHammerClips — As 14 fichas `BanHammer_*` em 60 FPS (GDD 08 §5).
	Empunhadura R6: 2 Mãos Pesada (`Right Arm` líder + `Left Arm` apoiando o cabo).
]=]

local isRoblox = typeof(game) == "Instance"
local M = if isRoblox then require(script.Parent:WaitForChild("R6PoseMath")) else require("./R6PoseMath")
local P = M.Pose
local K = M.Key
local Mk = M.Mk

local idlePoseA = {
	["Right Arm"] = P("Right Arm", 34, 14, 12, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 38, -22, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local idlePoseB = {
	["Right Arm"] = P("Right Arm", 38, 14, 13, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 42, -22, -11, 0, 0, 0, "CubicV2", "InOut"),
}

local idleReturnFull = {
	["Torso"] = P("Torso", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Head"] = P("Head", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Right Arm"] = P("Right Arm", 34, 14, 12, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 38, -22, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local blockPose = {
	["Right Arm"] = P("Right Arm", 84, 24, 10, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 82, -28, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local BanHammerClips: { [string]: M.ClipSpec } = {
	BanHammer_Idle = M.Clip({
		Name = "BanHammer_Idle",
		TotalFrames = 72,
		Loop = true,
		Priority = "Idle",
		Keyframes = {
			K(0, idlePoseA),
			K(36, idlePoseB),
			K(72, idlePoseA),
		},
		Markers = {},
	}),

	BanHammer_Block = M.Clip({
		Name = "BanHammer_Block",
		TotalFrames = 24,
		Loop = true,
		Priority = "Action",
		Keyframes = {
			K(0, blockPose),
			K(12, {
				["Right Arm"] = P("Right Arm", 86, 26, 10, 0, 0, 0, "CubicV2", "InOut"),
				["Left Arm"] = P("Left Arm", 84, -30, -10, 0, 0, 0, "CubicV2", "InOut"),
			}),
			K(24, blockPose),
		},
		Markers = {},
	}),

	BanHammer_BlockHit = M.Clip({
		Name = "BanHammer_BlockHit",
		TotalFrames = 12,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, blockPose),
			K(4, {
				["Torso"] = P("Torso", 6, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 10, 0, 0),
				["Right Arm"] = P("Right Arm", 72, 20, 14),
				["Left Arm"] = P("Left Arm", 70, -24, -14),
			}),
			K(12, {
				["Torso"] = P("Torso", 0, 0, 0),
				["Head"] = P("Head", 0, 0, 0),
				["Right Arm"] = P("Right Arm", 84, 24, 10),
				["Left Arm"] = P("Left Arm", 82, -28, -10),
			}),
		},
		Markers = {
			Mk(1, "Deflect", ""),
			Mk(1, "VFX", "Sparks"),
			Mk(1, "SFX", "HeavyBlock"),
		},
	}),

	BanHammer_M1 = M.Clip({
		Name = "BanHammer_M1",
		TotalFrames = 25,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(7, {
				["Torso"] = P("Torso", -4, -46, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 4, 34, 0),
				["Right Arm"] = P("Right Arm", 76, -50, 38),
				["Left Arm"] = P("Left Arm", 70, 14, 20),
			}),
			K(11, {
				["Torso"] = P("Torso", -10, 40, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 8, -28, 0),
				["Right Arm"] = P("Right Arm", 86, 40, -24),
				["Left Arm"] = P("Left Arm", 82, -32, -16),
			}),
			K(25, idleReturnFull),
		},
		Markers = {
			Mk(3, "Lunge", "2.0"),
			Mk(8, "TrailOn", ""),
			Mk(8, "SFX", "HeavyWhoosh"),
			Mk(10, "HitboxOn", "M1"),
			Mk(10, "Hit", "1"),
			Mk(14, "HitboxOff", "M1"),
			Mk(14, "TrailOff", ""),
			Mk(14, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	BanHammer_M2 = M.Clip({
		Name = "BanHammer_M2",
		TotalFrames = 25,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(7, {
				["Torso"] = P("Torso", -6, 42, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 6, -30, 0),
				["Right Arm"] = P("Right Arm", 42, 44, -24),
				["Left Arm"] = P("Left Arm", 48, -28, -20),
			}),
			K(9, {
				["Torso"] = P("Torso", -2, 2, 0, 0, 0, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 2, 0, 0),
				["Right Arm"] = P("Right Arm", 84, 4, 0),
				["Left Arm"] = P("Left Arm", 84, -2, 0),
			}),
			K(11, {
				["Torso"] = P("Torso", 4, -36, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -4, 28, 0),
				["Right Arm"] = P("Right Arm", 116, -36, 22),
				["Left Arm"] = P("Left Arm", 112, 24, 18),
			}),
			K(25, idleReturnFull),
		},
		Markers = {
			Mk(3, "Lunge", "2.0"),
			Mk(8, "TrailOn", ""),
			Mk(8, "SFX", "HeavyWhoosh"),
			Mk(10, "HitboxOn", "M2"),
			Mk(10, "Hit", "2"),
			Mk(14, "HitboxOff", "M2"),
			Mk(14, "TrailOff", ""),
			Mk(14, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	BanHammer_M3 = M.Clip({
		Name = "BanHammer_M3",
		TotalFrames = 27,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(8, {
				["Torso"] = P("Torso", 8, -18, 0, 0, 0, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 132, -16, 14),
				["Left Arm"] = P("Left Arm", 130, 16, -14),
			}),
			K(12, {
				["Torso"] = P("Torso", -16, 14, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 12, -10, 0),
				["Right Arm"] = P("Right Arm", 58, 20, -12),
				["Left Arm"] = P("Left Arm", 56, -16, 12),
			}),
			K(27, idleReturnFull),
		},
		Markers = {
			Mk(4, "Lunge", "2.5"),
			Mk(9, "TrailOn", ""),
			Mk(9, "SFX", "HeavyWhoosh"),
			Mk(11, "HitboxOn", "M3"),
			Mk(11, "Hit", "3"),
			Mk(15, "HitboxOff", "M3"),
			Mk(15, "TrailOff", ""),
			Mk(15, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	BanHammer_M4 = M.Clip({
		Name = "BanHammer_M4",
		TotalFrames = 41,
		Loop = false,
		Priority = "Action2",
		NoTrail = true,
		Keyframes = {
			K(0, idleReturnFull),
			K(9, {
				["Torso"] = P("Torso", -4, -76, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 4, 48, 0),
				["Right Arm"] = P("Right Arm", 84, -52, 36),
				["Left Arm"] = P("Left Arm", 78, 14, 20),
			}),
			K(12, {
				["Torso"] = P("Torso", -8, -28, 0, 0, 0, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 6, 18, 0),
				["Right Arm"] = P("Right Arm", 88, -4, 4),
				["Left Arm"] = P("Left Arm", 84, -12, 0),
			}),
			K(15, {
				["Torso"] = P("Torso", -12, 18, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 8, -14, 0),
				["Right Arm"] = P("Right Arm", 92, 44, -28),
				["Left Arm"] = P("Left Arm", 88, -36, -20),
			}),
			K(41, idleReturnFull),
		},
		Markers = {
			Mk(5, "Lunge", "3.5"),
			Mk(12, "SFX", "BassWhoosh"),
			Mk(14, "HitboxOn", "M4"),
			Mk(14, "Hit", "heavy"),
			Mk(14, "VFX", "Shockwave"),
			Mk(19, "HitboxOff", "M4"),
		},
	}),

	BanHammer_Uppercut = M.Clip({
		Name = "BanHammer_Uppercut",
		TotalFrames = 36,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -24, 0, 0, 0, -0.42, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 20, 18, -12),
				["Left Arm"] = P("Left Arm", 22, -18, 12),
				["Right Leg"] = P("Right Leg", 36, 0, 8),
				["Left Leg"] = P("Left Leg", -36, 0, -8),
			}),
			K(13, {
				["Torso"] = P("Torso", 16, 0, 0, 0, 0.12, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -18, 0, 0),
				["Right Arm"] = P("Right Arm", 125, 16, -8),
				["Left Arm"] = P("Left Arm", 122, -16, 8),
			}),
			K(36, idlePoseA),
		},
		Markers = {
			Mk(4, "Lunge", "2.0"),
			Mk(11, "SFX", "HeavyUpSwing"),
			Mk(13, "HitboxOn", "Uppercut"),
			Mk(13, "VFX", "GroundDust"),
			Mk(18, "HitboxOff", "Uppercut"),
		},
	}),

	BanHammer_Downslam = M.Clip({
		Name = "BanHammer_Downslam",
		TotalFrames = 32,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 25, 0, 0, 0, 0.15, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 132, 14, 0),
				["Left Arm"] = P("Left Arm", 130, -14, 0),
			}),
			K(6, {
				["Torso"] = P("Torso", -65, 0, 0, 0, 0.25, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 126, 12, 0),
				["Left Arm"] = P("Left Arm", 124, -12, 0),
			}),
			K(12, {
				["Torso"] = P("Torso", -36, 0, 0, 0, -0.32, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 22, 0, 0),
				["Right Arm"] = P("Right Arm", 45, 16, -12),
				["Left Arm"] = P("Left Arm", 44, -16, 12),
			}),
			K(32, idlePoseA),
		},
		Markers = {
			Mk(1, "SFX", "AirWhoosh"),
			Mk(12, "HitboxOn", "Downslam"),
			Mk(12, "Impact", "fire"),
			Mk(12, "VFX", "Crater"),
			Mk(17, "HitboxOff", "Downslam"),
		},
	}),

	BanHammer_Skill1 = M.Clip({
		Name = "BanHammer_Skill1",
		TotalFrames = 34,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, idlePoseA),
			K(5, {
				["Torso"] = P("Torso", 8, -8, 0, 0, -0.02, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 92, -4, 16),
				["Left Arm"] = P("Left Arm", 104, 14, -8),
			}),
			K(10, {
				["Torso"] = P("Torso", 18, 0, 0, 0, 0.05, 0, "CubicV2", "In"),
				["Head"] = P("Head", -14, 0, 0),
				["Right Arm"] = P("Right Arm", 155, 14, 0),
				["Left Arm"] = P("Left Arm", 152, -14, 0),
			}),
			K(15, {
				["Torso"] = P("Torso", -34, 0, 0, 0, -0.38, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 20, 0, 0),
				["Right Arm"] = P("Right Arm", 58, 16, 0),
				["Left Arm"] = P("Left Arm", 56, -16, 0),
				["Right Leg"] = P("Right Leg", 35, 0, 8),
				["Left Leg"] = P("Left Leg", -35, 0, -8),
			}),
			K(34, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "ChargeUp"),
			Mk(14, "SFX", "GroundSmash"),
			Mk(15, "HitboxOn", "Skill1"),
			Mk(15, "Impact", "fire"),
			Mk(15, "VFX", "RockLine"),
			Mk(20, "HitboxOff", "Skill1"),
		},
	}),

	BanHammer_Skill2 = M.Clip({
		Name = "BanHammer_Skill2",
		TotalFrames = 56,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -16, -24, 0, 0, -0.18, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", -32, -20, 26),
				["Left Arm"] = P("Left Arm", 65, -24, -18),
			}),
			K(15, {
				["Torso"] = P("Torso", -28, 12, 0, 0, -0.28, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", -20, -16, 22),
				["Left Arm"] = P("Left Arm", 88, 10, -12),
				["Right Leg"] = P("Right Leg", 34, 0, 6),
				["Left Leg"] = P("Left Leg", -34, 0, -6),
			}),
			K(25, {
				["Torso"] = P("Torso", -6, 6, 0, 0, -0.10, 0, "CubicV2", "InOut"),
				["Right Arm"] = P("Right Arm", 64, 4, 10),
				["Left Arm"] = P("Left Arm", 112, -4, -6),
			}),
			K(34, {
				["Torso"] = P("Torso", 14, 0, 0, 0, 0.05, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 142, 16, 0),
				["Left Arm"] = P("Left Arm", 138, -16, 0),
			}),
			K(48, {
				["Torso"] = P("Torso", -32, 0, 0, 0, -0.35, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 52, 18, 0),
				["Left Arm"] = P("Left Arm", 50, -18, 0),
			}),
			K(56, idlePoseA),
		},
		Markers = {
			Mk(12, "DashStart", "24.0"),
			Mk(12, "HyperArmorOn", ""),
			Mk(12, "GrabCheck", ""),
			Mk(32, "HyperArmorOff", ""),
			Mk(48, "HitboxOn", "Skill2_Slam"),
			Mk(48, "Impact", "fire"),
			Mk(48, "GrabRelease", ""),
		},
	}),

	BanHammer_Skill3 = M.Clip({
		Name = "BanHammer_Skill3",
		TotalFrames = 58,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, idlePoseA),
			K(10, {
				["Torso"] = P("Torso", -10, 0, 0, 0, -0.15, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 86, 20, -12),
				["Left Arm"] = P("Left Arm", 84, -22, 12),
			}),
			K(18, {
				["Torso"] = P("Torso", -10, -90, 0, 0, -0.15, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 86, 20, -12),
				["Left Arm"] = P("Left Arm", 84, -22, 12),
			}),
			K(26, {
				["Torso"] = P("Torso", -10, -180, 0, 0, -0.15, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 86, 20, -12),
				["Left Arm"] = P("Left Arm", 84, -22, 12),
			}),
			K(34, {
				["Torso"] = P("Torso", -10, -270, 0, 0, -0.15, 0, "Linear", "InOut"),
				["Right Arm"] = P("Right Arm", 86, 20, -12),
				["Left Arm"] = P("Left Arm", 84, -22, 12),
			}),
			K(42, {
				["Torso"] = P("Torso", -10, -360, 0, 0, -0.15, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 86, 20, -12),
				["Left Arm"] = P("Left Arm", 84, -22, 12),
			}),
			K(58, idlePoseA),
		},
		Markers = {
			Mk(10, "VFX", "SpinRingOn"),
			Mk(11, "HitboxOn", "Skill3_Tick"),
			Mk(11, "SFX", "SpinWhoosh"),
			Mk(19, "HitboxOn", "Skill3_Tick"),
			Mk(19, "SFX", "SpinWhoosh"),
			Mk(27, "HitboxOn", "Skill3_Tick"),
			Mk(27, "SFX", "SpinWhoosh"),
			Mk(35, "HitboxOn", "Skill3_Tick"),
			Mk(35, "SFX", "SpinWhoosh"),
			Mk(35, "Hit", "heavy"),
			Mk(42, "HitboxOff", "Skill3_Tick"),
			Mk(42, "VFX", "SpinRingOff"),
		},
	}),

	BanHammer_Skill4 = M.Clip({
		Name = "BanHammer_Skill4",
		TotalFrames = 58,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -18, 0, 0, 0, -0.35, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 110, 12, 0),
				["Left Arm"] = P("Left Arm", 108, -12, 0),
			}),
			K(14, {
				["Torso"] = P("Torso", 24, 0, 0, 0, 0.35, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", -18, 0, 0),
				["Right Arm"] = P("Right Arm", 162, 14, 0),
				["Left Arm"] = P("Left Arm", 158, -14, 0),
			}),
			K(25, {
				["Torso"] = P("Torso", -36, 0, 0, 0, -0.45, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 22, 0, 0),
				["Right Arm"] = P("Right Arm", 52, 18, 0),
				["Left Arm"] = P("Left Arm", 50, -18, 0),
				["Right Leg"] = P("Right Leg", 40, 0, 8),
				["Left Leg"] = P("Left Leg", -40, 0, -8),
			}),
			K(58, idlePoseA),
		},
		Markers = {
			Mk(1, "SFX", "Leap"),
			Mk(1, "VFX", "Telegraph"),
			Mk(12, "HyperArmorOn", ""),
			Mk(25, "HitboxOn", "Skill4"),
			Mk(25, "Impact", "fire"),
			Mk(25, "VFX", "MeteorCrater"),
			Mk(25, "SFX", "Boom"),
			Mk(32, "HitboxOff", "Skill4"),
			Mk(32, "HyperArmorOff", ""),
		},
	}),

	BanHammer_Ultimate = M.Clip({
		Name = "BanHammer_Ultimate",
		TotalFrames = 62,
		Loop = false,
		Priority = "Action4",
		Keyframes = {
			K(0, idlePoseA),
			K(7, {
				["Torso"] = P("Torso", 10, -8, 0, 0, 0.04, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -8, 8, 0),
				["Right Arm"] = P("Right Arm", 96, -4, 16),
				["Left Arm"] = P("Left Arm", 108, 12, -8),
			}),
			K(14, {
				["Torso"] = P("Torso", 22, 0, 0, 0, 0.15, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", -18, 0, 0),
				["Right Arm"] = P("Right Arm", 164, 14, 0),
				["Left Arm"] = P("Left Arm", 160, -14, 0),
			}),
			K(25, {
				["Torso"] = P("Torso", -38, 0, 0, 0, -0.48, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 24, 0, 0),
				["Right Arm"] = P("Right Arm", 56, 16, 0),
				["Left Arm"] = P("Left Arm", 54, -16, 0),
				["Right Leg"] = P("Right Leg", 42, 0, 10),
				["Left Leg"] = P("Left Leg", -42, 0, -10),
			}),
			K(62, idlePoseA),
		},
		Markers = {
			Mk(1, "HyperArmorOn", ""),
			Mk(1, "VFX", "Telegraph"),
			Mk(1, "SFX", "ChargeRoar"),
			Mk(25, "HitboxOn", "Ultimate"),
			Mk(25, "Impact", "fire"),
			Mk(25, "VFX", "BanStampShockwave"),
			Mk(25, "SFX", "ThunderSlam"),
			Mk(34, "HitboxOff", "Ultimate"),
			Mk(34, "HyperArmorOff", ""),
		},
	}),
}

return table.freeze(BanHammerClips)
