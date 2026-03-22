# Image Classifier/image_api.py
import os
import torch
from PIL import Image

# Import the core logic from your existing predict.py script
from predict import load_model, predict_dense

# 1. Setup paths dynamically
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CHECKPOINT_PATH = os.path.join(CURRENT_DIR, "checkpoints", "best.pt")

# 2. Initialize the device and model GLOBALLY
# This ensures it only loads into VRAM once when FastAPI starts!
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"[Image API] Loading Vision Model to {device}...")

try:
    image_model = load_model(CHECKPOINT_PATH, device)
except Exception as e:
    print(f"[Image API] ❌ Failed to load model: {e}")
    image_model = None

def scan_image_directory(directory_path: str):
    """
    Scans all downloaded images in a folder and returns the NSFW verdict.
    """
    if not image_model or not os.path.exists(directory_path):
        return {"has_nsfw_images": False, "max_image_score": 0.0, "scanned_count": 0}

    exts = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    paths = [os.path.join(directory_path, f) for f in os.listdir(directory_path) 
             if os.path.splitext(f)[1].lower() in exts]
    
    has_nsfw = False
    max_score = 0.0
    
    print(f"\n[📸] Scanning {len(paths)} images with Dense Sliding-Window...")

    for path in paths:
        try:
            img = Image.open(path).convert('RGB')
            
            # Call your custom predict function
            pred, score, n_patches = predict_dense(image_model, img, device)
            
            if score > max_score:
                max_score = score
                
            if pred == 1:
                has_nsfw = True
                print(f"🚨 NSFW Detected: {os.path.basename(path)} (Score: {score:.3f}, Patches: {n_patches})")
                
                # We can 'break' early here to save time if we only need a boolean verdict for the site
                # break 
                
        except Exception as e:
            print(f"Failed to scan {os.path.basename(path)}: {e}")
            continue
            
    return {
        "has_nsfw_images": bool(has_nsfw),
        "max_image_score": round(max_score, 4),
        "scanned_count": len(paths)
    }