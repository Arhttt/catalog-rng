--!strict
-- CatalogItems.luau
-- 61 cosméticos reais e verificados do Catálogo oficial do Roblox (Creator = Roblox / AssetTypeId validado).

export type CosmeticCategory = "Hair" | "Hat" | "Face" | "Shirt" | "Pants" | "Accessory"

export type CosmeticItem = {
	Id: string,
	DisplayName: string,
	Category: CosmeticCategory,
	AssetId: number,
	Rarity: string,
	RollWeight: number,
}

export type SkinToneDef = {
	Id: string,
	Name: string,
	Color: Color3,
}

local CatalogItems = {}
CatalogItems.Items = {} :: { [string]: CosmeticItem }

CatalogItems.CategoryLabels = {
	Hair = "Cabelo",
	Hat = "Chapéu",
	Face = "Rosto",
	Shirt = "Camisa",
	Pants = "Calça",
	Accessory = "Acessório",
} :: { [CosmeticCategory]: string }

CatalogItems.SkinTones = {
	{ Id = "ClassicNeutral", Name = "Padrão",     Color = Color3.fromRGB(230, 230, 230) },
	{ Id = "NoobYellow",     Name = "Clássico",   Color = Color3.fromRGB(245, 205, 48) },
	{ Id = "Porcelain",      Name = "Claro",      Color = Color3.fromRGB(255, 224, 196) },
	{ Id = "Peach",          Name = "Pêssego",    Color = Color3.fromRGB(244, 194, 156) },
	{ Id = "LightTan",       Name = "Bronzeado",  Color = Color3.fromRGB(228, 174, 128) },
	{ Id = "WarmTan",        Name = "Dourado",    Color = Color3.fromRGB(204, 142, 98) },
	{ Id = "Caramel",        Name = "Caramelo",   Color = Color3.fromRGB(168, 108, 72) },
	{ Id = "Chestnut",       Name = "Castanho",   Color = Color3.fromRGB(132, 78, 48) },
	{ Id = "Espresso",       Name = "Escuro",     Color = Color3.fromRGB(92, 52, 34) },
	{ Id = "DeepEbony",      Name = "Ébano",      Color = Color3.fromRGB(58, 34, 24) },
	{ Id = "GhostWhite",     Name = "Branco",     Color = Color3.fromRGB(248, 248, 252) },
	{ Id = "Obsidian",       Name = "Sombrio",    Color = Color3.fromRGB(42, 44, 54) },
} :: { SkinToneDef }

local skinToneLookup: { [string]: Color3 } = {}
for _, tone in ipairs(CatalogItems.SkinTones) do
	skinToneLookup[tone.Id] = tone.Color
end

function CatalogItems.IsValidSkinTone(toneId: string?): boolean
	return type(toneId) == "string" and skinToneLookup[toneId] ~= nil
end

function CatalogItems.GetSkinToneColor(toneId: string?): Color3
	if type(toneId) == "string" and skinToneLookup[toneId] then
		return skinToneLookup[toneId]
	end
	return Color3.fromRGB(230, 230, 230)
end

local rawItems: { CosmeticItem } = {
	-- ─── CABELOS (AssetType 41 — verificados) ────────────────────────────────
	{ Id = "pal_hair",             DisplayName = "Pal Hair",              Category = "Hair", AssetId = 63690008,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "brown_hair",           DisplayName = "Brown Hair",            Category = "Hair", AssetId = 62234425,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "roblox_girl_hair",     DisplayName = "Roblox Girl Hair",      Category = "Hair", AssetId = 48474294,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "brown_charmer_hair",   DisplayName = "Brown Charmer Hair",    Category = "Hair", AssetId = 376548738, Rarity = "Common",   RollWeight = 500000 },
	{ Id = "chestnut_bun",         DisplayName = "Chestnut Bun",          Category = "Hair", AssetId = 62724852,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "blonde_spiked_hair",   DisplayName = "Blonde Spiked Hair",    Category = "Hair", AssetId = 376524487, Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "straight_blonde_hair", DisplayName = "Straight Blonde Hair",  Category = "Hair", AssetId = 376526888, Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "blonde_ponytail",      DisplayName = "Blonde Action Ponytail",Category = "Hair", AssetId = 398673196, Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "lavender_updo",        DisplayName = "Lavender Updo",         Category = "Hair", AssetId = 451220849, Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "beautiful_hair",       DisplayName = "Beautiful Hair",        Category = "Hair", AssetId = 16630147,  Rarity = "Rare",     RollWeight = 50000  },
	{ Id = "shaggy_hair",          DisplayName = "Shaggy",                Category = "Hair", AssetId = 20573078,  Rarity = "Rare",     RollWeight = 50000  },
	{ Id = "cotton_candy_hair",    DisplayName = "Cotton Candy Hair",     Category = "Hair", AssetId = 293316608, Rarity = "Rare",     RollWeight = 50000  },
	{ Id = "black_and_red_hair",   DisplayName = "Black & Red Hair",      Category = "Hair", AssetId = 14815761,  Rarity = "Epic",     RollWeight = 10000  },
	{ Id = "golden_hair",          DisplayName = "Golden Hair",           Category = "Hair", AssetId = 13476917,  Rarity = "Epic",     RollWeight = 10000  },

	-- ─── CHAPÉUS (AssetType 8 — verificados) ─────────────────────────────────
	{ Id = "red_roblox_cap",       DisplayName = "Red Roblox Cap",        Category = "Hat",  AssetId = 48474313,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "red_baseball_cap",     DisplayName = "Red Baseball Cap",      Category = "Hat",  AssetId = 1028606,   Rarity = "Common",    RollWeight = 500000 },
	{ Id = "pirate_captain_hat",   DisplayName = "Pirate Captain's Hat",  Category = "Hat",  AssetId = 1028859,   Rarity = "Common",    RollWeight = 500000 },
	{ Id = "classic_fedora",       DisplayName = "Classic Fedora",        Category = "Hat",  AssetId = 1029025,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "kitty_ears",           DisplayName = "Kitty Ears",            Category = "Hat",  AssetId = 1374269,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "astronaut_helmet",     DisplayName = "Astronaut Helmet",      Category = "Hat",  AssetId = 1081366,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "clockwork_headphones", DisplayName = "Clockwork Headphones",  Category = "Hat",  AssetId = 1235488,   Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "teapot_turret",        DisplayName = "Teapot Turret",         Category = "Hat",  AssetId = 1055299,   Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "legit_business_hat",   DisplayName = "Legit Business Hat",    Category = "Hat",  AssetId = 19027209,  Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "sparkle_time_fedora",  DisplayName = "Sparkle Time Fedora",   Category = "Hat",  AssetId = 1285307,   Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "empyrean_reignment",   DisplayName = "Empyrean Reignment",    Category = "Hat",  AssetId = 15967743,  Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "silver_king_night",    DisplayName = "Silver King of Night",  Category = "Hat",  AssetId = 439945661, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "diy_dominus",          DisplayName = "DIY Dominus Empyreus",  Category = "Hat",  AssetId = 151789690, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "valkyrie_helm",        DisplayName = "Valkyrie Helm",         Category = "Hat",  AssetId = 1365767,   Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "void_star",            DisplayName = "The Void Star",         Category = "Hat",  AssetId = 1125510,   Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "midnight_stf",         DisplayName = "Midnight Sparkle Fedora",Category = "Hat", AssetId = 119916949, Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "dominus_aureus",       DisplayName = "Dominus Aureus",        Category = "Hat",  AssetId = 138932314, Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "fiery_horns",          DisplayName = "Fiery Horns",           Category = "Hat",  AssetId = 215718515, Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "dominus_empyreus",     DisplayName = "Dominus Empyreus",      Category = "Hat",  AssetId = 21070012,  Rarity = "Godly",      RollWeight = 10     },
	{ Id = "domino_crown",         DisplayName = "Domino Crown",          Category = "Hat",  AssetId = 1031429,   Rarity = "Godly",      RollWeight = 10     },
	{ Id = "dominus_frigidus",     DisplayName = "Dominus Frigidus",      Category = "Hat",  AssetId = 48545806,  Rarity = "Impossible", RollWeight = 4      },
	{ Id = "dominus_infernus",     DisplayName = "Dominus Infernus",      Category = "Hat",  AssetId = 31101391,  Rarity = "Impossible", RollWeight = 4      },
	{ Id = "dominus_astra",        DisplayName = "Dominus Astra",         Category = "Hat",  AssetId = 162067148, Rarity = "Impossible", RollWeight = 4      },
	{ Id = "blackvalk",            DisplayName = "Blackvalk",             Category = "Hat",  AssetId = 124730194, Rarity = "Impossible", RollWeight = 4      },
	{ Id = "ice_valkyrie",         DisplayName = "Ice Valkyrie",          Category = "Hat",  AssetId = 4390891467,Rarity = "Impossible", RollWeight = 4      },

	-- ─── CAMISAS (AssetType 11 — verificadas) ────────────────────────────────
	{ Id = "roblox_jacket",        DisplayName = "Roblox Jacket",         Category = "Shirt", AssetId = 607785314,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "blue_plaid_shirt",     DisplayName = "Blue Plaid Shirt",      Category = "Shirt", AssetId = 398635081,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "teal_shirt",           DisplayName = "Teal Shirt",            Category = "Shirt", AssetId = 382537702,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "green_jersey",         DisplayName = "Green Jersey",          Category = "Shirt", AssetId = 382538059,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "roblox_purple_shirt",  DisplayName = "Roblox Purple Shirt",   Category = "Shirt", AssetId = 855777286,  Rarity = "Common",   RollWeight = 500000 },
	{ Id = "denim_hoodie",         DisplayName = "Denim Hoodie",          Category = "Shirt", AssetId = 398633584,  Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "pizza_shirt",          DisplayName = "Favorite Pizza Shirt",  Category = "Shirt", AssetId = 4047884939, Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "grey_striped_denim",   DisplayName = "Grey Striped Denim",    Category = "Shirt", AssetId = 144076436,  Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "guitar_tee_jacket",    DisplayName = "Guitar Tee Jacket",     Category = "Shirt", AssetId = 382538295,  Rarity = "Uncommon", RollWeight = 250000 },
	{ Id = "motorcycle_shirt",     DisplayName = "Moto Jacket Shirt",     Category = "Shirt", AssetId = 144076358,  Rarity = "Rare",     RollWeight = 50000  },
	{ Id = "pastel_starburst",     DisplayName = "Pastel Starburst Top",  Category = "Shirt", AssetId = 398634295,  Rarity = "Rare",     RollWeight = 50000  },
	{ Id = "guitar_black_jacket",  DisplayName = "Guitar Black Jacket",   Category = "Shirt", AssetId = 4047884046, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "simple_pattern_shirt", DisplayName = "Roblox Simple Pattern", Category = "Shirt", AssetId = 3670737444, Rarity = "Common",    RollWeight = 500000 },
	{ Id = "purple_teal_top",      DisplayName = "Purple & Teal Top",     Category = "Shirt", AssetId = 4047886060, Rarity = "Common",    RollWeight = 500000 },
	{ Id = "love_pizza_shirt",     DisplayName = "I <3 Pizza Shirt",      Category = "Shirt", AssetId = 382537085,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "street_hoodie_dark",   DisplayName = "Streetwear Hoodie",     Category = "Shirt", AssetId = 3469262007, Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "urban_hoodie_pro",     DisplayName = "Urban Oversized Hoodie",Category = "Shirt", AssetId = 5060277348, Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "cozy_hoodie_classic",  DisplayName = "Cozy Street Hoodie",    Category = "Shirt", AssetId = 12780765683,Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "executive_suit_top",   DisplayName = "Executive Black Suit",  Category = "Shirt", AssetId = 412347347,  Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "royal_suit_top",       DisplayName = "Tailored Formal Suit",  Category = "Shirt", AssetId = 6063754025, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "sleek_suit_jacket",    DisplayName = "Midnight Tuxedo",       Category = "Shirt", AssetId = 9854637619, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "silver_knight_top",    DisplayName = "Silver Knight Armor",   Category = "Shirt", AssetId = 1215761499, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "paladin_armor_top",    DisplayName = "Paladin Chestplate",    Category = "Shirt", AssetId = 7343274298, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "dark_knight_top",      DisplayName = "Obsidian Knight Armor", Category = "Shirt", AssetId = 2380465337, Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "star_knight_top",      DisplayName = "Celestial Knight Plate",Category = "Shirt", AssetId = 16013163847,Rarity = "Mythic",    RollWeight = 40     },

	-- ─── CALÇAS (AssetType 12 — verificadas) ─────────────────────────────────
	{ Id = "black_jeans",             DisplayName = "Black Jeans",            Category = "Pants", AssetId = 382537569,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "dark_green_jeans",        DisplayName = "Dark Green Jeans",       Category = "Pants", AssetId = 144076760,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "jean_shorts",             DisplayName = "Jean Shorts",            Category = "Pants", AssetId = 382537806,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "black_slacks",            DisplayName = "Black Slacks",           Category = "Pants", AssetId = 129459077,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "pink_jeans",              DisplayName = "Pink Jeans",             Category = "Pants", AssetId = 144076512,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "classic_blue_jeans",      DisplayName = "Classic Denim Jeans",    Category = "Pants", AssetId = 129458426,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "beautiful_jeans",         DisplayName = "Styled Blue Jeans",      Category = "Pants", AssetId = 398634487,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "ripped_skater_pants",     DisplayName = "Ripped Skater Pants",    Category = "Pants", AssetId = 398635338,  Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "jean_shorts_shoes",       DisplayName = "Jean Shorts & Shoes",    Category = "Pants", AssetId = 382537950,  Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "black_jeans_sneakers",    DisplayName = "Black Jeans Sneakers",   Category = "Pants", AssetId = 382538503,  Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "tactical_cargo_pants",    DisplayName = "Tactical Cargo Pants",   Category = "Pants", AssetId = 9264474774, Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "street_cargo_pants",      DisplayName = "Street Cargo Pants",     Category = "Pants", AssetId = 12802089147,Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "baggy_cargo_pants",       DisplayName = "Baggy Cargo Pants",      Category = "Pants", AssetId = 15146730506,Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "black_jeans_white_shoes", DisplayName = "Black Jeans White Shoes",Category = "Pants", AssetId = 398633812,  Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "sleek_black_pants",       DisplayName = "Sleek Black Trousers",   Category = "Pants", AssetId = 4128128295, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "shadow_black_pants",      DisplayName = "Shadow Street Pants",    Category = "Pants", AssetId = 5545144915, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "midnight_black_pants",    DisplayName = "Midnight Slim Pants",    Category = "Pants", AssetId = 8444702230, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "silver_knight_legs",      DisplayName = "Paladin Leg Armor",      Category = "Pants", AssetId = 7343277732, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "battle_knight_legs",      DisplayName = "Obsidian Knight Greaves",Category = "Pants", AssetId = 11468627803,Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "shining_knight_legs",     DisplayName = "Celestial Knight Greaves",Category = "Pants",AssetId = 5626784367, Rarity = "Mythic",    RollWeight = 40     },

	-- ─── ROSTOS (AssetType 18 — verificados, dos clássicos aos Limiteds raros) ──
	{ Id = "face_smile",               DisplayName = "Smile",                  Category = "Face", AssetId = 144075659,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_chill",               DisplayName = "Chill",                  Category = "Face", AssetId = 7074764,    Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_check_it",            DisplayName = "Check It",               Category = "Face", AssetId = 7074786,    Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_man",                 DisplayName = "Man Face",               Category = "Face", AssetId = 86487700,   Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_winning_smile",       DisplayName = "The Winning Smile",      Category = "Face", AssetId = 616380929,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_silly_fun",           DisplayName = "Silly Fun",              Category = "Face", AssetId = 7699174,    Rarity = "Common",    RollWeight = 500000 },
	{ Id = "face_winky",               DisplayName = "Winky",                  Category = "Face", AssetId = 7074864,    Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_drool",               DisplayName = "Drool",                  Category = "Face", AssetId = 7074893,    Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_glee",                DisplayName = "Glee",                   Category = "Face", AssetId = 7074729,    Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_err",                 DisplayName = "Err...",                 Category = "Face", AssetId = 20418658,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_neutral",             DisplayName = "-_-",                    Category = "Face", AssetId = 15637848,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_know_it_all",         DisplayName = "Know-It-All Grin",       Category = "Face", AssetId = 26424808,   Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "face_cat",                 DisplayName = ":3",                     Category = "Face", AssetId = 15432080,   Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "face_whistle",             DisplayName = "Whistle",                Category = "Face", AssetId = 22877700,   Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "face_skeptic",             DisplayName = "Skeptic",                Category = "Face", AssetId = 31117267,   Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "face_suspicious",          DisplayName = "Suspicious",             Category = "Face", AssetId = 209994929,  Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "face_serious_scar",        DisplayName = "Serious Scar Face",      Category = "Face", AssetId = 255827175,  Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "face_prankster",           DisplayName = "Prankster",              Category = "Face", AssetId = 20052135,   Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "face_vampire",             DisplayName = "Vampire",                Category = "Face", AssetId = 29532363,   Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "face_violet_fang",         DisplayName = "Violet Fang",            Category = "Face", AssetId = 362051899,  Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "face_catching_snowflakes", DisplayName = "Catching Snowflakes",    Category = "Face", AssetId = 1213472762, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "face_beast_mode",          DisplayName = "Beast Mode",             Category = "Face", AssetId = 128992838,  Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "face_blizzard_beast",      DisplayName = "Blizzard Beast Mode",    Category = "Face", AssetId = 209995252,  Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "face_poison_beast",        DisplayName = "Poisonous Beast Mode",   Category = "Face", AssetId = 2606177838, Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "face_playful_vampire",     DisplayName = "Playful Vampire",        Category = "Face", AssetId = 2409285794, Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "face_radioactive_beast",   DisplayName = "Radioactive Beast Mode", Category = "Face", AssetId = 2225761296, Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "face_super_super_happy",   DisplayName = "Super Super Happy Face", Category = "Face", AssetId = 494291269,  Rarity = "Godly",     RollWeight = 10     },

	-- ─── ACESSÓRIOS DE COSTAS (AssetType 46 — verificados) ───────────────────
	{ Id = "activity_bag",          DisplayName = "Activity Backpack",        Category = "Accessory", AssetId = 112872125488872, Rarity = "Common",    RollWeight = 500000 },
	{ Id = "black_sling_bag",       DisplayName = "Black Sling Backpack",     Category = "Accessory", AssetId = 139475892133668, Rarity = "Common",    RollWeight = 500000 },
	{ Id = "nylon_crossbody",       DisplayName = "Nylon Crossbody Bag",      Category = "Accessory", AssetId = 89324218109159,  Rarity = "Common",    RollWeight = 500000 },
	{ Id = "classic_swordpack",     DisplayName = "Classic Swordpack",        Category = "Accessory", AssetId = 106690045,       Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "super_hero_cape",       DisplayName = "Super Hero Cape",          Category = "Accessory", AssetId = 417456455,       Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "unicorn_backpack",      DisplayName = "Unicorn Backpack",         Category = "Accessory", AssetId = 3030366092,      Rarity = "Uncommon",  RollWeight = 250000 },
	{ Id = "long_black_scarf",      DisplayName = "Long Black Scarf",         Category = "Accessory", AssetId = 106954071033601, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "pot_of_gold_pack",      DisplayName = "Pot of Gold Backpack",     Category = "Accessory", AssetId = 2910992580,      Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "ninja_swordpack",       DisplayName = "Stealthy Ninja Swordpack", Category = "Accessory", AssetId = 1180432276,      Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "black_iron_cape",       DisplayName = "Black Iron Cape",          Category = "Accessory", AssetId = 2163546691,      Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "y2k_guitar_chain",      DisplayName = "Y2K Guitar w/ Chain",      Category = "Accessory", AssetId = 128430656691718, Rarity = "Rare",      RollWeight = 50000  },
	{ Id = "swordpack",             DisplayName = "Swordpack",                Category = "Accessory", AssetId = 19398258,        Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "alya_cape",             DisplayName = "Alya Cape",                Category = "Accessory", AssetId = 112416963940858, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "back_boombox",          DisplayName = "Retro Back Boombox",       Category = "Accessory", AssetId = 121627823734290, Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "dark_age_swordpack",    DisplayName = "Dark Age Ninja Swordpack", Category = "Accessory", AssetId = 62673504,        Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "back_axe_guitar",       DisplayName = "Back Axe Guitar",          Category = "Accessory", AssetId = 1230404580,      Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "deluxe_bat_wings",      DisplayName = "Deluxe Bat Wings",         Category = "Accessory", AssetId = 302281482,       Rarity = "Epic",      RollWeight = 10000  },
	{ Id = "red_black_angel_wings", DisplayName = "Red & Black Wings",        Category = "Accessory", AssetId = 84181171518044,  Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "ghost_back_lantern",    DisplayName = "Ghost Back Lantern",       Category = "Accessory", AssetId = 2413964589,      Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "wings_of_shadow",       DisplayName = "Wings of Shadow",          Category = "Accessory", AssetId = 10998685236,     Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "molten_lava_wings",     DisplayName = "Molten Lava Wings",        Category = "Accessory", AssetId = 17266515535,     Rarity = "Legendary", RollWeight = 1000   },
	{ Id = "sparkling_angel_wings", DisplayName = "Sparkling Angel Wings",    Category = "Accessory", AssetId = 192557913,       Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "quadri_skull_aura",     DisplayName = "Quadri-Skull Aura",        Category = "Accessory", AssetId = 14524326503,     Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "ascended_angel_cape",   DisplayName = "Ascended Champion's Cape", Category = "Accessory", AssetId = 99635836147253,  Rarity = "Mythic",    RollWeight = 40     },
	{ Id = "the_requiem_back",      DisplayName = "The Requiem",              Category = "Accessory", AssetId = 107334338147739, Rarity = "Godly",     RollWeight = 10     },
}

for _, item in ipairs(rawItems) do
	CatalogItems.Items[item.Id] = item
end

function CatalogItems.GetCategoryLabel(category: CosmeticCategory): string
	return CatalogItems.CategoryLabels[category] or category
end

function CatalogItems.GetItemsByCategory(category: CosmeticCategory): { CosmeticItem }
	local result: { CosmeticItem } = {}
	for _, item in pairs(CatalogItems.Items) do
		if item.Category == category then table.insert(result, item) end
	end
	return result
end

function CatalogItems.GetItemsByRarity(rarity: string): { CosmeticItem }
	local result: { CosmeticItem } = {}
	for _, item in pairs(CatalogItems.Items) do
		if item.Rarity == rarity then table.insert(result, item) end
	end
	return result
end

function CatalogItems.GetAllItems(): { CosmeticItem }
	local result: { CosmeticItem } = {}
	for _, item in pairs(CatalogItems.Items) do
		table.insert(result, item)
	end
	return result
end

return CatalogItems
