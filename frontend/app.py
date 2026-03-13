import sys
import os
import cv2
import streamlit as st
from PIL import Image
import numpy as np

# Fix backend import
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from backend.detector import GroceryDetector


st.set_page_config(page_title="AI Self Checkout", layout="wide")


# ---------------- UI HEADER ----------------

st.markdown(
"""
# 🛒 AI Self Checkout System
### Real-Time Grocery Detection & Automatic Billing
Place grocery items in front of the camera or upload an image.
"""
)


# Initialize detector
detector = GroceryDetector()



prices = {
    "banana": 5,
    "apple": 10,
    "carrot": 8,
    "onion": 6,
    "potato": 4,
    "tomato": 7,
    "cabbage": 12,
    "cellphone":10000
}


# ---------------- SESSION STORAGE ----------------

if "bill" not in st.session_state:
    st.session_state.bill = {}

if "camera_active" not in st.session_state:
    st.session_state.camera_active = False


# ---------------- BILL UPDATE FUNCTION ----------------

def update_bill(item_counts):

    for item, count in item_counts.items():

        if item in st.session_state.bill:
            st.session_state.bill[item] += count
        else:
            st.session_state.bill[item] = count


# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Controls")

mode = st.sidebar.radio(
    "Choose Input",
    ["📷 Camera Detection", "🖼 Upload Image"]
)


# ---------------- CAMERA MODE ----------------

if mode == "📷 Camera Detection":

    st.subheader("📷 Live Detection")

    start = st.button("Start Camera")
    stop = st.button("Stop Camera")

    FRAME_WINDOW = st.empty()

    if start:
        st.session_state.camera_active = True

    if stop:
        st.session_state.camera_active = False


    if st.session_state.camera_active:

        camera = cv2.VideoCapture(0)

        while st.session_state.camera_active:

            ret, frame = camera.read()

            if not ret:
                st.error("Camera not detected")
                break

            item_counts, result_img = detector.detect(frame)

            update_bill(item_counts)

            FRAME_WINDOW.image(result_img, channels="BGR")

        camera.release()


# ---------------- IMAGE UPLOAD MODE ----------------

if mode == "🖼 Upload Image":

    st.subheader("Upload Grocery Image")

    uploaded_file = st.file_uploader(
        "Upload image for detection",
        type=["jpg", "png", "jpeg"]
    )

    if uploaded_file:

        image = Image.open(uploaded_file)
        frame = np.array(image)

        item_counts, result_img = detector.detect(frame)

        update_bill(item_counts)

        st.image(result_img, channels="BGR")

        st.success("Items Detected!")

        for item, count in item_counts.items():
            st.write(f"**{item} : {count}**")


# ---------------- BILL PAGE ----------------

st.markdown("---")
st.header("🧾 Checkout Bill")

total = 0

if len(st.session_state.bill) == 0:

    st.info("No grocery items detected yet.")

else:

    col1, col2, col3 = st.columns(3)

    col1.markdown("### Item")
    col2.markdown("### Quantity")
    col3.markdown("### Price")

    st.markdown("---")

    for item, count in st.session_state.bill.items():

        price = prices.get(item, 0)
        subtotal = price * count
        total += subtotal

        col1, col2, col3 = st.columns(3)

        col1.write(item)
        col2.write(count)
        col3.write(f"₹{subtotal}")

    st.markdown("---")

    st.markdown(f"# 💰 Total: ₹{total}")


# ---------------- CLEAR BILL ----------------

if st.button("🗑 Clear Bill"):

    st.session_state.bill = {}
    st.success("Bill Cleared!")