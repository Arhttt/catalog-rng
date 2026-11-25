--!strict
-- WorldSetup.luau
-- Ponto de entrada modular que delega a construção do Lobby & Arena para World/LobbyBuilder.luau.

local LobbyBuilder = require(script.Parent.World.LobbyBuilder)

local WorldSetup = {}

function WorldSetup.Init()
	LobbyBuilder.Build()
end

return WorldSetup
