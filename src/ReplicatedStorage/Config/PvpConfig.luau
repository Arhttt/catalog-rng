--!strict
-- PvpConfig.luau
-- Constantes compartilhadas (servidor + cliente) do PvP opcional no lobby (workspace.MapV2).
-- O PvP substitui a Arena antiga: a Arena só volta se ARENA_LEGACY_ENABLED for true.

local PvpConfig = {}

-- false: Arena antiga (ArenaBuilder, teleporte do ZoneService, portal) não é gerada nem usada.
PvpConfig.ARENA_LEGACY_ENABLED = false

-- Tag das partes invisíveis que marcam zonas seguras (spawn, loja, interiores).
PvpConfig.SAFE_ZONE_TAG = "PvpSafeZone"
-- Grupo de colisão das zonas seguras: não colide com nada, então raycasts/overlaps comuns as ignoram.
PvpConfig.SAFE_ZONE_COLLISION_GROUP = "PvpSafeZone"

-- Segundos sem dar nem levar dano para poder DESLIGAR o PvP (combat tag).
PvpConfig.COMBAT_TAG_SECONDS = 10

-- Intervalo mínimo entre pedidos de alternar (rate-limit por jogador).
PvpConfig.TOGGLE_COOLDOWN = 0.75

-- Nome do BillboardGui acima da cabeça de quem está com PvP ligado.
PvpConfig.INDICATOR_NAME = "PvpIndicator"

-- Atributo replicado no Player (leitura do cliente; a verdade fica no servidor).
PvpConfig.ATTRIBUTE_ON = "PvpOn"
PvpConfig.ATTRIBUTE_TAG_END = "PvpCombatTagEnd"

-- Verdadeiro se a posição estiver dentro de alguma parte com a tag de zona segura.
-- Usa a caixa orientada da parte (sem margem), com tolerância vertical para pulos.
function PvpConfig.IsInsideSafeZone(position: Vector3, parts: { Instance }): boolean
	for _, inst in ipairs(parts) do
		if not inst:IsA("BasePart") then continue end
		local localPos = inst.CFrame:PointToObjectSpace(position)
		local half = inst.Size * 0.5
		if
			math.abs(localPos.X) <= half.X
			and math.abs(localPos.Z) <= half.Z
			and localPos.Y >= -half.Y - 4
			and localPos.Y <= half.Y + 8
		then
			return true
		end
	end
	return false
end

return PvpConfig
