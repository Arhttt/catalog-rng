--!strict
-- Rarities.luau
-- Gerencia as tabelas de raridades, cores da interface, títulos e pesos de probabilidade do RNG.

export type RarityInfo = {
    Name: string,
    DisplayName: string,
    Color: Color3,
    ChanceDenominator: number, -- Ex: 100 significa 1 em 100
    RollWeight: number,        -- Peso para o cálculo do sorteio
    AnnouncementRequired: boolean, -- Se avisa no chat do servidor
}

local Rarities: { [string]: RarityInfo } = {
    Common = {
        Name = "Common",
        DisplayName = "Comum",
        Color = Color3.fromRGB(180, 180, 180),
        ChanceDenominator = 2, -- 1 em 2 (50%)
        RollWeight = 500000,
        AnnouncementRequired = false,
    },
    Uncommon = {
        Name = "Uncommon",
        DisplayName = "Incomum",
        Color = Color3.fromRGB(100, 220, 100),
        ChanceDenominator = 4, -- 1 em 4 (25%)
        RollWeight = 250000,
        AnnouncementRequired = false,
    },
    Rare = {
        Name = "Rare",
        DisplayName = "Raro",
        Color = Color3.fromRGB(80, 150, 255),
        ChanceDenominator = 20, -- 1 em 20 (5%)
        RollWeight = 50000,
        AnnouncementRequired = false,
    },
    Epic = {
        Name = "Epic",
        DisplayName = "Épico",
        Color = Color3.fromRGB(170, 70, 255),
        ChanceDenominator = 100, -- 1 em 100 (1%)
        RollWeight = 10000,
        AnnouncementRequired = false,
    },
    Legendary = {
        Name = "Legendary",
        DisplayName = "Lendário",
        Color = Color3.fromRGB(255, 190, 40),
        ChanceDenominator = 1000, -- 1 em 1.000 (0.1%)
        RollWeight = 1000,
        AnnouncementRequired = true,
    },
    Mythic = {
        Name = "Mythic",
        DisplayName = "Mítico",
        Color = Color3.fromRGB(255, 60, 90),
        ChanceDenominator = 25000, -- 1 em 25.000
        RollWeight = 40,
        AnnouncementRequired = true,
    },
    Godly = {
        Name = "Godly",
        DisplayName = "Divino",
        Color = Color3.fromRGB(0, 255, 240),
        ChanceDenominator = 100000, -- 1 em 100.000
        RollWeight = 10,
        AnnouncementRequired = true,
    },
    Impossible = {
        Name = "Impossible",
        DisplayName = "Impossível",
        Color = Color3.fromRGB(255, 32, 128),
        ChanceDenominator = 1000000, -- 1 em 1.000.000
        RollWeight = 2,
        AnnouncementRequired = true,
    },
}

return Rarities
