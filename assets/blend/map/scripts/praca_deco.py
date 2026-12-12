"""Kit de decoracao verde da praca/caminhos do lobby (Catalog RNG), estilo das referencias de 2026-12-10:
canteiros com moitas baixas, cercas de madeira, bancos, lanternas com estandarte roxo de coroa, topiarias, flores.

Reaproveita o gerador voxel de terracos_deco (grade 0.5 stud, malha gulosa, sem z-fighting).
No Studio cada prototipo vira Model em ServerStorage._PracaDecoProtos e as pecas sao clones (instancing).

    import praca_deco as P
    P.build()      # colecao COL_Map_V2_DecoPraca, prototipos estacionados fora do mapa
    P.export()     # assets/fbx/map/MapV3_DecoPraca_01.fbx + v3_decopraca_manifest.json
"""

import bpy

import terracos_deco as D
import terracos_lobby as TL

COL = "COL_Map_V2_DecoPraca"
PARK = (-600.0, 0.0, -420.0)  # origem do prototipo i = PARK + (30*i, 0, 0)  (coords Studio)

D.PAL.update({
    "hedge_a": (74, 150, 62), "hedge_b": (56, 126, 52), "hedge_c": (96, 172, 74), "hedge_d": (42, 100, 42),
    "banner": (96, 60, 168), "banner_d": (70, 42, 130), "gold": (238, 196, 80), "iron": (42, 44, 52),
    "soil": (92, 64, 44),
})


def _hedge(f):  # 6 studs ao longo de X
    f(-3, 3, 0, 0.5, -1, 1, "hedge_d")
    f(-3, 3, 0.5, 2, -1, 1, "hedge_b")
    f(-3, 3, 2, 2.5, -1, 1, "hedge_a")
    f(-2.5, -1, 2.5, 3, -0.5, 0.5, "hedge_c")
    f(0.5, 2, 2.5, 3, -1, 0, "hedge_c")
    f(-1, 0.5, 1, 2, -1.5, -1, "hedge_a")   # tufos saltados nas laterais
    f(1.5, 2.5, 0.5, 1.5, 1, 1.5, "hedge_a")


def _topiary(f):
    f(-1.5, 1.5, 0, 1, -1.5, 1.5, "stone_c")
    f(-1.5, 1.5, 1, 3.5, -1, 1, "hedge_b")
    f(-1, 1, 1, 3.5, -1.5, 1.5, "hedge_b")
    f(-1, 1, 3.5, 4.5, -1, 1, "hedge_a")
    f(-0.5, 0.5, 4.5, 5, -0.5, 0.5, "hedge_c")


def _fence(f):  # 8 studs ao longo de X
    f(-4, -3, 0, 3.5, -0.5, 0.5, "wood_d")
    f(3, 4, 0, 3.5, -0.5, 0.5, "wood_d")
    f(-4, -3, 3.5, 4, -0.5, 0.5, "wood")
    f(3, 4, 3.5, 4, -0.5, 0.5, "wood")
    f(-3, 3, 1, 1.5, -0.5, 0, "wood")
    f(-3, 3, 2.5, 3, -0.5, 0, "wood")


def _bench(f):  # frente em -Z
    f(-3.5, -2.5, 0, 1.5, -1, 1, "iron")
    f(2.5, 3.5, 0, 1.5, -1, 1, "iron")
    f(-3.5, 3.5, 1.5, 2, -1, 1, "wood")
    f(-3.5, 3.5, 2, 4, 0.5, 1, "wood_d")
    f(-3.5, 3.5, 3, 3.5, 0.5, 1, "wood")
    f(-4, -3.5, 1.5, 2.5, -1, 1, "iron")
    f(3.5, 4, 1.5, 2.5, -1, 1, "iron")


def _lantern_banner(f):  # estandarte para +X, face no plano XY
    f(-1, 1, 0, 1, -1, 1, "stone_c")
    f(-0.5, 0.5, 1, 11, -0.5, 0.5, "iron")
    f(-1, 1, 11, 11.5, -1, 1, "iron")
    f(-1, 1, 11.5, 13, -1, 1, "lamp")
    f(-1.5, 1.5, 13, 13.5, -1.5, 1.5, "iron")
    f(-0.5, 0.5, 13.5, 14.5, -0.5, 0.5, "gold")
    f(0.5, 4.5, 9.5, 10, -0.5, 0, "iron")
    f(0.5, 4, 4.5, 9.5, -0.5, 0, "banner")
    f(0.5, 4, 4.5, 5, -0.5, 0, "banner_d")
    f(0.5, 1, 4, 4.5, -0.5, 0, "banner")
    f(3.5, 4, 4, 4.5, -0.5, 0, "banner")
    f(2, 2.5, 4, 4.5, -0.5, 0, "banner")
    for z0, z1 in ((-1, -0.5), (0, 0.5)):   # coroa dourada (3 pontas) nas duas faces
        f(1, 3.5, 6, 7, z0, z1, "gold")
        f(1, 1.5, 7, 8, z0, z1, "gold")
        f(2, 2.5, 7, 8.5, z0, z1, "gold")
        f(3, 3.5, 7, 8, z0, z1, "gold")


def _lamp_post(f):
    f(-1, 1, 0, 0.5, -1, 1, "stone_c")
    f(-0.5, 0.5, 0.5, 7, -0.5, 0.5, "iron")
    f(-1, 1, 7, 7.5, -1, 1, "iron")
    f(-1, 1, 7.5, 9, -1, 1, "lamp")
    f(-1.5, 1.5, 9, 9.5, -1.5, 1.5, "iron")
    f(-0.5, 0.5, 9.5, 10, -0.5, 0.5, "iron")


def _planter(f):  # jardineira 4x2 com flores
    f(-2, 2, 0, 1.5, -1, 1, "wood_d")
    f(-2, 2, 1.5, 2, -1, -0.5, "wood")
    f(-2, 2, 1.5, 2, 0.5, 1, "wood")
    f(-1.5, 1.5, 1.5, 1.5 + 0.5, -0.5, 0.5, "soil")
    for k, (x, c) in enumerate(((-1.5, "fl_r"), (-0.5, "fl_y"), (0.5, "fl_p"), (1, "fl_w"))):
        h = 2.5 + 0.5 * (k % 2)
        f(x, x + 0.5, 2, h, -0.5, 0, "stem")
        f(x - 0.5, x + 1, h, h + 0.5, -0.5, 0.5, c)


def _flowers(f):
    D._flowers(f)


PROTOS = [
    ("hedge", _hedge), ("topiary", _topiary), ("fence", _fence), ("bench", _bench),
    ("lantern_banner", _lantern_banner), ("lamp_post", _lamp_post), ("planter", _planter),
    ("flowers", _flowers), ("bush", D._bush), ("tree", D._tree_a), ("crystal", D._crystal), ("rock", D._rock_b),
]


def build():
    col = bpy.data.collections.get(COL)
    if col is None:
        col = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    tris = {}
    for i, (name, fn) in enumerate(PROTOS):
        org = (PARK[0] + 30 * i, PARK[1], PARK[2])
        ob = D.proto_object(f"SM_PracaDeco_{name}", fn, org, col)
        tris[name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    return tris


def export():
    return TL.export(prefix="MapV3_DecoPraca", manifest="v3_decopraca_manifest.json", collection=COL,
                     folder="DecoPraca", max_tris=60000)
