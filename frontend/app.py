import sys
import os
import cv2
import streamlit as st
from PIL import Image
import numpy as np
import pandas as pd
from collections import Counter
import time

backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, backend_path)

from backend.detector import GroceryDetector
from backend.database import ProductDatabase

st.set_page_config(page_title="AI Self Checkout", layout="wide")

st.markdown("# 🛒 AI Self Checkout - **Continuous Detection**")

detector = GroceryDetector()
db = ProductDatabase("prices.csv")

if "bill" not in st.session_state:
    st.session_state.bill = {}
if "camera_running" not in st.session_state:
    st.session_state.camera_running = False


def update_bill(new_items):
    for item, count in new_items.items():
        st.session_state.bill[item] = st.session_state.bill.get(item, 0) + count


# === SIDEBAR - MODE SELECTION ===
st.sidebar.title("🎮 Controls")
mode = st.sidebar.radio("Choose Mode:", ["📷 Live Camera", "🖼️ Image", "🎥 Video"])

# === LIVE CAMERA ===
if mode == "📷 Live Camera":
    st.header("📹 **Live Continuous Detection**")

    col1, col2 = st.columns([3, 1])

    with col1:
        frame_placeholder = st.empty()
        status_placeholder = st.empty()

    with col2:
        if st.button("▶️ **START CAMERA**", use_container_width=True):
            st.session_state.camera_running = True
            detector.reset()
        if st.button("⏹ **STOP CAMERA**", use_container_width=True):
            st.session_state.camera_running = False

        st.markdown("---")
        st.metric("Items in Cart", len(st.session_state.bill))

    # Camera loop
    if st.session_state.camera_running:
        camera = cv2.VideoCapture(0)
        camera.set(3, 640)
        camera.set(4, 480)

        new_items_this_run = Counter()

        while st.session_state.camera_running:
            ret, frame = camera.read()
            if not ret:
                status_placeholder.error("❌ Camera error")
                break

            new_items, annotated_frame = detector.detect(frame)
            if new_items:
                update_bill(new_items)
                new_items_this_run.update(new_items)
                status_placeholder.success(f"✅ **NEW**: {dict(new_items)}")
            else:
                status_placeholder.info("👀 Scanning...")

            frame_placeholder.image(annotated_frame, channels="BGR", width=640)
            time.sleep(0.03)

        camera.release()

# === IMAGE UPLOAD ===
elif mode == "🖼️ Image":
    st.header("🖼️ **Image Detection**")

    uploaded_file = st.file_uploader("Upload grocery image",
                                     type=["jpg", "jpeg", "png"],
                                     key="image_uploader")

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        frame = np.array(image)

        col1, col2 = st.columns(2)

        with col1:
            st.image(image, caption="Original", width=400)

        with col2:
            with st.spinner("🔍 Detecting..."):
                detector.reset()
                new_items, result_img = detector.detect(frame)
                update_bill(new_items)

            st.image(result_img, caption="Detected", width=400)

            if new_items:
                st.success(f"✅ **ADDED TO CART**: {dict(new_items)}")
            else:
                st.warning("❌ No new grocery items found")

# === VIDEO UPLOAD ===
elif mode == "🎥 Video":
    st.header("🎥 **Video Detection**")

    uploaded_file = st.file_uploader("Upload video",
                                     type=["mp4", "avi", "mov", "mkv"],
                                     key="video_uploader")

    if uploaded_file is not None:
        tfile = st.bytesio(uploaded_file.read())
        vf = cv2.VideoCapture()
        vf.open(tfile)

        frame_placeholder = st.empty()
        progress_bar = st.progress(0)

        frame_count = 0
        new_items_total = Counter()

        while vf.isOpened():
            ret, frame = vf.read()
            if not ret:
                break

            new_items, annotated_frame = detector.detect(frame)
            if new_items:
                new_items_total.update(new_items)

            frame_placeholder.image(annotated_frame, channels="BGR", width=640)
            progress_bar.progress(frame_count / int(vf.get(cv2.CAP_PROP_FRAME_COUNT)))
            frame_count += 1
            time.sleep(0.01)

        vf.release()

        if new_items_total:
            update_bill(new_items_total)
            st.success(f"✅ **VIDEO COMPLETE** - Added: {dict(new_items_total)}")
        else:
            st.warning("❌ No items detected in video")

# === SHOPPING CART ===
st.markdown("─" * 80)
st.header("🧾 **Shopping Cart**")

if not st.session_state.bill:
    st.info("🎯 **Use Camera/Image/Video** to add items to cart!")
else:
    total = 0

    # Headers
    col1, col2, col3, col4 = st.columns(4)
    col1.markdown("**📦 Item**")
    col2.markdown("**🔢 Qty**")
    col3.markdown("**💵/unit**")
    col4.markdown("**💰 Total**")

    st.markdown("─" * 80)

    for item, qty in st.session_state.bill.items():
        price = db.get_price(item) or 25
        subtotal = price * qty
        total += subtotal

        col1, col2, col3, col4 = st.columns(4)
        display_name = item.replace("cell phone", "📱 Cell Phone")
        col1.write(f"**{display_name.title()}**")
        col2.write(f"**{qty}**")
        col3.write(f"₹{price}")
        col4.write(f"**₹{subtotal}**")

    st.markdown("─" * 80)

    col1, col2 = st.columns(2)
    with col2:
        st.markdown(f"# 💰 **GRAND TOTAL**")
        st.metric("Total", f"₹{total}")

# === CONTROLS ===
st.markdown("─" * 80)
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🔄 **RESET CART**", use_container_width=True):
        st.session_state.bill = {}
        detector.reset()
        st.rerun()
