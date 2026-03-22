# Text Classifier/api.py
import sys
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import requests
from urllib.parse import urlparse, urljoin

class Config:
    pass

# 1. Find where this api.py file lives
current_dir = os.path.dirname(os.path.abspath(__file__))

# 2. Navigate UP two levels to the main "NSFW" folder
nsfw_root_dir = os.path.dirname(os.path.dirname(current_dir))

# 3. Build the exact path to the Text Classifier folder
text_classifier_path = os.path.join(nsfw_root_dir, "Text Classifier")
image_classifier_path = os.path.join(nsfw_root_dir, "Image Classifier")

# 4. Add that folder to Python's internal dictionary of modules
sys.path.append(text_classifier_path)
sys.path.append(image_classifier_path)

# 5. NOW you can import them cleanly!
from scraper import crawl_url
from text_classifier import analyze_text_nsfw
from image_api import scan_image_directory

# Initialize the API
app = FastAPI(title="NSFW Detection API")

# Setup CORS so your React frontend (e.g., localhost:5173) can talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, change this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define what the incoming request looks like
class AnalyzeRequest(BaseModel):
    url: str

def download_scraped_images(base_url, image_list):
    """Downloads images and returns the path to the folder."""
    if not image_list:
        return None
        
    parsed_url = urlparse(base_url)
    folder_name = parsed_url.path.strip('/').split('/')[-1] or parsed_url.netloc 
    
    target_dir = os.path.join(image_classifier_path, folder_name)
    os.makedirs(target_dir, exist_ok=True)
    
    # ---> THE STEALTH UPGRADE: Fake a real Windows Chrome Browser <---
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
        
        if os.path.exists(file_path):
            downloaded_count += 1
            continue 
            
        try:
            # Pass our stealth headers into the request
            response = requests.get(img_url, headers=headers, timeout=10)
            
            # ---> SECOND UPGRADE: Make sure it's actually an image, not an HTML error page! <---
            content_type = response.headers.get('Content-Type', '').lower()
            
            if response.status_code == 200 and 'image' in content_type:
                with open(file_path, 'wb') as file:
                    file.write(response.content)
                downloaded_count += 1
            else:
                print(f"Skipped image {i+1}: Server returned non-image content or error.")
                
        except Exception as e:
            print(f"Skipped image {i+1}: {e}")
            continue
            
    # If we didn't successfully download ANY images, return None so the model skips the folder
    if downloaded_count == 0:
        return None
        
    return target_dir

@app.post("/api/analyze")
async def analyze_url_endpoint(request: AnalyzeRequest):
    print(f"\n[API] Received request to scan: {request.url}")
    
    try:
        # 1. Scrape URL
        scraped_content = crawl_url(request.url)
        
        # 2. Analyze Text
        text_results = analyze_text_nsfw(scraped_content)
        
        # 3. Download Images & Analyze Vision
        folder_path = download_scraped_images(request.url, scraped_content.get("images", []))
        if folder_path:
            image_results = scan_image_directory(folder_path)
        else:
            image_results = {"has_nsfw_images": False, "max_image_score": 0.0, "scanned_count": 0}
            
        # 4. Final Fused Verdict!
        final_verdict = text_results["is_nsfw"] or image_results["has_nsfw_images"]
        
        response = {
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
        
        return response

    except Exception as e:
        print(f"[API] Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)