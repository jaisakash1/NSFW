
from scraper import crawl_url
from text_classifier import analyze_text_nsfw
import json
import os
import requests
from urllib.parse import urlparse

def download_scraped_images(base_url, image_list):
    """
    Downloads images from the scraped list and saves them into a specific 
    folder inside the 'Image Classifier' directory based on the URL name.
    Skips downloading if the image already exists.
    """
    if not image_list:
        return 0
        
    parsed_url = urlparse(base_url)
    folder_name = parsed_url.path.strip('/').split('/')[-1]
    
    if not folder_name:
        folder_name = parsed_url.netloc 
        
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    target_dir = os.path.join(parent_dir, "Image Classifier", folder_name)
    
    os.makedirs(target_dir, exist_ok=True)
    print(f"\n[⬇️] Checking {len(image_list)} images for: Image Classifier/{folder_name}/")
    
    available_images_count = 0
    newly_downloaded = 0
    skipped_existing = 0
    
    for i, img_data in enumerate(image_list):
        img_url = img_data['src']
        
        if not img_url.startswith('http'):
            continue
            
        file_path = os.path.join(target_dir, f"image_{i+1}.jpg")
        

        if os.path.exists(file_path):
            skipped_existing += 1
            available_images_count += 1
            continue 
            

        try:
            response = requests.get(img_url, timeout=5)
            if response.status_code == 200:
                with open(file_path, 'wb') as file:
                    file.write(response.content)
                newly_downloaded += 1
                available_images_count += 1
        except Exception as e:
            print(f"Failed to download image {i+1}: {e}")
            
    if skipped_existing > 0:
        print(f"⏩ Skipped downloading {skipped_existing} images (already exist).")
    if newly_downloaded > 0:
        print(f"✅ Downloaded {newly_downloaded} new images.")
        
    return available_images_count

def process_url(url):
    print(f"\n[1] Crawling URL: {url}...")
    try:
        scraped_content = crawl_url(url)
        print(f"Successfully extracted {len(scraped_content['paragraphs'])} paragraphs and {len(scraped_content['images'])} images.")
    except Exception as e:
        print(f"Failed to crawl URL: {e}")
        return

    # Download the images
    images_saved = download_scraped_images(url, scraped_content['images'])
    print(f"Successfully saved {images_saved} images to disk.")

    print("\n[2] Running Text Classification...")
    text_results = analyze_text_nsfw(scraped_content)
    
    print("\n--- FINAL REPORT ---")
    report = {
        "url": url,
        "text_analysis": text_results,
        "images_pending_analysis": len(scraped_content['images']),
        "images_saved_to_disk": images_saved
    }
    
    report_json = json.dumps(report, indent=4)
    print(report_json)


    current_dir = os.path.dirname(os.path.abspath(__file__))
    result_file_path = os.path.join(current_dir, "result.txt")
    
 
    try:
        with open(result_file_path, "w", encoding="utf-8") as file:
            file.write(report_json)
        print(f"\n✅ Successfully saved report to: {result_file_path}")
    except Exception as e:
        print(f"\n❌ Failed to save result.txt: {e}")

if __name__ == "__main__":
    test_url = "https://knowyourmeme.com/memes/navy-seal-copypasta"
    process_url(test_url)