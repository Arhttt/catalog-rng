--!strict

--[=[
	EscudoClips — As 14 fichas `Escudo_*` em 60 FPS (GDD 08 §6).
	Empunhadura R6: Antebraço Esquerdo (`Left Arm` com escudo; `Right Arm` livre para punhos).
]=]

local isRoblox = typeof(game) == "Instance"
local M = if isRoblox then require(script.Parent:WaitForChild("R6PoseMath")) else require("./R6PoseMath")
local P = M.Pose
local K = M.Key
local Mk = M.Mk

local idlePoseA = {
	["Right Arm"] = P("Right Arm", 24, -10, 8, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 42, 22, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local idlePoseB = {
	["Right Arm"] = P("Right Arm", 28, -10, 9, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 46, 24, -11, 0, 0, 0, "CubicV2", "InOut"),
}

local idleReturnFull = {
	["Torso"] = P("Torso", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Head"] = P("Head", 0, 0, 0, 0, 0, 0, "CubicV2", "Out"),
	["Right Arm"] = P("Right Arm", 24, -10, 8, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 42, 22, -10, 0, 0, 0, "CubicV2", "InOut"),
}

local blockPose = {
	["Right Arm"] = P("Right Arm", 68, 28, -18, 0, 0, 0, "CubicV2", "InOut"),
	["Left Arm"] = P("Left Arm", 88, 34, -22, 0, 0, 0, "CubicV2", "InOut"),
}

local EscudoClips: { [string]: M.ClipSpec } = {
	Escudo_Idle = M.Clip({
		Name = "Escudo_Idle",
		TotalFrames = 60,
		Loop = true,
		Priority = "Idle",
		Keyframes = {
			K(0, idlePoseA),
			K(30, idlePoseB),
			K(60, idlePoseA),
		},
		Markers = {},
	}),

	Escudo_Block = M.Clip({
		Name = "Escudo_Block",
		TotalFrames = 20,
		Loop = true,
		Priority = "Action",
		Keyframes = {
			K(0, blockPose),
			K(10, {
				["Right Arm"] = P("Right Arm", 70, 30, -20, 0, 0, 0, "CubicV2", "InOut"),
				["Left Arm"] = P("Left Arm", 90, 36, -24, 0, 0, 0, "CubicV2", "InOut"),
			}),
			K(20, blockPose),
		},
		Markers = {},
	}),

	Escudo_BlockHit = M.Clip({
		Name = "Escudo_BlockHit",
		TotalFrames = 10,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, blockPose),
			K(3, {
				["Torso"] = P("Torso", 5, 12, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 80, 28, -18),
				["Right Arm"] = P("Right Arm", 62, 22, -14),
			}),
			K(10, {
				["Torso"] = P("Torso", 0, 0, 0),
				["Left Arm"] = P("Left Arm", 88, 34, -22),
				["Right Arm"] = P("Right Arm", 68, 28, -18),
			}),
		},
		Markers = {
			Mk(1, "Deflect", ""),
			Mk(1, "VFX", "BlueSpark"),
			Mk(1, "SFX", "HeavyShieldClang"),
		},
	}),

	Escudo_M1 = M.Clip({
		Name = "Escudo_M1",
		TotalFrames = 18,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(5, {
				["Torso"] = P("Torso", -4, 30, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 78, 48, -24),
				["Right Arm"] = P("Right Arm", 28, -18, 12),
			}),
			K(8, {
				["Torso"] = P("Torso", -8, -26, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 88, -24, 18),
				["Right Arm"] = P("Right Arm", 32, -12, 14),
			}),
			K(18, idleReturnFull),
		},
		Markers = {
			Mk(2, "Lunge", "2.5"),
			Mk(5, "TrailOn", ""),
			Mk(5, "SFX", "ShieldWhoosh"),
			Mk(7, "HitboxOn", "M1"),
			Mk(7, "Hit", "1"),
			Mk(10, "HitboxOff", "M1"),
			Mk(10, "TrailOff", ""),
			Mk(10, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	Escudo_M2 = M.Clip({
		Name = "Escudo_M2",
		TotalFrames = 18,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(5, {
				["Torso"] = P("Torso", -4, -28, 0, 0, 0, 0, "CubicV2", "Out"),
				["Right Arm"] = P("Right Arm", 38, -42, 22),
				["Left Arm"] = P("Left Arm", 64, 22, -14),
			}),
			K(8, {
				["Torso"] = P("Torso", -10, 30, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 8, -22, 0),
				["Right Arm"] = P("Right Arm", 90, 22, -10),
				["Left Arm"] = P("Left Arm", 40, 32, -18),
			}),
			K(18, idleReturnFull),
		},
		Markers = {
			Mk(2, "Lunge", "2.5"),
			Mk(5, "SFX", "FistWhoosh"),
			Mk(7, "HitboxOn", "M2"),
			Mk(7, "Hit", "2"),
			Mk(10, "HitboxOff", "M2"),
			Mk(10, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	Escudo_M3 = M.Clip({
		Name = "Escudo_M3",
		TotalFrames = 20,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, idleReturnFull),
			K(6, {
				["Torso"] = P("Torso", -8, 18, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 30, 28, -14),
				["Right Arm"] = P("Right Arm", 32, -14, 10),
			}),
			K(9, {
				["Torso"] = P("Torso", 6, -18, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 116, -14, 12),
				["Right Arm"] = P("Right Arm", 26, -10, 12),
			}),
			K(20, idleReturnFull),
		},
		Markers = {
			Mk(3, "Lunge", "3.0"),
			Mk(6, "TrailOn", ""),
			Mk(6, "SFX", "MetalWhoosh"),
			Mk(8, "HitboxOn", "M3"),
			Mk(8, "Hit", "3"),
			Mk(11, "HitboxOff", "M3"),
			Mk(11, "TrailOff", ""),
			Mk(11, "CancelWindowOpen", "Skill,Dash"),
		},
	}),

	Escudo_M4 = M.Clip({
		Name = "Escudo_M4",
		TotalFrames = 33,
		Loop = false,
		Priority = "Action2",
		NoTrail = true,
		Keyframes = {
			K(0, idleReturnFull),
			K(8, {
				["Torso"] = P("Torso", 6, 18, 0, 0, 0, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 74, 26, -14),
				["Right Arm"] = P("Right Arm", 68, 14, -10),
			}),
			K(12, {
				["Torso"] = P("Torso", -12, 0, 0, 0, 0, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 10, 0, 0),
				["Left Arm"] = P("Left Arm", 92, -10, 6),
				["Right Arm"] = P("Right Arm", 88, 18, -8),
			}),
			K(33, idleReturnFull),
		},
		Markers = {
			Mk(4, "Lunge", "4.5"),
			Mk(9, "SFX", "HeavyBash"),
			Mk(11, "HitboxOn", "M4"),
			Mk(11, "Hit", "heavy"),
			Mk(11, "VFX", "ImpactRing"),
			Mk(15, "HitboxOff", "M4"),
		},
	}),

	Escudo_Uppercut = M.Clip({
		Name = "Escudo_Uppercut",
		TotalFrames = 28,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", -20, 14, 0, 0, -0.38, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 24, 24, -18),
				["Right Arm"] = P("Right Arm", 28, -16, 14),
			}),
			K(10, {
				["Torso"] = P("Torso", 14, -14, 0, 0, 0.12, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -16, 0, 0),
				["Left Arm"] = P("Left Arm", 126, -12, 12),
				["Right Arm"] = P("Right Arm", 40, -10, 14),
			}),
			K(28, idlePoseA),
		},
		Markers = {
			Mk(3, "Lunge", "2.0"),
			Mk(8, "SFX", "UpwardBash"),
			Mk(10, "HitboxOn", "Uppercut"),
			Mk(10, "VFX", "UpSpark"),
			Mk(14, "HitboxOff", "Uppercut"),
		},
	}),

	Escudo_Downslam = M.Clip({
		Name = "Escudo_Downslam",
		TotalFrames = 26,
		Loop = false,
		Priority = "Action2",
		Keyframes = {
			K(0, {
				["Torso"] = P("Torso", 20, 0, 0, 0, 0.15, 0, "Linear", "InOut"),
				["Left Arm"] = P("Left Arm", 128, -12, 10),
				["Right Arm"] = P("Right Arm", 85, -18, 12),
			}),
			K(5, {
				["Torso"] = P("Torso", -45, 0, 0, 0, 0.20, 0, "Linear", "InOut"),
				["Left Arm"] = P("Left Arm", 112, -8, 10),
			}),
			K(9, {
				["Torso"] = P("Torso", -32, 0, 0, 0, -0.32, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 46, -12, 16),
				["Right Arm"] = P("Right Arm", 48, 14, -12),
			}),
			K(26, idlePoseA),
		},
		Markers = {
			Mk(1, "SFX", "AirBash"),
			Mk(9, "HitboxOn", "Downslam"),
			Mk(9, "Impact", "holy"),
			Mk(9, "VFX", "SlamDown"),
			Mk(13, "HitboxOff", "Downslam"),
		},
	}),

	Escudo_Skill1 = M.Clip({
		Name = "Escudo_Skill1",
		TotalFrames = 30,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, blockPose),
			K(8, {
				["Torso"] = P("Torso", -26, 22, 0, 0, -0.30, 0, "Linear", "InOut"),
				["Left Arm"] = P("Left Arm", 92, 40, -26),
				["Right Arm"] = P("Right Arm", 65, 28, -18),
				["Right Leg"] = P("Right Leg", 34, 0, 8),
				["Left Leg"] = P("Left Leg", -34, 0, -8),
			}),
			K(18, {
				["Torso"] = P("Torso", -24, 16, 0, 0, -0.26, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 94, 34, -22),
				["Right Arm"] = P("Right Arm", 68, 22, -16),
			}),
			K(30, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "BlueCharge"),
			Mk(8, "DashStart", "18.0"),
			Mk(8, "HyperArmorOn", ""),
			Mk(8, "HitboxOn", "Skill1"),
			Mk(8, "SFX", "ShieldRush"),
			Mk(20, "HitboxOff", "Skill1"),
			Mk(20, "HyperArmorOff", ""),
		},
	}),

	Escudo_Skill2 = M.Clip({
		Name = "Escudo_Skill2",
		TotalFrames = 26,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, idlePoseA),
			K(7, {
				["Torso"] = P("Torso", -6, 62, 0, 0, -0.14, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 68, 65, -24),
				["Right Arm"] = P("Right Arm", 40, -24, 18),
			}),
			K(11, {
				["Torso"] = P("Torso", -16, -42, 0, 0, -0.20, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 92, -32, 16),
				["Right Arm"] = P("Right Arm", -26, -18, 22),
			}),
			K(22, {
				["Torso"] = P("Torso", -8, 12, 0, 0, -0.14, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 88, 24, -18),
			}),
			K(26, idlePoseA),
		},
		Markers = {
			Mk(1, "SFX", "SpinWindup"),
			Mk(10, "SpawnProjectile", "Escudo_Skill2"),
			Mk(10, "SFX", "ShieldThrow"),
			Mk(24, "VFX", "CatchFlash"),
		},
	}),

	Escudo_Skill3 = M.Clip({
		Name = "Escudo_Skill3",
		TotalFrames = 34,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, idlePoseA),
			K(8, {
				["Torso"] = P("Torso", 12, 10, 0, 0, 0.25, 0, "CubicV2", "InOut"),
				["Left Arm"] = P("Left Arm", 142, 18, -14),
				["Right Arm"] = P("Right Arm", 58, -18, 18),
			}),
			K(13, {
				["Torso"] = P("Torso", -30, 8, 0, 0, -0.42, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 48, 22, -16),
				["Right Arm"] = P("Right Arm", -25, -18, 24),
				["Right Leg"] = P("Right Leg", 38, 0, 10),
				["Left Leg"] = P("Left Leg", -38, 0, -10),
			}),
			K(34, idlePoseA),
		},
		Markers = {
			Mk(1, "VFX", "Telegraph"),
			Mk(10, "HyperArmorOn", ""),
			Mk(13, "HitboxOn", "Skill3"),
			Mk(13, "Impact", "holy"),
			Mk(13, "VFX", "ShockDome"),
			Mk(13, "SFX", "Shockwave"),
			Mk(18, "HitboxOff", "Skill3"),
			Mk(18, "HyperArmorOff", ""),
		},
	}),

	Escudo_Skill4 = M.Clip({
		Name = "Escudo_Skill4",
		TotalFrames = 45,
		Loop = false,
		Priority = "Action3",
		Keyframes = {
			K(0, blockPose),
			K(8, {
				["Torso"] = P("Torso", -10, 14, 0, 0, -0.22, 0, "CubicV2", "InOut"),
				["Head"] = P("Head", 8, -12, 0),
				["Left Arm"] = P("Left Arm", 88, 36, -24),
				["Right Arm"] = P("Right Arm", 32, -26, 20),
				["Right Leg"] = P("Right Leg", -26, 0, 12),
				["Left Leg"] = P("Left Leg", 28, 0, -12),
			}),
			K(34, {
				["Torso"] = P("Torso", -10, 14, 0, 0, -0.22, 0, "CubicV2", "Out"),
				["Head"] = P("Head", 8, -12, 0),
				["Left Arm"] = P("Left Arm", 88, 36, -24),
				["Right Arm"] = P("Right Arm", 32, -26, 20),
				["Right Leg"] = P("Right Leg", -26, 0, 12),
				["Left Leg"] = P("Left Leg", 28, 0, -12),
			}),
			K(45, idlePoseA),
		},
		Markers = {
			Mk(3, "CounterWindowOn", ""),
			Mk(3, "VFX", "AegisAura"),
			Mk(45, "CounterWindowOff", ""),
		},
	}),

	Escudo_Ultimate = M.Clip({
		Name = "Escudo_Ultimate",
		TotalFrames = 68,
		Loop = false,
		Priority = "Action4",
		Keyframes = {
			K(0, blockPose),
			K(15, {
				["Torso"] = P("Torso", -26, 12, 0, 0, -0.32, 0, "Linear", "InOut"),
				["Left Arm"] = P("Left Arm", 96, 36, -22),
				["Right Arm"] = P("Right Arm", 88, 28, -16),
				["Right Leg"] = P("Right Leg", 34, 0, 10),
				["Left Leg"] = P("Left Leg", -34, 0, -10),
			}),
			K(34, {
				["Torso"] = P("Torso", -24, 10, 0, 0, -0.28, 0, "CubicV2", "Out"),
				["Left Arm"] = P("Left Arm", 98, 28, -18),
				["Right Arm"] = P("Right Arm", 90, 22, -14),
			}),
			K(38, {
				["Torso"] = P("Torso", 8, -28, 0, 0, -0.14, 0, "CubicV2", "Out"),
				["Head"] = P("Head", -8, 18, 0),
				["Left Arm"] = P("Left Arm", 86, -34, 24),
				["Right Arm"] = P("Right Arm", 65, -36, 28),
			}),
			K(68, idlePoseA),
		},
		Markers = {
			Mk(1, "HyperArmorOn", ""),
			Mk(1, "VFX", "Telegraph"),
			Mk(1, "SFX", "TitanHorn"),
			Mk(15, "HitboxOn", "Ult_Charge"),
			Mk(37, "HitboxOn", "Ult_Blast"),
			Mk(37, "Impact", "holy"),
			Mk(37, "VFX", "TitanNova"),
			Mk(37, "SFX", "Boom"),
			Mk(46, "HitboxOff", "Ult_Blast"),
			Mk(46, "HyperArmorOff", ""),
		},
	}),
}

return table.freeze(EscudoClips)
