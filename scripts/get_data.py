"""
Dataset setup and sample leaf generator script.
Usage:
  python scripts/get_data.py

Capabilities:
1. PlantDoc Dataset (field photos via Git clone depth 1).
2. PlantVillage New Plant Diseases Dataset (via Kaggle CLI if kaggle.json is configured).
3. Built-in Sample Leaf Generator: Creates high-quality synthetic test leaf images
   in data/sample_leaves/ (healthy, rust, blight, leaf spot) so the full web app
   and API can be tested immediately even without multi-gigabyte downloads.
"""
import os
import shutil
import subprocess
import sys
import zipfile
import numpy as np
from PIL import Image, ImageDraw

DATA = "data"
os.makedirs(DATA, exist_ok=True)


def run(cmd):
    print(">", " ".join(cmd))
    try:
        return subprocess.call(cmd)
    except Exception as e:
        print(f"Command failed ({e})")
        return 1


def generate_sample_test_leaves():
    """
    Creates test leaf images with distinct visual symptoms for testing the web app.
    Saved to data/sample_leaves/
    """
    out_dir = os.path.join(DATA, "sample_leaves")
    os.makedirs(out_dir, exist_ok=True)

    # 1. Healthy Leaf (Vibrant green, uniform texture, clear venation)
    img_healthy = np.zeros((224, 224, 3), dtype=np.uint8)
    # Background: soft neutral gray-white
    img_healthy[:, :] = [240, 244, 238]
    # Elliptical leaf blade
    cv2_leaf = Image.fromarray(img_healthy)
    draw = ImageDraw.Draw(cv2_leaf)
    # Leaf contour
    draw.polygon([(112, 18), (170, 70), (185, 130), (145, 190), (112, 215), (79, 190), (39, 130), (54, 70)], fill=(46, 125, 50))
    # Main vein
    draw.line([(112, 28), (112, 210)], fill=(80, 160, 85), width=3)
    # Lateral veins
    for y in range(50, 180, 25):
        draw.line([(112, y), (160, y - 15)], fill=(70, 150, 75), width=2)
        draw.line([(112, y), (64, y - 15)], fill=(70, 150, 75), width=2)
    cv2_leaf.save(os.path.join(out_dir, "healthy_leaf.jpg"))

    # 2. Rust Leaf (Wheat/Corn - Yellow and orange powder stripes)
    cv2_rust = cv2_leaf.copy()
    draw_rust = ImageDraw.Draw(cv2_rust)
    # Add yellowish and orange rust pustule streaks along leaf veins
    for x in [85, 95, 110, 125, 140]:
        for y in range(45, 180, 12):
            draw_rust.ellipse([(x - 3, y - 2), (x + 3, y + 4)], fill=(225, 140, 15))
            draw_rust.ellipse([(x - 1, y), (x + 2, y + 2)], fill=(250, 200, 25))
    cv2_rust.save(os.path.join(out_dir, "rust_leaf.jpg"))

    # 3. Blight Leaf (Potato/Tomato - Spreading dark brown necrotic lesions with yellow halos)
    cv2_blight = cv2_leaf.copy()
    draw_blight = ImageDraw.Draw(cv2_blight)
    # Large necrotic lesion 1
    draw_blight.ellipse([(120, 60), (175, 125)], fill=(210, 180, 40))  # chlorotic halo
    draw_blight.ellipse([(128, 68), (168, 118)], fill=(70, 35, 15))   # necrotic center
    # Large necrotic lesion 2
    draw_blight.ellipse([(55, 120), (105, 175)], fill=(200, 170, 35))
    draw_blight.ellipse([(62, 128), (98, 168)], fill=(60, 30, 10))
    cv2_blight.save(os.path.join(out_dir, "blight_leaf.jpg"))

    # 4. Leaf Spot Leaf (Cercospora / Septoria - Multiple dark target spots)
    cv2_spot = cv2_leaf.copy()
    draw_spot = ImageDraw.Draw(cv2_spot)
    centers = [(90, 70), (135, 85), (80, 130), (120, 145), (150, 125), (100, 175)]
    for (cx, cy) in centers:
        draw_spot.ellipse([(cx - 9, cy - 9), (cx + 9, cy + 9)], fill=(190, 180, 50))
        draw_spot.ellipse([(cx - 6, cy - 6), (cx + 6, cy + 6)], fill=(65, 30, 10))
        draw_spot.ellipse([(cx - 2, cy - 2), (cx + 2, cy + 2)], fill=(130, 120, 110))
    cv2_spot.save(os.path.join(out_dir, "leaf_spot.jpg"))

    print(f"Generated sample leaf test set in {out_dir}:")
    print(" - healthy_leaf.jpg")
    print(" - rust_leaf.jpg")
    print(" - blight_leaf.jpg")
    print(" - leaf_spot.jpg")


# --- 1. Generate local verification leaves ---
generate_sample_test_leaves()

# --- 2. PlantDoc (real-field images via git) ---
if not os.path.isdir(f"{DATA}/PlantDoc-Dataset"):
    rc = run(["git", "clone", "--depth", "1", "https://github.com/pratikkayal/PlantDoc-Dataset.git",
              f"{DATA}/PlantDoc-Dataset"])
    if rc != 0:
        print("Git clone skipped (no git or network blocked). Using sample leaf datasets.")
else:
    print("PlantDoc dataset already present.")

# --- 3. PlantVillage (Kaggle) ---------------------------------------------
if os.path.isdir(f"{DATA}/train") and os.path.isdir(f"{DATA}/valid"):
    print("data/train and data/valid already present.")
else:
    print("Checking Kaggle dataset download...")
    rc = run([sys.executable, "-m", "kaggle", "datasets", "download",
              "-d", "vipoooool/new-plant-diseases-dataset", "-p", DATA])
    if rc == 0 and os.path.exists(f"{DATA}/new-plant-diseases-dataset.zip"):
        z = f"{DATA}/new-plant-diseases-dataset.zip"
        print(f"Extracting {z}...")
        with zipfile.ZipFile(z) as f:
            f.extractall(f"{DATA}/_raw")
        for root, dirs, _ in os.walk(f"{DATA}/_raw"):
            for d in list(dirs):
                if d in ("train", "valid") and not os.path.isdir(f"{DATA}/{d}"):
                    shutil.move(os.path.join(root, d), f"{DATA}/{d}")
                    dirs.remove(d)
        shutil.rmtree(f"{DATA}/_raw", ignore_errors=True)
        os.remove(z)
        print("Done: data/train and data/valid ready")
    else:
        print("\nNote: Kaggle API token not detected or network restricted.")
        print("For full 38-class PlantVillage training, place kaggle.json in ~/.kaggle/")
        print("or download manually from: https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset")
        print("Sample test images are ready in data/sample_leaves/ for immediate testing.")
