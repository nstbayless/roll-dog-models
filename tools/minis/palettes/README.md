# Colour schemes: authoring guide

Every model gets named colour schemes: the same mesh in other paint. A scheme is defined in a palette module here
(one per army or category) and, for layout changes, in the model's own code. `schemes.py` turns the definitions into
`models/original/<name>[_base|_figure].schemes.npz` (generated and gitignored). These hold per-vertex RGB and material
for each scheme. The viewer (`c`) and the strips (`previews/<name>_variants.webp`) read them.

How a scheme is made:
1. The model's code runs again without meshing, with `sc.scheme` set to the scheme's name.
2. The scheme's rules recolour every paint point. A paint point knows its original hex, its material, whether it is
   on the base or the figure, its part tag and its position.
3. The points are blended onto the existing PLY's vertices exactly as the build blends them: the same nearest point,
   soft edges and materials.

Nothing is remeshed, and no STL changes.

## Commands (run on spekkio or dandy, never the laptop)

    uv run tools/minis/schemes.py sq_ --render          # npz + strips for every sq_ model (prefixes end in _)
    uv run tools/minis/schemes.py barbarian --render    # one model
    uv run tools/minis/schemes.py lizardfolk --tags     # the part tags on a model's paint, with shares and hexes
    uv run tools/minis/schemes.py lizardfolk --list     # its paints: hex, material, share, base/figure, hue, light

To spread a batch over cores, run `xargs -P 3` over model names, one `schemes.py <name> --render` each. That takes
about 3 s per model of throughput on spekkio, or 3-10 s each in isolation (models with layout branches are re-run
once per scheme). The PLY must exist. If the run prints "N% of verts differ from the PLY: rebuild it", the model's
code has changed since its build: rebuild it first.

## Palette module

    from schemes import (Scheme, hue, hexes, mats, base, figure, lum, sat, val, tag, holy, ANY,
                         hsv, to, ramp, exact, keep,
                         stripes, halves, quarters, camo, hem, chevron, checks, darker)
    MEMBERS = dict(prefixes=("pa_",), names=(), categories=(), modules=(), exclude=())
    SCHEMES = [Scheme("glacier", rule, rule, ...), Scheme("oathsworn", ...), Scheme("blight", ...)]
    OVERRIDES = {"pa_cavalry": {"glacier": [rule, ...]}}   # per model, run last, beat exact() and keep()
    MODEL_SCHEMES = {"hermit_crab": [Scheme("tide pool", ...), ...]}  # a model's OWN named schemes: they
                                           # replace the shared SCHEMES for it (use for non-army categories)

Matchers (combine with `&`, `|`, `~`):

| matcher | matches |
|---|---|
| `hexes(...)` | the ORIGINAL hex |
| `mats(...)` | the current material |
| `hue(lo, hi, smin, smax, vmin, vmax)`, `sat()`, `val()`, `lum()` | the CURRENT colour (after earlier rules) |
| `base` / `figure` | where the paint point is |
| `tag("shield")` | paint from a tagged part (see below) |
| `holy` | holy-magic paint (see the holy rule) |

The changes are `hsv`, `to`, `ramp`, `exact` (final) and `keep` (freeze). See the docstring of `schemes.py`. Rules run
in order on each paint. Matchers that test colour see the colour left by the rules before them, so put patterns and
tag rules whose matcher tests colour FIRST, while the paint still has its original colour.

## 1. Part tags

Every paint sample records two kinds of tag:
- **Automatically**, the model-code functions on the call stack, outermost first:
  `pa_rifleman/finish/pauldron/key_sigil`, `barbarian/arm/hand`, `paladin/kite_shield`.
- **Explicitly**, after a `|`, anything inside `with sc.tag("name"):` (nestable). For example,
  `paladin/ribbon|tabard`.

`tag(...)` matches a paint point in three ways:
- A plain word matches any tag component that contains it: `tag("shield")` matches `kite_shield` and `shield`.
- A glob matches whole components: `tag("arm*")`.
- A pattern with a `/` is matched against the whole path: `tag("*/hand/*")`.

Most models are already tagged by their function names. Run `--tags` to see them. When two parts share a hex but must
take different colours, wrap one of them in `with sc.tag("...")` in the model's code. Tagging never changes the mesh or
the build's colours (verified: rebuilt PLYs are bit-identical). Examples from the pilot:
- the ant's shield: `horde.py ant_person`;
- blade_rush's hair and sash: `saints.py`;
- the skeleton druid's leaves and moss: `skelarmy.py skel_druid`;
- the paladin's tabard and cross: `characters2.py`.

Do not tag a whole model with a "holy..." function name. A component starting with `holy` (other than the model's own
function) marks the paint as holy.

## 2. Patterns

A pattern is a rule that lays a colour pattern over the paint it matches, chosen per paint point from its position.
- **Colours.** Each pattern colour is a `"#hex"`, `None` (the paint's own final colour, after every rule) or a
  function of the final paint, such as `darker(0.6)`.
- **Order.** Patterns are applied after all the rules, in rule order, so a later pattern lies over an earlier one.
- **Common arguments.** `frame="part"` (default) measures positions within the bounds of everything the rule matched.
  `frame="model"` measures in model mm: the figure faces -Y, its right hand is at -X, z is up and the base top is near
  z=3. `per="tag"` gives each distinct tag its own bounds. `per="side"` splits left and right (x<0 / x>=0), for
  paired pauldrons and greaves. `sharp=0.97` gives crisp edges. `mat=` sets the material.

| pattern | what it does |
|---|---|
| `stripes(m, [c0, c1, ...], width=1.0, axis="z", count=None, offset=0)` | bands across axis (a vector or "x"/"y"/"z"), cycling through the colours; `count` bands over the part instead of `width` mm |
| `halves(m, [a, b], axis="x", at=0.5)` | per pale (x: left/right) or per fess (z: top/bottom) |
| `quarters(m, [a, b] or [a, b, c, d], axes=("x", "z"))` | quartered: a/b alternate, or four colours in reading order as seen from the front |
| `checks(m, colours, size=1.0, axes=("x", "z"))` | a chequer |
| `camo(m, colours, scale=2.5, seed=0, weights=None)` | smooth seeded blotches, cut by share (model space, so they run across parts) |
| `hem(m, colour, width=0.8, edge="low", axis="z")` | a band at the low or high edge of the part: hem, cuff, rim, trim |
| `chevron(m, colour or (bg, band), width, at, slope, point="down"/"up", count, gap, axis="z", across="x")` | chevron bands, centred across the part |

Pilot examples:
- the arm tattoos: `stripes` in `adventurers.py`, under barbarian;
- the quartered tabard with a gold hem: `quarters` and `hem` in `adventurers.py`, under paladin;
- the lizard banding and mottle: `stripes` and `camo` in `demihuman.py`, under lizardfolk;
- the snow camouflage: `camo` in `squad.py`, under sq_trooper;
- the rank chevrons on each pauldron: `chevron(..., per="side")` in `powerarmour.py`, oathsworn.

Each vertex gets one colour, so a pattern can be no sharper than the mesh. The paint points are about 0.3 mm apart and
the vertices about 0.2 mm. Bands narrower than about 0.4 mm look ragged. For crisp small patterns, wrap the part in
`with sc.scheme_detail(0.1):` in the model code. That gives finer paint sampling only while a scheme is painted, so the
build is unchanged. The PA pauldrons use it.

## 3. Layout branches (model code)

Model code may test `sc.scheme` and lay paint out differently: other colours on some parts, other materials,
hand-placed points, or `sc.daub(polyline, direction, colour, width)`. `daub` is a paint-only stroke laid on the
surface, for warpaint, tattoos and sigils. Examples:
- `characters.py barbarian`: woad warpaint in "winter";
- `characters2.py paladin`: a gilt cross in "royal", over the quartered tabard.

The GEOMETRY MUST NOT CHANGE. schemes.py asserts that every scheme's part table equals the build's, and fails the
model otherwise. Watch out: a colour with a default texture (`sc.texture`) adds surface noise to the rows, so swapping
such a colour inside a branch changes geometry. Paint applied in a branch still goes through the scheme's rules. Tag it
(`with sc.tag("warpaint")`) and pin its colour in OVERRIDES, as barbarian does, if a broad rule would catch it. Reading
`sc.scheme` (or using `scheme_detail`) makes schemes.py re-run the model per scheme. That takes a few seconds more.

## Holy magic is always gold

Holy magic keeps its gold in every scheme. A paint point is holy if it is any of:
- a holy glow (`specialists.HOLY` / `HOLY_LT`, `#ffd36b` / `#fff1b8`, with material glow; muzzle flashes that borrow
  the hex are excluded);
- painted inside `with sc.tag("holy"):`;
- made in a model-code function whose name starts with `holy` (such as `holy_gout`).

Every scheme rule skips holy paint, broad rules and `exact()` included. Only a model's OVERRIDES can change it, and
schemes.py prints a WARNING when one does. When a new holy effect uses another colour, tag it `holy` in the model code
rather than relying on rules to avoid it. Plain gold trim, jewellery and gilt armour are not magic and may change.

## Committed data

The definitions (these modules and the model code) are the source. The old per-model JSON maps in
`models/original/schemes/` are legacy. They cannot express tags, patterns or branches, and the viewer uses them only
where a model has no current `.schemes.npz`. `schemes.py --json` still writes them. Once phase B has regenerated every
model, they can be deleted.

## Original designs only

Scheme names and designs must be original. Do not use the names or liveries of other franchises.
