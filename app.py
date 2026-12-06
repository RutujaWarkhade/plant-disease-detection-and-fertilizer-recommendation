import json, os
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image
from knowledge import get_advice, PLANTS, SOIL_ADVICE, parse_class

st.set_page_config(page_title="Plant Doctor", page_icon="🌿", layout="wide")

@st.cache_resource
def load_model():
    import tensorflow as tf
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
    model = tf.keras.models.load_model(
        "model.keras",
        custom_objects={"preprocess_input": preprocess_input},
        safe_mode=False,
    )
    names = json.load(open("class_names.json"))
    return model, names

def predict(model, names, img):
    arr = np.array(img.convert("RGB").resize((224, 224)), dtype="float32")[None]
    probs = model.predict(arr, verbose=0)[0]
    top = probs.argsort()[::-1][:3]
    return [(names[i], float(probs[i])) for i in top]

# ---------- sidebar ----------
st.sidebar.title("🌿 Plant Doctor")
page = st.sidebar.radio("Menu", ["🔍 Detect Disease", "🧪 Fertilizer Guide", "ℹ️ About"])
if os.path.exists("metrics.json"):
    m = json.load(open("metrics.json"))
    st.sidebar.metric("Model validation accuracy", f"{m['val_accuracy']*100:.1f}%")
    st.sidebar.caption(f"{m['classes']} classes • 10 plants")

# ---------- page 1 ----------
if page == "🔍 Detect Disease":
    st.title("🌿 Plant Disease Detection & Fertilizer Recommendation")
    st.write("Upload a leaf photo (or use the camera) and get the disease, treatment and fertilizer advice.")

    if not (os.path.exists("model.keras") and os.path.exists("class_names.json")):
        st.error("Model not found. Run `python train.py` first (see README).")
        st.stop()
    model, names = load_model()

    c1, c2 = st.columns([1, 1.3])
    with c1:
        src = st.radio("Input", ["Upload image", "Camera"], horizontal=True)
        file = st.file_uploader("Leaf image", type=["jpg", "jpeg", "png"]) if src == "Upload image" \
            else st.camera_input("Take a photo of the leaf")
        st.markdown("**Optional: soil test (for fertilizer advice)**")
        s1, s2, s3 = st.columns(3)
        soil = {"N": s1.selectbox("N", ["Not known", "Low", "Medium", "High"]),
                "P": s2.selectbox("P", ["Not known", "Low", "Medium", "High"]),
                "K": s3.selectbox("K", ["Not known", "Low", "Medium", "High"])}

    if file:
        img = Image.open(file)
        with c1:
            st.image(img, caption="Input leaf", use_container_width=True)
        with st.spinner("Analysing leaf..."):
            top3 = predict(model, names, img)
        best, conf = top3[0]
        adv = get_advice(best)

        with c2:
            st.subheader("Result")
            a, b, c = st.columns(3)
            a.metric("Plant", adv["plant"])
            b.metric("Condition", adv["name"])
            c.metric("Confidence", f"{conf*100:.1f}%")
            if conf < 0.6:
                st.warning("Low confidence — try a clearer, close-up photo of a single leaf.")
            elif adv["healthy"]:
                st.success("✅ The plant looks healthy.")
            else:
                st.error(f"⚠️ Disease detected • Severity: {adv['severity']}")

            st.markdown("### 💊 Treatment")
            st.info(adv["treatment"])
            st.markdown("### 🧪 Fertilizer Recommendation")
            st.success(adv["fertilizer"])

            if any(v != "Not known" for v in soil.values()):
                st.markdown("### 🌱 Based on your soil test")
                for k, v in soil.items():
                    if v != "Not known":
                        st.write(f"**{k} ({v}):** {SOIL_ADVICE[k][v]}")

            st.markdown("### Top 3 predictions")
            df = pd.DataFrame({"Class": [t[0].replace("___", " – ").replace("_", " ") for t in top3],
                               "Probability": [t[1] for t in top3]}).set_index("Class")
            st.bar_chart(df)
    else:
        with c2:
            st.info("👈 Upload a leaf image to begin. Tip: use pictures from the `sample_images/` folder for the demo.")

# ---------- page 2 ----------
elif page == "🧪 Fertilizer Guide":
    st.title("🧪 Crop Fertilizer Guide")
    plant = st.selectbox("Select crop", list(PLANTS))
    st.success(f"**Recommended nutrition:** {PLANTS[plant]['npk']}")
    st.info(PLANTS[plant]["tip"])
    st.subheader("Soil nutrient check")
    cols = st.columns(3)
    for col, k, label in zip(cols, "NPK", ["Nitrogen", "Phosphorus", "Potassium"]):
        lvl = col.selectbox(label, ["Low", "Medium", "High"], index=1, key=k)
        col.write(SOIL_ADVICE[k][lvl])

# ---------- page 3 ----------
else:
    st.title("ℹ️ About the project")
    st.markdown("""
**Goal:** help farmers detect leaf diseases early and get fertilizer advice.

**Plants covered:** Apple, Cherry, Corn, Grape, Peach, Pepper, Potato, Squash, Strawberry, Tomato
""")
    if os.path.exists("training_curves.png"):
        st.image("training_curves.png", caption="Training curves")
