import sys
import os
import re
import requests
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from urllib.parse import urlparse, urljoin

# 1. Setup paths to include both modules
current_dir = os.path.dirname(os.path.abspath(__file__))
nsfw_root_dir = os.path.dirname(os.path.dirname(current_dir))

text_classifier_path = os.path.join(nsfw_root_dir, "Text Classifier")
image_classifier_path = os.path.join(nsfw_root_dir, "Image Classifier")

sys.path.append(text_classifier_path)
sys.path.append(image_classifier_path)

# 2. Imports from your custom modules
from scraper import crawl_url
from text_classifier import analyze_text_nsfw
from image_api import scan_image_directory

# Initialize FastAPI
app = FastAPI(title="NSFW Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    url: str

# --- Helper: Fixes the [WinError 267] Colon Error ---
def sanitize_folder_name(name):
    """Replaces illegal Windows characters like ':' with underscores."""
    return re.sub(r'[\\/*?:"<>|]', '_', str(name))

def download_scraped_images(base_url, image_list):
    """Downloads images directly into the Image Classifier folder."""
    if not image_list:
        return None
        
    parsed_url = urlparse(base_url)
    raw_name = parsed_url.path.strip('/').split('/')[-1] or parsed_url.netloc 
    safe_folder = sanitize_folder_name(raw_name)
    
    # --- CHANGED: Removed "downloads" subfolder ---
    target_dir = os.path.join(image_classifier_path, safe_folder)
    os.makedirs(target_dir, exist_ok=True)
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8"
    }
    
    downloaded_count = 0
    
    for i, img_data in enumerate(image_list):
        raw_url = img_data.get('src', '')
        img_url = urljoin(base_url, raw_url)
        
        if not img_url.startswith('http'):
            continue
            
        file_path = os.path.join(target_dir, f"image_{i+1}.jpg")
        
        # Skip if already downloaded to save time
        if os.path.exists(file_path):
            downloaded_count += 1
            continue 
            
        try:
            response = requests.get(img_url, headers=headers, timeout=10)
            content_type = response.headers.get('Content-Type', '').lower()
            
            if response.status_code == 200 and 'image' in content_type:
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                downloaded_count += 1
        except Exception as e:
            print(f"Skipped image {i+1}: {e}")
            continue
            
    return target_dir if downloaded_count > 0 else None

@app.post("/api/analyze")
async def analyze_url_endpoint(request: AnalyzeRequest):
    print(f"\n[API] Received request to scan: {request.url}")
    
    try:
        # 1. Scrape Content
        scraped_content = crawl_url(request.url)
        
        # 2. Text Analysis (Dictionary + BERT)
        text_results = analyze_text_nsfw(scraped_content)
        
        # 3. Image Analysis (Downloading + Vision Model)
        folder_path = download_scraped_images(request.url, scraped_content.get("images", []))
        if folder_path:
            image_results = scan_image_directory(folder_path)
        else:
            image_results = {"has_nsfw_images": False, "max_image_score": 0.0, "scanned_count": 0}
            
        # 4. Global Verdict Calculation
        # Final NSFW is True if either text OR images are flagged
        final_verdict = text_results["is_nsfw"] or image_results["has_nsfw_images"]
        
        return {
            "url": request.url,
            "is_nsfw": final_verdict,
            "text_analysis": text_results,
            "image_analysis": image_results,
            "extracted_content": {
                "headings_count": len(scraped_content.get("headings", [])),
                "paragraphs_count": len(scraped_content.get("paragraphs", [])),
                "images_count": image_results["scanned_count"]
            }
        }

    except Exception as e:
        print(f"[API] Global Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)