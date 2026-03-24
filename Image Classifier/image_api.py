import os
import torch
import re
from PIL import Image

# 1. ADD THIS CLASS HERE - It must match the structure used during training
class Config:
    def __init__(self):
        pass # Add any specific config attributes if you had them (e.g., self.num_classes = 2)

# Import the core logic
from predict import load_model, predict_dense

# --- Helper: Fixes the Windows Directory Error ---
def sanitize_path(path):
    parent_dir, folder_name = os.path.split(path)
    safe_folder = re.sub(r'[\\/*?:"<>|]', '_', folder_name)
    return os.path.join(parent_dir, safe_folder)

# Setup paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CHECKPOINT_PATH = os.path.join(CURRENT_DIR, "checkpoints", "best.pt")

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"[Image API] Loading Vision Model to {device}...")

# 2. FIX THE LOADING LOGIC
try:
    # We add Config to the global namespace so torch.load can see it
    import sys
    import __main__
    __main__.Config = Config 
    
    image_model = load_model(CHECKPOINT_PATH, device)
    print("[Image API] ✅ Model loaded successfully!")
except Exception as e:
    print(f"[Image API] ❌ Failed to load model: {e}")
    image_model = None

def scan_image_directory(directory_path: str):
    # Apply sanitization to find the folder correctly
    directory_path = sanitize_path(directory_path)

    if not image_model:
        print("[Image API] 🛑 Scan aborted: Model not loaded.")
        return {"has_nsfw_images": False, "max_image_score": 0.0, "scanned_count": 0}

    if not os.path.exists(directory_path):
        print(f"[Image API] 🛑 Scan aborted: Path does not exist -> {directory_path}")
        return {"has_nsfw_images": False, "max_image_score": 0.0, "scanned_count": 0}

    exts = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    paths = [os.path.join(directory_path, f) for f in os.listdir(directory_path) 
             if os.path.splitext(f)[1].lower() in exts]
    
    has_nsfw = False
    max_score = 0.0
    
    print(f"\n[📸] Scanning {len(paths)} images in {os.path.basename(directory_path)}...")

    for path in paths:
        try:
            img = Image.open(path).convert('RGB')
            pred, score, n_patches = predict_dense(image_model, img, device)
            
            if score > max_score:
                max_score = score
            if pred == 1:
                has_nsfw = True
                print(f"🚨 NSFW Detected: {os.path.basename(path)} (Score: {score:.3f})")
        except Exception as e:
            print(f"Failed to scan {os.path.basename(path)}: {e}")
            continue
            
    return {
        "has_nsfw_images": bool(has_nsfw),
        "max_image_score": round(max_score, 4),
        "scanned_count": len(paths)
    }