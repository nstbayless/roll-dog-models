"""Pirates, the rest of the crew (pirates_crew.py): each pirate has its own three schemes (MODEL_SCHEMES). Every
scheme gives the pirate another skin tone and hair (a mixed crew, so any of them could be from anywhere: pale and
freckled to very dark), plus other plausible slop-chest dyes: faded wool, oatmeal and tarred canvas, madder,
indigo, ochre, bottle green. Names are internal only. No glows, no gold.

MEMBERS lists the names explicitly. palettes/pirates.py also matches them (prefix "pirate_" and the "pirates"
category), but schemes.py gathers a model's MODEL_SCHEMES from every matching module by name, and pirates.py holds
none for these, so only the schemes here apply.
"""
from scene import shade
from palettes.adventurers import own
from pirates_crew import MK, PS, SW, BR, YG, GN, SG, BS, QM, NU

MEMBERS = dict(names=("pirate_musket", "pirate_pistol", "pirate_sword", "pirate_brute", "pirate_youngun",
                      "pirate_gunner", "pirate_surgeon", "pirate_boatswain", "pirate_quartermaster", "nurse"))

# the shade factors the model code applies to its cloth colours (patches, edges, folds, cuffs, hat bands)
_KS = (0.62, 0.7, 0.72, 0.75, 0.8, 0.85, 0.88, 0.9, 0.92, 0.93, 0.95, 1.25, 1.3)


def _fam(h):
    """A paint and the shades the code derives from it: the original first (it is the shift's reference)."""
    out = [h]
    for k in _KS:
        s = shade(h, k)
        if s not in out:
            out.append(s)
    return " ".join(out)


def _skin(h):
    """Skin, the lips (the Figure's default shade 0.78) and the mouth-line points (the lips at 0.55)."""
    lip = shade(h, 0.78)
    return " ".join((h, lip, shade(lip, 0.55)))


def scheme(C, name, **new):
    """own() from the model's palette dict: SKIN shifts skin, lips and mouth; other keys shift a paint and its
    shades. Keys sharing one original hex (HAIR and BEARD) are merged, the last given winning."""
    spec = {}
    for k, v in new.items():
        key = _skin(C[k]) if k == "SKIN" else _fam(C[k])
        spec[key] = v
    return own(name, spec)


MODEL_SCHEMES = {
    "pirate_musket": [
        # a Bengali lascar: brown skin, black hair; olive waistcoat, madder head-cloth, oatmeal slops
        scheme(MK, "lascar", SKIN="#8a5a3a", HAIR="#141010", BEARD="#181412", VEST="#5a5a34", WRAP="#7a2e26",
               SLOPS="#b2a684", KERCHIEF="#2e3a50"),
        # a Zeeland sailor: pale, ruddy, sandy beard; navy waistcoat, red head-cloth, tarred slops
        scheme(MK, "zeeland", SKIN="#e0b49a", HAIR="#9a7040", BEARD="#9a6a3a", VEST="#2e3a50", WRAP="#8a3a2a",
               SLOPS="#3a3632", HORN="#a8946a"),
        # a creole of the islands: light brown, dark brown beard; bottle green, ochre head-cloth, sky slops
        scheme(MK, "island creole", SKIN="#b07a52", HAIR="#2a1e16", BEARD="#3a2a1e", VEST="#34483a",
               WRAP="#b08a3a", SLOPS="#7a8a96", KERCHIEF="#7a2e26"),
    ],
    "pirate_pistol": [
        # dark brown skin, black braid; russet waistcoat, grey slops, ochre sash
        scheme(PS, "russet", SKIN="#5a3626", HAIR="#161210", EYE="#1c120c", VEST="#7a3e26", SLOPS="#5e5e58",
               SASH="#a8823a"),
        # olive skin, dark brown braid; indigo waistcoat, oatmeal slops, green sash, crimson ribbon
        scheme(PS, "indigo", SKIN="#c09068", HAIR="#3a2618", EYE="#2a1a10", VEST="#2e3a5a", SLOPS="#b0a484",
               SASH="#4e5e3a", RIBBON="#8a2030"),
        # light East Asian skin, black braid; dull red waistcoat, black slops, blue sash, a brown hat
        scheme(PS, "black slops", SKIN="#dcb48e", HAIR="#121010", EYE="#1a120c", VEST="#7a2a2a", SLOPS="#262422",
               SASH="#34506a", HAT="#4a3a2a"),
    ],
    "pirate_sword": [
        # deep brown skin; a rust jacket over grey breeches, a blue sash
        scheme(SW, "rust", SKIN="#4a2c1e", JACKET="#6a3428", CUFF="#4a2420", TROUSERS="#6a6a62", SASH="#34465a"),
        # pale skin, auburn hair; a grey-green jacket, navy breeches, a red sash
        scheme(SW, "grey green", SKIN="#e8c4a6", HAIR="#6a3a20", BEARD="#7a4426", JACKET="#4a5646",
               CUFF="#363e34", TROUSERS="#2e3648", SASH="#7a2e26"),
        # medium brown skin; a black jacket, ochre breeches, a madder sash
        scheme(SW, "black", SKIN="#a0704c", JACKET="#2a2826", CUFF="#1c1a1a", TROUSERS="#a8843e", SASH="#7a3026"),
    ],
    "pirate_brute": [
        # pale, sunburnt, a red beard; brown wool waistcoat, grey slops, red sash
        scheme(BR, "red beard", SKIN="#e2b49a", BEARD="#8a4a26", EYE="#3a5068", VEST="#5a4434",
               SLOPS="#6e6c64", SASH="#7a2e26", SCAR="#c48a76"),
        # olive skin, a black beard going grey; navy waistcoat, oatmeal slops, green sash
        scheme(BR, "navy", SKIN="#a87a54", BEARD="#4a4440", VEST="#28324a", SLOPS="#b4a888", SASH="#4a5a36",
               SCAR="#8a5c40"),
        # very dark skin, a grizzled grey beard; oxblood waistcoat, tarred slops, indigo sash
        scheme(BR, "grizzled", SKIN="#2e1c14", BEARD="#6e6a64", VEST="#5a2226", SLOPS="#3c3834",
               SASH="#2e3a5a", SCAR="#4a3024"),
    ],
    "pirate_youngun": [
        # pale and freckle-faced, ginger hair; blue-grey slops, a blue hat band
        scheme(YG, "ginger", SKIN="#f0caa8", HAIR="#9a4a22", EYE="#3d5a4a", SLOPS="#5a6878", HATBAND="#2e3a5a"),
        # very dark skin, black hair; rust slops, oatmeal shirt
        scheme(YG, "rust slops", SKIN="#3a2418", HAIR="#121010", SLOPS="#7a3a26", SHIRT="#a8a088",
               HATBAND="#4a5a36"),
        # light tan skin, dark brown hair; black slops, a darker, older hat
        scheme(YG, "black slops", SKIN="#d0a07a", HAIR="#3a2618", SLOPS="#2a2826", HAT="#a88c58",
               CASE="#5e4630"),
    ],
    "pirate_gunner": [
        # very dark skin; rust waistcoat, green sash, red band
        scheme(GN, "rust", SKIN="#3e2619", VEST="#6a3424", SASH="#4a5a36", BAND="#7a2e26", SLOPS="#4a4640"),
        # pale skin, dark brown hair; navy waistcoat, ochre sash, a grey band
        scheme(GN, "navy", SKIN="#e6c2a6", HAIR="#4a3020", EYE="#3a4a5a", VEST="#28324a", SASH="#a8823a",
               BAND="#6a6660", SLOPS="#8a826c"),
        # light olive skin; a grey waistcoat, a madder sash, a green band, tarred slops
        scheme(GN, "grey", SKIN="#c49870", VEST="#58585a", SASH="#7a2a24", BAND="#3a5a3a", SLOPS="#34302c"),
    ],
    "pirate_surgeon": [
        # very dark skin, white fringe and beard; a black apron, a navy shirt
        scheme(SG, "black apron", SKIN="#4a2c20", HAIR="#c8c2b6", BEARD="#bdb6aa", APRON="#2a2420",
               SHIRT="#5a6070", SLOPS="#4a4236"),
        # ruddy pale skin, sandy-grey hair; an oatmeal shirt, a tan apron, brown slops
        scheme(SG, "tan apron", SKIN="#e2b49a", HAIR="#a89a80", BEARD="#9a8c74", EYE="#4a6272", APRON="#7a5a3a",
               SHIRT="#c8bca0", SLOPS="#4e3e2e"),
        # East Asian skin, iron-grey hair; a faded blue shirt, an oxblood apron
        scheme(SG, "blue shirt", SKIN="#d2a47c", HAIR="#5a5650", BEARD="#4e4a44", APRON="#4a2a24",
               SHIRT="#6e7e8a", SLOPS="#2e2c2a"),
    ],
    "nurse": [
        # dark skin, black hair; bottle green waistcoat, a near-black apron
        scheme(NU, "bottle green", SKIN="#4e3022", HAIR="#141010", VEST="#2e4436", APRON="#3e2e22",
               KERCHIEF="#a8823a"),
        # very pale skin, fair hair going grey; navy waistcoat, a red kerchief, a tan apron
        scheme(NU, "navy", SKIN="#f0d0bc", HAIR="#a89070", EYE="#4a6272", VEST="#2a3450", APRON="#8a6a46",
               KERCHIEF="#8a2e26"),
        # medium brown skin, black hair; mustard waistcoat, a dark slate kerchief
        scheme(NU, "mustard", SKIN="#8e5e3e", HAIR="#1a1412", VEST="#8a6a2a", KERCHIEF="#3a4450",
               SLOPS="#2e2a26"),
    ],
    "pirate_boatswain": [
        # deep brown skin, grey hair; bottle green jacket, navy cap
        scheme(BS, "green", SKIN="#4a2c1e", CHEEK="#5e3426", EYE="#1e140e", JACKET="#2e4a3a", CAP="#28324a",
               KERCHIEF="#7a2e26"),
        # medium brown skin, white hair; rust jacket, grey cap, oatmeal slops
        scheme(BS, "rust", SKIN="#9a6a48", CHEEK="#a86850", EYE="#24160c", HAIR="#d8d4cc", JACKET="#6a3426",
               CAP="#5a5a58", SLOPS="#9a9078"),
        # light olive skin, iron grey hair; black jacket, mustard cap, blue kerchief
        scheme(BS, "black", SKIN="#c8a07a", CHEEK="#c88a6a", EYE="#2a1a10", HAIR="#7a7670", JACKET="#262626",
               CAP="#9a7a2e", KERCHIEF="#3a4a6a"),
    ],
    "pirate_quartermaster": [
        # very dark skin, grey beard; navy coat, a bleached turban, a red sash
        scheme(QM, "navy", SKIN="#3a2418", BEARD="#a09a92", COAT="#28324a", CUFF="#1c2232", TURBAN="#c8c0a8",
               SASH="#7a2e26"),
        # pale skin, iron grey beard; bottle green coat, indigo turban, ochre sash
        scheme(QM, "green", SKIN="#e8c8b0", EYE="#3a4a5a", BEARD="#6e6a66", COAT="#2e4434", CUFF="#1e2c22",
               TURBAN="#2e3a5a", SASH="#a8823a"),
        # light brown skin, dark grey beard; black coat, saffron turban, red sash
        scheme(QM, "black", SKIN="#b8865c", BEARD="#4e4a46", COAT="#262422", CUFF="#3a2a24", TURBAN="#b8862e",
               SASH="#8a2a24"),
    ],
}
