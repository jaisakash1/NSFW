from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

def crawl_url(url):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    # Anti-Bot Stealth Tactics 
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        
        data = extract_textual_content(soup)
        data["images"] = extract_visible_content_images(driver)

        return data

    finally:
        driver.quit()

def extract_textual_content(soup):
    data = {}

    # Strip out non-visible elements
    for script in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        script.decompose()

    # Headings
    data["headings"] = [
        h.get_text(separator=' ', strip=True)
        for tag in ['h1','h2','h3','h4','h5','h6']
        for h in soup.find_all(tag)
        if h.get_text(separator=' ', strip=True)
    ]

    # ---> THE FIX: Extract Paragraphs, Tables, Lists, and Spans <---
    # We append them all to the "paragraphs" key so we don't break your downstream text_classifier.py
    data["paragraphs"] = []
    seen_texts = set() # Prevent duplicate text if tags are nested
    
    for tag in soup.find_all(['p', 'td', 'th', 'li', 'span', 'blockquote']):
        text = tag.get_text(separator=' ', strip=True)
        if text and len(text) > 1 and text not in seen_texts:
            data["paragraphs"].append(text)
            seen_texts.add(text)

    # Metadata
    metadata = {}
    for meta in soup.find_all("meta"):
        if meta.get("name") and meta.get("content"):
            metadata[meta["name"]] = meta["content"]
        elif meta.get("property") and meta.get("content"):
            metadata[meta["property"]] = meta["content"]

    data["metadata"] = metadata

    return data

def extract_visible_content_images(driver):
    images = driver.find_elements(By.TAG_NAME, "img")
    filtered_images = []

    for img in images:
        if not img.is_displayed():
            continue

        # ---> NEW: Size Filtering! <---
        # Get the actual width and height of the image as it appears on the site
        size = img.size 
        if size['width'] < 100 or size['height'] < 100:
            continue  # Instantly skip emojis, tiny logos, and UI icons

        src = img.get_attribute("src")
        alt = img.get_attribute("alt")

        if not src:
            continue

        # Skip base64 encoded strings (often used for tiny inline icons)
        if src.startswith("data:image"):
            continue

        # Existing URL-based noise filters
        if "/static/" in src or "logo" in src.lower() or "icon" in src.lower():
            continue

        if src.startswith("//"):
            src = "https:" + src

        filtered_images.append({
            "src": src,
            "alt": alt
        })

    return filtered_images
    images = driver.find_elements(By.TAG_NAME, "img")
    filtered_images = []

    for img in images:
        if not img.is_displayed():
            continue

        src = img.get_attribute("src")
        alt = img.get_attribute("alt")

        if not src:
            continue

        if "/static/" in src or "logo" in src.lower() or "icon" in src.lower() or "40px" in src or "60px" in src:
            continue

        if src.startswith("//"):
            src = "https:" + src

        filtered_images.append({
            "src": src,
            "alt": alt
        })

    return filtered_images