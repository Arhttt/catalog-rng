"""Gera o Luau que monta a organizacao natural do lobby no Studio (dados embutidos).

python organizacao_studio_gen.py  ->  organizacao_studio_place.luau. Rodar no Studio (modo Edit) com os FBX inseridos:
  workspace.Org_01 .. Org_NN  (MapV3_Organizacao_01..NN.fbx, NN = manifest "files": praca, caminhos, trilhas,
                               riacho, terra, anel, flores e flora)
  workspace.OrgProtos                 (MapV3_OrgProtos_01.fbx: coqueiro, cadeira, guarda-sois, mesa, tronco, pedra
                                       grande, horta, arvores redondas, moitas, ponte)
O script:
  1. copia MapV2.DecoracaoVerde e os caminhos antigos (SM_MapV2_{Cafe,Library,Mine,Museum}_Path__*) para
     ServerStorage._Legacy_Backup (atributo OrigPath) e so entao tira os originais do workspace;
  2. cria MapV2.Organizacao/{Malhas, Props}: malhas no lugar do manifest (Studs em chao/caminhos/trilhas/anel;
     agua e flora sem colisao nem sombra), prototipos em ServerStorage._OrgProtos;
  3. clona props (kit _PracaDecoProtos, _OrgProtos e pecas das MeadowTree do mapa) por raycast: acerta a altura
     no chao do Studio e PULA o prop se cair em cima de predio ou a menos de 8 studs de spawn/prompt.
Colisao em caixa so nas pecas listadas em meta.collide (tronco de arvore, pedras grandes, tronco caido, mesa,
cadeira, horta, coqueiro) e nas que o kit da praca ja tinha (banco, moita, jardineira).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "..", "fbx", "map"))

# origem (base) de cada prototipo no Studio = origem do objeto no Blender / 1.1 com eixos (x, z, -y)
ORG_ORDER = []  # ordem de NEW_PROTOS (meta.org_order): parque + 40 studs em x cada
PARK_DECO = {"bench": (-510, 0, -420), "lamp_post": (-450, 0, -420), "bush": (-360, 0, -420),
             "rock": (-270, 0, -420), "planter": (-420, 0, -420)}
MEADOW_SRC = {  # MeadowTree do mapa (origem na base, yaw -180, escala 1.0997)
    "SM_MapV2_MeadowTree_01": ((-1406.87, 6.36, 150.46), -180.0, 1.0997),
    "SM_MapV2_MeadowTree_06": ((-1293.744, 6.333, 77.362), -180.0, 1.0997),
    "SM_MapV2_MeadowTree_08": ((-1089.808, 6.333, 41.374), -180.0, 1.0997),
}
STUDS_SRC = ("SM_Org_Caminho_", "SM_Org_Trilha_", "SM_Org_TerraPortas", "SM_Org_AnelPraca", "SM_Org_CafeBorda",
             "SM_Org_Praca_")


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def vec(v):
    return "{" + ",".join(num(float(x)) for x in v) + "}"


def kind_of(src):
    if src.startswith("SM_Org_Riacho_Agua"):
        return "water"
    if src.startswith(("SM_Org_Flora", "SM_Org_Flores", "SM_Org_Degraus", "SM_Org_Riacho_Margem")):
        return "flora"
    if src.startswith(STUDS_SRC):
        return "ground"
    return "deco"


def main():
    mjs = json.load(open(os.path.join(FBX, "v3_organizacao_manifest.json")))
    man = mjs["pieces"]
    n_files = len(mjs["files"])
    pman = json.load(open(os.path.join(FBX, "v3_orgprotos_manifest.json")))["pieces"]
    dman = json.load(open(os.path.join(FBX, "v3_decopraca_manifest.json")))
    dman = dman.get("pieces", dman)
    vman = json.load(open(os.path.join(FBX, "v2_manifest.json")))
    pl = json.load(open(os.path.join(FBX, "organizacao_placements.json")))
    meta = pl["meta"]
    park = meta["protos_park_studio"]
    collide = meta["collide"]
    ORG_ORDER[:] = meta["org_order"]

    # pecas de cada prototipo: (nome da peca, pos no Studio, material curto)
    pieces = {}
    for name, d in dman.items():
        pieces.setdefault(("PracaDeco", d["src"].replace("SM_PracaDeco_", "")), []).append((name, d["pos"], d["mat"]))
    for name, d in pman.items():
        pieces.setdefault(("Org", d["src"].replace("SM_OrgProto_", "")), []).append((name, d["pos"], d["mat"]))
    for name, d in vman.items():
        if d["src"] in MEADOW_SRC:
            pieces.setdefault(("Meadow", d["src"]), []).append((name, d["pos"], d["mat"]))
    def src_frame(src, proto):
        if src == "PracaDeco":
            return PARK_DECO[proto], 0.0, 1.0
        if src == "Org":
            return (park[0] + 40 * ORG_ORDER.index(proto), park[1], park[2]), 0.0, 1.0
        return MEADOW_SRC[proto]

    out = ["--!strict", "-- GERADO por assets/blend/map/scripts/organizacao_studio_gen.py (nao editar a mao)", ""]
    out.append("type Part = { p: { number }, c: { number }, t: number, m: string, k: string }")
    out.append("type Proto = { p: { number }, c: { number }, t: number, m: string, coll: boolean }")
    out.append("type Row = { n: string, o: { number }, c: boolean }")
    out.append("type Place = { b: { number }, y: number, s: number, src: string, pr: string, parts: { Row } }")
    out.append("local PARTS: { [string]: Part } = {")
    for name, d in man.items():
        mat = d["mat"].replace("M_LM_", "").replace("M_MapV2_", "")
        out.append(f'\t["{name}"] = {{p={vec(d["pos"])}, c={vec(d["color"])}, t={num(float(d["transparency"]))}, '
                   f'm="{mat}", k="{kind_of(d["src"])}"}},')
    out.append("}")
    out.append("local PROTO: { [string]: Proto } = {")
    for name, d in pman.items():
        mat = d["mat"].replace("M_DC_", "").replace("M_LM_", "")
        proto = d["src"].replace("SM_OrgProto_", "")
        coll = mat in collide.get(proto, [])
        out.append(f'\t["{name}"] = {{p={vec(d["pos"])}, c={vec(d["color"])}, t={num(float(d["transparency"]))}, '
                   f'm="{mat}", coll={str(coll).lower()}}},')
    out.append("}")

    # cada prop: {base Studio, yaw(graus), proto, src, {{peca, offset (Studio, ja girado e escalado), escala, yawRel, coll}}}
    out.append("local PLACE: { Place } = {")
    missing = set()
    for p in pl["placements"]:
        key = (p["src"], p["proto"])
        plist = pieces.get(key)
        if not plist:
            missing.add(key)
            continue
        loc, syaw, sscale = src_frame(*key)
        base = 1.1 if p["src"] == "Meadow" else 1.0
        s_rel = base * p["s"] / sscale
        yrel = p["yaw"] - syaw
        a = math.radians(yrel)
        ca, sa = math.cos(a), math.sin(a)
        rows = []
        for name, pos, mat in plist:
            dx, dy, dz = pos[0] - loc[0], pos[1] - loc[1], pos[2] - loc[2]
            # Angles(0, a, 0) aplicado a (dx, dz): x' = x cos + z sin ; z' = -x sin + z cos
            ox, oz = (dx * ca + dz * sa) * s_rel, (-dx * sa + dz * ca) * s_rel
            short = mat.replace("M_DC_", "").replace("M_LM_", "").replace("M_Oak_", "")
            coll = False
            if p["src"] == "Org":
                coll = short in collide.get(p["proto"], [])
            elif p["src"] == "Meadow":
                coll = "Bark" in mat
            rows.append(f'{{n="{name}", o={vec((ox, dy * s_rel, oz))}, c={str(coll).lower()}}}')
        out.append(f'\t{{b={vec(p["pos"])}, y={num(float(yrel))}, s={num(float(s_rel))}, '
                   f'src="{p["src"]}", pr="{p["proto"]}", parts={{{", ".join(rows)}}}}},')
    out.append("}")
    out.append("local IMPORTS = {" + ", ".join(f'"Org_{k:02d}"' for k in range(1, n_files + 1)) + "}")
    out.append("local OLD_PATHS = {" + ", ".join(f'"{x}"' for x in meta["old_paths"]) + "}")
    out.append(LOGIC)
    path = os.path.join(HERE, "organizacao_studio_place.luau")
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(path, "malhas", len(man), "protos", len(pman), "props", len(pl["placements"]) - len(missing),
          "sem pecas:", sorted(missing))


LOGIC = r'''
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local map = workspace:WaitForChild("MapV2")
local imports: { Instance } = {}
for _, n in IMPORTS do
	local f = workspace:FindFirstChild(n)
	assert(f, "insira MapV3_Organizacao_0X.fbx como workspace." .. n)
	table.insert(imports, f)
end
local protosImp = workspace:FindFirstChild("OrgProtos")
assert(protosImp, "insira MapV3_OrgProtos_01.fbx como workspace.OrgProtos")
assert(not map:FindFirstChild("Organizacao"), "MapV2.Organizacao ja existe (rode so uma vez)")

-- 1. backup antes de mexer ------------------------------------------------------------------------------
local function folder(parent: Instance, name: string): Instance
	local f = parent:FindFirstChild(name)
	if f then
		return f
	end
	local nf = Instance.new("Folder")
	nf.Name = name
	nf.Parent = parent
	return nf
end

local backup = folder(ServerStorage, "_Legacy_Backup")
local bk = Instance.new("Folder")
bk.Name = "PreOrganizacao_" .. os.date("!%Y%m%d_%H%M")
bk.Parent = backup

local deco = map:FindFirstChild("DecoracaoVerde")
if deco then
	deco:SetAttribute("OrigPath", deco:GetFullName())
	deco.Parent = bk -- a decoracao em aneis/fileiras sai; a copia fica no backup
end
local caminhos = Instance.new("Folder")
caminhos.Name = "CaminhosAntigos"
caminhos.Parent = bk
local nOld = 0
for _, d in map:GetDescendants() do
	if d:IsA("MeshPart") then
		for _, pre in OLD_PATHS do
			if string.sub(d.Name, 1, #pre) == pre then
				d:SetAttribute("OrigPath", d:GetFullName())
				d.Parent = caminhos
				nOld += 1
				break
			end
		end
	end
end

-- rotacao do importador: a mesma das malhas do mapa
local rot = CFrame.Angles(0, math.pi, 0)
for _, d in map:GetDescendants() do
	if d:IsA("MeshPart") and string.find(d.Name, "SM_MapV2_Terrain", 1, true) then
		rot = d.CFrame.Rotation
		break
	end
end

local root = Instance.new("Folder")
root.Name = "Organizacao"
local malhas = Instance.new("Folder")
malhas.Name = "Malhas"
malhas.Parent = root
local propsFolder = Instance.new("Folder")
propsFolder.Name = "Props"
propsFolder.Parent = root

local function look(inst: MeshPart, c: { number }, t: number, studs: boolean)
	inst.Anchored = true
	inst.CanTouch = false
	inst.Color = Color3.fromRGB(c[1], c[2], c[3])
	inst.Transparency = t
	inst.CollisionFidelity = Enum.CollisionFidelity.Box
	inst.Material = if studs then Enum.Material.Plastic else Enum.Material.SmoothPlastic
	inst.MaterialVariant = if studs then "Studs" else ""
end

-- 2. malhas -----------------------------------------------------------------------------------------------
local placed, missing = 0, 0
for _, f in imports do
	for _, inst in f:GetDescendants() do
		local d = if inst:IsA("MeshPart") then PARTS[inst.Name] else nil
		if d and inst:IsA("MeshPart") then
			look(inst, d.c, d.t, d.k == "ground")
			inst.CanCollide = false
			inst.CanQuery = d.k == "ground"
			if d.k == "water" then
				inst.CastShadow = false
				if string.find(d.m, "Water", 1, true) then
					inst.Material = Enum.Material.Glass
				end
			elseif d.k == "flora" then
				inst.CastShadow = false
			end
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

-- prototipos novos -> ServerStorage._OrgProtos (moldes); kit da praca e MeadowTree servem de molde no lugar
local orgProtos = folder(ServerStorage, "_OrgProtos")
for _, inst in protosImp:GetDescendants() do
	local d = if inst:IsA("MeshPart") then PROTO[inst.Name] else nil
	if d and inst:IsA("MeshPart") then
		look(inst, d.c, d.t, true)
		inst.CanCollide = d.coll
		inst.CastShadow = true
		inst.CFrame = CFrame.new(v3(d.p)) * rot
		inst.Parent = orgProtos
	end
end

local templates: { [string]: MeshPart } = {}
local function index(container: Instance?)
	if not container then
		return
	end
	for _, d in container:GetDescendants() do
		if d:IsA("MeshPart") and not templates[d.Name] then
			templates[d.Name] = d
		end
	end
end
index(orgProtos)
index(ServerStorage:FindFirstChild("_PracaDecoProtos"))
index(bk:FindFirstChild("DecoracaoVerde"))
index(map)

-- 3. props por raycast --------------------------------------------------------------------------------------
local avoid: { Vector3 } = {}
for _, tag in { "RollZoneSpawn", "BattleZoneSpawn", "FloatingSpawnPillar" } do
	for _, t in CollectionService:GetTagged(tag) do
		if t:IsA("BasePart") then
			table.insert(avoid, t.Position)
		end
	end
end
for _, d in workspace:GetDescendants() do
	if d:IsA("SpawnLocation") then
		table.insert(avoid, d.Position)
	elseif d:IsA("ProximityPrompt") and d.Parent and d.Parent:IsA("BasePart") then
		table.insert(avoid, (d.Parent :: BasePart).Position)
	end
end
local landmarks = map:FindFirstChild("Landmarks")
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = { root, bk }

local nProps, skipped = 0, {}
for i, e in PLACE do
	local b = v3(e.b)
	local why: string? = nil
	if e.src ~= "PracaDeco" or e.pr ~= "bush" then
		for _, a in avoid do
			if (Vector3.new(a.X, 0, a.Z) - Vector3.new(b.X, 0, b.Z)).Magnitude < 8 then
				why = "spawn/prompt"
				break
			end
		end
	end
	local hit = workspace:Raycast(b + Vector3.new(0, 30, 0), Vector3.new(0, -60, 0), params)
	local dy = 0
	if hit then
		local onBuilding = landmarks ~= nil and hit.Instance:IsDescendantOf(landmarks)
			and not string.find(hit.Instance.Name, "Calcada", 1, true)
			and not string.find(hit.Instance.Name, "Gramado", 1, true)
		if onBuilding and hit.Position.Y > b.Y + 1.5 then
			why = "predio"
		elseif hit.Position.Y - b.Y > 3 then
			why = "obstaculo"
		elseif math.abs(hit.Position.Y - b.Y) < 4 then
			dy = hit.Position.Y - b.Y
		end
	end
	if why then
		table.insert(skipped, string.format("%d %s/%s (%s)", i, e.src, e.pr, why))
		continue
	end
	local m = Instance.new("Model")
	m.Name = e.pr
	local r = CFrame.Angles(0, math.rad(e.y), 0)
	for _, row in e.parts do
		local tpl = templates[row.n]
		if tpl then
			local cl = tpl:Clone()
			cl.Anchored = true
			cl.Size = tpl.Size * e.s
			cl.CFrame = CFrame.new(b + Vector3.new(0, dy, 0) + v3(row.o)) * r * tpl.CFrame.Rotation
			if e.src ~= "PracaDeco" then
				cl.CanCollide = row.c
				cl.CollisionFidelity = Enum.CollisionFidelity.Box
			end
			cl.Parent = m
		else
			warn("faltando molde", row.n)
		end
	end
	if #m:GetChildren() > 0 then
		m.Parent = propsFolder
		nProps += 1
	end
end

root.Parent = map
for _, f in imports do
	f:Destroy()
end
protosImp:Destroy()
for _, s in skipped do
	print("pulado:", s)
end
return string.format("malhas %d (faltando %d), props %d (pulados %d), caminhos antigos no backup %d, deco %s",
	placed, missing, nProps, #skipped, nOld, if deco then "no backup" else "nao achada")
'''

if __name__ == "__main__":
    main()
