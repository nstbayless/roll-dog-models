# Adding miniatures: a guide for humans and LLMs

The cast is built from code. Each figure is a Python function that adds signed-distance primitives (spheres,
capsules, boxes and so on) to a `Scene`. `build.py` meshes the result into a printable STL and a painted PLY,
and renders a preview PNG. Nothing is sculpted by hand, and there are no model files to edit.

Read this file first, then `NOTES.md`, which lists pitfalls we hit and the rule that avoids each one.

When you add a model, also list it under a themed category in `models/original/categories.json` (the viewer's
category menu). Army models (`lg_`, `sq_`, `rd_`, `mr_`, `ct_`) need no entry: they go to their army; `fae_` ones go to "misremembered (army)" unless listed (the other fae, faeries etc., are listed under "fae"); `orc_`, `elf_` and `kobold_` go to the orcs, elves and kobolds armies; `goblin_` to demihuman.

## Files

| file | what it holds |
|---|---|
| `scene.py` | `Scene`: the primitive API, paint sampling, `surface()` probes, `scaled()`, `build()` (mesh, decimate, paint) |
| `sdf.py` | numba kernels: part SDFs, smooth union/subtract, clip planes, colour blending. Rarely touched |
| `body.py` | `Figure`: the humanoid rig (torso, head, arms, hands, legs, clothing helpers), `base()`, `scale_joints()` |
| `monsters.py` | `Frame`, `beast_head`, `wing`, `tail`, `quadruped`, `spider`, `eyes` for non-humanoids |
| `materials.py` | material names (metal, gloss, satin, leather, skin, glow, matte, clear), PLY I/O, preview shading |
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
| `build.py` | `uv run tools/minis/build.py [names...] [--vox 0.1] [--tris 135000] [--no-render] [--parts all\|base\|figure\|split]` |
| `impostors.py` | low-LOD atlases (8 side, 8 three-quarter, top views + base top/bottom) and billboard maths: `uv run tools/minis/impostors.py [names...]`; viewer.py shows them with t |
| `rustbots.py` | creepy rust-apocalypse bots: rb_hollow, rb_skitter, rb_nanny, rb_stalker, rb_husk (doll_face, claw_hand, drone; blood in machines.py) |
| `elementals.py` | frost, water, air, carbon, lithium, porkbrains elementals on a shared skeleton (SKEL, bones, shard, puffs, gyri) |
| `marines.py` | mr_* 1960s camo marines with dark pads and a hard-SF kit (marine, camo, armour, webbing, helmet; mr_rifle, mr_lmg, mr_shotgun, riot_shield). Also mr_psycho (failing psi-dampener helmet, clawing at his temples), mr_axe (screaming tomahawk + machete-axe charge), mr_sniper (seated on a log, long bolt-action), mr_ghillie (prone in jute and jungle sprigs); `mr_cursed_blade` (side lunge, blade fused into the bloodstream; helpers `on_limb`, `cursed_blade`); `mr_sword_pistol` (`sabre`) |
| `cultists.py` | ct_* the cult of the Ninth Eye: oxblood robes, bone masks with a third eye; acolyte, rifle, kneeling, marksman, gunner, censer, priest, bloodletter, bellringer, shield, shotgun, zealot, possessed, turret (gun altar), psycho (mask torn off, third eye split and bleeding light), radio (valve set, ritual-staff antenna), axe (leaping, headsman's + crescent axes), sniper (seated on a boulder), ghillie (prone under oxblood rags), arcanist (reeling back, opening an eye of sickly light); `ct_cursed_blade` (uses marines `cursed_blade`) |
| (misc) | hermit_crab, walking_clam (creatures.py), rd_psycho / rd_butcher (specialists.py), lg_turret / mr_turret (machines.py) |
| `gothic.py` | kasa_obake (one-eyed paper umbrella on one leg), vampire_lady (bustled gown, lace parasol, glass of red), eldritch_cat (three-eyed, two-tailed purple energy cat in a summoning circle); `scarecrow` (haunted, lurching off its empty post, ember eyes, sickle, crow); `jack_lantern` (stick man in a tailcoat, carved pumpkin head lit from inside: cuts probed from the surface with dense glow inserts set just behind them) |
| `fae.py` | `FAE` deep-wood fae, pine/cedar nature misremembering modern war: fae_bean_sidhe, fae_elk_knight, fae_knight (bark-masked, not quite human), fae_owl_wizard (summoning something unclear), antlered fern soldiers fae_fern_sword/bow/rifle/rocket/bramble. Helpers antlers, frond, pinecone, pinecone_helmet, kit, cedar_sword, longbow, wood_rifle, log_launcher, bramble_spray; `fae_psycho`, `fae_radio`, `fae_axe`, `fae_sniper`, `fae_ghillie`, `fae_cursed_blade`. All fern soldiers wear a full-face bark great helm (`pinecone_helmet`) and get gauze nightgown, cedar plates and bramble via `night_and_wood()` (from `finish()`). Helpers `gauze`, `bramble_twine`, `long_rifle`, `beam_pts` |
| `succubi.py` | `SUCCUBI`: succubus_a (lounging on a broken column), succubus_b (hovering on a flight stand, off-shoulder gown), succubus_c (standing, beckoning, open silk shirt); bat wings with finger-bones |
| `sheets.py` | contact sheets (cast / faces / hands): `uv run tools/minis/sheets.py [names...] --prefix P --cols N` |

Output goes to `models/original/<name>.stl|.ply` and to `models/original/previews/<name>.png`. Each preview
shows three views plus a face close-up.

**Base and figure as separate outputs (experimental).** Every row belongs to a part: `"figure"` by default,
`"base"` inside `with sc.part("base"):`. `base()` and functions decorated `@base_part` add base rows.
`--parts split` writes `<name>`, `<name>_base` and `<name>_figure`. The figure alone is cut flat at
`sc.base_top` (3, or the waterline for a sea) and keeps every sizeable piece. **Anything that fills the
whole base area belongs to the base**: water, raised ground, floor plates, flagstone joints, scorch marks.

**Nothing extends below the base.** `base()` sets `sc.floor`, the base underside, and `sc.clip_z`. Every build
intersects the scene with the half-space above it (one extra row added in `Scene.table`). Vehicles have no
base; rusty robots do.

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
6. Look at `models/original/previews/my_figure.png`. Check every armed figure from the side too, because a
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

Builds are CPU- and memory-heavy. The user's own machine has 6 GB of RAM, and two local builds froze it.
**Run builds on the host `dandy` over ssh** (16 cores, 14 GB): rsync `pyproject.toml uv.lock tools` to
`dandy:minis-remote/`, run `build.py --no-render` there (about 6 jobs at once, `OMP_NUM_THREADS=1
NUMBA_NUM_THREADS=1`), and rsync the `.ply/.stl` back. Render previews locally (`build.render` on the PLY,
`nice`, one core): dandy has no display, and software GL takes minutes per preview. Locally, stick to light
work: editing, and rendering a sheet one process at a time.
