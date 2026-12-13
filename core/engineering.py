"""MAT-VERSE calculation engine. Keep engineering calculations separate from Streamlit."""
import math

# === EDIT HERE: Fe-C teaching-model constants (verify with course advisor) ===
EUTECTOID_C = 0.76       # wt% carbon
EUTECTOID_T = 727.0      # degree C
FERRITE_MAX_C = 0.022    # wt% carbon at eutectoid temperature
CEMENTITE_C = 6.70       # wt% carbon


def _positive(name, value):
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")


def phaselab(carbon_wt, temperature_c):
    """Simplified Fe-C steel-region teaching model; not a full assessed phase diagram."""
    if not 0 <= carbon_wt <= 2.14:
        raise ValueError("Carbon must be between 0 and 2.14 wt% for this steel-region model.")
    if not 20 <= temperature_c <= 1000:
        raise ValueError("Temperature must be between 20 and 1000 °C.")
    c = carbon_wt
    # Simplified A3/Acm interpolation used only to locate broad regions.
    a3 = 912 - (912 - 727) * min(c / EUTECTOID_C, 1.0)
    acm = 727 + (1147 - 727) * max(0.0, min((c - EUTECTOID_C) / (2.14 - EUTECTOID_C), 1.0))
    if temperature_c > max(a3, acm) and c < EUTECTOID_C:
        region = "Austenite (γ) — simplified estimate"
    elif temperature_c > acm and c >= EUTECTOID_C:
        region = "Austenite (γ) — simplified estimate"
    elif temperature_c > EUTECTOID_T:
        region = "α + γ / γ + Fe₃C transition field (schematic)"
    elif abs(c - EUTECTOID_C) < 1e-9:
        region = "Pearlite (eutectoid transformation product)"
    elif c < EUTECTOID_C:
        region = "Proeutectoid ferrite + pearlite"
    else:
        region = "Pearlite + proeutectoid cementite"

    # Below A1: lever rule on eutectoid tie-line gives microconstituent fractions.
    result = {"region": region, "a3_c": a3, "acm_c": acm, "fractions": {},
              "description": "Equilibrium/slow-cooling teaching estimate. The diagram and boundaries are schematic."}
    if temperature_c <= EUTECTOID_T:
        if c < EUTECTOID_C:
            ferrite = (EUTECTOID_C - c) / (EUTECTOID_C - FERRITE_MAX_C)
            pearlite = 1 - ferrite
            result["fractions"] = {"Proeutectoid ferrite": ferrite * 100, "Pearlite": pearlite * 100}
        elif c > EUTECTOID_C:
            cementite = (c - EUTECTOID_C) / (CEMENTITE_C - EUTECTOID_C)
            pearlite = 1 - cementite
            result["fractions"] = {"Pearlite": pearlite * 100, "Proeutectoid cementite": cementite * 100}
        else:
            result["fractions"] = {"Pearlite": 100.0}
    else:
        result["fractions"] = {"Not calculated": 0.0}
        result["description"] += " Lever-rule fractions are not supplied above the eutectoid line in this MVP."
    return result


def heatlab(carbon_wt, treatment, cooling, manganese=0.0, nickel=0.0, chromium=0.0, molybdenum=0.0):
    if not 0 <= carbon_wt <= 2.14:
        raise ValueError("Carbon must be between 0 and 2.14 wt%.")
    treatments = {"Annealing": ("Coarse/softer ferrite-pearlite expected", "Lower hardness; improved ductility"),
                  "Normalizing": ("Finer ferrite-pearlite expected", "Generally higher strength/hardness than annealed condition"),
                  "Quenching": ("Martensite may form, depending on section size and hardenability", "High hardness / lower ductility trend")}
    if treatment not in treatments:
        raise ValueError("Select Annealing, Normalizing, or Quenching.")
    if cooling not in ["Furnace", "Air", "Oil", "Water"]:
        raise ValueError("Select a listed cooling condition.")
    if min(manganese, nickel, chromium, molybdenum) < 0:
        raise ValueError("All alloy contents must be zero or positive.")
    micro, prop = treatments[treatment]
    if treatment == "Annealing":
        micro = "Slow furnace cooling: coarse ferrite + pearlite expected (for suitable plain-carbon steel)."
    elif treatment == "Normalizing":
        micro = "Air cooling: relatively finer ferrite + pearlite expected (for suitable plain-carbon steel)."
    else:
        micro = "Rapid cooling: martensite may form; actual result depends on alloy, geometry and quench severity."
        if carbon_wt < 0.20:
            micro += " Low-carbon steel warning: attainable hardening is limited."
    ms = 539 - 423*carbon_wt - 30.4*manganese - 17.7*nickel - 12.1*chromium - 7.5*molybdenum
    return {"microstructure": micro, "property_trend": prop, "ms_c": ms,
            "note": "Expected trend only — not a measured hardness or a full CCT/TTT simulation."}


def corrosion_weight_loss(weight_loss_mg, area_cm2, time_hours, density_g_cm3):
    for n, v in [("Weight loss", weight_loss_mg), ("Area", area_cm2), ("Exposure time", time_hours), ("Density", density_g_cm3)]:
        _positive(n, v)
    # Standard weight-loss expression with the stated units.
    return 87.6 * weight_loss_mg / (density_g_cm3 * area_cm2 * time_hours)


def corrosion_current(i_corr_uA_cm2, equivalent_weight, density_g_cm3):
    for n, v in [("Corrosion current density", i_corr_uA_cm2), ("Equivalent weight", equivalent_weight), ("Density", density_g_cm3)]:
        _positive(n, v)
    return 3.27e-3 * i_corr_uA_cm2 * equivalent_weight / density_g_cm3

# Illustrative potential table only; replace with advisor-approved values for the chosen electrolyte.
GALVANIC = {"Magnesium": -1.60, "Zinc": -1.03, "Aluminium": -0.80, "Carbon steel": -0.60,
            "Cast iron": -0.55, "Tin": -0.14, "Lead": -0.13, "Copper": 0.34,
            "Brass": 0.30, "Bronze": 0.25, "Stainless steel (passive)": 0.20}


def galvanic_check(metal_a, metal_b, area_a_cm2, area_b_cm2):
    if metal_a not in GALVANIC or metal_b not in GALVANIC:
        raise ValueError("Choose metals from the built-in illustrative galvanic list.")
    _positive("Area A", area_a_cm2); _positive("Area B", area_b_cm2)
    if metal_a == metal_b:
        return {"difference_v": 0.0, "anode": "No dissimilar-metal pair", "risk": "Low", "warning": "Same selected material."}
    va, vb = GALVANIC[metal_a], GALVANIC[metal_b]
    anode, anode_area, cathode_area = (metal_a, area_a_cm2, area_b_cm2) if va < vb else (metal_b, area_b_cm2, area_a_cm2)
    dv = abs(va-vb)
    risk = "Low" if dv < 0.25 else ("Moderate" if dv < 0.50 else "High")
    warning = "Small-anode/large-cathode area combination can accelerate attack." if anode_area < cathode_area else "Area ratio is less unfavorable, but galvanic attack is still possible."
    return {"difference_v": dv, "anode": anode, "risk": risk, "warning": warning + " Risk depends strongly on electrolyte and surface condition."}


def ecolab(scrap_mass_kg, metal_content_pct, recovery_eff_pct):
    _positive("Scrap mass", scrap_mass_kg)
    if not 0 <= metal_content_pct <= 100 or not 0 <= recovery_eff_pct <= 100:
        raise ValueError("Metal content and recovery efficiency must each be from 0 to 100%.")
    contained = scrap_mass_kg * metal_content_pct / 100
    recovered = contained * recovery_eff_pct / 100
    return {"contained_kg": contained, "recovered_kg": recovered, "loss_kg": contained-recovered}


FAILURE_RULES = {
    "Cracking": ("Fatigue / brittle or overload cracking", "Crack morphology, loading history and fracture surface are needed to distinguish mechanisms.", ["Fractography", "Metallography", "Load-history review"]),
    "High hardness": ("Quench-related hardening or brittle microstructure", "High hardness can be consistent with martensitic transformation, but is not unique evidence.", ["Hardness mapping", "Metallography", "Heat-treatment record"]),
    "Corrosion damage": ("Uniform, pitting or galvanic corrosion", "Corrosion morphology and environment help narrow the mechanism.", ["Visual inspection", "Chemical/environment analysis", "Cross-section microscopy"]),
    "Wear": ("Abrasive or adhesive wear", "Surface grooves, transferred material and contact conditions are relevant evidence.", ["Wear-track microscopy", "Surface roughness", "Contact-condition review"]),
    "High temperature exposure": ("Oxidation, creep or thermal degradation", "Temperature and duration may contribute to oxidation or time-dependent damage.", ["Oxide analysis", "Metallography", "Service-temperature history"]),
    "Sudden overload": ("Ductile overload or brittle fracture", "A single high load can produce fracture; inspect deformation and fracture features.", ["Fractography", "Mechanical testing", "Design-load review"])
}


def autopsy(selected_symptoms):
    if not selected_symptoms:
        return []
    results = []
    for symptom in selected_symptoms:
        if symptom in FAILURE_RULES:
            mechanism, why, tests = FAILURE_RULES[symptom]
            results.append({"symptom": symptom, "possible_mechanism": mechanism, "why": why, "investigations": tests})
    return results
