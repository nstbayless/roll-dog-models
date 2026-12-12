"""Shared paint classes and a scheme builder for the individual-character categories (adventurers, feudal, the fae
category, constructs). Not a palette itself: it has no MEMBERS.

Each paint falls into one class, tested on its ORIGINAL colour (so a recoloured paint can't fall into a second
class): skin, glow, clear, gold, steel (other metal), tiny (under 0.4% of the surface: lips, eyes, buttons; kept),
brown (leather, wood, hair), drab (brown matte cloth), pale (linen, white), dark (black cloth), grey (grey cloth,
stone), warm and cool cloth (everything else on the figure, split by hue), and the ground. The class rules freeze what they paint, so per-model OVERRIDES must be wrapped in force().
"""
from schemes import Match, Rule, hexes, mats, base, figure, hue, sat, lum, hsv, to, ramp, keep, Scheme

RIM = "#2a2724"  # the base's black rim, never repainted


def orig(m):
    """A matcher tested on the paint's original colour and material."""
    def f(p):
        cur = (p.hex, p.mat)
        p.hex, p.mat = p.orig, p.orig_mat
        try:
            return m(p)
        finally:
            p.hex, p.mat = cur
    return Match(f)


skin = orig(mats("skin"))
glow = orig(mats("glow"))
clear = orig(mats("clear"))  # wings, flight stands: left alone unless a scheme says otherwise
gold = orig(mats("metal") & hue(28, 62, smin=0.35))
steel = orig(mats("metal")) & ~gold
tiny = figure & Match(lambda p: p.share < 0.004) & orig(~mats("metal", "glow", "clear"))  # lips, eyes, buttons
_rest = figure & ~skin & ~glow & ~clear & ~tiny & orig(~mats("metal"))
_brownish = _rest & orig(hue(8, 50, smin=0.33, vmax=0.66))
brown = _brownish & orig(~mats("matte"))  # leather, wood, hair
drab = _brownish & orig(mats("matte"))  # brown homespun cloth (and matte bark: give drab_ where that matters)
pale = _rest & ~_brownish & orig(sat(0, 0.26) & lum(0.66, 1))
dark = _rest & ~_brownish & ~pale & orig(lum(0, 0.24) & sat(0, 0.45))
grey = _rest & ~_brownish & ~pale & ~dark & orig(sat(0, 0.16))  # grey cloth, stone, unpainted iron
cloth = _rest & ~_brownish & ~pale & ~dark & ~grey
warm = cloth & orig(hue(290, 90))  # plums, reds, pinks, oranges, yellows, olives
cool = cloth & ~warm  # greens, blues, violets
ground = base & ~hexes(RIM) & orig(lum(0.2, 1))  # the darkest base paints are rims: leave them


def fin(rule):
    """The rule, then freeze the paint, so later class rules don't catch its new colour."""
    def ch(p):
        rule.change(p)
        p.frozen = True
    return Rule(rule.match, ch)


class _Force(Rule):
    def apply(self, p):
        if self.match(p):
            self.change(p)
            p.frozen = True


def force(*rules):
    """Rules that repaint even frozen paints (for OVERRIDES, which run after the frozen class rules)."""
    return [_Force(r.match, r.change) for r in rules]


def _paint(m, spec):
    """spec: None (leave), "keep", "#hex", (dark, light[, mat]) for a ramp, or dict of hsv() args."""
    if spec is None:
        return []
    if spec == "keep":
        return [keep(m)]
    if isinstance(spec, str):
        return [fin(to(m, spec))]
    if isinstance(spec, dict):
        return [fin(hsv(m, **spec))]
    d, l_, *rest = spec  # (dark, light[, mat[, lo, hi]]): lightness lo..hi maps onto dark..light
    mat = rest[0] if rest else None
    lo, hi = rest[1:3] if len(rest) >= 3 else (0.1, 0.8)
    return [fin(ramp(m, d, l_, mat=mat, lo=lo, hi=hi))]


def restore(*hs):
    """For OVERRIDES: put these original paints back (hair, a tongue, a grenade that shouldn't change)."""
    def ch(p):
        p.hex, p.mat = p.orig, p.orig_mat
    return force(Rule(hexes(*hs), ch))


def scheme(name, *, warm_=None, cool_=None, drab_=None, pale_=None, dark_=None, grey_=None, brown_=None,
           steel_=None, gold_=None, glow_=None, clear_=None, skin_="keep", ground_=None, first=()):
    """A scheme over the paint classes; each spec is None (leave), "keep", "#hex", a dict of hsv() arguments or
    (dark, light[, mat[, lo, hi]]) for a ramp. Warm and cool cloth take different colours so two-tone outfits stay
    two-tone; drab (brown matte cloth) goes with the warm cloth unless drab_ is given. `first`: rules (exact()
    and the like) that run before the classes."""
    rules = [keep(hexes(RIM)), keep(tiny), *first]
    for m, spec in ((skin, skin_), (glow, glow_), (clear, clear_), (gold, gold_), (steel, steel_), (brown, brown_),
                    (drab, drab_ if drab_ is not None else warm_), (pale, pale_), (dark, dark_), (grey, grey_),
                    (warm, warm_), (cool, cool_), (ground, ground_)):
        rules += _paint(m, spec)
    return Scheme(name, *rules)
