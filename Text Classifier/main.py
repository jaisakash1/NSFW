
from scraper import crawl_url
from text_classifier import analyze_text_nsfw
import json
import os

def process_url(url):
    print(f"\n[1] Crawling URL: {url}...")
    try:
        scraped_content = crawl_url(url)
        print(f"Successfully extracted {len(scraped_content['paragraphs'])} paragraphs and {len(scraped_content['images'])} images.")
    except Exception as e:
        print(f"Failed to crawl URL: {e}")
        return

    print("\n[2] Running Text Classification...")
    text_results = analyze_text_nsfw(scraped_content)
    
    print("\n--- FINAL REPORT ---")
    report = {
        "url": url,
        "text_analysis": text_results,
        "images_pending_analysis": len(scraped_content['images'])
    }
    
    
    print(json.dumps(report, indent=4))

if __name__ == "__main__":
    test_url = "https://knowyourmeme.com/memes/navy-seal-copypasta"
    process_url(test_url)

