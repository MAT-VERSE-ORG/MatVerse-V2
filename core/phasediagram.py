"""Fe-Fe3C (metastable) phase diagram engine: region detection, lever rule, microstructure picture.
Teaching-grade diagram built from standard textbook critical points (not a CALPHAD assessment)."""
import numpy as np
from matplotlib.path import Path

C_CEM = 6.67
# (C, T) vertices of every field. Same polygons are used for drawing AND for locating the input point.
REGIONS = {
    "L":            ("Liquid (L)", "#ffd9a8", [(0,1538),(0.53,1493),(4.30,1147),(C_CEM,1227),(C_CEM,1600),(0,1600)]),
    "L+δ":          ("L + δ", "#ffe9c7", [(0,1538),(0.53,1493),(0.09,1493)]),
    "δ":            ("δ-ferrite", "#f4c2c2", [(0,1394),(0,1538),(0.09,1493)]),
    "δ+γ":          ("δ + γ", "#e8b4d8", [(0,1394),(0.09,1493),(0.17,1493)]),
    "L+γ":          ("L + γ", "#ffc98b", [(0.53,1493),(4.30,1147),(2.14,1147),(0.17,1493)]),
    "γ":            ("Austenite (γ)", "#9fd3a8", [(0,912),(0,1394),(0.17,1493),(2.14,1147),(0.76,727)]),
    "α+γ":          ("α + γ", "#b7d7f0", [(0,912),(0.76,727),(0.022,727)]),
    "α":            ("Ferrite (α)", "#d9e8fb", [(0,20),(0,912),(0.022,727),(0.008,400),(0.0005,20)]),
    "γ+Fe3C":       ("γ + Fe₃C", "#f7e08a", [(0.76,727),(2.14,1147),(C_CEM,1147),(C_CEM,727)]),
    "L+Fe3C":       ("L + Fe₃C", "#f3b6a0", [(4.30,1147),(C_CEM,1227),(C_CEM,1147)]),
    "α+Fe3C":       ("α + Fe₃C", "#c9b8e8", [(0.0005,20),(0.008,400),(0.022,727),(C_CEM,727),(C_CEM,20)]),
}
LABEL_POS = {"L":(3.0,1400),"L+γ":(2.9,1250),"γ":(1.0,1000),"α+γ":(0.3,770),"α":(0.012,350),
             "γ+Fe3C":(3.8,930),"L+Fe3C":(6.0,1175),"α+Fe3C":(3.3,380)}
# priority order when a point sits exactly on a boundary
_ORDER = ["α","α+γ","γ","γ+Fe3C","α+Fe3C","δ","δ+γ","L+δ","L+γ","L+Fe3C","L"]
_PATHS = {k: Path(v[2]) for k, v in REGIONS.items()}

# Two-phase tie-line boundaries as (C, T) polylines: (left_phase, left_line, right_phase, right_line)
TIE = {
    "α+γ":    ("α",  [(0,912),(0.022,727)],            "γ",    [(0,912),(0.76,727)]),
    "γ+Fe3C": ("γ",  [(0.76,727),(2.14,1147)],         "Fe₃C", [(C_CEM,727),(C_CEM,1147)]),
    "α+Fe3C": ("α",  [(0.0005,20),(0.008,400),(0.022,727)], "Fe₃C", [(C_CEM,20),(C_CEM,727)]),
    "L+γ":    ("γ",  [(0.17,1493),(2.14,1147)],        "L",    [(0.53,1493),(4.30,1147)]),
    "L+Fe3C": ("L",  [(4.30,1147),(4.30,1147)],        "Fe₃C", [(C_CEM,1147),(C_CEM,1227)]),
    "L+δ":    ("δ",  [(0,1538),(0.09,1493)],           "L",    [(0,1538),(0.53,1493)]),
    "δ+γ":    ("δ",  [(0,1394),(0.09,1493)],           "γ",    [(0,1394),(0.17,1493)]),
}


def _c_at(line, t):
    pts = sorted(line, key=lambda p: p[1])
    return float(np.interp(t, [p[1] for p in pts], [p[0] for p in pts]))


def _tie_ends(key, t):
    lp, ll, rp, rl = TIE[key]
    if key == "L+Fe3C":   # liquidus runs 4.30 -> 6.67 between 1147 and 1227 C
        return lp, float(np.interp(t, [1147, 1227], [4.30, C_CEM])), rp, C_CEM
    return lp, _c_at(ll, t), rp, _c_at(rl, t)


def locate(c, t):
    for dc, dt in [(0,0),(0,1e-6),(1e-6,0),(0,-1e-6),(-1e-6,0)]:
        for k in _ORDER:
            if _PATHS[k].contains_point((c+dc, t+dt)):
                return k
    return "L" if t > 1500 else "α+Fe3C"


def _below_a1(c):
    """Microconstituents after slow cooling to below 727 C, plus total phases."""
    cem_total = (c - 0.022) / (C_CEM - 0.022) * 100
    phases = {"Ferrite (α)": 100 - cem_total, "Cementite (Fe₃C)": cem_total}
    if c <= 0.022:
        return {"Ferrite (α)": 100.0}, {"Ferrite (α)": 100.0}, "Ferrite (single phase)"
    if c < 0.76:
        fe = (0.76 - c) / (0.76 - 0.022) * 100
        return {"Proeutectoid ferrite": fe, "Pearlite": 100 - fe}, phases, "Hypoeutectoid steel"
    if abs(c - 0.76) < 1e-9:
        return {"Pearlite": 100.0}, phases, "Eutectoid steel"
    if c <= 2.14:
        cm = (c - 0.76) / (C_CEM - 0.76) * 100
        return {"Pearlite": 100 - cm, "Proeutectoid cementite (grain-boundary)": cm}, phases, "Hypereutectoid steel"
    sec = (2.14 - 0.76) / (C_CEM - 0.76)
    if c < 4.30:
        wp = (4.30 - c) / (4.30 - 2.14)
        return ({"Pearlite (from primary γ)": wp * (1 - sec) * 100,
                 "Secondary cementite": wp * sec * 100,
                 "Ledeburite (transformed)": (1 - wp) * 100}, phases, "Hypoeutectic white cast iron")
    if abs(c - 4.30) < 1e-9:
        return {"Ledeburite (transformed)": 100.0}, phases, "Eutectic white cast iron"
    wp = (c - 4.30) / (C_CEM - 4.30) * 100
    return {"Primary cementite": wp, "Ledeburite (transformed)": 100 - wp}, phases, "Hypereutectic white cast iron"


MICRO_TEXT = {
    "L": "Fully molten. No microstructure yet.",
    "L+δ": "Liquid with first δ-ferrite dendrites forming.",
    "δ": "Single-phase δ-ferrite (BCC) at very high temperature.",
    "δ+γ": "δ-ferrite is transforming to austenite.",
    "L+γ": "Austenite dendrites growing in remaining liquid.",
    "γ": "Single-phase austenite (FCC): equiaxed grains. Non-magnetic, soft and ductile.",
    "α+γ": "Ferrite nucleates on austenite grain boundaries as steel cools through A3.",
    "α": "Single-phase ferrite (BCC): soft, ductile, magnetic.",
    "γ+Fe3C": "Cementite precipitates on austenite grain boundaries as steel cools through Acm.",
    "L+Fe3C": "Primary cementite plates in remaining liquid.",
    "α+Fe3C": "Ferrite + cementite. After slow cooling this appears as the microconstituents listed below.",
}


def analyze(c, t):
    if not 0 <= c <= C_CEM:
        raise ValueError("Carbon must be between 0 and 6.67 wt%.")
    if not 20 <= t <= 1600:
        raise ValueError("Temperature must be between 20 and 1600 °C.")
    key = locate(c, t)
    out = {"key": key, "region": REGIONS[key][0], "text": MICRO_TEXT[key], "phases": {}, "micro": {},
           "tie": None, "class": None}
    if key in TIE:
        lp, cl, rp, cr = _tie_ends(key, t)
        w_right = 0.0 if cr == cl else (c - cl) / (cr - cl)
        w_right = min(max(w_right, 0.0), 1.0)
        out["phases"] = {f"{lp} ({cl:.3f} wt% C)": (1 - w_right) * 100, f"{rp} ({cr:.3f} wt% C)": w_right * 100}
        out["tie"] = (cl, cr)
    else:
        out["phases"] = {REGIONS[key][0]: 100.0}
    if key == "α+Fe3C":
        out["micro"], out["phases"], out["class"] = _below_a1(c)
        lp, cl, rp, cr = _tie_ends("α+Fe3C", t)
        w = (c - cl) / (cr - cl) * 100
        out["phases"] = {f"α ({cl:.3f} wt% C)": 100 - w, f"Fe₃C ({cr:.2f} wt% C)": w}
        out["tie"] = (cl, cr)
    return out


# ---------------------------------------------------------------- microstructure picture
def _grain_map(n, size, rng):
    sx, sy = rng.random(n) * size, rng.random(n) * size
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    d = (xx[..., None] - sx) ** 2 + (yy[..., None] - sy) ** 2
    return d.argmin(-1)


def _edges(lab, width=1):
    b = np.zeros(lab.shape, bool)
    b[:, 1:] |= lab[:, 1:] != lab[:, :-1]
    b[1:, :] |= lab[1:, :] != lab[:-1, :]
    for _ in range(width):
        b = b | np.roll(b, 1, 0) | np.roll(b, 1, 1)
    return b


def _pick(lab, n, frac, rng):
    ids = rng.permutation(n)
    area = np.bincount(lab.ravel(), minlength=n)[ids] / lab.size
    chosen = ids[np.cumsum(area) - area / 2 <= frac]
    return np.isin(lab, chosen)


def _lamellae(lab, ids_mask, rng, period=5.0):
    size = lab.shape[0]
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    ang = rng.random(lab.max() + 1) * np.pi
    a = ang[lab]
    coord = xx * np.cos(a) + yy * np.sin(a)
    return (np.sin(2 * np.pi * coord / period) > 0.15) & ids_mask


def render_micro(c, t, size=360, seed=7):
    res = analyze(c, t)
    key = res["key"]
    rng = np.random.default_rng(seed)
    n = 70
    lab = _grain_map(n, size, rng)
    edges = _edges(lab, 1)
    noise = rng.normal(0, 0.012, (size, size))
    img = np.ones((size, size, 3), np.float32) * 0.9

    def paint(mask, rgb):
        img[mask] = rgb

    if key in ("L", "L+δ", "L+γ", "L+Fe3C"):
        img[:] = (1.0, 0.72, 0.35)
        if key != "L":
            fr = res["phases"]
            solid = 1 - list(fr.values())[1 if "L" == list(res["phases"])[0][0] else 0] / 100 if False else 0.5
            w = list(fr.values())
            lw = [v for k, v in fr.items() if k.startswith("L")]
            solid = 1 - (lw[0] / 100 if lw else 0.5)
            paint(_pick(lab, n, solid, rng), (0.62, 0.8, 0.6) if "γ" in key else (0.85, 0.7, 0.75))
            paint(edges, (0.55, 0.3, 0.1))
    elif key in ("γ", "δ", "α"):
        base = {"γ": (0.82, 0.88, 0.82), "δ": (0.9, 0.8, 0.8), "α": (0.93, 0.95, 0.98)}[key]
        img[:] = base
        paint(edges, (0.25, 0.25, 0.25))
    elif key in ("α+γ", "δ+γ"):
        a_frac = list(res["phases"].values())[0] / 100
        img[:] = (0.75, 0.82, 0.75)
        paint(_pick(lab, n, a_frac, rng), (0.94, 0.96, 1.0))
        paint(edges, (0.3, 0.3, 0.3))
    elif key == "γ+Fe3C":
        img[:] = (0.8, 0.87, 0.8)
        paint(edges, (0.25, 0.25, 0.25))
        cem = list(res["phases"].values())[1] / 100
        paint(_edges(lab, 1 + int(cem * 14)), (1, 1, 1))
        paint(_edges(lab, 0), (0.3, 0.3, 0.3))
    else:  # alpha + Fe3C : slow-cooled microconstituents
        m = res["micro"]
        names = list(m)
        if "Ledeburite (transformed)" in m:
            led = m["Ledeburite (transformed)"] / 100
            img[:] = (0.97, 0.97, 0.97)                      # cementite matrix
            dots = rng.random((size, size)) < 0.05
            dots = np.roll(dots, 1, 0) | dots | np.roll(dots, 1, 1) | np.roll(dots, -1, 1)
            ledmask = _pick(lab, n, led, rng)
            paint(ledmask & dots, (0.2, 0.2, 0.2))
            pm = ~ledmask
            if "Primary cementite" in m:
                from PIL import Image, ImageDraw
                im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
                for _ in range(int(6 + m["Primary cementite"] / 4)):
                    x, y = rng.integers(0, size, 2); a = rng.random() * np.pi; L = rng.integers(60, 160)
                    dr.line([x, y, x + L * np.cos(a), y + L * np.sin(a)], fill=(255, 255, 255), width=9)
                    dr.line([x, y, x + L * np.cos(a), y + L * np.sin(a)], fill=(120, 120, 120), width=1)
                img[:] = np.asarray(im, np.float32) / 255
            else:
                lam = _lamellae(lab, pm, rng)
                paint(pm, (0.3, 0.3, 0.32)); paint(pm & ~lam, (0.65, 0.65, 0.68))
        else:
            pearl = m.get("Pearlite", 0) / 100
            ferr = m.get("Proeutectoid ferrite", 0) / 100 + m.get("Ferrite (α)", 0) / 100
            if ferr >= 0.999:
                img[:] = (0.93, 0.95, 0.98); paint(edges, (0.3, 0.3, 0.3))
            else:
                img[:] = (0.93, 0.95, 0.98)
                pmask = _pick(lab, n, pearl, rng)
                lam = _lamellae(lab, pmask, rng)
                paint(pmask, (0.32, 0.32, 0.36)); paint(pmask & ~lam, (0.68, 0.68, 0.72))
                paint(edges & ~pmask, (0.35, 0.35, 0.35))
                cm = m.get("Proeutectoid cementite (grain-boundary)", 0)
                if cm:
                    ring = _edges(lab, 1 + int(cm / 100 * 40))
                    paint(ring, (1, 1, 1)); paint(_edges(lab, 0), (0.45, 0.45, 0.45))
    img = np.clip(img + noise[..., None], 0, 1)
    return (img * 255).astype(np.uint8), res


# ---------------------------------------------------------------- diagram plot
def plot_diagram(c, t, zoom_steel=False):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    res = analyze(c, t)
    fig, ax = plt.subplots(figsize=(9.5, 6.4))
    for k, (name, col, pts) in REGIONS.items():
        ax.add_patch(Polygon(pts, closed=True, facecolor=col, edgecolor="#333", linewidth=.9))
    ax.axhline(727, color="#c0392b", lw=1.4, ls="--"); ax.axhline(1147, color="#c0392b", lw=1.0, ls="--")
    ax.axhline(912, color="#555", lw=.6, ls=":")
    for k, (x, y) in LABEL_POS.items():
        if (not zoom_steel) or x <= 2.4:
            ax.text(x, y, REGIONS[k][0], ha="center", va="center", fontsize=9, fontweight="bold", color="#222")
    ax.text(0.01 if not zoom_steel else .03, 735, " A1 = 727 °C", fontsize=8, color="#c0392b", va="bottom")
    ax.text(1.4 if zoom_steel else 2.3, 1155, "1147 °C eutectic", fontsize=8, color="#c0392b", va="bottom")
    ax.text(0.03, 1470, "δ", fontsize=8); ax.text(0.15, 1510, "L+δ", fontsize=6)
    ax.plot([0.76, 0.76], [20, 727], color="#2c3e50", lw=1, ls=":"); ax.plot([4.30, 4.30], [20, 1147], color="#2c3e50", lw=1, ls=":")
    ax.text(0.76, 5, "0.76", ha="center", va="top", fontsize=8); ax.text(4.30, 5, "4.30", ha="center", va="top", fontsize=8)
    if res["tie"]:
        ax.plot(res["tie"], [t, t], color="black", lw=1.8)
        ax.scatter(res["tie"], [t, t], s=28, color="black", zorder=6)
    ax.axvline(c, color="black", lw=.8, ls="--", alpha=.7)
    ax.scatter([c], [t], s=170, marker="o", facecolor="white", edgecolor="black", linewidth=2.2, zorder=8)
    ax.scatter([c], [t], s=30, color="red", zorder=9)
    xmax = 2.3 if zoom_steel else C_CEM
    ax.set(xlim=(0, xmax), ylim=(0, 1600), xlabel="Carbon (wt% C)", ylabel="Temperature (°C)",
           title=f"Fe–Fe₃C phase diagram  |  {c:.2f} wt% C, {t:.0f} °C → {res['region']}")
    ax.grid(alpha=.2); fig.tight_layout()
    return fig
