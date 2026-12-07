# SDF code-generalted TTRPG miniatures

(Pure LLM slop. But the models turned out okay.)

Around 660 tabletop miniatures, each generated from Python code. Every figure is a function that places
signed-distance primitives in a scene. The generator meshes the scene into a printable STL and a painted PLY,
and renders a preview. Nothing is sculpted by hand.

![A marine rifleman: front, side, back and face](docs/mr_rifleman.jpg)

The cast is grouped into **armies** and themed categories. An army is a faction with the full set of roles:
specialists, riders, vehicles, heavy gunners, pikemen and so on. The armies are a sci-fi squad, marines, a
1880s–1940 legion, power armour, raiders, cultists, elves, fae, orcs, kobolds and skeletons. The themed categories
cover adventurers, beasts, demihumans, horrors, the undead, elementals and more.

| | |
|---|---|
| ![gnome with a too-big revolver](docs/gnome_magnum.jpg) | ![fairy hauling an acorn bomb](docs/fae_grenade_fairy.jpg) |

## Colour schemes

Every model has three alternative colour schemes on the same mesh. A scheme re-runs the model's paint step, not its
geometry, so it can do more than swap colours:
- target parts by tag (a shield, hair or a banner),
- lay down patterns (camouflage, heraldic quarters, stripes, hems),
- branch to a different paint layout.

Armies share faction schemes. Other models have their own, so a horse gets other breeds and a centaur other coats.
Gold is reserved for holy magic, and schemes never recolour it.

![paladin schemes](docs/paladin_variants.jpg)
![centaur schemes](docs/centaur_variants.jpg)
![tank camouflage schemes](docs/sq_tank_variants.jpg)

## Usage

```sh
uv run tools/minis/build.py NAME [NAME ...] --parts split   # mesh + paint + preview (models/original/)
uv run tools/minis/schemes.py NAME --render                 # colour schemes + previews/NAME_variants.png
uv run viewer.py                                            # browse, leave notes (Enter), c: schemes, t: impostor
```

Building is CPU-heavy, so run it on a machine with cores to spare.

All output is generated and untracked: meshes, previews, palettes and impostors. To regenerate it, run
`build.py` with no names, then `schemes.py --render`.

## Where things are

- `tools/minis/GUIDE.md`: how the generator is laid out and how to add a miniature.
- `tools/minis/NOTES.md`: lessons learned (pitfalls and the rules that avoid them).
- `tools/minis/palettes/README.md`: how to write colour schemes.
- `models/original/categories.json`: the viewer's categories.
- `models/original/feedback.json`: notes left in the viewer.
