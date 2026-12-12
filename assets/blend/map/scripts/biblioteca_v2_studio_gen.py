"""Gera o Luau que troca a Biblioteca de enxaimel pela Biblioteca V2 "PUBLIC LIBRARY" no Studio (dados embutidos).

python biblioteca_v2_studio_gen.py  ->  biblioteca_v2_studio_place.luau. Rodar no Studio (modo Edit) com os 2 FBX:
  workspace.BibliotecaV2_Predio (MapV3_BibliotecaV2_Predio_01.fbx)
  workspace.BibliotecaV2_Props  (MapV3_BibliotecaV2_Props_01.fbx)
O script:
  1. COPIA Landmarks.Biblioteca para ServerStorage._Legacy_Backup ("Biblioteca_OLD") e tira a original do mapa
     (o terreno - Library_Berm/Foundation/Path - fica no mapa em Biblioteca/Terreno); a zona segura antiga tambem vai
     para o backup;
  2. cria Landmarks.Biblioteca em escala 1 (sem o x1.3): Malhas, Props (clones dos prototipos), Colisao (caixas e
     rampas invisiveis), Luzes (NightOnly + tag NightOnlyLight), Assentos_Sentaveis e a zona segura nova;
  3. migra a colecao: os itens reais da biblioteca antiga (mesmos nomes de library_og_items.json) vao para
     Biblioteca/Colecao nas vagas novas (escala 1/1.3); ProximityPrompts e tags da antiga sao preservados.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "..", "fbx", "map"))
PFX_MAT = "M_LM_bv2_"
STUDS = {"pv1", "pv2", "pv3", "gm", "gs", "gd"}


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def vec(v):
    return "{" + ",".join(num(float(x)) for x in v) + "}"


def main():
    man = json.load(open(os.path.join(FBX, "v3_biblioteca_v2_manifest.json")))
    col = json.load(open(os.path.join(FBX, "biblioteca_v2_collision.json")))
    lj = json.load(open(os.path.join(FBX, "biblioteca_v2_lights.json")))
    seats = json.load(open(os.path.join(FBX, "v3_biblioteca_v2_seats.json")))
    pl = json.load(open(os.path.join(FBX, "biblioteca_v2_placements.json")))
    og = json.load(open(os.path.join(FBX, "biblioteca_v2_og_items.json"), encoding="utf-8"))
    meta = pl["meta"]
    o0 = meta["studio_origin"]
    th = math.radians(meta["theta_deg"])
    c, s = math.cos(th), math.sin(th)

    sh = meta.get("shift", [0.0, 0.0])

    def to_studio(x, y, z):
        x, y = x + sh[0], y + sh[1]
        return (o0[0] + (c * x - s * y), o0[1] + z, o0[2] - (s * x + c * y))

    out = ["--!strict", "-- GERADO por assets/blend/map/scripts/biblioteca_v2_studio_gen.py (nao editar a mao)", ""]
    out.append("local PARTS = {")
    for name, d in man.items():
        if d["proto"]:
            continue
        mat = d["mat"].replace(PFX_MAT, "")
        kind = "deco" if "_GramaDeco" in d["src"] else ("studs" if mat in STUDS else "")
        out.append(f'\t["{name}"] = {{p={vec(d["pos"])}, c={vec(d["color"])}, t={num(float(d["transparency"]))}, '
                   f'm="{mat}", k="{kind}"}},')
    out.append("}")
    out.append("local PROTO = {")
    for name, d in man.items():
        if d["proto"]:
            mat = d["mat"].replace(PFX_MAT, "")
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
        rot = ""
        if "rx_deg" in cc:
            rot = f', rx={num(float(cc["rx_deg"]))}, rz={num(float(cc["rz_deg"]))}'
        out.append(f'\t{{n="{cc["name"]}", c={vec(cc["center"])}, s={vec(cc["size"])}{rot}}},')
    out.append("}")
    out.append(f"local YAW = math.rad({num(float(meta['theta_deg']))})")
    out.append("local LIGHTS = {")
    for d in lj["lights"]:
        h = d["color"].lstrip("#")
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        extra = f', tg={vec(d["studio_target"])}' if "studio_target" in d else ""
        out.append(f'\t{{n="{d["name"]}", k="{d["type"]}", p={vec(d["studio_pos"])}, c={vec(rgb)}, '
                   f'b={num(float(d["brightness"]))}, r={num(float(d["range"]))}{extra}}},')
    out.append("}")
    out.append("local SEATS = {")
    for st in seats:
        out.append(f'\t{{p={vec(st["pos"])}, l={vec(st["look"])}, w={num(float(st["w"]))}, d={num(float(st["d"]))}}},')
    out.append("}")
    out.append("local SLOTS = { -- itens reais da colecao (nome, tipo, base, frente, escala)")
    for sl in og["slots"]:
        flip = "true" if sl.get("old_front_y", -1) > 0 else "false"
        out.append(f'\t{{item="{sl["item"]}", kind="{sl["kind"]}", p={vec(sl["studio_pos"])}, '
                   f'f={vec(sl["studio_front"])}, s={num(float(sl["scale"]))}, flip={flip}}},')
    out.append("}")
    sz = meta["safe_zone"]
    out.append(f'local SAFE_C, SAFE_S = {vec(sz["center"])}, {vec(sz["size"])}')
    out.append(LOGIC)
    path = os.path.join(HERE, "biblioteca_v2_studio_place.luau")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    n_place = sum(len(pieces[p["proto"]]) for p in pl["placements"])
    print(path, "malhas", sum(1 for d in man.values() if not d["proto"]), "props", n_place, "coll", len(col),
          "luzes", len(lj["lights"]), "assentos", len(seats), "vagas", len(og["slots"]))


LOGIC = r'''
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local OLD_STUDIO_SCALE = 1.3 -- a biblioteca antiga era escalada x1.3 so no Studio

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local map = workspace:WaitForChild("MapV2")
local lm = map:WaitForChild("Landmarks")
local zones = map:FindFirstChild("PvpSafeZones")
local predio = workspace:FindFirstChild("BibliotecaV2_Predio")
local props = workspace:FindFirstChild("BibliotecaV2_Props")
assert(predio and props, "insira os FBX como workspace.BibliotecaV2_Predio e workspace.BibliotecaV2_Props")

local backup = ServerStorage:FindFirstChild("_Legacy_Backup") or Instance.new("Folder")
backup.Name = "_Legacy_Backup"
backup.Parent = ServerStorage

local bib = Instance.new("Model")
bib.Name = "Biblioteca"
bib:SetAttribute("BibliotecaVersion", 2)
bib:SetAttribute("StudioScale", 1)

local terreno = Instance.new("Folder")
terreno.Name = "Terreno"
terreno.Parent = bib
local colecao = Instance.new("Folder")
colecao.Name = "Colecao"
colecao.Parent = bib
local interacoes = Instance.new("Folder")
interacoes.Name = "Interacoes"
interacoes.Parent = bib

local function isTerrain(name: string): boolean
	return name:find("Library_Berm") ~= nil or name:find("Library_Foundation") ~= nil or name:find("Library_Path") ~= nil
end

local function slotFor(name: string)
	local low = name:lower()
	for _, sl in SLOTS do
		if low == sl.item:lower() or low:find(sl.item:lower(), 1, true) then
			return sl
		end
	end
	return nil
end

-- biblioteca atual: copia inteira para o backup; da original saem terreno, itens da colecao e prompts
local old = lm:FindFirstChild("Biblioteca")
local rot = CFrame.Angles(0, math.pi, 0)
local items: { { inst: Instance, slot: any } } = {}
local nPrompts = 0
if old then
	local copy = old:Clone()
	local prev = old:GetAttribute("BibliotecaVersion")
	copy.Name = if prev then string.format("Biblioteca_V%s_Anterior", tostring(prev)) else "Biblioteca_OLD"
	copy:SetAttribute("OrigPath", "Workspace.MapV2.Landmarks.Biblioteca")
	local stale = backup:FindFirstChild(copy.Name)
	if stale then
		stale.Name ..= "_" .. os.time()
	end
	copy.Parent = backup
	for _, tag in CollectionService:GetTags(old) do
		CollectionService:AddTag(bib, tag)
	end
	for _, d in old:GetDescendants() do
		if d:IsA("MeshPart") and isTerrain(d.Name) then
			d.Parent = terreno
		elseif d:IsA("MeshPart") and rot == CFrame.Angles(0, math.pi, 0) and d.Name:find("LM_Library") then
			rot = d.CFrame.Rotation
		end
	end
	for _, d in old:GetDescendants() do
		if (d:IsA("Accessory") or d:IsA("Model") or d:IsA("Tool")) and d.Parent ~= nil then
			local sl = slotFor(d.Name)
			if sl and not d:FindFirstAncestorWhichIsA("Accessory") then
				table.insert(items, { inst = d, slot = sl })
			end
		end
	end
	for _, d in old:GetDescendants() do
		if d:IsA("ProximityPrompt") then
			local host = d.Parent
			if host and host:IsA("BasePart") then
				host.Parent = interacoes
			elseif host and host:IsA("Attachment") and host.Parent and host.Parent:IsA("BasePart") then
				host.Parent.Parent = interacoes
			end
			nPrompts += 1
			warn("ProximityPrompt preservado (revisar posicao):", d:GetFullName(), d:GetAttribute("PromptAction"))
		end
	end
end
local oldZone: BasePart? = nil
if zones then
	for _, z in zones:GetChildren() do
		local n = z.Name:lower()
		if z:IsA("BasePart") and (n:find("bibli") or n:find("library")) then
			oldZone = z
		end
	end
end
local zoneTemplate: BasePart? = nil
if oldZone then
	zoneTemplate = oldZone:Clone()
	oldZone:SetAttribute("OrigPath", oldZone:GetFullName())
	oldZone.Name ..= "_OLD"
	oldZone.Parent = backup
end

local function style(inst: MeshPart, c: { number }, t: number, m: string, k: string?)
	inst.Anchored = true
	inst.CanCollide = false
	inst.CanTouch = false
	inst.CanQuery = k ~= "deco"
	inst.CollisionFidelity = Enum.CollisionFidelity.Box
	inst.Color = Color3.fromRGB(c[1], c[2], c[3])
	inst.Transparency = t
	if k == "deco" then
		inst.CastShadow = false
	end
	if k == "studs" then -- regra 4: studs so no chao (grama e calcada)
		inst:SetAttribute("PreStudsMaterial", "SmoothPlastic")
		inst.Material = Enum.Material.Plastic
		inst.MaterialVariant = "Studs"
	elseif m == "glass" or m == "sky" then
		inst.Material = Enum.Material.Glass
	elseif m == "lamp" then
		inst.Material = Enum.Material.Neon
		inst:SetAttribute("Glow", true)
	else
		inst.Material = Enum.Material.SmoothPlastic
	end
end

local malhas = Instance.new("Folder")
malhas.Name = "Malhas"
malhas.Parent = bib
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
propsFolder.Parent = bib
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

-- colisao: caixas invisiveis giradas; escadarias = rampas inclinadas (degraus visuais sem colisao)
local colisao = Instance.new("Folder")
colisao.Name = "Colisao"
colisao.Parent = bib
for _, c in COLL do
	local p = Instance.new("Part")
	p.Name = c.n
	p.Anchored = true
	p.CanCollide = true
	p.CanTouch = false
	p.Transparency = 1
	p.CastShadow = false
	p.Size = v3(c.s)
	p.CFrame = CFrame.new(v3(c.c))
		* CFrame.Angles(0, YAW, 0)
		* CFrame.Angles(math.rad(c.rx or 0), 0, math.rad(c.rz or 0))
	p.Parent = colisao
end

local luzes = Instance.new("Folder")
luzes.Name = "Luzes"
luzes.Parent = bib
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
	local light: Light
	if l.k == "SpotLight" and l.tg then
		p.CFrame = CFrame.lookAt(v3(l.p), v3(l.tg))
		local s = Instance.new("SpotLight")
		s.Face = Enum.NormalId.Front
		s.Angle = 50
		light = s
	else
		p.CFrame = CFrame.new(v3(l.p))
		light = Instance.new("PointLight")
	end
	light.Color = Color3.fromRGB(l.c[1], l.c[2], l.c[3])
	light.Brightness = l.b
	;(light :: any).Range = l.r * 1.25
	light.Shadows = false
	light.Enabled = false
	light.Parent = p
	p:SetAttribute("NightOnly", true)
	CollectionService:AddTag(p, "NightOnlyLight")
	p.Parent = luzes
end

-- colecao: cada item real vai para a vaga nova (escala 1/1.3, mesma rotacao relativa; vira 180 se a vaga antiga
-- olhava para +y). head = encaixa sobre a cabeca de manequim; rest = apoia na almofada.
local function scaleItem(inst: Instance, f: number)
	if inst:IsA("Model") then
		inst:ScaleTo(inst:GetScale() * f)
	else
		for _, d in inst:GetDescendants() do
			if d:IsA("BasePart") then
				d.Size *= f
			elseif d:IsA("SpecialMesh") then
				d.Scale *= f
			elseif d:IsA("Attachment") then
				d.Position *= f
			end
		end
	end
end
local function bbox(inst: Instance): (CFrame, Vector3)
	if inst:IsA("Model") then
		return inst:GetBoundingBox()
	end
	local h = inst:FindFirstChildWhichIsA("BasePart", true)
	assert(h, "item sem parte")
	return h.CFrame, h.Size
end
local function moveBy(inst: Instance, delta: CFrame)
	if inst:IsA("Model") then
		inst:PivotTo(delta * inst:GetPivot())
	else
		for _, d in inst:GetDescendants() do
			if d:IsA("BasePart") then
				d.CFrame = delta * d.CFrame
			end
		end
	end
end
local nItems = 0
for _, e in items do
	local it, sl = e.inst, e.slot
	scaleItem(it, 1 / OLD_STUDIO_SCALE)
	local cf, size = bbox(it)
	local base = v3(sl.p)
	local target: Vector3
	if sl.kind == "head" then
		local s = sl.s
		if it.Name:lower():find("shades") then
			target = base + Vector3.new(0, 0.95 * s, 0) + v3(sl.f) * (0.75 * s)
		else
			target = base + Vector3.new(0, 1.7 * s - 0.45 * s + size.Y / 2, 0)
		end
	else
		target = base + Vector3.new(0, size.Y / 2, 0)
	end
	local turn = if sl.flip then CFrame.Angles(0, math.pi, 0) else CFrame.identity
	local pivot = CFrame.new(cf.Position)
	moveBy(it, CFrame.new(target) * turn * pivot:Inverse())
	it.Parent = colecao
	nItems += 1
end
if #items == 0 then
	warn("nenhum item da colecao encontrado pelo nome; posicione-os em Biblioteca/Colecao pelas vagas de SLOTS")
end

if old then
	old:Destroy() -- a copia integral ja esta em ServerStorage._Legacy_Backup
end
bib.Parent = lm
predio:Destroy()
props:Destroy()

-- assentos (bancos e cadeiras): Seat invisivel encostado por raycast nas malhas
local assentos = Instance.new("Folder")
assentos.Name = "Assentos_Sentaveis"
assentos.Parent = bib
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { malhas, propsFolder }
for i, s in SEATS do
	local pos = v3(s.p)
	local hit = workspace:Raycast(pos + Vector3.new(0, 1.5, 0), Vector3.new(0, -3, 0), params)
	if hit then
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

-- zona segura nova (predio + escadaria + praca)
if zones then
	local z: BasePart = zoneTemplate or Instance.new("Part")
	z.Name = "SafeZone_Biblioteca"
	z.Anchored = true
	z.CanCollide = false
	z.Transparency = 1
	z.Size = v3(SAFE_S)
	z.CFrame = CFrame.new(v3(SAFE_C)) * CFrame.Angles(0, YAW, 0)
	CollectionService:AddTag(z, "PvpSafeZone")
	z.Parent = zones
end

return string.format(
	"malhas %d (faltando %d), props %d, colisao %d, luzes %d, assentos %d, colecao %d/%d, prompts %d, terreno %d",
	placed,
	missing,
	nProps,
	#COLL,
	#LIGHTS,
	#SEATS,
	nItems,
	#SLOTS,
	nPrompts,
	#terreno:GetChildren()
)
'''

if __name__ == "__main__":
    main()
