# app.py
import streamlit as st
from PIL import Image
import io
import zipfile
import rembg

st.set_page_config(
    page_title="Image Resizer Pro",
    page_icon="Image",
    layout="centered",
    initial_sidebar_state="expanded"
)

st.title("Image **Image Resizer Pro**")
st.markdown("**Upload → Resize + Remove BG → Download!**")

# Sidebar
st.sidebar.header("Settings")
width = st.sidebar.number_input("Width (px)", min_value=1, value=800)
height = st.sidebar.number_input("Height (px)", min_value=1, value=600)
quality = st.sidebar.slider("Quality %", 1, 100, 90)
format_out = st.sidebar.selectbox("Output Format", ["JPEG", "PNG", "WebP"])
remove_bg = st.sidebar.checkbox("Remove Background")
compress = st.sidebar.checkbox("Compress")

# Upload
uploaded_files = st.file_uploader(
    "Upload Images",
    type=['png', 'jpg', 'jpeg', 'webp'],
    accept_multiple_files=True
)

def process_image(img):
    img = img.resize((width, height), Image.LANCZOS)
    if remove_bg:
        img = rembg.remove(img)
    
    buf = io.BytesIO()
    save_format = format_out
    if save_format == "JPEG" and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.save(buf, format=save_format, quality=quality, optimize=compress)
    buf.seek(0)
    return buf

if uploaded_files and st.button("PROCESS IMAGES", type="primary"):
    with st.spinner("Processing..."):
        output_files = []
        for i, uploaded_file in enumerate(uploaded_files):
            img = Image.open(uploaded_file)
            buf = process_image(img)
            ext = format_out.lower()
            if ext == "jpeg": ext = "jpg"
            name = uploaded_file.name.rsplit('.', 1)[0] + f".{ext}"
            output_files.append((name, buf.getvalue()))
        
        if len(output_files) == 1:
            st.download_button("Download", data=output_files[0][1], file_name=output_files[0][0])
        else:
            zip_buf = io.BytesIO()
            with zipfile.ZipFile(zip_buf, "w") as z:
                for n, d in output_files:
                    z.writestr(n, d)
            zip_buf.seek(0)
            st.download_button("Download All (ZIP)", data=zip_buf.getvalue(), file_name="images.zip")
        
        st.success("Done!")
        st.balloons()

st.markdown("---")
st.markdown("**Free Forever | Made with ❤️**")