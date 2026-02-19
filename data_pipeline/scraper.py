import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
import threading
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from config import TEXT_OUTPUT_DIR, FILE_OUTPUT_DIR, THREAD_LIMIT, START_URL


visited = set()
lock = threading.Lock()

def clean_filename(url):
    """Convert URL into a safe filename."""
    path = urlparse(url).path.strip('/')
    safe_name = re.sub(r'[^a-zA-Z0-9_\-]', '_', path)
    return safe_name or "index"

def save_text(content, url):
    """Save cleaned text to disk."""
    os.makedirs(TEXT_OUTPUT_DIR, exist_ok=True)
    filename = os.path.join(TEXT_OUTPUT_DIR, clean_filename(url) + ".txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

def save_file(content, url):
    """Save binary files like PDF, DOCX, XLSX."""
    os.makedirs(FILE_OUTPUT_DIR, exist_ok=True)
    filename = os.path.join(FILE_OUTPUT_DIR, clean_filename(url))
    if not os.path.splitext(filename)[1]:
        filename += os.path.splitext(urlparse(url).path)[1]
    with open(filename, "wb") as f:
        f.write(content)
    print(f"[FILE SAVED] {filename}")

def extract_text_from_html(url):
    """Fetch page, strip all HTML, scripts, and styles."""
    try:
        response = requests.get(url, timeout=15, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
            tag.decompose()

        text = re.sub(r'\s+', ' ', soup.get_text(separator=' ', strip=True))
        return text
    except Exception as e:
        print(f"[HTML ERROR] {url}: {e}")
        return ""

def scrape_url(url):
    """Recursively scrape URLs within the same domain."""
    with lock:
        if url in visited:
            return
        visited.add(url)

    print(f"[SCRAPING] {url}")
    parsed = urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower()
    text = ""

    if ext in [".html", ".htm", ""]:
        text = extract_text_from_html(url)
    elif ext in [".doc", ".docx", ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".pdf", ".txt"]:
        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            save_file(response.content, url)
        except Exception as e:
            print(f"[FILE ERROR] {url}: {e}")
        return
    else:
        print(f"[SKIP] Unsupported file type: {url}")
        return

    if text:
        save_text(text, url)

    if ext in [".html", ".htm", ""]:
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            base = f"{parsed.scheme}://{parsed.netloc}"
            links = [urljoin(base, a.get("href")) for a in soup.find_all("a", href=True)]

            threads = []
            for link in links:
                link = link.split('#')[0]
                if not link.startswith("http"):
                    continue
                if urlparse(link).netloc != parsed.netloc:
                    continue

                t = threading.Thread(target=scrape_url, args=(link,))
                threads.append(t)
                t.start()

                if len(threads) >= THREAD_LIMIT:
                    for th in threads:
                        th.join()
                    threads = []

            for th in threads:
                th.join()

        except Exception as e:
            print(f"[LINK ERROR] {url}: {e}")

if __name__ == "__main__":
    os.makedirs(TEXT_OUTPUT_DIR, exist_ok=True)
    os.makedirs(FILE_OUTPUT_DIR, exist_ok=True)

    scrape_url(START_URL)
    print(f"\n✅ Crawl finished!")
    print(f"📁 Text files saved in: {TEXT_OUTPUT_DIR}")
    print(f"📦 Downloaded files saved in: {FILE_OUTPUT_DIR}")