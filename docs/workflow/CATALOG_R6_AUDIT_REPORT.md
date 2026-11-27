# Relatório de Auditoria R6 — `CatalogItems.luau`

- **Total auditado no Studio (`MarketplaceService:GetProductInfo`):** `136` itens (`136` AssetIds únicos)
- **Aprovados (R6 compatível, categoria & tipo exatos):** `136`
- **Duplicatas de AssetId:** `0`
- **Erros de API:** `0`
- **Divergências de tipo (`TypeMismatch`):** `0`
- **Layered Clothing / R15-only (`AssetTypeId >= 64`):** `0`
- **Acessórios fora de `BackAccessory` (`46`):** `0`

> **Nota:** A discrepância anterior de contagem (`61` no cabeçalho vs `136` reais) é apenas comentário desatualizado em `CatalogItems.luau` (que será alinhado na Etapa R6). Todos os **25** itens em `Category = "Accessory"` retornaram `AssetTypeId = 46` (`BackAccessory`), **100% compatíveis com rig R6**.

## Contagem por Categoria & AssetTypeId

| Categoria | Qtd | AssetTypeId Observado | Status R6 |
| --- | ---: | --- | --- |
| `Accessory` | 25 | `46` (BackAccessory) | 100% OK |
| `Face` | 27 | `18` (Face) | 100% OK |
| `Hair` | 14 | `41` (HairAccessory) | 100% OK |
| `Hat` | 25 | `8` (Hat) | 100% OK |
| `Pants` | 20 | `12` (Pants) | 100% OK |
| `Shirt` | 25 | `11` (Shirt) | 100% OK |

## Catálogo Completo Validado (136/136)

| Id | DisplayName | Category | Rarity | AssetId | AssetTypeId | Status |
| --- | --- | --- | --- | ---: | ---: | --- |
| `activity_bag` | Activity Backpack | `Accessory` | `Common` | `112872125488872` | `46` | `OK` |
| `alya_cape` | Alya Cape | `Accessory` | `Epic` | `112416963940858` | `46` | `OK` |
| `ascended_angel_cape` | Ascended Champion's Cape | `Accessory` | `Mythic` | `99635836147253` | `46` | `OK` |
| `back_axe_guitar` | Back Axe Guitar | `Accessory` | `Epic` | `1230404580` | `46` | `OK` |
| `back_boombox` | Retro Back Boombox | `Accessory` | `Epic` | `121627823734290` | `46` | `OK` |
| `black_iron_cape` | Black Iron Cape | `Accessory` | `Rare` | `2163546691` | `46` | `OK` |
| `black_sling_bag` | Black Sling Backpack | `Accessory` | `Common` | `139475892133668` | `46` | `OK` |
| `classic_swordpack` | Classic Swordpack | `Accessory` | `Uncommon` | `106690045` | `46` | `OK` |
| `dark_age_swordpack` | Dark Age Ninja Swordpack | `Accessory` | `Epic` | `62673504` | `46` | `OK` |
| `deluxe_bat_wings` | Deluxe Bat Wings | `Accessory` | `Epic` | `302281482` | `46` | `OK` |
| `ghost_back_lantern` | Ghost Back Lantern | `Accessory` | `Legendary` | `2413964589` | `46` | `OK` |
| `long_black_scarf` | Long Black Scarf | `Accessory` | `Rare` | `106954071033601` | `46` | `OK` |
| `molten_lava_wings` | Molten Lava Wings | `Accessory` | `Legendary` | `17266515535` | `46` | `OK` |
| `ninja_swordpack` | Stealthy Ninja Swordpack | `Accessory` | `Rare` | `1180432276` | `46` | `OK` |
| `nylon_crossbody` | Nylon Crossbody Bag | `Accessory` | `Common` | `89324218109159` | `46` | `OK` |
| `pot_of_gold_pack` | Pot of Gold Backpack | `Accessory` | `Rare` | `2910992580` | `46` | `OK` |
| `quadri_skull_aura` | Quadri-Skull Aura | `Accessory` | `Mythic` | `14524326503` | `46` | `OK` |
| `red_black_angel_wings` | Red & Black Wings | `Accessory` | `Legendary` | `84181171518044` | `46` | `OK` |
| `sparkling_angel_wings` | Sparkling Angel Wings | `Accessory` | `Mythic` | `192557913` | `46` | `OK` |
| `super_hero_cape` | Super Hero Cape | `Accessory` | `Uncommon` | `417456455` | `46` | `OK` |
| `swordpack` | Swordpack | `Accessory` | `Epic` | `19398258` | `46` | `OK` |
| `the_requiem_back` | The Requiem | `Accessory` | `Godly` | `107334338147739` | `46` | `OK` |
| `unicorn_backpack` | Unicorn Backpack | `Accessory` | `Uncommon` | `3030366092` | `46` | `OK` |
| `wings_of_shadow` | Wings of Shadow | `Accessory` | `Legendary` | `10998685236` | `46` | `OK` |
| `y2k_guitar_chain` | Y2K Guitar w/ Chain | `Accessory` | `Rare` | `128430656691718` | `46` | `OK` |
| `face_beast_mode` | Beast Mode | `Face` | `Legendary` | `128992838` | `18` | `OK` |
| `face_blizzard_beast` | Blizzard Beast Mode | `Face` | `Legendary` | `209995252` | `18` | `OK` |
| `face_cat` | :3 | `Face` | `Rare` | `15432080` | `18` | `OK` |
| `face_catching_snowflakes` | Catching Snowflakes | `Face` | `Epic` | `1213472762` | `18` | `OK` |
| `face_check_it` | Check It | `Face` | `Common` | `7074786` | `18` | `OK` |
| `face_chill` | Chill | `Face` | `Common` | `7074764` | `18` | `OK` |
| `face_drool` | Drool | `Face` | `Uncommon` | `7074893` | `18` | `OK` |
| `face_err` | Err... | `Face` | `Uncommon` | `20418658` | `18` | `OK` |
| `face_glee` | Glee | `Face` | `Uncommon` | `7074729` | `18` | `OK` |
| `face_know_it_all` | Know-It-All Grin | `Face` | `Uncommon` | `26424808` | `18` | `OK` |
| `face_man` | Man Face | `Face` | `Common` | `86487700` | `18` | `OK` |
| `face_neutral` | -_- | `Face` | `Uncommon` | `15637848` | `18` | `OK` |
| `face_playful_vampire` | Playful Vampire | `Face` | `Mythic` | `2409285794` | `18` | `OK` |
| `face_poison_beast` | Poisonous Beast Mode | `Face` | `Legendary` | `2606177838` | `18` | `OK` |
| `face_prankster` | Prankster | `Face` | `Epic` | `20052135` | `18` | `OK` |
| `face_radioactive_beast` | Radioactive Beast Mode | `Face` | `Mythic` | `2225761296` | `18` | `OK` |
| `face_serious_scar` | Serious Scar Face | `Face` | `Rare` | `255827175` | `18` | `OK` |
| `face_silly_fun` | Silly Fun | `Face` | `Common` | `7699174` | `18` | `OK` |
| `face_skeptic` | Skeptic | `Face` | `Rare` | `31117267` | `18` | `OK` |
| `face_smile` | Smile | `Face` | `Common` | `144075659` | `18` | `OK` |
| `face_super_super_happy` | Super Super Happy Face | `Face` | `Godly` | `494291269` | `18` | `OK` |
| `face_suspicious` | Suspicious | `Face` | `Rare` | `209994929` | `18` | `OK` |
| `face_vampire` | Vampire | `Face` | `Epic` | `29532363` | `18` | `OK` |
| `face_violet_fang` | Violet Fang | `Face` | `Epic` | `362051899` | `18` | `OK` |
| `face_whistle` | Whistle | `Face` | `Rare` | `22877700` | `18` | `OK` |
| `face_winky` | Winky | `Face` | `Uncommon` | `7074864` | `18` | `OK` |
| `face_winning_smile` | The Winning Smile | `Face` | `Common` | `616380929` | `18` | `OK` |
| `beautiful_hair` | Beautiful Hair | `Hair` | `Rare` | `16630147` | `41` | `OK` |
| `black_and_red_hair` | Black & Red Hair | `Hair` | `Epic` | `14815761` | `41` | `OK` |
| `blonde_ponytail` | Blonde Action Ponytail | `Hair` | `Uncommon` | `398673196` | `41` | `OK` |
| `blonde_spiked_hair` | Blonde Spiked Hair | `Hair` | `Uncommon` | `376524487` | `41` | `OK` |
| `brown_charmer_hair` | Brown Charmer Hair | `Hair` | `Common` | `376548738` | `41` | `OK` |
| `brown_hair` | Brown Hair | `Hair` | `Common` | `62234425` | `41` | `OK` |
| `chestnut_bun` | Chestnut Bun | `Hair` | `Common` | `62724852` | `41` | `OK` |
| `cotton_candy_hair` | Cotton Candy Hair | `Hair` | `Rare` | `293316608` | `41` | `OK` |
| `golden_hair` | Golden Hair | `Hair` | `Epic` | `13476917` | `41` | `OK` |
| `lavender_updo` | Lavender Updo | `Hair` | `Uncommon` | `451220849` | `41` | `OK` |
| `pal_hair` | Pal Hair | `Hair` | `Common` | `63690008` | `41` | `OK` |
| `roblox_girl_hair` | Roblox Girl Hair | `Hair` | `Common` | `48474294` | `41` | `OK` |
| `shaggy_hair` | Shaggy | `Hair` | `Rare` | `20573078` | `41` | `OK` |
| `straight_blonde_hair` | Straight Blonde Hair | `Hair` | `Uncommon` | `376526888` | `41` | `OK` |
| `astronaut_helmet` | Astronaut Helmet | `Hat` | `Uncommon` | `1081366` | `8` | `OK` |
| `blackvalk` | Blackvalk | `Hat` | `Impossible` | `124730194` | `8` | `OK` |
| `classic_fedora` | Classic Fedora | `Hat` | `Uncommon` | `1029025` | `8` | `OK` |
| `clockwork_headphones` | Clockwork Headphones | `Hat` | `Rare` | `1235488` | `8` | `OK` |
| `diy_dominus` | DIY Dominus Empyreus | `Hat` | `Epic` | `151789690` | `8` | `OK` |
| `domino_crown` | Domino Crown | `Hat` | `Godly` | `1031429` | `8` | `OK` |
| `dominus_astra` | Dominus Astra | `Hat` | `Impossible` | `162067148` | `8` | `OK` |
| `dominus_aureus` | Dominus Aureus | `Hat` | `Mythic` | `138932314` | `8` | `OK` |
| `dominus_empyreus` | Dominus Empyreus | `Hat` | `Godly` | `21070012` | `8` | `OK` |
| `dominus_frigidus` | Dominus Frigidus | `Hat` | `Impossible` | `48545806` | `8` | `OK` |
| `dominus_infernus` | Dominus Infernus | `Hat` | `Impossible` | `31101391` | `8` | `OK` |
| `empyrean_reignment` | Empyrean Reignment | `Hat` | `Epic` | `15967743` | `8` | `OK` |
| `fiery_horns` | Fiery Horns | `Hat` | `Mythic` | `215718515` | `8` | `OK` |
| `ice_valkyrie` | Ice Valkyrie | `Hat` | `Impossible` | `4390891467` | `8` | `OK` |
| `kitty_ears` | Kitty Ears | `Hat` | `Uncommon` | `1374269` | `8` | `OK` |
| `legit_business_hat` | Legit Business Hat | `Hat` | `Rare` | `19027209` | `8` | `OK` |
| `midnight_stf` | Midnight Sparkle Fedora | `Hat` | `Legendary` | `119916949` | `8` | `OK` |
| `pirate_captain_hat` | Pirate Captain's Hat | `Hat` | `Common` | `1028859` | `8` | `OK` |
| `red_baseball_cap` | Red Baseball Cap | `Hat` | `Common` | `1028606` | `8` | `OK` |
| `red_roblox_cap` | Red Roblox Cap | `Hat` | `Common` | `48474313` | `8` | `OK` |
| `silver_king_night` | Silver King of Night | `Hat` | `Epic` | `439945661` | `8` | `OK` |
| `sparkle_time_fedora` | Sparkle Time Fedora | `Hat` | `Epic` | `1285307` | `8` | `OK` |
| `teapot_turret` | Teapot Turret | `Hat` | `Rare` | `1055299` | `8` | `OK` |
| `valkyrie_helm` | Valkyrie Helm | `Hat` | `Legendary` | `1365767` | `8` | `OK` |
| `void_star` | The Void Star | `Hat` | `Legendary` | `1125510` | `8` | `OK` |
| `baggy_cargo_pants` | Baggy Cargo Pants | `Pants` | `Uncommon` | `15146730506` | `12` | `OK` |
| `battle_knight_legs` | Obsidian Knight Greaves | `Pants` | `Legendary` | `11468627803` | `12` | `OK` |
| `beautiful_jeans` | Styled Blue Jeans | `Pants` | `Common` | `398634487` | `12` | `OK` |
| `black_jeans` | Black Jeans | `Pants` | `Common` | `382537569` | `12` | `OK` |
| `black_jeans_sneakers` | Black Jeans Sneakers | `Pants` | `Uncommon` | `382538503` | `12` | `OK` |
| `black_jeans_white_shoes` | Black Jeans White Shoes | `Pants` | `Rare` | `398633812` | `12` | `OK` |
| `black_slacks` | Black Slacks | `Pants` | `Common` | `129459077` | `12` | `OK` |
| `classic_blue_jeans` | Classic Denim Jeans | `Pants` | `Common` | `129458426` | `12` | `OK` |
| `dark_green_jeans` | Dark Green Jeans | `Pants` | `Common` | `144076760` | `12` | `OK` |
| `jean_shorts` | Jean Shorts | `Pants` | `Common` | `382537806` | `12` | `OK` |
| `jean_shorts_shoes` | Jean Shorts & Shoes | `Pants` | `Uncommon` | `382537950` | `12` | `OK` |
| `midnight_black_pants` | Midnight Slim Pants | `Pants` | `Rare` | `8444702230` | `12` | `OK` |
| `pink_jeans` | Pink Jeans | `Pants` | `Common` | `144076512` | `12` | `OK` |
| `ripped_skater_pants` | Ripped Skater Pants | `Pants` | `Uncommon` | `398635338` | `12` | `OK` |
| `shadow_black_pants` | Shadow Street Pants | `Pants` | `Rare` | `5545144915` | `12` | `OK` |
| `shining_knight_legs` | Celestial Knight Greaves | `Pants` | `Mythic` | `5626784367` | `12` | `OK` |
| `silver_knight_legs` | Paladin Leg Armor | `Pants` | `Epic` | `7343277732` | `12` | `OK` |
| `sleek_black_pants` | Sleek Black Trousers | `Pants` | `Rare` | `4128128295` | `12` | `OK` |
| `street_cargo_pants` | Street Cargo Pants | `Pants` | `Uncommon` | `12802089147` | `12` | `OK` |
| `tactical_cargo_pants` | Tactical Cargo Pants | `Pants` | `Uncommon` | `9264474774` | `12` | `OK` |
| `blue_plaid_shirt` | Blue Plaid Shirt | `Shirt` | `Common` | `398635081` | `11` | `OK` |
| `cozy_hoodie_classic` | Cozy Street Hoodie | `Shirt` | `Uncommon` | `12780765683` | `11` | `OK` |
| `dark_knight_top` | Obsidian Knight Armor | `Shirt` | `Legendary` | `2380465337` | `11` | `OK` |
| `denim_hoodie` | Denim Hoodie | `Shirt` | `Uncommon` | `398633584` | `11` | `OK` |
| `executive_suit_top` | Executive Black Suit | `Shirt` | `Rare` | `412347347` | `11` | `OK` |
| `green_jersey` | Green Jersey | `Shirt` | `Common` | `382538059` | `11` | `OK` |
| `grey_striped_denim` | Grey Striped Denim | `Shirt` | `Uncommon` | `144076436` | `11` | `OK` |
| `guitar_black_jacket` | Guitar Black Jacket | `Shirt` | `Epic` | `4047884046` | `11` | `OK` |
| `guitar_tee_jacket` | Guitar Tee Jacket | `Shirt` | `Uncommon` | `382538295` | `11` | `OK` |
| `love_pizza_shirt` | I <3 Pizza Shirt | `Shirt` | `Common` | `382537085` | `11` | `OK` |
| `motorcycle_shirt` | Moto Jacket Shirt | `Shirt` | `Rare` | `144076358` | `11` | `OK` |
| `paladin_armor_top` | Paladin Chestplate | `Shirt` | `Epic` | `7343274298` | `11` | `OK` |
| `pastel_starburst` | Pastel Starburst Top | `Shirt` | `Rare` | `398634295` | `11` | `OK` |
| `pizza_shirt` | Favorite Pizza Shirt | `Shirt` | `Uncommon` | `4047884939` | `11` | `OK` |
| `purple_teal_top` | Purple & Teal Top | `Shirt` | `Common` | `4047886060` | `11` | `OK` |
| `roblox_jacket` | Roblox Jacket | `Shirt` | `Common` | `607785314` | `11` | `OK` |
| `roblox_purple_shirt` | Roblox Purple Shirt | `Shirt` | `Common` | `855777286` | `11` | `OK` |
| `royal_suit_top` | Tailored Formal Suit | `Shirt` | `Rare` | `6063754025` | `11` | `OK` |
| `silver_knight_top` | Silver Knight Armor | `Shirt` | `Epic` | `1215761499` | `11` | `OK` |
| `simple_pattern_shirt` | Roblox Simple Pattern | `Shirt` | `Common` | `3670737444` | `11` | `OK` |
| `sleek_suit_jacket` | Midnight Tuxedo | `Shirt` | `Rare` | `9854637619` | `11` | `OK` |
| `star_knight_top` | Celestial Knight Plate | `Shirt` | `Mythic` | `16013163847` | `11` | `OK` |
| `street_hoodie_dark` | Streetwear Hoodie | `Shirt` | `Uncommon` | `3469262007` | `11` | `OK` |
| `teal_shirt` | Teal Shirt | `Shirt` | `Common` | `382537702` | `11` | `OK` |
| `urban_hoodie_pro` | Urban Oversized Hoodie | `Shirt` | `Uncommon` | `5060277348` | `11` | `OK` |

## Validação Real em Rig R6 dos 18 Itens UGC (`AssetId > 10B`)

Executada via `Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R6)` no Studio (`Client`, `2026-11-26`):
- **Aprovados:** `18 / 18` (`ugcOk = 18`, `ugcFail = 0`)
- **`WrapLayer` (R15-only) detectados:** `0`
- **Acessórios montados corretamente no R6 (`Accessory` count = 1):** `13 / 13` (`activity_bag`, `alya_cape`, `ascended_angel_cape`, `back_boombox`, `black_sling_bag`, `long_black_scarf`, `molten_lava_wings`, `nylon_crossbody`, `quadri_skull_aura`, `red_black_angel_wings`, `the_requiem_back`, `wings_of_shadow`, `y2k_guitar_chain`)
- **Roupas clássicas montadas corretamente no R6 (`Shirt` / `Pants`):** `5 / 5` (`cozy_hoodie_classic`, `star_knight_top`, `baggy_cargo_pants`, `battle_knight_legs`, `street_cargo_pants`)
