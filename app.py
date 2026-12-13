import json
from datetime import datetime
from io import BytesIO

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps, ImageFilter

from core.phasediagram import analyze as pd_analyze, plot_diagram, render_micro, C_CEM
from core import prep
from core.engineering import (phaselab, heatlab, corrosion_weight_loss,
    corrosion_current, galvanic_check, ecolab, autopsy, GALVANIC)

st.set_page_config(page_title="MAT-VERSE | Materials Engineering", page_icon="assets/mat_verse_icon.png", layout="wide")

# === SHARED APP STYLE ===
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600&family=Playfair+Display:ital,wght@0,600;1,500&display=swap');
.main {background: linear-gradient(180deg,#f7faff 0%,#ffffff 55%);}
.block-container {padding-top: 1.5rem; max-width: 1450px;}
.hero {padding: 1.5rem 1.8rem; border-radius: 18px; background: linear-gradient(115deg,#10233f,#155e91); color:white; margin-bottom:1rem;}
.hero h1 {color:white; font-size:2.5rem; margin:0; letter-spacing:1px;}
.hero p {color:#dcecff; margin:.35rem 0 0 0;}
.credits {margin:1rem 0 1.2rem 0; padding:1.4rem 1.6rem; border-radius:18px; background:linear-gradient(135deg,#0b1d36,#14507f); color:#fff; text-align:center; box-shadow:0 6px 22px rgba(16,35,63,.25); border:1px solid rgba(255,215,130,.35);}
.credits .ttl {font-family:'Cinzel','Georgia',serif; letter-spacing:4px; font-size:.95rem; color:#f3d98b; margin-bottom:.7rem;}
.credits .row {font-family:'Playfair Display','Georgia',serif; font-size:1.25rem; line-height:1.9; color:#ffffff;}
.credits .dot {color:#f3d98b; margin:0 .55rem;}
.credits .sup {margin-top:.9rem; padding-top:.8rem; border-top:1px solid rgba(255,255,255,.25); font-family:'Cinzel','Georgia',serif; font-size:1.05rem; color:#f3d98b;}
.credits .inst {font-family:'Playfair Display','Georgia',serif; font-style:italic; font-size:.95rem; color:#dcecff; margin-top:.25rem;}
.small-note {color:#52657b;font-size:.9rem;}
</style>""", unsafe_allow_html=True)

if "journey" not in st.session_state:
    st.session_state.journey = {}

st.sidebar.image("assets/mat_verse_icon.png", width=112)
st.sidebar.markdown("## MAT-VERSE")
st.sidebar.caption("Materials Engineering Virtual Intelligence & Simulation Environment")
page = st.sidebar.radio("APPLICATION MODULES", ["Home Dashboard", "PhaseLab", "HeatLab", "CorroLab", "MicroLab", "Autopsy", "EcoLab", "Material Journey"])
st.sidebar.divider()
st.sidebar.caption("CSC-214 • B.Sc. Metallurgy & Materials Engineering")
st.sidebar.caption("Supervisor: Dr.-Ing. Waseem Amin")
st.sidebar.caption("Institute of Metallurgy and Materials Engineering, University of the Punjab, Lahore")
st.sidebar.caption("Educational prototype | Estimate & screening support only")


def header(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)
    st.info("Educational engineering tool. Outputs are estimates/screening guidance, not laboratory measurements or certified industrial diagnoses.")


AUTHORS = [["Syed Shehsawar Hussain Rizvi","Tooba Malik","Saman Fatima"],
           ["Syed Ali Husnain Bukhari","Mehreen Irfan","Ayesha Iqbal"],
           ["Muhammad Ismail Ayyan","Hassan Jamil","Amina Minahil"]]
SUPERVISOR = "Dr.-Ing. Waseem Amin"


def credits_block():
    rows = "".join('<div class="row">' + '<span class="dot">•</span>'.join(r) + '</div>' for r in AUTHORS)
    st.markdown(f'''<div class="credits"><div class="ttl">DEVELOPED BY</div>{rows}
<div class="sup">Supervisor: {SUPERVISOR}</div>
<div class="inst">Institute of Metallurgy and Materials Engineering<br>University of the Punjab, Lahore, Punjab, Pakistan</div></div>''', unsafe_allow_html=True)


def save_result(key, result):
    st.session_state.journey[key] = {"timestamp": datetime.now().isoformat(timespec="seconds"), "result": result}


def plot_fe_c(carbon, temp):
    # Schematic steel-region diagram: lines are simplified, not a digitized equilibrium chart.
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot([0, .76], [912, 727], linewidth=2.4, label="A3 (schematic)")
    ax.plot([.76, 2.14], [727, 1147], linewidth=2.4, label="Acm (schematic)")
    ax.axhline(727, linestyle="--", alpha=.65, label="Eutectoid temperature: 727 °C")
    ax.axvline(.76, linestyle=":", alpha=.65, label="Eutectoid composition: 0.76 wt% C")
    ax.scatter([carbon], [temp], s=110, marker="o", edgecolor="black", zorder=5, label="Your input")
    ax.set(xlim=(0,2.14), ylim=(20,1000), xlabel="Carbon composition (wt% C)", ylabel="Temperature (°C)", title="Fe–C steel region — simplified teaching schematic")
    ax.grid(alpha=.22); ax.legend(fontsize=8, loc="upper right"); fig.tight_layout()
    return fig

if page == "Home Dashboard":
    st.image("assets/mat_verse_brand_poster.png", use_container_width=True)
    header("MAT-VERSE", "From Material Design to Failure — One Digital Materials Engineering Environment.")
    credits_block()
    st.markdown("### One material. Six engineering laboratories. One connected journey.")
    cards = [("🔬 PhaseLab", "Live Fe–Fe₃C phase diagram, phases, Lever Rule fractions and schematic microstructure."),
             ("🔥 HeatLab", "Heat-treatment scenarios, expected microstructure and Ms estimate."),
             ("🧪 CorroLab", "Weight-loss/current-density corrosion rate and galvanic screening."),
             ("🔍 MicroLab", "Grinding-paper (grit) advisor from a sample photo + micrograph analysis."),
             ("🩺 Autopsy", "Evidence-linked screening of possible failure mechanisms."),
             ("♻️ EcoLab", "Contained metal, recovery and material-loss calculations.")]
    cols = st.columns(3)
    for i,(name,desc) in enumerate(cards):
        with cols[i%3]:
            with st.container(border=True):
                st.subheader(name); st.write(desc)
    st.markdown("### Material Journey")
    st.markdown("**Material Input → Phase Behavior → Heat Treatment → Microstructure → Service/Corrosion → Failure Investigation → Recycling/Recovery**")
    st.success("Choose any laboratory from the sidebar to begin. Each module stores its latest result in Material Journey.")
    st.caption("Prototype scope follows the uploaded MAT-VERSE proposal. MicroLab is a controlled threshold demonstration; advanced grain-boundary recognition is not claimed.")

elif page == "PhaseLab":
    header("PHASELAB", "Live Fe–Fe₃C phase diagram: phases, fractions and microstructure update automatically")
    left,right = st.columns([1,2.2])
    for k, v in (("c_s", 0.45), ("c_n", 0.45), ("t_s", 25), ("t_n", 25.0)):
        st.session_state.setdefault(k, v)
    def _sync(src, dst, cast=float):
        st.session_state[dst] = cast(st.session_state[src])
    with left:
        st.slider("Carbon (wt% C)", 0.0, C_CEM, key="c_s", step=0.01, on_change=_sync, args=("c_s", "c_n"))
        st.number_input("…or type carbon (wt% C)", 0.0, C_CEM, key="c_n", step=0.01, on_change=_sync, args=("c_n", "c_s"))
        st.slider("Temperature (°C)", 20, 1600, key="t_s", step=5, on_change=_sync, args=("t_s", "t_n"))
        st.number_input("…or type temperature (°C)", 20.0, 1600.0, key="t_n", step=5.0, on_change=lambda: st.session_state.update(t_s=int(st.session_state["t_n"])))
        zoom = st.toggle("Zoom on steel region (0–2.3 % C)", value=False)
    c, t = float(st.session_state['c_s']), float(st.session_state['t_s'])
    try:
        r = pd_analyze(c, t)
        save_result("PhaseLab", {"carbon_wt_pct": c, "temperature_c": t, "region": r["region"], "phases": r["phases"], "microconstituents": r["micro"]})
        with right:
            st.subheader(r["region"] + (f"  •  {r['class']}" if r["class"] else ""))
            st.pyplot(plot_diagram(c, t, zoom))
        st.info(r["text"])
        p1, p2 = st.columns(2)
        with p1:
            st.markdown("#### Phases present (lever rule)")
            for name, val in r["phases"].items(): st.metric(name, f"{val:.1f} %")
            if r["tie"]: st.caption(f"Tie-line ends at {r['tie'][0]:.3f} and {r['tie'][1]:.3f} wt% C. Fraction = opposite lever arm / total tie-line.")
        with p2:
            st.markdown("#### Microconstituents (slow cooling)")
            if r["micro"]:
                for name, val in r["micro"].items(): st.metric(name, f"{val:.1f} %")
            else: st.write("Microconstituents form only after cooling below 727 °C. Lower the temperature to see them.")
        st.markdown("#### Schematic microstructure")
        img, _ = render_micro(c, t)
        st.image(img, caption=f"Schematic microstructure at {c:.2f} wt% C, {t:.0f} °C (equilibrium / slow cooling). Not a real micrograph.", width=420)
    except ValueError as e: right.error(str(e))
    with st.expander("Equations, assumptions & limitations"):
        st.latex(r"W_{\alpha}=\frac{C_{Fe_3C}-C_0}{C_{Fe_3C}-C_{\alpha}}\qquad W_{pearlite}=\frac{C_0-0.022}{0.76-0.022}\ (\text{hypoeutectoid})")
        st.write("Diagram uses standard textbook Fe–Fe₃C critical points (A1 727 °C, eutectoid 0.76, eutectic 1147 °C at 4.30, peritectic 1493 °C). Boundaries are straight-line teaching approximations. Equilibrium / very slow cooling only; quenching, alloying elements and the stable Fe–graphite system are not modelled.")

elif page == "HeatLab":
    header("HEATLAB", "Heat-treatment decision support for selected steel scenarios")
    a,b = st.columns(2)
    with a:
        c = st.number_input("Carbon (wt% C)",0.0,2.14,.45,.01)
        treatment = st.selectbox("Treatment",["Annealing","Normalizing","Quenching"])
        cooling = st.selectbox("Cooling condition",["Furnace","Air","Oil","Water"])
    with b:
        mn=st.number_input("Manganese (wt%)",0.0,5.0,.70,.01)
        ni=st.number_input("Nickel (wt%)",0.0,5.0,0.0,.01)
        cr=st.number_input("Chromium (wt%)",0.0,5.0,0.0,.01)
        mo=st.number_input("Molybdenum (wt%)",0.0,5.0,0.0,.01)
    if st.button("Evaluate Treatment",type="primary"):
        try:
            r=heatlab(c,treatment,cooling,mn,ni,cr,mo); save_result("HeatLab",{"carbon_wt_pct":c,"treatment":treatment,"cooling":cooling,**r})
            st.subheader("Expected transformation / microstructure")
            st.write(r["microstructure"]); st.metric("Andrews Ms estimate",f"{r['ms_c']:.1f} °C")
            st.write("**Property trend:**",r["property_trend"]); st.warning(r["note"])
        except ValueError as e: st.error(str(e))
    with st.expander("Model assumptions"):
        st.write("Treatment descriptions are qualitative trends for suitable plain-carbon steels. Ms uses the Andrews approximation: Ms = 539 − 423C − 30.4Mn − 17.7Ni − 12.1Cr − 7.5Mo (all composition values in wt%). Verify applicability and constants with the course advisor. No hardness value is predicted.")

elif page == "CorroLab":
    header("CORROLAB", "Corrosion-rate calculator and galvanic compatibility screening")
    tab1,tab2=st.tabs(["Weight-loss rate","Galvanic screening"])
    with tab1:
        c1,c2=st.columns(2)
        with c1:
            w=st.number_input("Weight loss (mg)",min_value=0.0,value=50.0,step=1.0)
            area=st.number_input("Exposed area (cm²)",min_value=0.0,value=10.0,step=.5)
        with c2:
            hours=st.number_input("Exposure time (hours)",min_value=0.0,value=240.0,step=1.0)
            rho=st.number_input("Density (g/cm³)",min_value=0.0,value=7.85,step=.05)
        if st.button("Calculate Corrosion Rate",type="primary"):
            try:
                rate=corrosion_weight_loss(w,area,hours,rho); save_result("CorroLab",{"rate_mm_per_year":rate,"method":"weight loss"})
                st.metric("Corrosion rate",f"{rate:.5f} mm/year")
                if rate>1: st.warning("High calculated rate: verify units, exposure data and test conditions.")
                st.caption("CR = 87.6 W / (ρ A t); W in mg, ρ in g/cm³, A in cm², t in hours.")
            except ValueError as e: st.error(str(e))
    with tab2:
        names=list(GALVANIC.keys())
        g1,g2=st.columns(2)
        with g1:
            ma=st.selectbox("Material A",names,index=3); aa=st.number_input("Area A (cm²)",min_value=.01,value=10.0)
        with g2:
            mb=st.selectbox("Material B",names,index=7); ab=st.number_input("Area B (cm²)",min_value=.01,value=10.0)
        if st.button("Check Galvanic Pair"):
            try:
                r=galvanic_check(ma,mb,aa,ab); save_result("CorroLab",{"material_a":ma,"material_b":mb,**r})
                st.metric("Potential difference",f"{r['difference_v']:.3f} V"); st.metric("Screening risk",r["risk"]); st.write("**Likely anode:**",r["anode"]); st.warning(r["warning"])
            except ValueError as e: st.error(str(e))
        st.caption("Built-in potentials are illustrative placeholders. Replace with advisor-approved EMF/galvanic-series values for the relevant electrolyte before scientific submission.")
    with st.expander("Electrochemical pathway"):
        st.write("An optional current-density equation is implemented in core/engineering.py: CR = 3.27 × 10⁻³ × i_corr × EW / ρ. The GUI currently exposes the weight-loss pathway and galvanic screen.")

elif page == "MicroLab":
    header("MICROLAB", "Digital metallography — controlled threshold-based area fraction")
    tab_a, tab_b = st.tabs(["🧼 Sample prep advisor (grinding)", "🔬 Micrograph threshold analysis"])
    with tab_b:
        st.write("Upload a metallographic image. Select a grayscale threshold to separate dark features from the background. Calibrate the scale to report physical dimensions; area fraction itself is a pixel-area estimate.")
        file=st.file_uploader("Upload micrograph",type=["png","jpg","jpeg","tif","tiff"])
        threshold=st.slider("Grayscale threshold (0 = black, 255 = white)",0,255,110)
        scale=st.number_input("Scale (µm per pixel; enter 0 if unknown)",min_value=0.0,value=0.0,step=.01,format="%.4f")
        if file:
            try:
                img=Image.open(file).convert("RGB")
                gray=ImageOps.grayscale(img)
                arr=np.array(gray)
                mask=arr<threshold
                pct=float(mask.mean()*100)
                overlay=np.array(img).copy(); overlay[mask]=[255,40,40]
                c1,c2=st.columns(2)
                with c1: st.image(img,caption="Original micrograph",use_container_width=True)
                with c2: st.image(overlay,caption="Threshold overlay (red = pixels below threshold)",use_container_width=True)
                st.metric("Dark-feature area fraction",f"{pct:.2f}%")
                st.metric("Threshold used",str(threshold))
                if scale>0:
                    st.metric("Image width",f"{img.width*scale:.2f} µm")
                    st.metric("Image height",f"{img.height*scale:.2f} µm")
                else: st.warning("No scale calibration entered. Physical dimensions are withheld; only pixel area fraction is shown.")
                st.caption("Method limitation: thresholding is sensitive to etching, illumination, contrast and polishing. Red pixels are not automatically a verified phase identification or porosity measurement.")
                if st.button("Save MicroLab Result"):
                    save_result("MicroLab",{"dark_area_fraction_pct":pct,"threshold":threshold,"scale_um_per_pixel":scale or None,"image_size_px":[img.width,img.height]})
            except Exception as e: st.error(f"Could not process this image: {e}")
        else: st.info("No image uploaded yet. You can test with a clear, evenly illuminated micrograph.")


    with tab_a:
        st.write("Upload a photo of your sample surface, say which grit paper you used last, and MAT-VERSE tells you which paper to use next.")
        pf = st.file_uploader("Photo of sample surface", type=["png","jpg","jpeg"], key="prep_photo")
        cA, cB = st.columns(2)
        with cA: last = st.selectbox("Last grit you finished (P-number)", prep.GRITS, index=2)
        with cB: hist = st.multiselect("Grits already used (optional, to check for skipped steps)", prep.GRITS, default=[80,120])
        metrics = None
        if pf:
            try:
                photo = Image.open(pf); photo.load(); metrics, ov = prep.photo_metrics(photo)
                i1, i2 = st.columns(2)
                with i1: st.image(photo, caption="Your photo", use_container_width=True)
                with i2: st.image(ov, caption="Red = rust/corrosion-coloured pixels", use_container_width=True)
                m1, m2, m3 = st.columns(3)
                m1.metric("Rust area", f"{metrics['rust_pct']:.1f}%"); m2.metric("Roughness index", f"{metrics['roughness']:.3f}"); m3.metric("Scratch alignment", f"{metrics['coherence']:.2f}")
            except Exception as ex: st.error(f"Could not read photo: {ex}")
        adv = prep.advise(last, metrics, sorted(hist) if len(hist) > 1 else None)
        if adv["stage_label"]: st.write("**Surface looks like:**", adv["stage_label"])
        if adv["action"]: st.warning(adv["action"])
        if adv["next_grit"]: st.success(f"Next paper: **P{adv['next_grit']}**")
        for n_ in adv["notes"]: st.error(n_)
        st.markdown("#### Remaining plan")
        st.write(" → ".join(f"P{g}" for g in adv["plan"]) + "  → " + " → ".join(adv["final"]))
        with st.expander("Grinding rules (read once)"):
            for r_ in adv["rules"]: st.write("• " + r_)
        st.caption("Photo scoring is a screening estimate: it depends on lighting and camera. Final check is always by eye or low-power microscope: one uniform scratch direction, no old scratches left.")

elif page == "Autopsy":
    header("AUTOPSY", "Explainable failure-mechanism screening")
    symptoms=st.multiselect("Select observed symptoms / service conditions",["Cracking","High hardness","Corrosion damage","Wear","High temperature exposure","Sudden overload"])
    if st.button("Run Failure Screening",type="primary"):
        results=autopsy(symptoms); save_result("Autopsy",{"selected_symptoms":symptoms,"possible_mechanisms":results})
        if not results: st.info("Select at least one symptom to begin screening.")
        for r in results:
            with st.container(border=True):
                st.subheader("Possible mechanism: "+r["possible_mechanism"])
                st.write("**Matched observation:**",r["symptom"])
                st.write("**WHY considered?**",r["why"])
                st.write("**Recommended investigations:**",", ".join(r["investigations"]))
        st.warning("These are hypotheses for investigation, not a definitive failure diagnosis.")

elif page == "EcoLab":
    header("ECOLAB", "Metal recycling, recovery and material-loss analyzer")
    a,b,c=st.columns(3)
    with a: mass=st.number_input("Scrap mass (kg)",min_value=0.0,value=100.0,step=5.0)
    with b: content=st.number_input("Metal content (%)",0.0,100.0,85.0,1.0)
    with c: eff=st.number_input("Recovery efficiency (%)",0.0,100.0,92.0,1.0)
    if st.button("Analyze Recovery",type="primary"):
        try:
            r=ecolab(mass,content,eff); save_result("EcoLab",{"scrap_mass_kg":mass,"metal_content_pct":content,"recovery_efficiency_pct":eff,**r})
            x,y,z=st.columns(3)
            x.metric("Contained metal",f"{r['contained_kg']:.3f} kg"); y.metric("Recovered metal",f"{r['recovered_kg']:.3f} kg"); z.metric("Metal loss",f"{r['loss_kg']:.3f} kg")
            fig,ax=plt.subplots(); ax.bar(["Recovered","Loss"],[r['recovered_kg'],r['loss_kg']]); ax.set_ylabel("Mass (kg)"); ax.set_title("Metal recovery balance"); st.pyplot(fig)
            st.caption("Contained = scrap mass × metal content; recovered = contained × recovery efficiency; loss = contained − recovered.")
        except ValueError as e: st.error(str(e))
    st.caption("No carbon-footprint or energy-saving claim is generated because no validated environmental dataset was supplied.")

elif page == "Material Journey":
    header("MATERIAL JOURNEY MODE", "A connected summary of the material's latest module analyses")
    stages=["PhaseLab","HeatLab","MicroLab","CorroLab","Autopsy","EcoLab"]
    for stage in stages:
        with st.container(border=True):
            st.subheader(stage)
            if stage in st.session_state.journey:
                item=st.session_state.journey[stage]
                st.caption("Last run: "+item["timestamp"])
                st.json(item["result"])
            else: st.info("This stage has not been analyzed in this session.")
    payload=json.dumps(st.session_state.journey,indent=2,default=str)
    st.download_button("Download Material Journey Summary (JSON)",payload,file_name="mat_verse_journey.json",mime="application/json")
    st.caption("Journey Mode summarizes analyses performed in this browser session; it does not automatically infer unmeasured material properties between modules.")

st.divider()
st.caption("Developed by Syed Shehsawar Hussain Rizvi, Tooba Malik, Saman Fatima, Syed Ali Husnain Bukhari, Ayesha Iqbal, Mehreen Irfan, Muhammad Ismail Ayyan, Hassan Jamil, Amina Minahil • Supervisor: Dr.-Ing. Waseem Amin")
st.caption("MAT-VERSE • CSC-214 • Prototype build | Verify all constants, equations and datasets with the course advisor before final engineering use.")
