"""Gera o Luau que troca o Cafe Grao & Brasa pelo Cafe V2 "COFFEE" no Studio (dados embutidos).

python cafe2_studio_gen.py  ->  cafe2_studio_place.luau. Rodar no Studio (modo Edit) com os dois FBX inseridos:
  workspace.CafeV2_Predio  (MapV3_CafeV2_Predio_01.fbx)   workspace.CafeV2_Props (MapV3_CafeV2_Props_01.fbx)
O script:
  1. move Landmarks.Cafe para ServerStorage._Legacy_Backup como "Cafe_OLD" (o terreno do cafe antigo - Berm,
     Foundation, Path - fica no mapa, na pasta Cafe/Terreno) e a zona segura antiga do cafe tambem;
  2. cria Landmarks.Cafe (escala 1, sem o x0.6): Malhas, Props (clones dos prototipos), Colisao (caixas
     invisiveis giradas), Luzes (NightOnly + tag NightOnlyLight), Assentos_Sentaveis (Seats) e a zona segura nova.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "..", "fbx", "map"))


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def vec(v):
    return "{" + ",".join(num(float(x)) for x in v) + "}"


def main():
    man = json.load(open(os.path.join(FBX, "v3_cafe_v2_manifest.json")))
    col = json.load(open(os.path.join(FBX, "cafe_v2_collision.json")))
    lj = json.load(open(os.path.join(FBX, "cafe_v2_lights.json")))
    seats = json.load(open(os.path.join(FBX, "v3_cafe_v2_seats.json")))
    pl = json.load(open(os.path.join(FBX, "cafe_v2_placements.json")))
    meta = pl["meta"]
    o0 = meta["studio_origin"]
    th = math.radians(meta["theta_deg"])
    c, s = math.cos(th), math.sin(th)

    def to_studio(x, y, z):
        return (o0[0] + (c * x - s * y), o0[1] + z, o0[2] - (s * x + c * y))

    out = ["--!strict", "-- GERADO por assets/blend/map/scripts/cafe2_studio_gen.py (nao editar a mao)", ""]
    out.append("local PARTS = {")
    for name, d in man.items():
        if d["proto"]:
            continue
        mat = d["mat"].replace("M_LM_cf2_", "")
        kind = "grass" if "_Gramado" in d["src"] else ("deco" if "_GramaDeco" in d["src"] else "")
        out.append(f'\t["{name}"] = {{p={vec(d["pos"])}, c={vec(d["color"])}, t={num(float(d["transparency"]))}, '
                   f'm="{mat}", k="{kind}"}},')
    out.append("}")
    out.append("local PROTO = {")
    for name, d in man.items():
        if d["proto"]:
            mat = d["mat"].replace("M_LM_cf2_", "")
            out.append(f'\t["{name}"] = {{c={vec(d["color"])}, t={num(float(d["transparency"]))}, m="{mat}"}},')
    out.append("}")
    pieces = {}
    for name, d in man.items():
        if d["proto"]:
            pieces.setdefault(d["src"], []).append((name, d["pos"]))
    out.append("local PLACE = { -- {peca, pos, yaw(graus)}")
    for p in pl["placements"]:
        x, y, z = p["draw"]
        a = math.radians(p["psi_deg"])
        for name, pos in pieces[p["proto"]]:
            lx, ly, lz = pos[0], -pos[2], pos[1]
            wx, wy = x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a)
            out.append(f'\t{{"{name}", {vec(to_studio(wx, wy, z + lz))}, {num(float(p["yaw_deg"]))}}},')
    out.append("}")
    out.append("local COLL = {")
    for cc in col:
        out.append(f'\t{{n="{cc["name"]}", c={vec(cc["center"])}, s={vec(cc["size"])}}},')
    out.append("}")
    out.append(f"local YAW = math.rad({num(float(meta['theta_deg']))})")
    out.append("local LIGHTS = {")
    for d in lj["lights"]:
        h = d["color"].lstrip("#")
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        extra = ""
        if d["type"] == "SpotLight":
            extra = f', face="{d.get("face", "Bottom")}", angle={num(float(d.get("angle", 60)))}'
        elif d["type"] == "SurfaceLight":
            faces = ",".join(f'"{f}"' for f in d.get("faces", ["Front"]))
            extra = f', size={vec(d["size"])}, faces={{{faces}}}, angle={num(float(d.get("angle", 90)))}'
        out.append(f'\t{{n="{d["name"]}", k="{d["type"]}", p={vec(d["studio_pos"])}, c={vec(rgb)}, '
                   f'b={num(float(d["brightness"]))}, r={num(float(d["range"]))}{extra}}},')
    out.append("}")
    out.append("local SEATS = {")
    for st in seats:
        out.append(f'\t{{p={vec(st["pos"])}, l={vec(st["look"])}, w={num(float(st["w"]))}, d={num(float(st["d"]))}}},')
    out.append("}")
    sz = meta["safe_zone"]
    out.append(f'local SAFE_C, SAFE_S = {vec(sz["center"])}, {vec(sz["size"])}')
    out.append(LOGIC)
    path = os.path.join(HERE, "cafe2_studio_place.luau")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    n_place = sum(len(pieces[p["proto"]]) for p in pl["placements"])
    print(path, "malhas", sum(1 for d in man.values() if not d["proto"]), "props", n_place, "coll", len(col),
          "luzes", len(lj["lights"]), "assentos", len(seats))


LOGIC = r'''
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local map = workspace:WaitForChild("MapV2")
local lm = map:WaitForChild("Landmarks")
local zones = map:FindFirstChild("PvpSafeZones")
local predio = workspace:FindFirstChild("CafeV2_Predio")
local props = workspace:FindFirstChild("CafeV2_Props")
assert(predio and props, "insira os FBX como workspace.CafeV2_Predio e workspace.CafeV2_Props")

local backup = ServerStorage:FindFirstChild("_Legacy_Backup") or Instance.new("Folder")
backup.Name = "_Legacy_Backup"
backup.Parent = ServerStorage

local cafe = Instance.new("Model")
cafe.Name = "Cafe"
cafe:SetAttribute("CafeVersion", 2)
cafe:SetAttribute("StudioScale", 1)

-- cafe atual -> ServerStorage (Cafe_OLD se for o Grao & Brasa, Cafe_V2_Anterior se for uma versao anterior do V2);
-- o terreno (Berm/Foundation/Path) continua no mapa. A rotacao do importador vem das malhas do cafe atual.
local old = lm:FindFirstChild("Cafe")
local rot = CFrame.Angles(0, math.pi, 0)
local terreno = Instance.new("Folder")
terreno.Name = "Terreno"
terreno.Parent = cafe
if old then
	local oldMalhas = old:FindFirstChild("Malhas")
	local ref = (oldMalhas or old):FindFirstChildWhichIsA("MeshPart", true)
	if ref and not (ref.Name:find("Cafe_Berm") or ref.Name:find("Cafe_Foundation") or ref.Name:find("Cafe_Path")) then
		rot = ref.CFrame.Rotation
	end
	for _, d in old:GetDescendants() do
		if d:IsA("MeshPart") then
			if d.Name:find("Cafe_Berm") or d.Name:find("Cafe_Foundation") or d.Name:find("Cafe_Path") then
				d.Parent = terreno
			elseif rot == CFrame.Angles(0, math.pi, 0) then
				rot = d.CFrame.Rotation
			end
		end
	end
	for _, tag in CollectionService:GetTags(old) do
		CollectionService:AddTag(cafe, tag)
	end
	local prev = old:GetAttribute("CafeVersion")
	old.Name = if prev then string.format("Cafe_V%s_Anterior", tostring(prev)) else "Cafe_OLD"
	old:SetAttribute("OrigPath", "Workspace.MapV2.Landmarks.Cafe")
	local stale = backup:FindFirstChild(old.Name)
	if stale then
		stale.Name ..= "_" .. os.time()
	end
	old.Parent = backup
end
local oldZone: Instance? = nil
local zoneTemplate: BasePart? = nil
if zones then
	for _, z in zones:GetChildren() do
		if z:IsA("BasePart") and z.Name:lower():find("cafe") then
			oldZone = z
		end
	end
end
if oldZone and oldZone:IsA("BasePart") then
	zoneTemplate = oldZone:Clone()
	oldZone:SetAttribute("OrigPath", oldZone:GetFullName())
	oldZone.Name = oldZone.Name .. "_OLD"
	oldZone.Parent = backup
end

local function style(inst: MeshPart, c: { number }, t: number, m: string, k: string?)
	inst.Anchored = true
	inst.CanCollide = false
	inst.CanTouch = false
	inst.CanQuery = k ~= "deco" -- raycast dos assentos e da camera (tufos e flores ficam de fora)
	inst.CollisionFidelity = Enum.CollisionFidelity.Box
	inst.Color = Color3.fromRGB(c[1], c[2], c[3])
	inst.Transparency = t
	if k == "deco" then
		inst.CastShadow = false
	end
	if k == "grass" then
		-- mesma grama do resto do mapa: Plastic + MaterialVariant "Studs"
		inst.Material = Enum.Material.Plastic
		inst.MaterialVariant = "Studs"
	elseif m == "glass" then
		inst.Material = Enum.Material.Glass
	elseif m == "lamp" or m == "neon" then
		inst.Material = Enum.Material.Neon
		inst:SetAttribute("Glow", true)
	else
		inst.Material = Enum.Material.SmoothPlastic
	end
end

local malhas = Instance.new("Folder")
malhas.Name = "Malhas"
malhas.Parent = cafe
local placed, missing = 0, 0
for _, inst in predio:GetDescendants() do
	if inst:IsA("MeshPart") then
		local d = PARTS[inst.Name]
		if d then
			style(inst, d.c, d.t, d.m, d.k)
			inst.CFrame = CFrame.new(v3(d.p)) * rot
			inst.Parent = malhas
			placed += 1
		end
	end
end
for name in PARTS do
	if not malhas:FindFirstChild(name) then
		missing += 1
		warn("faltando malha", name)
	end
end

-- prototipos: um MeshPart por peca, clonado em cada posicao (mesmo MeshId)
local protoParts: { [string]: MeshPart } = {}
for _, inst in props:GetDescendants() do
	if inst:IsA("MeshPart") and PROTO[inst.Name] then
		local d = PROTO[inst.Name]
		style(inst, d.c, d.t, d.m)
		protoParts[inst.Name] = inst
	end
end
local propsFolder = Instance.new("Folder")
propsFolder.Name = "Props"
propsFolder.Parent = cafe
local nProps = 0
for _, e in PLACE do
	local src = protoParts[e[1]]
	if src then
		local cl = src:Clone()
		cl.CFrame = CFrame.new(v3(e[2])) * CFrame.Angles(0, math.rad(e[3]), 0) * rot
		cl.Parent = propsFolder
		nProps += 1
	else
		warn("faltando prototipo", e[1])
	end
end

local colisao = Instance.new("Folder")
colisao.Name = "Colisao"
colisao.Parent = cafe
for _, c in COLL do
	local p = Instance.new("Part")
	p.Name = c.n
	p.Anchored = true
	p.CanCollide = true
	p.CanTouch = false
	p.Transparency = 1
	p.CastShadow = false
	p.Size = v3(c.s)
	p.CFrame = CFrame.new(v3(c.c)) * CFrame.Angles(0, YAW, 0)
	p.Parent = colisao
end

local luzes = Instance.new("Folder")
luzes.Name = "Luzes"
luzes.Parent = cafe
for _, l in LIGHTS do
	local p = Instance.new("Part")
	p.Name = l.n
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Transparency = 1
	p.CastShadow = false
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = CFrame.new(v3(l.p))
	local lights: { Light } = {}
	if l.k == "SpotLight" then
		local s = Instance.new("SpotLight")
		s.Face = Enum.NormalId[l.face or "Bottom"]
		s.Angle = l.angle or 60
		table.insert(lights, s)
	elseif l.k == "SurfaceLight" then
		-- placa do letreiro: parte do tamanho do oval, girada com o cafe; Front/Back = verso/frente da placa
		p.Size = Vector3.new(l.size[1], l.size[2], l.size[3])
		p.CFrame = CFrame.new(v3(l.p)) * CFrame.Angles(0, YAW, 0)
		for _, f in l.faces do
			local s = Instance.new("SurfaceLight")
			s.Face = Enum.NormalId[f]
			s.Angle = l.angle or 90
			table.insert(lights, s)
		end
	else
		table.insert(lights, Instance.new("PointLight"))
	end
	for _, light in lights do
		light.Color = Color3.fromRGB(l.c[1], l.c[2], l.c[3])
		light.Brightness = l.b
		;(light :: any).Range = l.r * 1.25
		light.Shadows = false
		light.Enabled = false
		light.Parent = p
	end
	p:SetAttribute("NightOnly", true)
	CollectionService:AddTag(p, "NightOnlyLight")
	p.Parent = luzes
end

cafe.Parent = lm
predio:Destroy()
props:Destroy()

-- assentos: Seat invisivel com o topo no estofado, encostado por raycast nas malhas
local assentos = Instance.new("Folder")
assentos.Name = "Assentos_Sentaveis"
assentos.Parent = cafe
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { malhas, propsFolder }
local maxSnap = 0
for i, s in SEATS do
	local pos = v3(s.p)
	local hit = workspace:Raycast(pos + Vector3.new(0, 1.5, 0), Vector3.new(0, -3, 0), params)
	if hit then
		maxSnap = math.max(maxSnap, math.abs(hit.Position.Y - pos.Y))
		pos = hit.Position
	end
	local seat = Instance.new("Seat")
	seat.Name = string.format("Seat_%02d", i)
	seat.Anchored = true
	seat.CanCollide = false
	seat.Transparency = 1
	seat.CastShadow = false
	seat.Size = Vector3.new(s.w, 0.2, s.d)
	local look = v3(s.l)
	seat.CFrame = CFrame.lookAt(pos - Vector3.new(0, 0.1, 0), pos - Vector3.new(0, 0.1, 0) + look)
	seat.Parent = assentos
end

-- zona segura nova (cobre predio, terraco, escada e patio)
if zones then
	local z: BasePart = zoneTemplate or Instance.new("Part")
	z.Name = "SafeZone_Cafe"
	z.Anchored = true
	z.CanCollide = false
	z.Transparency = 1
	z.Size = v3(SAFE_S)
	z.CFrame = CFrame.new(v3(SAFE_C)) * CFrame.Angles(0, YAW, 0)
	CollectionService:AddTag(z, "PvpSafeZone")
	z.Parent = zones
end

return string.format("malhas %d (faltando %d), props %d, colisao %d, luzes %d, assentos %d (snap max %.2f), terreno %d",
	placed, missing, nProps, #COLL, #LIGHTS, #SEATS, maxSnap, #terreno:GetChildren())
'''

if __name__ == "__main__":
    main()
