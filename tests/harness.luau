--!strict
-- tests/harness.luau
-- Carrega módulos de servidor do src/ fora do Roblox (Lune) com um `game` falso, relógio controlável
-- (os.clock) e substitutos (mocks) para serviços com dados/rede (ProfileDataService, RemotesRegistry...).
-- Só para testes: nada aqui roda no jogo.

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local task = require("@lune/task")

local Harness = {}

local function signal()
	local s = {}
	s._handlers = {} :: { (...any) -> () }
	function s:Connect(fn: (...any) -> ())
		table.insert(s._handlers, fn)
		return { Disconnect = function() end }
	end
	function s:Fire(...: any)
		for _, fn in s._handlers do
			fn(...)
		end
	end
	return s
end
Harness.Signal = signal

-- Remotes falsos: qualquer grupo/remote existe; guarda OnServerInvoke e conta os disparos.
local function fakeRemotes()
	local fired: { { name: string, args: { any } } } = {}
	local groups = setmetatable({}, {
		__index = function(t, groupName)
			local g = setmetatable({}, {
				__index = function(gt, remoteName)
					local r = { Name = remoteName }
					function r:FireClient(...: any)
						table.insert(fired, { name = groupName .. "." .. remoteName, args = { ... } })
					end
					function r:FireAllClients(...: any)
						table.insert(fired, { name = groupName .. "." .. remoteName, args = { ... } })
					end
					rawset(gt, remoteName, r)
					return r
				end,
			})
			rawset(t, groupName, g)
			return g
		end,
	})
	return groups, fired
end

-- Cria um ambiente isolado. overrides: { ["ServerScriptService/Services/ProfileDataService"] = mock, ... }
function Harness.new(overrides: { [string]: any }?)
	local ctx = {}
	ctx.now = 1000
	ctx.overrides = overrides or {}
	ctx.cache = {} :: { [string]: any }
	ctx.remotes, ctx.fired = fakeRemotes()
	ctx.tagged = {} :: { [string]: { any } }

	local proxyMeta = {}
	local function proxy(path: string)
		return setmetatable({ __path = path }, proxyMeta)
	end
	proxyMeta.__index = function(self: any, key: string)
		local base = rawget(self, "__path")
		if key == "Parent" then
			local parent = string.match(base, "^(.*)/[^/]+$") or base
			return proxy(parent)
		elseif key == "WaitForChild" or key == "FindFirstChild" then
			return function(s: any, name: string)
				return proxy(rawget(s, "__path") .. "/" .. name)
			end
		end
		return proxy(base .. "/" .. key)
	end

	local services: { [string]: any } = {
		ReplicatedStorage = proxy("ReplicatedStorage"),
		ServerScriptService = proxy("ServerScriptService"),
		Players = {
			PlayerAdded = signal(),
			PlayerRemoving = signal(),
			GetPlayers = function()
				return {}
			end,
		},
		MarketplaceService = {},
		CollectionService = {
			GetTagged = function(_, tag: string)
				return ctx.tagged[tag] or {}
			end,
			GetInstanceAddedSignal = function()
				return signal()
			end,
		},
		PhysicsService = {
			RegisterCollisionGroup = function() end,
			IsCollisionGroupRegistered = function()
				return true
			end,
			CollisionGroupSetCollidable = function() end,
			GetRegisteredCollisionGroups = function()
				return {}
			end,
		},
		RunService = {
			IsStudio = function()
				return true
			end,
			Heartbeat = signal(),
		},
	}
	ctx.services = services
	local game = {
		GetService = function(_, name: string)
			return services[name] or error("harness: servico sem mock: " .. name)
		end,
	}

	local fakeOs = setmetatable({
		clock = function()
			return ctx.now
		end,
	}, { __index = os })
	local fakeWorkspace = {
		GetServerTimeNow = function()
			return ctx.now
		end,
	}
	local fakeRandom = {
		new = function(_seed: number?)
			return {
				NextNumber = function(_, a: number?, b: number?)
					local lo, hi = a or 0, b or 1
					return lo + math.random() * (hi - lo)
				end,
				NextInteger = function(_, a: number, b: number)
					return math.random(a, b)
				end,
			}
		end,
	}

	local requireProxy: (any) -> any
	local function loadPath(path: string): any
		if ctx.overrides[path] ~= nil then return ctx.overrides[path] end
		if path == "ReplicatedStorage/RemotesRegistry" then
			return {
				Get = function()
					return ctx.remotes
				end,
			}
		end
		if ctx.cache[path] ~= nil then return ctx.cache[path] end
		local file, scriptPath = nil, path
		for _, cand in { "src/" .. path .. ".luau", "src/" .. path .. ".lua" } do
			if fs.isFile(cand) then
				file = cand
				break
			end
		end
		if not file then file = "src/" .. path .. "/init.luau" end
		local env = setmetatable({
			game = game,
			script = proxy(scriptPath),
			require = requireProxy,
			workspace = fakeWorkspace,
			os = fakeOs,
			task = task,
			warn = function() end,
			Random = fakeRandom,
			Vector3 = (roblox :: any).Vector3,
			CFrame = (roblox :: any).CFrame,
			Color3 = (roblox :: any).Color3,
			UDim2 = (roblox :: any).UDim2,
			Enum = (roblox :: any).Enum,
			Instance = (roblox :: any).Instance,
			NumberSequence = (roblox :: any).NumberSequence,
			NumberSequenceKeypoint = (roblox :: any).NumberSequenceKeypoint,
			ColorSequence = (roblox :: any).ColorSequence,
			ColorSequenceKeypoint = (roblox :: any).ColorSequenceKeypoint,
		}, { __index = _G })
		local fn = luau.load(fs.readFile(file), { debugName = file, environment = env })
		local result = fn()
		ctx.cache[path] = result
		return result
	end
	requireProxy = function(target: any): any
		if type(target) == "table" and rawget(target, "__path") then return loadPath(rawget(target, "__path")) end
		error("harness: require de alvo nao suportado: " .. tostring(target))
	end

	function ctx.load(path: string): any
		return loadPath(path)
	end
	function ctx.advance(seconds: number)
		ctx.now += seconds
	end
	return ctx
end

-- Jogador falso: atributos, Character opcional com HumanoidRootPart em `position`.
function Harness.fakePlayer(name: string, position: any?)
	local attrs: { [string]: any } = {}
	local p: any = { Name = name, UserId = #name }
	function p:SetAttribute(k: string, v: any)
		attrs[k] = v
	end
	function p:GetAttribute(k: string)
		return attrs[k]
	end
	function p:SetPosition(pos: any)
		if pos == nil then
			p.Character = nil
			return
		end
		local root = {
			Position = pos,
			IsA = function(_, c: string)
				return c == "BasePart"
			end,
		}
		p.Character = {
			FindFirstChild = function(_, n: string)
				return if n == "HumanoidRootPart" then root else nil
			end,
		}
	end
	p:SetPosition(position)
	return p
end

return Harness
