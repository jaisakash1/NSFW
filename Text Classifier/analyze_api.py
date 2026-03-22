"""
Entry point for Node.js bridge.
Usage: python analyze_api.py <url>
Outputs JSON to stdout for the Express backend to consume.
"""
import sys
import json
from scraper import crawl_url
from text_classifier import analyze_text_nsfw

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No URL provided"}))
        sys.exit(1)

    url = sys.argv[1]

    try:
        # Step 1: Crawl
        scraped = crawl_url(url)

        # Step 2: Classify text
        text_result = analyze_text_nsfw(scraped)

        # Step 3: Build response
        result = {
            "url": url,
            "text_analysis": {
                "is_nsfw": text_result["is_nsfw"],
                "confidence": text_result["confidence"],
                "detailed_scores": text_result["detailed_scores"]
            },
            "extracted_content": {
                "headings_count": len(scraped.get("headings", [])),
                "paragraphs_count": len(scraped.get("paragraphs", [])),
                "images_count": len(scraped.get("images", [])),
                "headings": scraped.get("headings", [])[:5],
                "paragraphs_preview": [p[:200] for p in scraped.get("paragraphs", [])[:3]],
                "images": scraped.get("images", [])
            }
        }

        print(json.dumps(result))

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

if __name__ == "__main__":
    main()
