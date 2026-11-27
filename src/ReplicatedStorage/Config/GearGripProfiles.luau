--!strict
-- GearGripProfiles.luau
-- Calibração individual de empunhadura (posição, rotação, mão ativa, espelhamento DualWield,
-- remoção de FakeHandles legados e malha offhand do Korblox Shield) para todas as 29 Gears.

export type AnimFamily =
	| "Sword"
	| "Katana"
	| "Greatsword"
	| "Daggers"
	| "Hammer"
	| "Shield"
	| "Pistol"
	| "Blowgun"
	| "Rifle"
	| "Rocket"
	| "Throw"
	| "Staff"
	| "Potion"
	| "Coil"
	| "Boombox"

export type HandMode = "Right" | "Left" | "Dual" | "SwordAndShield"

export type AttachmentKind = "Blade" | "Hammer" | "Muzzle" | "Staff" | "Potion" | "Coil" | "Boombox" | "Shield"

export type CustomMeshSpec = {
	Name: string,
	Size: Vector3,
	MeshId: string,
	TextureId: string,
	Scale: Vector3,
	Color: Color3?,
	Material: Enum.Material?,
}

export type GearGripProfile = {
	Hand: HandMode,
	AnimFamily: AnimFamily,
	AttachmentKind: AttachmentKind,
	RightAdjustC0: CFrame,
	LeftAdjustC0: CFrame?,
	IgnoreParts: { string }?,
	CustomOffhandMesh: CustomMeshSpec?,
	UseTrail: boolean,
	TrailLifetime: number?,
}

local GearGripProfiles = {}

local PROFILES: { [string]: GearGripProfile } = {
	-- =========================================================================
	-- SWORDS (6) — Fio da lâmina para frente (-Z no espaço R6), palma no cabo
	-- =========================================================================
	classic_sword = {
		Hand = "Right",
		AnimFamily = "Sword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, 0),
		UseTrail = false,
		TrailLifetime = 0.22,
	},
	firebrand = {
		Hand = "Right",
		AnimFamily = "Sword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, 0),
		UseTrail = false,
		TrailLifetime = 0.26,
	},
	ronin_katana = {
		Hand = "Right",
		AnimFamily = "Katana",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, -0.10),
		UseTrail = false,
		TrailLifetime = 0.20,
	},
	venomshank = {
		Hand = "Right",
		AnimFamily = "Sword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, 0),
		UseTrail = false,
		TrailLifetime = 0.24,
	},
	illumina = {
		Hand = "Right",
		AnimFamily = "Sword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, 0),
		UseTrail = false,
		TrailLifetime = 0.24,
	},
	azure_periastron = {
		Hand = "Right",
		AnimFamily = "Sword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, -0.08),
		UseTrail = false,
		TrailLifetime = 0.24,
	},

	-- =========================================================================
	-- GREATSWORDS (3) — Espadões pesados com apoio visual de 2 mãos
	-- =========================================================================
	darkheart = {
		Hand = "Right",
		AnimFamily = "Greatsword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, -0.10),
		UseTrail = false,
		TrailLifetime = 0.28,
	},
	rainbow_periastron = {
		Hand = "Right",
		AnimFamily = "Greatsword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, -0.10),
		UseTrail = false,
		TrailLifetime = 0.30,
	},
	ivory_periastron = {
		Hand = "Right",
		AnimFamily = "Greatsword",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, -0.12),
		UseTrail = false,
		TrailLifetime = 0.30,
	},

	-- =========================================================================
	-- DUAL-WIELD DAGGERS (2) — Espelhamento simétrico Mão Direita + Mão Esquerda
	-- =========================================================================
	ice_dagger = {
		Hand = "Dual",
		AnimFamily = "Daggers",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.Angles(0, math.rad(6), 0),
		LeftAdjustC0 = CFrame.Angles(0, math.rad(-6), 0),
		UseTrail = false,
		TrailLifetime = 0.18,
	},
	dual_darkhearts = {
		Hand = "Dual",
		AnimFamily = "Daggers",
		AttachmentKind = "Blade",
		-- Remove FakeHandle flutuante (-2.21, 3.74, 1.59) do gear original do catálogo
		IgnoreParts = { "FakeHandle" },
		RightAdjustC0 = CFrame.Angles(0, math.rad(7), 0),
		LeftAdjustC0 = CFrame.Angles(0, math.rad(-7), 0),
		UseTrail = false,
		TrailLifetime = 0.20,
	},

	-- =========================================================================
	-- HAMMERS (2) — Cabeça frontal alinhada ao plano vertical de impacto
	-- =========================================================================
	sledge_hammer = {
		Hand = "Right",
		AnimFamily = "Hammer",
		AttachmentKind = "Hammer",
		RightAdjustC0 = CFrame.identity,
		UseTrail = false,
		TrailLifetime = 0.28,
	},
	ban_hammer = {
		Hand = "Right",
		AnimFamily = "Hammer",
		AttachmentKind = "Hammer",
		RightAdjustC0 = CFrame.identity,
		UseTrail = false,
		TrailLifetime = 0.30,
	},

	-- =========================================================================
	-- SHIELD + SWORD (1) — Espada Korblox na direita + Escudo Korblox na esquerda
	-- =========================================================================
	korblox_shield = {
		Hand = "SwordAndShield",
		AnimFamily = "Shield",
		AttachmentKind = "Blade",
		RightAdjustC0 = CFrame.new(0, 0, 0),
		-- Escudo Korblox clássico acoplado ao antebraço esquerdo cobrindo o lado frontal-esquerdo
		LeftAdjustC0 = CFrame.new(-0.56, 0.32, 0.05) * CFrame.Angles(math.rad(-90), 0, math.rad(-90)),
		CustomOffhandMesh = {
			Name = "KorbloxShield",
			Size = Vector3.new(2, 0.2, 4),
			MeshId = "rbxassetid://68377909",
			TextureId = "rbxassetid://68377905",
			Scale = Vector3.new(1.3, 1.3, 1.3),
			Color = Color3.fromRGB(70, 120, 200),
			Material = Enum.Material.Metal,
		},
		UseTrail = false,
		TrailLifetime = 0.24,
	},

	-- =========================================================================
	-- RANGED (6) — Cano apontando exatamente para frente (-Z ao mirar)
	-- =========================================================================
	paintball_gun = {
		Hand = "Right",
		AnimFamily = "Pistol",
		AttachmentKind = "Muzzle",
		RightAdjustC0 = CFrame.new(0, 0.35, 0.30) * CFrame.Angles(0, math.rad(45), 0),
		UseTrail = false,
	},
	bamboo_blowgun = {
		Hand = "Right",
		AnimFamily = "Blowgun",
		AttachmentKind = "Muzzle",
		-- Redireciona tubo de Arm -Z para Arm -Y (aponta reto ao elevar o braço para a boca)
		RightAdjustC0 = CFrame.new(0, 0.20, 0) * CFrame.Angles(math.rad(-90), 0, 0),
		UseTrail = false,
	},
	hyperlaser_gun = {
		Hand = "Right",
		AnimFamily = "Rifle",
		AttachmentKind = "Muzzle",
		RightAdjustC0 = CFrame.new(0, 0.05, 0),
		UseTrail = false,
	},
	red_hyperlaser = {
		Hand = "Right",
		AnimFamily = "Rifle",
		AttachmentKind = "Muzzle",
		RightAdjustC0 = CFrame.new(0, 0.05, 0),
		UseTrail = false,
	},
	rocket_launcher = {
		Hand = "Right",
		AnimFamily = "Rocket",
		AttachmentKind = "Muzzle",
		-- Apoia o tubo pesadamente sobre o ombro direito, apontando para frente
		RightAdjustC0 = CFrame.new(0.18, 0.15, 0.30),
		UseTrail = false,
	},
	subspace_tripmine = {
		Hand = "Right",
		AnimFamily = "Throw",
		AttachmentKind = "Muzzle",
		RightAdjustC0 = CFrame.new(0, 0.38, -0.10),
		UseTrail = false,
	},

	-- =========================================================================
	-- STAFFS (2) — Haste firme na mão com topo mágico apontando para frente/cima
	-- =========================================================================
	ice_staff = {
		Hand = "Right",
		AnimFamily = "Staff",
		AttachmentKind = "Staff",
		RightAdjustC0 = CFrame.new(0, 0.25, 0),
		UseTrail = true,
		TrailLifetime = 0.24,
	},
	crimson_staff = {
		Hand = "Right",
		AnimFamily = "Staff",
		AttachmentKind = "Staff",
		RightAdjustC0 = CFrame.new(0, 0.25, 0),
		UseTrail = true,
		TrailLifetime = 0.24,
	},

	-- =========================================================================
	-- POTIONS (4) — Lata/frasco em pé na palma direita sem atravessar rosto ao beber
	-- =========================================================================
	bloxy_cola = {
		Hand = "Right",
		AnimFamily = "Potion",
		AttachmentKind = "Potion",
		RightAdjustC0 = CFrame.new(0, 0.08, 0),
		UseTrail = false,
	},
	healing_potion = {
		Hand = "Right",
		AnimFamily = "Potion",
		AttachmentKind = "Potion",
		RightAdjustC0 = CFrame.new(0, 0.08, 0),
		UseTrail = false,
	},
	ninja_blink_potion = {
		Hand = "Right",
		AnimFamily = "Potion",
		AttachmentKind = "Potion",
		RightAdjustC0 = CFrame.new(0.15, -0.35, 0.15),
		UseTrail = false,
	},
	epicsauce = {
		Hand = "Right",
		AnimFamily = "Potion",
		AttachmentKind = "Potion",
		RightAdjustC0 = CFrame.new(0, 0.10, 0),
		UseTrail = false,
	},

	-- =========================================================================
	-- COILS & BOOMBOX (3) — Molas envoltas no antebraço; Boombox sobre ombro direito
	-- =========================================================================
	speed_coil = {
		Hand = "Right",
		AnimFamily = "Coil",
		AttachmentKind = "Coil",
		RightAdjustC0 = CFrame.identity,
		UseTrail = true,
		TrailLifetime = 0.18,
	},
	gravity_coil = {
		Hand = "Right",
		AnimFamily = "Coil",
		AttachmentKind = "Coil",
		RightAdjustC0 = CFrame.identity,
		UseTrail = true,
		TrailLifetime = 0.20,
	},
	golden_boombox = {
		Hand = "Right",
		AnimFamily = "Boombox",
		AttachmentKind = "Boombox",
		RightAdjustC0 = CFrame.new(0.16, 0.0, 0.05),
		UseTrail = false,
	},
}

local DEFAULT_PROFILE: GearGripProfile = {
	Hand = "Right",
	AnimFamily = "Sword",
	AttachmentKind = "Blade",
	RightAdjustC0 = CFrame.identity,
	UseTrail = true,
	TrailLifetime = 0.22,
}

function GearGripProfiles.Get(weaponId: string): GearGripProfile
	return PROFILES[weaponId] or DEFAULT_PROFILE
end

function GearGripProfiles.GetAll(): { [string]: GearGripProfile }
	return PROFILES
end

return GearGripProfiles
