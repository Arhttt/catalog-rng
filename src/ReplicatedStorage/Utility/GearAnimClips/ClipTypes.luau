--!strict
-- ClipTypes.luau
-- Tipos compartilhados entre clipes R6 data-driven, ClipPlayer e GearAnimRegistry.

export type CueKind = "WindupSFX" | "SwingSFX" | "VFX" | "TrailOn" | "TrailOff"

export type AnimCue = {
	T: number,
	Kind: CueKind,
}

export type ClipSpec = {
	Id: string,
	Duration: number,
	HitTimeFrac: number,
	AllowSpin: boolean,
	Cues: { AnimCue },
	-- Cada linha: { t, root(3), torso(3), head(3), rArm(3), lArm(3), rLeg(3), lLeg(3), rWrist(3), lWrist(3) } (28 números)
	Frames: { { number } },
}

export type BakedFrame = {
	T: number,
	RootPos: Vector3,
	Torso: CFrame,
	Head: CFrame,
	RightArm: CFrame,
	LeftArm: CFrame,
	RightLeg: CFrame,
	LeftLeg: CFrame,
	RightWrist: CFrame,
	LeftWrist: CFrame,
}

export type BakedClip = {
	Id: string,
	Duration: number,
	HitTimeFrac: number,
	AllowSpin: boolean,
	Cues: { AnimCue },
	Frames: { BakedFrame },
}

export type RigPose = {
	RootPos: Vector3,
	Torso: CFrame,
	Head: CFrame,
	RightArm: CFrame,
	LeftArm: CFrame,
	RightLeg: CFrame,
	LeftLeg: CFrame,
	RightWrist: CFrame,
	LeftWrist: CFrame,
	AllowSpin: boolean?,
}

return {}
