import os
import sys

# ---> PYTORCH PICKLE FIX <---
class Config:
    pass
# ----------------------------

current_dir = os.path.dirname(os.path.abspath(__file__))
nsfw_root_dir = os.path.dirname(os.path.dirname(current_dir))
sys.path.append(os.path.join(nsfw_root_dir, "Image Classifier"))

from image_api import scan_image_directory

def run_manual_test():
    test_folder = os.path.join(nsfw_root_dir, "Image Classifier", "manual-test")
    os.makedirs(test_folder, exist_ok=True)
    
    print(f"\n📁 Scanning all images inside: {test_folder}")
    print("🚀 Running Dense Sliding-Window Scan...\n")
    
    results = scan_image_directory(test_folder)
    
    print("\n--- 📊 FINAL VISION RESULTS ---")
    print(results)

if __name__ == "__main__":
    run_manual_test()