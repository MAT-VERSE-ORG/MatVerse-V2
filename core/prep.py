"""Metallographic sample-preparation advisor (grinding sequence) with photo-based screening.
Heuristic: image metrics are indicative only; lighting and camera strongly affect them."""
import numpy as np
from PIL import Image, ImageFilter, ImageOps

GRITS = [60, 80, 120, 240, 320, 400, 600, 800, 1000, 1200]   # FEPA "P" / SiC paper series
FINAL = ["Polish 6 µm → 3 µm → 1 µm diamond (or 0.05 µm alumina/silica) on cloth", "Rinse, alcohol, dry",
         "Etch: 2–4 % Nital for steels (a few seconds), rinse, dry, then view"]


def photo_metrics(img: Image.Image):
    im = ImageOps.exif_transpose(img).convert("RGB")
    im.thumbnail((900, 900))
    arr = np.asarray(im, np.float32) / 255
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    mx, mn = arr.max(-1), arr.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    rust = (r > g * 1.12) & (g >= b * 0.9) & (sat > 0.35) & (mx > 0.15) & (mx < 0.85)
    gray = ImageOps.grayscale(im)
    g_arr = np.asarray(gray, np.float32) / 255
    blur = np.asarray(gray.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    hp = g_arr - blur
    rough = float(hp.std() / (g_arr.mean() + 1e-6))
    gy, gx = np.gradient(np.asarray(gray.filter(ImageFilter.GaussianBlur(1.2)), np.float32))
    jxx, jyy, jxy = (gx * gx).mean(), (gy * gy).mean(), (gx * gy).mean()
    coh = float(np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-9))   # 0 random .. 1 aligned scratches
    ang = float(np.degrees(0.5 * np.arctan2(2 * jxy, jxx - jyy)))
    shine = float((mx > 0.93).mean())
    overlay = np.asarray(im).copy(); overlay[rust] = [255, 40, 40]
    return {"rust_pct": float(rust.mean() * 100), "roughness": rough, "coherence": coh,
            "scratch_angle_deg": ang, "bright_pct": shine * 100}, overlay


def estimate_stage(m):
    """Map metrics to a rough surface-state label and equivalent grit (indicative)."""
    if m["rust_pct"] > 8:
        return "Rust / corrosion layer still present", 80
    r = m["roughness"]
    if r > 0.12: return "Very coarse, deep scratches (about P80–P120 level)", 120
    if r > 0.07: return "Coarse scratches (about P180–P240 level)", 240
    if r > 0.04: return "Medium scratches (about P320–P400 level)", 400
    if r > 0.02: return "Fine scratches (about P600–P800 level)", 800
    return "Very fine / near-mirror (P1000+ level)", 1200


def next_grit(last):
    for g in GRITS:
        if g > last:
            return g
    return None


def advise(last_grit, metrics=None, skipped_from=None):
    """Return dict with verdict, next step and remaining plan."""
    notes, action = [], None
    stage_label, stage_grit = (None, None)
    if metrics:
        stage_label, stage_grit = estimate_stage(metrics)
        if metrics["rust_pct"] > 8:
            action = f"Rust/corrosion covers ~{metrics['rust_pct']:.0f}% of the photo. Do NOT move finer yet: keep grinding on P{min(last_grit,120)} (or go back to P80/P120) until all rust and pits are gone."
            last_for_plan = min(last_grit, 120)
        elif stage_grit * 1.7 < last_grit:
            action = f"The surface still looks rougher (≈ {stage_label}) than expected for P{last_grit}. Grind longer on P{last_grit} until old scratches are completely replaced by one uniform direction."
            last_for_plan = last_grit
        else:
            action = f"Surface looks consistent with P{last_grit}. If ONE uniform scratch direction covers the whole face, move to the next grit."
            last_for_plan = last_grit
        if metrics["coherence"] < 0.25 and metrics["rust_pct"] <= 8:
            notes.append("Scratch direction looks mixed or the photo is low contrast. Re-photograph with lighting from the side and fill the frame with the sample.")
    else:
        last_for_plan = last_grit
    nxt = next_grit(last_for_plan)
    plan = [g for g in GRITS if last_for_plan < g <= 1200]
    if skipped_from:
        prev = skipped_from[0]
        for a, b in zip(skipped_from, skipped_from[1:]):
            if b > 2 * a:
                idx = [g for g in GRITS if a < g < b]
                notes.append(f"Jump P{a} → P{b} is too big: scratches from P{a} will not be removed in reasonable time. Insert {', '.join('P'+str(i) for i in idx if i in (240,320,180,600,800,1000) or len(idx)<3)}.")
    rules = ["Use water (wet grinding), light even pressure, always one direction on each paper.",
             "Rotate the sample 90° at each grit change; grind until the old scratches are fully gone (about 2× the time they took to appear).",
             "Do not jump more than about 1.5–2× in grit number (e.g. P120 → P240, not P120 → P400).",
             "P280 is not a standard step; the usual series is P120 → P240 → P320 → P400 → P600 → P800 → P1000 → P1200.",
             "Clean the sample and your hands between papers to avoid carrying coarse particles."]
    return {"stage_label": stage_label, "action": action, "next_grit": nxt, "plan": plan, "final": FINAL,
            "notes": notes, "rules": rules}
