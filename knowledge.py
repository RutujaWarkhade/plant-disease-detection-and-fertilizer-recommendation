"""Knowledge base: disease treatment + fertilizer recommendations (general agronomy guidance)."""
import re

PLANTS = {
    "Apple":      {"npk": "Balanced 10-10-10 in early spring (split into 2 doses)", "tip": "Add calcium (gypsum) and boron if fruit quality is poor."},
    "Cherry":     {"npk": "Low-nitrogen 5-10-10 after fruit set", "tip": "Avoid late-season nitrogen; it weakens winter hardiness."},
    "Corn":       {"npk": "High nitrogen: Urea in 2-3 split doses + DAP at sowing", "tip": "Apply zinc sulphate if leaves show pale-yellow stripes."},
    "Grape":      {"npk": "Potassium-rich 10-10-20 + moderate nitrogen", "tip": "Add magnesium if interveinal yellowing appears."},
    "Peach":      {"npk": "Balanced 10-10-10 in spring + zinc spray", "tip": "Split nitrogen into 2 applications."},
    "Pepper":     {"npk": "5-10-10 at flowering, nitrogen at planting", "tip": "Add calcium to prevent blossom-end rot."},
    "Potato":     {"npk": "10-20-20 (high P and K) at planting", "tip": "Potassium improves tuber quality and disease tolerance."},
    "Squash":     {"npk": "10-10-10 at planting, then low-N / high-K at flowering", "tip": "Side-dress with compost mid-season."},
    "Strawberry": {"npk": "Low-nitrogen 10-10-10 (small doses)", "tip": "Excess nitrogen gives leaves but little fruit."},
    "Tomato":     {"npk": "19-19-19 for growth, then 5-10-10 / potash at flowering", "tip": "Add calcium nitrate to avoid blossom-end rot."},
}

# order matters: more specific keywords first
DISEASES = [
    ("healthy", dict(name="Healthy", severity="None",
        treatment="No disease detected. Keep up good irrigation, spacing and field hygiene.",
        fertilizer=None)),
    ("cedar_apple_rust", dict(name="Cedar Apple Rust", severity="Medium",
        treatment="Remove nearby juniper/cedar hosts, spray myclobutanil or mancozeb at pink-bud stage.",
        fertilizer="Balanced NPK + extra potassium to harden tissue. Avoid excess nitrogen.")),
    ("scab", dict(name="Apple Scab", severity="Medium",
        treatment="Rake and destroy fallen leaves, spray captan or sulfur fungicide from green-tip stage.",
        fertilizer="Balanced 10-10-10 with calcium. Do not over-apply nitrogen.")),
    ("black_rot", dict(name="Black Rot", severity="High",
        treatment="Prune and burn infected wood/mummified fruit, spray mancozeb or captan.",
        fertilizer="Potassium-rich fertilizer (MOP) and reduced nitrogen.")),
    ("northern_leaf_blight", dict(name="Northern Leaf Blight", severity="Medium",
        treatment="Use resistant hybrids, rotate crops, spray propiconazole or azoxystrobin if severe.",
        fertilizer="Balanced NPK; avoid excess nitrogen. Add potash for stalk strength.")),
    ("cercospora", dict(name="Gray Leaf Spot (Cercospora)", severity="Medium",
        treatment="Crop rotation, tillage to bury residue, fungicide (strobilurin) at tasseling if needed.",
        fertilizer="Balanced N-P-K with enough potassium; avoid over-fertilising with nitrogen.")),
    ("rust", dict(name="Common Rust", severity="Medium",
        treatment="Plant resistant hybrids, apply mancozeb/azoxystrobin when pustules appear early.",
        fertilizer="Balanced NPK with potassium; maintain steady nitrogen supply.")),
    ("esca", dict(name="Esca (Black Measles)", severity="High",
        treatment="No cure: prune infected wood in dry weather, disinfect tools, remove badly infected vines.",
        fertilizer="Moderate nitrogen + potassium and magnesium to keep vines vigorous.")),
    ("leaf_blight", dict(name="Leaf Blight (Isariopsis Leaf Spot)", severity="Medium",
        treatment="Improve canopy airflow, spray copper-based or mancozeb fungicide.",
        fertilizer="Potassium-rich fertilizer; avoid heavy nitrogen.")),
    ("leaf_scorch", dict(name="Leaf Scorch", severity="Medium",
        treatment="Remove infected leaves, avoid overhead watering, spray captan or copper fungicide.",
        fertilizer="Low-nitrogen balanced fertilizer; add potassium.")),
    ("powdery_mildew", dict(name="Powdery Mildew", severity="Medium",
        treatment="Spray sulfur or potassium bicarbonate, improve airflow, avoid wetting leaves late in the day.",
        fertilizer="Reduce nitrogen (soft growth is more susceptible); add potassium and silicon if available.")),
    ("early_blight", dict(name="Early Blight", severity="Medium",
        treatment="Remove lower infected leaves, rotate crops, spray chlorothalonil or mancozeb every 7-10 days.",
        fertilizer="Balanced NPK with adequate nitrogen (nitrogen-starved plants get worse) + potash.")),
    ("late_blight", dict(name="Late Blight", severity="Very High",
        treatment="Remove and destroy infected plants, spray metalaxyl + mancozeb or copper fungicide immediately.",
        fertilizer="Reduce nitrogen; apply potash (MOP) and phosphorus to strengthen plant resistance.")),
    ("bacterial_spot", dict(name="Bacterial Spot", severity="High",
        treatment="Use copper-based bactericide, disease-free seed, avoid overhead irrigation and handling wet plants.",
        fertilizer="Balanced NPK + calcium; avoid excess nitrogen.")),
    ("leaf_mold", dict(name="Leaf Mold", severity="Medium",
        treatment="Reduce humidity, improve ventilation, spray chlorothalonil or copper fungicide.",
        fertilizer="Balanced fertilizer with extra potassium; avoid excess nitrogen.")),
    ("septoria", dict(name="Septoria Leaf Spot", severity="Medium",
        treatment="Remove infected leaves, mulch soil, spray chlorothalonil or mancozeb.",
        fertilizer="Balanced NPK + potassium; keep nitrogen moderate.")),
    ("spider_mites", dict(name="Spider Mites", severity="Medium",
        treatment="Spray neem oil / insecticidal soap or miticide (abamectin); increase humidity and wash leaves.",
        fertilizer="Avoid excess nitrogen (it boosts mite populations); add potassium.")),
    ("target_spot", dict(name="Target Spot", severity="Medium",
        treatment="Improve airflow, remove infected leaves, spray azoxystrobin or chlorothalonil.",
        fertilizer="Balanced NPK with potassium; do not over-fertilise with nitrogen.")),
    ("yellow_leaf_curl", dict(name="Yellow Leaf Curl Virus", severity="Very High",
        treatment="No cure: remove infected plants, control whiteflies (yellow sticky traps, imidacloprid), use resistant varieties.",
        fertilizer="Balanced NPK + potassium and micronutrients to help plant recover; avoid excess nitrogen.")),
    ("mosaic_virus", dict(name="Mosaic Virus", severity="High",
        treatment="No cure: remove infected plants, disinfect tools/hands, control aphids, use certified seed.",
        fertilizer="Balanced NPK with micronutrients (Zn, Mn); no excess nitrogen.")),
]

SOIL_ADVICE = {
    "N": {"Low": "Apply nitrogen (Urea / Ammonium sulphate).",
          "Medium": "Maintain with a balanced NPK dose.",
          "High": "Skip nitrogen this cycle; excess N increases disease risk."},
    "P": {"Low": "Apply phosphorus (DAP / Single Super Phosphate).",
          "Medium": "Maintain with a small P dose at planting.",
          "High": "No phosphorus needed now."},
    "K": {"Low": "Apply potassium (MOP / Sulphate of Potash).",
          "Medium": "Maintain with a balanced dose.",
          "High": "No potassium needed now."},
}

def _norm(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")

def parse_class(cls):
    """'Tomato___Early_blight' -> ('Tomato', 'Early blight')"""
    parts = cls.split("___")
    plant = parts[0]
    disease = parts[1] if len(parts) > 1 else ""
    return plant, disease.replace("_", " ").strip()

def get_advice(cls):
    plant, disease = parse_class(cls)
    dn = _norm(disease)
    info = None
    for kw, d in DISEASES:
        if kw in dn:
            info = dict(d); break
    if info is None:
        info = dict(name=disease or "Unknown", severity="Unknown",
                    treatment="Consult your local agriculture extension officer.",
                    fertilizer=None)
    p = PLANTS.get(plant, {"npk": "Balanced NPK", "tip": ""})
    if info["fertilizer"] is None:   # healthy plant -> normal crop nutrition
        info["fertilizer"] = f"Regular schedule for {plant}: {p['npk']}. {p['tip']}"
    else:
        info["fertilizer"] += f"  (Normal {plant} schedule: {p['npk']})"
    info["plant"] = plant
    info["healthy"] = (info["name"] == "Healthy")
    return info
