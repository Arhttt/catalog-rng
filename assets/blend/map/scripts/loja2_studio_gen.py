"""Gera o Luau que monta a loja de dois andares no Studio (o Studio nao le arquivos locais: dados embutidos).

python loja2_studio_gen.py  ->  loja2_studio_place.luau (rodar no Studio, modo Edit, com o modelo do FBX inserido
em workspace.Loja2_Import). O script:
  1. move Landmarks.Loja (loja antiga) e MapV2.PvpSafeZones.SafeZone_Loja para ServerStorage._Legacy_Backup;
  2. cria Landmarks.Loja com as malhas (sem colisao, Box), Colisao (caixas invisiveis), Luzes, prompt OpenShop
     e a zona segura nova; a rotacao das malhas copia a da loja antiga (mesmo exportador, ja validado).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.abspath(os.path.join(HERE, "..", "..", "..", "fbx", "map"))


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def vec(v):
    return "{" + ",".join(num(float(x)) for x in v) + "}"


def main():
    man = json.load(open(os.path.join(FBX, "v3_loja2_manifest.json")))
    col = json.load(open(os.path.join(FBX, "loja2_collision.json")))
    lj = json.load(open(os.path.join(FBX, "loja2_lights.json")))
    out = ["--!strict", "-- GERADO por assets/blend/map/scripts/loja2_studio_gen.py (nao editar a mao)", ""]
    out.append("local PARTS = {")
    for name, d in man.items():
        mat = d["mat"].replace("M_LM_lj2_", "")
        out.append(f'\t["{name}"] = {{p={vec(d["pos"])}, c={vec(d["color"])}, t={num(float(d["transparency"]))}, '
                   f'm="{mat}"}},')
    out.append("}")
    out.append("local COLL = {")
    for c in col:
        out.append(f'\t{{n="{c["name"]}", c={vec(c["center"])}, s={vec(c["size"])}}},')
    out.append("}")
    out.append("local LIGHTS = {")
    for d in lj["lights"]:
        h = d["color"].lstrip("#")
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        extra = ""
        if d["type"] == "SpotLight":
            extra = f', face="{d.get("face", "Bottom")}", angle={num(float(d.get("angle", 60)))}'
        out.append(f'\t{{n="{d["name"]}", k="{d["type"]}", p={vec(d["studio_pos"])}, c={vec(rgb)}, '
                   f'b={num(float(d["brightness"]))}, r={num(float(d["range"]))}, night={str(bool(d.get("night_only"))).lower()}{extra}}},')
    out.append("}")
    m = lj["meta"]
    out.append(f'local PROMPT_POS = {vec(m["prompt_OpenShop"])}')
    out.append(f'local SAFE_C, SAFE_S = {vec(m["safe_zone"]["center"])}, {vec(m["safe_zone"]["size"])}')
    out.append(LOGIC)
    path = os.path.join(HERE, "loja2_studio_place.luau")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path, len(man), len(col), len(lj["lights"]))


LOGIC = r'''
local CollectionService = game:GetService("CollectionService")
local ServerStorage = game:GetService("ServerStorage")

local function v3(t: { number }): Vector3
	return Vector3.new(t[1], t[2], t[3])
end

local map = workspace:WaitForChild("MapV2")
local lm = map:WaitForChild("Landmarks")
local zones = map:FindFirstChild("PvpSafeZones")
local import = workspace:FindFirstChild("Loja2_Import")
assert(import, "insira o modelo do FBX como workspace.Loja2_Import")

local backup = ServerStorage:FindFirstChild("_Legacy_Backup") or Instance.new("Folder")
backup.Name = "_Legacy_Backup"
backup.Parent = ServerStorage

-- rotacao de referencia (malhas da loja antiga, mesmo exportador) e textos do prompt antigo
local old = lm:FindFirstChild("Loja")
local rot = CFrame.Angles(0, math.pi, 0)
local actionText, objectText = "Abrir", "Loja"
if old then
	local ref = old:FindFirstChildWhichIsA("MeshPart", true)
	if ref then
		rot = ref.CFrame.Rotation
	end
	for _, d in old:GetDescendants() do
		if d:IsA("ProximityPrompt") and d:GetAttribute("PromptAction") == "OpenShop" then
			actionText, objectText = d.ActionText, d.ObjectText
		end
	end
	old.Name = "Loja_Antiga_Voxel"
	old:SetAttribute("OrigPath", "Workspace.MapV2.Landmarks.Loja")
	old.Parent = backup
end
local oldZone = zones and zones:FindFirstChild("SafeZone_Loja")
local zoneTemplate: BasePart? = nil
if oldZone and oldZone:IsA("BasePart") then
	zoneTemplate = oldZone:Clone()
	oldZone.Name = "SafeZone_Loja_Antiga"
	oldZone:SetAttribute("OrigPath", "Workspace.MapV2.PvpSafeZones.SafeZone_Loja")
	oldZone.Parent = backup
end

local loja = Instance.new("Model")
loja.Name = "Loja"
local malhas = Instance.new("Folder")
malhas.Name = "Malhas"
malhas.Parent = loja

local placed, missing = 0, {}
for _, inst in import:GetDescendants() do
	if inst:IsA("MeshPart") then
		local d = PARTS[inst.Name]
		if d then
			inst.Anchored = true
			inst.CanCollide = false
			inst.CanTouch = false
			inst.CanQuery = false
			inst.CollisionFidelity = Enum.CollisionFidelity.Box
			inst.Color = Color3.fromRGB(d.c[1], d.c[2], d.c[3])
			inst.Transparency = d.t
			if d.m == "glass" then
				inst.Material = Enum.Material.Glass
			elseif d.m == "lamp" then
				inst.Material = Enum.Material.Neon
				inst:SetAttribute("Glow", true)
			else
				inst.Material = Enum.Material.SmoothPlastic
			end
			inst.CFrame = CFrame.new(v3(d.p)) * rot
			inst.Parent = malhas
			placed += 1
		end
	end
end
for name in PARTS do
	if not malhas:FindFirstChild(name) then
		table.insert(missing, name)
	end
end

local colisao = Instance.new("Folder")
colisao.Name = "Colisao"
colisao.Parent = loja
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
	p.Parent = colisao
end

local luzes = Instance.new("Folder")
luzes.Name = "Luzes"
luzes.Parent = loja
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
	local light: Light
	if l.k == "SpotLight" then
		local s = Instance.new("SpotLight")
		s.Face = Enum.NormalId[l.face or "Bottom"]
		s.Angle = l.angle or 60
		light = s
	else
		light = Instance.new("PointLight")
	end
	light.Color = Color3.fromRGB(l.c[1], l.c[2], l.c[3])
	light.Brightness = l.b
	;(light :: any).Range = l.r * 1.25
	light.Shadows = false
	if l.night then
		p:SetAttribute("NightOnly", true)
		CollectionService:AddTag(p, "NightOnlyLight")
		light.Enabled = false
	end
	light.Parent = p
	p.Parent = luzes
end

-- prompt do balcao (OpenShop)
local pp = Instance.new("Part")
pp.Name = "Loja_PromptBalcao"
pp.Anchored = true
pp.CanCollide = false
pp.CanTouch = false
pp.CanQuery = false
pp.Transparency = 1
pp.Size = Vector3.new(1, 1, 1)
pp.CFrame = CFrame.new(v3(PROMPT_POS))
local prompt = Instance.new("ProximityPrompt")
prompt.ActionText = actionText
prompt.ObjectText = objectText
prompt.HoldDuration = 0
prompt.MaxActivationDistance = 14
prompt.RequiresLineOfSight = false
prompt:SetAttribute("PromptAction", "OpenShop")
prompt.Parent = pp
pp.Parent = loja

loja.Parent = lm
import:Destroy()

-- zona segura nova (mesmas propriedades da antiga, se existir)
if zones then
	local z: BasePart = zoneTemplate or Instance.new("Part")
	z.Name = "SafeZone_Loja"
	z.Anchored = true
	z.CanCollide = false
	z.Transparency = 1
	z.Size = v3(SAFE_S)
	z.CFrame = CFrame.new(v3(SAFE_C))
	CollectionService:AddTag(z, "PvpSafeZone")
	z.Parent = zones
end

return string.format("malhas %d/%d, faltando %d, colisao %d, luzes %d", placed, #missing + placed, #missing,
	#COLL, #LIGHTS)
'''

if __name__ == "__main__":
    main()
