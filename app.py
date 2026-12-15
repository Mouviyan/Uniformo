import streamlit as st
from PIL import Image

st.set_page_config(page_title="Uniformo", page_icon="🎓", layout="centered")
st.title("Uniformo")
st.caption("AI-based School Uniform Verification")

st.subheader("Capture or upload an image")
photo = st.camera_input("Take a photo")
if photo is None:
    photo = st.file_uploader("Or choose an image", type=["jpg", "jpeg", "png"])

if photo:
    image = Image.open(photo).convert("RGB")
    st.image(image, caption="Selected image", use_container_width=True)
    st.info("Image received. The trained uniform-detection model is not connected yet.")
    st.caption("No student identity is inferred and no image is uploaded to a database by this prototype.")
else:
    st.write("Take a photo or upload a sample image to begin.")

st.divider()
st.caption("Prototype stage 1 · Model training and evaluation are the next steps.")
