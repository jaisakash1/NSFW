from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time


def crawl_url(url):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        html = driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        print(soup.title.string if soup.title else "No title found")
        data = extract_textual_content(soup)

  
        data["images"] = extract_visible_content_images(driver)

        return data

    finally:
        driver.quit()


def extract_textual_content(soup):
    data = {}


    for script in soup(["script", "style", "noscript"]):
        script.decompose()

    # Headings
    data["headings"] = [
        h.get_text(strip=True)
        for tag in ['h1','h2','h3','h4','h5','h6']
        for h in soup.find_all(tag)
        if h.get_text(strip=True)
    ]

    # Paragraphs
    data["paragraphs"] = [
        p.get_text(strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ]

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

        src = img.get_attribute("src")
        alt = img.get_attribute("alt")

        if not src:
            continue

        if "/static/" in src:
            continue
        if "logo" in src.lower():
            continue
        if "icon" in src.lower():
            continue
        if "40px" in src or "60px" in src:
            continue

        if src.startswith("//"):
            src = "https:" + src

        filtered_images.append({
            "src": src,
            "alt": alt
        })

    return filtered_images




url = "https://en.wikipedia.org/wiki/365_Days_(2020_film)"
content = crawl_url(url)

print("\nHeadings:\n", content["headings"][:5])
print("\nParagraphs:\n", content["paragraphs"][:3])
print("\nMetadata keys:\n", list(content["metadata"].keys())[:5])
print("\nFiltered Images:\n", content["images"])