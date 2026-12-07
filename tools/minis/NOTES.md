# Mini builder: lessons learned

Pitfalls hit while building the cast, and the rule that avoids each.

## Geometry
- **Check that a feature actually reaches the surface.** The lips sat inside the jaw ellipsoid for months
  and never showed. When adding a facial or clothing detail, probe the real surface with `sc.surface(p, dir)`
  and place relative to it (buttons, pockets, epaulettes, eye/mouth paint all do this now).
- **Spheres read as ball joints.** Shoulders/deltoids are teardrops along the upper arm, not balls; the same
  shape is reused for sleeves so clothed figures match.
- **Armour over a muscular body:** build the torso with `chest=False`, or the sculpted pecs poke through plates.
- **Ellipsoid plates look like balloons on limbs.** Use tapered capsule shells that follow the limb
  (`cplate` in `trooper`).
- **Weapons too small is the most common complaint.** Give props real miniature thickness and size: heroic
  scale ~1.5x in length AND girth (a rifle as long as the figure's leg, a pistol the size of the hand and forearm,
  shields covering shoulder to knee, swords and axes chunky). A true-scale rifle reads as a stick. When unsure, bigger.
- **Hands holding things:** decide the hand frame from the prop (pistol grip: fingers along the bore, palm
  toward the grip; handguard: palm up, fingers across), solve the wrist from the desired grip point, then run
  the prop through `J["grip*"]`.

- **Everything must connect.** The mesher keeps only the largest connected piece; a skeleton whose spine missed
  the pelvis by 0.2 mm silently lost its whole upper body. `build()` now warns when it drops a big piece.
  Bridge parts with real overlap (a sacrum, a neck), not smooth-union `k` across a gap.
- **Nothing thinner than ~0.1 mm radius in final size.** A thinner rod falls between voxels and vanishes, and
  whatever hung from it floats off and gets dropped (the child's lantern rod at 0.6 scale, the arcanist's rays).
  Remember that `sc.scaled()` shrinks radii too.
- **Read the floater warning's bbox** to find the culprit: it is in mm, and the figure faces -Y with its right
  at -X. Sealed air pockets (under breastplates or pauldrons) are dropped silently and are harmless.
- **Shell caps over moving joints** (pauldrons) lose contact when the arm lifts: pad the inside with a solid.
- **Never pass a zero vector to `unit()`/clip planes**: NaNs shred the whole mesh (the halfling vest).
- **Carved sockets need probed paint:** paint the socket floor via `sc.surface` (`socket_eye`), otherwise the
  point sits in empty space and its colour never lands.
- **Creatures and scaled folk:** build humanoids inside `sc.scaled(s)` (base outside), then `scale_joints`.
  Big heads (dwarves, goblins) use a nested `sc.scaled(..., pivot=head)`. Beast heads, wings, tails and
  quadrupeds live in `monsters.py`; large creatures get a bigger base radius (14-20).
- **One-shoulder drapes** (monk robe): clip chest/waist shells with a single diagonal plane from the bare
  armpit to the far side of the neck, and roll the edge with a torus lying in that plane.

- **Female anatomy is one soft, low-relief form** blended into the ribcage (`torso()`), never two separate
  spheres: those read as stuck-on and amateurish. Keep it modest; clothing drapes over it as one surface.
- **Guns posed by IK:** in `squad.py`, `hold()` places both hands from the gun's bore point/direction and
  solves elbows with two-bone IK (`ik_elbow`), so a new pose is just "where is the gun".
- **Front views hide guns pointed at the camera:** check every armed figure from a three-quarter side too.

- **Children** are built in `sc.scaled(~0.6)` with a nested head scale (`CHILD_HEAD`, about the neck) and a
  small nose. Proportions, not just size, make a child read as a child.
- **Fliers** sit on a clear rod (`mat="clear"`) that runs from the base into the body, as real tabletop
  flight stands do; the figure is scaled about a raised pivot.

## Paint
- **Parts that share a hex but must recolour apart** (a shield in the body's colour, hair matching a sash): wrap one in
  `with sc.tag("shield"):`. Colour-scheme rules match tags; see palettes/README.md. Tags never change the build.
- **Shell parts:** a shell's samples must be projected onto its *outer* face, and its hollow must count as
  occluding (`paint_points` does both now). Without this, hoods/plates were painted mostly by luck and
  whatever was underneath bled through.
- **Buried samples:** only parts of a *different* colour can bury a sample (eps 0.02); smooth-union seams
  otherwise leak skin through trousers and boots.
- **Thin features need finer samples.** Dense areas get spacing/density automatically; use `sc.detail(0.1)`
  for brows, hairlines, visors, masks. A 0.3 mm spacing on a 0.2 mm brow paints dots.
- **More skin samples drown sparse hand-placed points.** Eyes and mouths use clusters of points (iris + sclera
  + lid points), not one point each.

- **Armour pads that read as separate parts** (marines.py `armour`): low `k` (0.03) so there is a step, not a
  fillet; paint sharp 0.99 under `sc.detail(0.15)`; an unpainted solid core inside each shell (`_fill`) so cloth
  under the pad's wall can't win the paint; hand-placed camo points under or near pads dropped (`_bury_points`);
  a lighter rolled rim along the cut edge. Tilt torso plates with the figure's lean, or the cloth pokes through.
- **Paint reach:** each point only claims surface within ~its sample spacing (penalised beyond), so small
  details sampled with `sc.detail()` stay put instead of smearing over the garment around them.
- **Noise mode 2 ("rings") is for wraps and bandages only.** On a staff it makes a string of beads; wood
  wants mode 1 (lengthwise grain) and a small chain `k` so joints don't bulge.
- **Wraps follow the shape they wrap:** a capsule around a flat palm turns a fist into a cast.

## Materials and density
- Materials come from `sc.material(name, *colours)` per palette (metal, gloss, satin, leather, skin, glow,
  matte); the build writes them into the PLY. Use glow sparingly (gems, lenses, lamps).
- `sc.dense()` is for small important areas only (faces, hands, helmet fronts): keep the dense share under
  ~15% of vertices (the build prints it).

## Clothing
- Sleeves and trousers get folds by default (`_folds`): creases on the inside of bent joints, bunching at
  open ends. Pass `folds=False` for armour-like or skin-tight pieces.
- Garments read as garments through structure, not texture: hems/skirts, collars, lacing, straps, cuffs.

## Process

- Never let a giant helper part generate paint samples. The floor clip is a 800 x 800 mm box, and `box()`
  samples its whole surface at 0.3 mm spacing (millions of points). Built through `box()` on every
  `Scene.table` call, it made each `surface()` probe take seconds. Add rows like that with `_add(...,
  samples=None)`, once.
- Builds on dandy: a figure takes 5-20 s with the performance power profile. Previews are rendered locally.
- Always look at a close-up and a three-view after a change; check the faces sheet for regressions across
  the whole cast, since body.py changes hit everyone.

## Rules from the user's review notes (models/original/feedback.json, 2026-12-06)
These came from specific models but apply to every figure. Check new and old work against them.

- **Clothing must connect.** A skirt or robe cone must not end in a flat ledge below the chest or float at the
  back. Start it under the belt, or cover the join with a mantle/yoke shell that blends into the torso. Capes,
  coattails, hoods and ribbons attach at the shoulders/back with overlap, never just touching. Check the back view.
- **Held things are held.** Fingers wrap the grip; nothing passes through a palm, forearm, shoulder or head.
  Shields sit along the forearm/back they hang from. Shouldered guns: butt in the shoulder pocket (outside the
  collarbone), never at the throat; derive the barrel from the butt, not the butt from an aim point. Shoulder
  launchers sit on the shoulder with both grips forward so the forearm doesn't fold back.
- **Under armour, `torso(chest=False)`.** Sculpted pecs push through plates. Bare pecs are flat plates wrapping
  the ribcage (body.py), not sideways ovoids.
- **Masks fit the face.** The chin and nose stay inside the mask; size it from the head, not the reverse.
- **Fur/feather/scale noise is subtle:** amplitude about 0.03–0.05 at frequency 8 or more. Strong low-frequency
  noise reads as a "wiffle" ripple.
- **Poses need drama.** Avoid straight, symmetric stances: yaw the torso, lean, roll and pitch creatures.
  Asymmetry looks good (the mimic was praised for it).
- **Magic effects:** irregular and asymmetric, thrusting forward from the caster. Symmetric radial bursts read as
  holy light; keep them for gold/holy magic.
- **Avoid recognisable palettes** (red and white shrine maiden, orange-robed monk). Pick original colours.
- **Creatures need prominent eyes:** a brow ridge, a glossy eye and a catchlight.
- **Weapons read at table distance.** Small folk get oversized weapons, which is also funnier.
- **Hand colour stays on the hand.** Hand parts use sharp 0.97; soft colour sharpness bleeds skin onto cuffs.
- **Hair covers the whole scalp.** Hats and odd headgear must read clearly or be removed.
