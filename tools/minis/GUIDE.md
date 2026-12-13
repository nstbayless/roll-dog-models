# Adding miniatures: a guide for humans and LLMs

The cast is built from code. Each figure is a Python function that adds signed-distance primitives (spheres,
capsules, boxes and so on) to a `Scene`. `build.py` meshes the result into a printable STL and a painted PLY,
and renders a preview PNG. Nothing is sculpted by hand, and there are no model files to edit.

Read this file first, then `NOTES.md`, which lists pitfalls we hit and the rule that avoids each one.

When you add a model, also list it under a themed category in `models/original/categories.json` (the viewer's
category menu). Faction models (`lg_`, `sq_`, `rd_`, `ma_`, `pa_`, `ct_`) need no entry: they go to their faction; `fmr_` ones go to "misremembered (faction)" (the fae category, including the fae_ bean sidhe, knights, owl wizard and grenade fairy, is listed under "fae"); `orc_`, `elf_`, `kobold_` and `skel_` go to the orcs, elves, kobolds and skeletons factions; `goblin_` to demihuman.

A new faction model also goes in exactly one section of `models/original/faction_sections.json` (`{"fodder": [...],
"role": [...], "vehicle": [...]}`, each list sorted by name); the viewers order a faction fodder, role, vehicle and
show a model missing from it last, under "unsorted". The rules:
- **fodder**: the basic line troops fielded in numbers: riflemen (`rifleman*`, `rifle`, `soldier`, `trooper`,
  `kneeling`, `aiming`, `sentry`), the basic pike / halberd / spear / glaive / shield line, basic archers
  (`archer`, `crossbow`, `longbow`, `javelin`, `fern_bow`), basic swords (`elf_blade`, `fern_sword`), the faction's
  `risen`, its `wounded` trooper, and mooks (`orc`, `skeleton`, `skeleton_blunderbuss`, `skel_pistol`, `rd_scav`,
  `ct_acolyte`, `ct_zealot`, `ct_prostrate`).
- **role**: everyone on foot or on an animal with a distinct job or rank: leaders, casters, medics, radio, snipers,
  marksmen, scouts, grenadiers, shotgunners, breachers, heavy and rocket weapons, flamers, flyers (jump packs and
  wings), the melee specialists (axe, hammer, chainsaw, butcher, whip, sword_pistol, cursed_blade, martial,
  quarterstaff, psycho), musicians, bearers, porters (`packrat`), hostages, reporters, and `cavalry` (any rider on
  an animal or beast mount is role, never vehicle).
- **vehicle**: wheels, tracks, an engine or a war machine: `apc`, `car`, `jeep`, `tank`, `tanker` (the fuel truck),
  `bike`, every `*_crewed`, `rider` (all ride motorbikes or hover-bikes), `wasteland_bus`, and the fixed guns
  (`emplacement`, `turret`).

## Files

| file | what it holds |
|---|---|
| `scene.py` | `Scene`: the primitive API, paint sampling, `surface()` probes, `scaled()`, `build()` (mesh, decimate, paint) |
| `sdf.py` | numba kernels: part SDFs, smooth union/subtract, clip planes, colour blending. Rarely touched |
| `body.py` | `Figure`: the humanoid rig (torso, head, arms, hands, legs, clothing helpers), `base()`, `scale_joints()` |
| `monsters.py` | `Frame`, `beast_head`, `wing`, `tail`, `quadruped`, `spider`, `eyes` for non-humanoids |
| `materials.py` | material names (metal, gloss, satin, leather, skin, glow, matte, clear), mesh I/O (PLY and `.master`: `read_ply` reads both), preview shading, `save_image` |
| `slim.py` | colour-aware slimming of the display meshes (see Output); `uv run tools/minis/slim.py NAME... \| --stale` converts full PLYs in place |
| `stl.py` | print files on demand: `uv run tools/minis/stl.py NAME [--part figure\|base]` writes a full-resolution STL from the master |
| `lods.py` | the viewer's 8K level (l key), reduced on the spot, colour-aware |
| `characters.py` | the first cast, and the **`CHARACTERS` registry** that every other module is merged into |
| `characters2.py` | `MORE`: fantasy heroes and monsters, plus shared helpers (`legs`, `sword`, `robe`, `cape`, `hood_up`, `grin`, `socket_eye` ...) |
| `squad.py` | `SQUAD`: sci-fi soldiers. IK gun handling (`hold`, `place_hand`, `ik_elbow`), `gun()`, `kit()`, `gear()`, `cross_patch()`; `sq_radio`, `sq_cursed_blade`, `sq_shotgunner` (door kick), `sq_sword_pistol`. `soldier(grounded=)`, `kit(bare=)`, `own_foot`, `toe_foot`; `purity_seal()` lives in specialists.py |
| `legion.py` | `LEGION`: 1880s-1940 soldiers in one uniform, plus the reporter; `lg_psycho` (shell-shocked psychic), `lg_radio`, `lg_axe`, `lg_sniper` (boot on a rock), `lg_ghillie` (prone), `lg_cursed_blade`. Helpers `trench_axe`, `_hold_shaft`, `dress_arms(bare=)`; `lg_shotgunner` (`trench_shotgun`, `muzzle_flash`), `lg_sword_pistol` |
| `folk.py` | `FOLK`: aristocrat, fairy (on a clear flight rod), redcap, demon, peasants, children, kitsune |
| `raiders.py` | `RAIDERS`: post-apocalyptic gang. Scrap-armour helpers (`tyre_pauldron`, `scrap_plate`, `goggles` ...) ; `rd_radio`, `rd_axe`, `rd_sniper`, `rd_ghillie` (prone, `Laid`), `rd_cursed_blade` (sword fused to the bloodstream). Rig helpers `RFigure`, `arm_to`, `Laid`, face helpers `manic_eyes`, `skull_crack`, `veins` |
| `beasts.py` | `BEASTS`: dragon, bear, shoggoth, kraken, dinosaurs, mammoth, giant lizard. Helpers `hit`, `bez`, `limb`, `claw`, `toes`, `jaws_head`, `spines`, `tentacle` |
| `horde.py` | `HORDE`: witch, crowfolk, orcs, goblins, kobolds, fish person, dwarf, eye warlock, ant person. `hold_shaft`, `axe`, head helpers |
| `troupe.py` | `TROUPE`: elves, power knight, businessman, armour statue. `bow_draw` |
| `oddities.py` | `ODDITIES`: mimic, severed hand, flying book, centipede, magic sword, magic rifle, eye tentacle, skyward leg, maw pit, will-o'-wisp, winged eye, cube slime. Helpers `catmull`, `splat` (painted stains), `tooth`, `eyeball`, `glow_trail` |
| `specialists.py` | `SPECIALISTS`: per army a rocket man, gun emplacement and holy mage; flamer + arcanist for Squad and raiders; raider chainsaw skater. Helpers `burst` / `star_burst` (glowing rays), `fire_gout`, `sandbag_wall`, `tripod`, `spade_grips`, `man_the_gun`, `skate`, `chainsaw` |
| `saints.py` | `SAINTS`: nun cleric, friar, chainsaw nun, war angel, human demon, blade rush (anime swordfighter), ninja, shrine maiden, fae knight, feral elf, cyclops. Helpers `wimple`, `open_book`, `feather_wing`, `leaves`, `shuriken` |
| `creatures.py` | `CREATURES`: horse, unicorn, centaur, hydra, shark, koi, cù-sìth, mosquito, beetle, flesh hound, cat. `horse_body(sc, coat, mane, s=, oy=, head=, pose=)` is the shared horse rig (returns saddle/withers/chest/head/neck joints) |
| `variants.py` | `VARIANTS`: rifle, crossbow and bazooka for kobolds, orcs, goblins and elves (`{race}_{weapon}`). `fl_rifle`, `fl_crossbow`, `fl_launcher` (spikes / crystal / fuse options); `race_body` / `race_head`; aims are yawed across the body so front views show the weapon |
| `mounts.py` | `MOUNTS`: lg_cavalry (leather/brass barding, sabre), sq_cavalry (armoured cyber-mount, carbine), rd_cavalry (scrap barding, pipe lance), noble_rider (unarmoured, falcon). `rider(sc, J, ...)` seats a Figure (drop `SEAT`) with stirrup boots; `saddle`, `bridle` (returns bit rings), `reins`, and barding `peytral` / `crinet` / `chanfron` / `crupper` follow horse_body joints (horse shifted by `OY`) |
| `machines.py` | `MACHINES`: sq_turret (automated sentry), rust_turret, tin_can (crab claw, pizza-cutter saw, laser charm, three stubby legs), spider_bot, drill_walker, spike_wheel. All on bases. Helpers: `rust_materials`, `rust_base`, `rust_spots`, `rivet_ring`, `robo_leg`, `claw_arm`, `saw_disc`, `eye_lamp`. They return `_beast_fig({"head": eye})` for the face crops |
| `vehicles.py` | `VEHICLES` (no bases, ground at z=0, everything below cut): `{lg,sq,rd}_{tank,jeep,apc,car,tanker}`, `wasteland_bus`, `catapult`. One parametric builder per type with a per-faction `STYLE` and faction branches; parts `tyre`, `track`, `running_gear` (axles + rails so wheels connect), `fender`, `lamp`, `slit`, `plate`, `spike_row`, `rust_patches`, `spare`, `jerrycan`, `aim()` (yaws guns toward the sheet camera). Builders draw small and `_mk` scales by `SCALE` = 1.7 about the ground (bus 1.3, catapult 1.5) |
| `build.py` | `uv run tools/minis/build.py [names...] [--vox 0.1] [--tris 135000] [--no-render] [--parts all\|base\|figure\|split] [--stl]` |
| `impostors.py` | low-LOD atlases (8 side, 8 three-quarter, top views + base top/bottom) and billboard maths: `uv run tools/minis/impostors.py [names...]`; viewer.py shows them with t |
| `rustbots.py` | creepy rust-apocalypse bots: rb_hollow, rb_skitter, rb_nanny, rb_stalker, rb_husk (doll_face, claw_hand, drone; blood in machines.py) |
| `elementals.py` | frost, water, air, carbon, lithium, porkbrains elementals on a shared skeleton (SKEL, bones, shard, puffs, gyri) |
| `marines.py` | ma_* 1960s camo marines with dark pads and a hard-SF kit (marine, camo, armour, webbing, helmet; mr_rifle, mr_lmg, mr_shotgun, riot_shield). Also ma_psycho (failing psi-dampener helmet, clawing at his temples), ma_axe (screaming tomahawk + machete-axe charge), ma_sniper (seated on a log, long bolt-action), ma_ghillie (prone in jute and jungle sprigs); `ma_cursed_blade` (side lunge, blade fused into the bloodstream; helpers `on_limb`, `cursed_blade`); `ma_sword_pistol` (`sabre`) |
| `cultists.py` | ct_* the cult of the Ninth Eye: oxblood robes, bone masks with a third eye; acolyte, rifle, kneeling, marksman, gunner, censer, priest, bloodletter, bellringer, shield, shotgun, zealot, possessed, turret (gun altar), psycho (mask torn off, third eye split and bleeding light), radio (valve set, ritual-staff antenna), axe (leaping, headsman's + crescent axes), sniper (seated on a boulder), ghillie (prone under oxblood rags), arcanist (reeling back, opening an eye of sickly light); `ct_cursed_blade` (uses marines `cursed_blade`) |
| (misc) | hermit_crab, walking_clam (creatures.py), rd_psycho / rd_butcher (specialists.py), lg_turret / ma_turret (machines.py) |
| `gothic.py` | kasa_obake (one-eyed paper umbrella on one leg), vampire_lady (bustled gown, lace parasol, glass of red), eldritch_cat (three-eyed, two-tailed purple energy cat in a summoning circle); `scarecrow` (haunted, lurching off its empty post, ember eyes, sickle, crow); `jack_lantern` (stick man in a tailcoat, carved pumpkin head lit from inside: cuts probed from the surface with dense glow inserts set just behind them) |
| `fae.py` | `FAE` deep-wood fae, pine/cedar nature misremembering modern war: fae_bean_sidhe, fae_elk_knight, fae_knight (bark-masked, not quite human), fae_owl_wizard (summoning something unclear), antlered fern soldiers fmr_fern_sword/bow/rifle/rocket/bramble. Helpers antlers, frond, pinecone, pinecone_helmet, kit, cedar_sword, longbow, wood_rifle, log_launcher, bramble_spray; `fmr_psycho`, `fmr_radio`, `fmr_axe`, `fmr_sniper`, `fmr_ghillie`, `fmr_cursed_blade`. All fern soldiers wear a full-face bark great helm (`pinecone_helmet`) and get gauze nightgown, cedar plates and bramble via `night_and_wood()` (from `finish()`). Helpers `gauze`, `bramble_twine`, `long_rifle`, `beam_pts` |
| `succubi.py` | `SUCCUBI`: succubus_a (lounging on a broken column), succubus_b (hovering on a flight stand, off-shoulder gown), succubus_c (standing, beckoning, open silk shirt); bat wings with finger-bones |
| `pfp.py` | pfp cam: per-model square portrait thumbnails (format below). `uv run tools/minis/pfp.py NAME...`, `--init NAME... [--aim k=v ...]`, `--sheet NAME... --out F`; viewer.py shows them with p |
| `sheets.py` | contact sheets (cast / faces / hands): `uv run tools/minis/sheets.py [names...] --prefix P --cols N` |

Output goes to `models/original/` (all generated and untracked):

- `<name>.master`: the full-resolution build mesh (~135k triangles) with paint, materials and palette, lossless
  and compressed. It is the print source (`stl.py`) and what `schemes.py` repaints.
- `<name>.ply`: the **slim** display mesh that the viewer, pfp and impostors read. `slim.py` keeps triangles only
  where shape, shading or paint changes fast (faces, eyes, insignia, trim, camo), from about 13k (a plain base) to
  130k (a decal-heavy vehicle); ~60k for a typical figure. It holds a subset of the master's vertices, so its colours are exact. Its `.pal.npz` and `.schemes.npz`
  sidecars belong to it.
- `previews/<name>.webp`: three views plus a face close-up, rendered from the master. Only the whole model gets one.
- No STL. Run `uv run tools/minis/stl.py NAME [--part figure|base]` when printing (or build with `--stl`).

The build runs the model's colour schemes itself (schemes.py, from the master) before slimming, so scheme patterns
keep their triangles too. Re-running `schemes.py NAME` after a palette change repaints from the master and
re-slims. A uv environment without `meshoptimizer` falls back to the old output (a full PLY, no master); `uv run
tools/minis/slim.py --stale` converts those later.

**Base and figure as separate outputs (experimental).** Every row belongs to a part: `"figure"` by default,
`"base"` inside `with sc.part("base"):`. `base()` and functions decorated `@base_part` add base rows.
`--parts split` writes `<name>`, `<name>_base` and `<name>_figure`. The figure alone is cut flat at
`sc.base_top` (3, or the waterline for a sea) and keeps every sizeable piece. **Anything that fills the
whole base area belongs to the base**: water, raised ground, floor plates, flagstone joints, scorch marks.

**Nothing extends below the base.** `base()` sets `sc.floor`, the base underside, and `sc.clip_z`. Every build
intersects the scene with the half-space above it (one extra row added in `Scene.table`). Vehicles have no
base; rusty robots do.

## Web viewer and GitHub Pages

`uv run tools/minis/web.py [names...]` exports the browser viewer into `site/` (gitignored); its sources are
`tools/minis/web/`. It needs VTK and the built model outputs, so run it on dandy or spekkio. With names, only those
models are redone. Never commit `site/` to `main`: `tools/minis/publish_pages.sh dandy:/tmp/minis-web/site` (or a local
folder) copies it into a throwaway repository and force-pushes it as the single commit of the `gh-pages` branch, which
GitHub Pages serves as a plain static site (no Actions). Pages serves at most 1 GB, so keep the site under ~900 MB.

## pfp cam (portrait thumbnails)

Every model can have a square thumbnail for a game HUD: its face, or whatever says what it is. The camera and
lights live in **`models/original/pfp/<name>.json`** (tracked, one small file per model, so parallel work never
conflicts). Coordinates are the PLY's own frame: mm, Z up, the model facing -Y. No resolution is stored.

```json
{
  "camera": {"position": [x, y, z], "focal_point": [x, y, z], "view_up": [0, 0, 1],
             "projection": "perspective", "view_angle": 30},
  "light": {"position": [x, y, z], "color": "#fff2de", "intensity": 1.6},
  "ambient": {"color": "#c6d0e4", "intensity": 1.4},
  "background": "#454b58",
  "background_top": "#68707f",
  "scheme": "name",
  "shadows": 0.65,
  "aim": {"at": [x, y, z], "fwd": [x, y, z], "size": 7.0, "yaw": 30, "elev": -4, "...": "..."},
  "auto": "figure"
}
```

- `camera`: `projection` is `"perspective"` with `view_angle` (vertical, degrees), or `"parallel"` with
  `parallel_scale` (half the frame height, mm).
- `light`: the one point light (positional, no falloff). It casts shadows (self-shadowing and onto the base):
  VTK's shadow-map pass only takes positional lights as spots under 90 degrees, so the renderer makes it a spot
  aimed at the focal point with a cone just wide enough for everything in the frame (`pfp.cone_for`) and no cone
  falloff, which lights exactly as the point light. `ambient`: multiplies each material's own ambient term and
  the paint colour; glow parts keep their own. It fills the shadows, together with the part of the key a shadow
  leaves (`pfp.SHADOW_STRENGTH` 0.65: a shadow removes 65 % of the key). Nothing else lights the model.
- `shadows` (optional): `false` for none, or a number 0..1, this model's shadow strength (default 0.65).
- `background` (optional; a vertical gradient with the optional `background_top`); `scheme` (optional: a named
  colour scheme, default the original paint); `note` (optional, free text).
- `aim` (optional) holds the framing parameters the camera and light were made from (see `pfp.frame()`): the
  face point `at`, the direction it looks `fwd`, the frame height `size` in mm, and `yaw`, `elev`, `drop`,
  `roll`, `view_angle`, `key_yaw`, `key_elev`, `key`, `key_intensity`, `ambient`, `ambient_intensity`, `bg`,
  `bg_top`. The renderer ignores it; `--init NAME --aim yaw=45` re-derives the camera from it. `auto` marks a
  JSON nobody has curated yet (it names the face finder used).

Tools:

- `uv run tools/minis/pfp.py --init NAME...` writes a starting JSON. It constructs the model's scene without
  meshing, with opt-in hooks on `Figure.head` and `monsters.eyes` that record the head (or eyes) rows, so it
  knows the head centre, size and facing after any scaling or posing. Otherwise it uses the returned `J["head"]`,
  then the top front of the mesh. Existing files are skipped unless `--force` (start again) or `--aim` is given.
- `--init NAME --aim k=v ...` adjusts from the stored `aim`, for example
  `--aim at=0,-12,22 size=13 yaw=32 elev=-5 key_intensity=2`. NAME can be a glob (`'pa_*'`).
- `uv run tools/minis/pfp.py NAME... [--size 32]` renders `models/original/previews/pfp/<name>.png`
  (generated and ignored). Renders are supersampled and box-filtered down to the size.
- `--sheet NAME... --out sheet.png`: a contact sheet, each 32 px thumbnail shown 4x with nearest-neighbour,
  plus the 128 px one beside it.
- viewer.py: **p** toggles pfp cam (square viewport, exactly these lights); **x** shows the 32 px thumbnail.

Read NOTES.md "pfp cam" before curating.

## Conventions

- **Units are mm. Z is up.** The top of the base is at `z = 3`. The base is 21 mm across and 1.6 mm thick
  (`base(radius=10.5)`). Large creatures use a bigger radius.
- **The figure faces -Y.** Its **right** side is **-X** (`R`, with `sgn(R) = -1`); its left is +X (`L`).
- A standard human is about 28 mm tall. The head centre is `J["head"]`, at about z 27.6. Other joints: shoulders
  at z 23.9, chest at 22.2, pelvis at 16.9, hips at 16.3.
- `f.t(x, y, z)` gives torso-space points. It applies the figure's forward lean and its `drop` (crouch), so use
  it for anything worn on the body. `f.hp(x, y, z)` gives head-space points relative to the head centre,
  including head turn and tilt. Use it for hats, hair, faces and helmets.
- **Joints** live in `f.J`. Keys: `head neck chest pelvis`, `shoulderR/L hipR/L`, and after posing
  `elbowR/L wristR/L kneeR/L ankleR/L`. After `arm(..., "grip")` you also get `gripR/L`, the centre of the
  closed fist, and `gripaxis` (the axis through the fist). **Put held props through `J["gripR"]`.**
- Colours are hex strings. A material attaches to a colour with `sc.material("metal", COLOUR, ...)`, or to
  one part with `mat="glow"`.

## The primitive API (`Scene`)

Every primitive takes `colour`, `k` (smooth-union radius; small values like 0.02-0.1 keep edges crisp) and
`sharp` (paint edge sharpness). The optional keyword arguments are:

- `op="s"`: subtract instead of add (carve sockets, mouths, hollows). `colour=None` for cutters.
- `shell=t`: hollow the part to a skin of thickness `t` (hoods, plates, robes, capes).
- `clip=(n, p)` and `clip2=(n, p)`: cut the part with the plane through `p`. **`n` points at the side that is
  REMOVED.** Never pass a zero vector.
- `noise=(amp, freq, mode)`: surface noise. Mode 0 is lumpy, 1 is lengthwise grain (wood or fur), 2 is rings
  (wraps only).
- `mat="glow"`: a per-part material.

| call | notes |
|---|---|
| `sphere(c, r)` / `ellipsoid(c, (rx,ry,rz), axes=(u,v))` | `axes` rotates the ellipsoid |
| `capsule(a, b, ra, rb=None)` | tapered capsule: limbs, straps, shafts, rays |
| `chain(pts, radii)` | a run of capsules: tails, hair locks, cables |
| `box(c, half, round_, colour, axes=(x_axis, y_axis))` | rounded box; `half` holds the half-extents along those axes |
| `cylinder(c, axis, r, half_h, round_)` | discs, lenses, canisters, the fairy's flight rod |
| `torus(c, normal, Ru, r, Rv=None, u=None)` | rings, collars, rims (Ru/Rv set an elliptical ring) |
| `cone(cx, cy, z0, z1, r0, r1, folds, famp, expo, ...)` | vertical skirts, robes, coats (with `shell`) |
| `brim(c, R, thick, droop, wave)` | hat brims |
| `octa(c, size)` | gems, crystals |
| `point(p, colour)` | one hand-placed paint point (pupils, buttons, lamp glints) |

Helpers:

- `sc.surface(p, dir)` sends a ray from `p` and returns the first point where it hits what has been built so
  far. Use it to sit badges, pockets and patches exactly on cloth or armour whose depth you don't know.
- `with sc.dense(2):` adds mesh density for faces and hands only. Keep it under about 15% of the figure.
- `with sc.detail(0.1):` adds finer paint sampling for thin painted details.
- `with sc.scaled(s, pivot):` scales everything added inside it (goblins 0.6, children 0.6, ogres 1.3). Probes
  inside the block see unscaled parts. Call `scale_joints(f, s, pivot)` afterwards, because `f.J` is not
  scaled automatically. Blocks can be nested; children's big heads use an inner `scaled` about the neck.

## The humanoid rig (`Figure`)

```python
f = Figure(sc, SKIN, build="avg"|"slim"|"muscular"|"heavy", female=False, elf=False,
           lean=0.0, head_turn=0.0, head_tilt=0.0, nose=1.0, drop=0.0)
```

Call its methods in this order, because later parts are placed on earlier ones:

1. **Legs:** `f.leg(side, knee, ankle, foot=dir)`, or `legs(f, IDLE|WIDE|STRIDE)` from `characters2`.
   Feet are planted on the base. For fliers and kicks pass `grounded=False` and add a foot at `J["ankle"]`
   yourself, or it floats off.
2. **Lower clothing:** `f.trousers(c)`, `f.boots(c, height)`.
3. **Torso:** `f.torso(colour=..., chest=...)`. Pass the shirt colour so skin never shows through. Use
   `chest=False` under armour.
4. **Upper clothing:** `f.shirt(c)`, `f.belt(z, c, buckle)`, `robe(...)` and so on.
5. **Arms:** `f.arm(side, elbow, wrist, style, palm=, fwd=)`, where `style` is fist, grip, open or relaxed.
   Follow with `f.sleeve(side, c, ...)`. Shortcuts in `characters2` include `arm_down`, `arm_staff`,
   `arm_guard` and `arm_shield`. For guns use `squad.hold()`, which solves both arms by IK from the gun's
   position.
6. **Props** through `f.J["gripR"]`: `sword(...)`, `shaft(...)`, `squad.gun(...)`, `legion.rifle(...)` and
   others.
7. **Head:** `f.head()`, `f.brows(c)`, `f.hair(style, c)` (short, long, ponytail, braid, bun, topknot),
   `f.beard(style, c)`, then hats or helmets placed with `f.hp(...)`.

`f` is returned from the character function so `build.py` can frame the face close-up.

## Recipe: add a figure

1. Pick the module by theme, or create a new one (copy the imports from the top of `folk.py`).
2. Write a function `def my_figure(sc):` and give it a palette of named hex constants at the top. Look at
   `farmer` in `folk.py`: it is short and shows a complete figure.
3. Register it in that module's dict, for example `FOLK = {..., "my_figure": my_figure}`. A new module needs
   `from mymodule import MYDICT` and `CHARACTERS.update(MYDICT)` at the bottom of `characters.py`.
4. Build it:
   `uv run tools/minis/build.py my_figure`. A figure takes about 20-40 s at the default `--vox 0.1`; use
   `--vox 0.2` for quick drafts.
5. **Read the build output.** A line `WARNING: dropped a floating piece of N verts at [bbox]` means that
   part of your figure does not touch the rest and has been deleted. Look up which part sits in that box,
   then extend it until it overlaps the body by a real amount, about 0.1 mm or more. A smooth `k` does not
   bridge a gap. Sealed air pockets inside the body are dropped silently and need no fix.
6. Look at `models/original/previews/my_figure.webp`. Check every armed figure from the side too, because a
   gun pointing at the camera disappears in the front view.
7. Regenerate the contact sheets if the change touched shared code (`body.py`, `scene.py`). Any change there
   affects every figure.

## Design rules for this project

- **Original designs only.** Draw on a genre ("1920s trench soldier", "fox spirit"), never a specific
  copyrighted character or IP-specific monster.
- Serious and realistic in style. A diverse cast happens naturally; there is no quota.
- Female anatomy is modest: one soft blended form, which is already in `torso()`. Don't add more.
- Armed groups should carry an assortment of weapons and gear, not identical loadouts. Squads share one
  uniform.
- Miniature thickness is heroic: props are about 1.5x true scale, so they print and read.
- Anything that floats or flies stands on the clear acrylic rod: `flight_stand(sc, top)` from `body.py`, where `top`
  is a point inside the body. Use it freely; the user likes it (will-o'-wisp, winged eye, fairy).

## Machine etiquette

Builds and renders are CPU- and memory-heavy, and the user's own machine has only 6 GB of RAM. **Run nothing
heavy locally: no builds, renders or image processing.** Work on the hosts `dandy` (16 cores) or `spekkio`
(8 cores) over ssh, each job in its own directory under `/tmp` (`/tmp/minis-<task>`, never in the home folder), and delete
that directory when the job is done. Rsync `tools viewer.py pyproject.toml
uv.lock models/original/categories.json` there (the uv.lock brings meshoptimizer, which the build needs for masters
and slim meshes), run `uv run tools/minis/build.py NAME --parts split` and
`uv run tools/minis/schemes.py NAME --render` (at most 2-3 jobs at once), and rsync the model files
(`NAME*.master NAME*.ply NAME*.pal.npz NAME*.schemes.npz`) and previews (`previews/NAME*.webp`) back. Locally, only edit code and look at the finished preview images.
