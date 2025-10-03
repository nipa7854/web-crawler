import asyncio
import aiohttp
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re

# Local imports
from db import init_db, SessionLocal, CrawledPage
from utils import (
    extract_pdf_content,
    extract_docx_content,
    extract_excel_content,
    extract_csv_content,
)


# -----------------------------
# Utility: unwanted text cleaner
# -----------------------------
def clean_content(text: str) -> str:
    if not text:
        return ""

    unwanted_patterns = [
        "মূল পাঠ্য",
        "Choose a language below",
        "Google Translate",
        "Translate দ্বারা পরিচালিত"
    ]
    for pattern in unwanted_patterns:
        text = text.replace(pattern, "")

    cleaned = re.sub(r"\s+", " ", text).strip()
    english_only = re.sub(r"[^a-zA-Z0-9\s.,;:!?@#%&()\[\]\-_/']", "", cleaned)

    return english_only.strip() if english_only.strip() else text.strip()


# -----------------------------
# DB save helper
# -----------------------------
async def save_to_db(url, depth, file_type, content):
    session = SessionLocal()
    try:
        cleaned_content = clean_content(content or "")
        if not cleaned_content:
            print(f"⚠️ Skipped (empty/non-English): {url}")
            return
        page = CrawledPage(url=url, depth=depth, file_type=file_type, content=cleaned_content)
        session.add(page)
        session.commit()
        print(f"✅ Saved to DB: {url} ({file_type})")
    except Exception as e:
        session.rollback()
        print(f"❌ DB Error saving {url}: {e}")
    finally:
        session.close()


# -----------------------------
# HTTP helpers
# -----------------------------
async def fetch_html(session, url):
    try:
        async with session.get(url, timeout=30) as response:
            if response.status == 200 and "text/html" in response.headers.get("Content-Type", ""):
                return await response.text()
            return None
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


async def extract_links_manually(html, base_url):
    try:
        soup = BeautifulSoup(html, "html.parser")
        return [urljoin(base_url, a.get("href")) for a in soup.find_all("a", href=True)]
    except Exception as e:
        print(f"Error extracting links: {e}")
        return []


async def download_file(session, url):
    try:
        async with session.get(url, timeout=60) as response:
            if response.status == 200:
                return await response.read()
    except Exception as e:
        print(f"Error downloading {url}: {e}")
    return None


# -----------------------------
# Main crawler
# -----------------------------
async def main():
    init_db()

    url = input("Enter the starting URL: ").strip()
    try:
        max_depth = int(input("Enter the depth level: ").strip())
    except ValueError:
        max_depth = 2

    file_handlers = {
        ".pdf": {"extract": extract_pdf_content, "type": "PDF"},
        ".docx": {"extract": extract_docx_content, "type": "Word"},
        ".xlsx": {"extract": extract_excel_content, "type": "Excel"},
        ".csv": {"extract": extract_csv_content, "type": "CSV"},
    }

    # -------------------------------
    # CASE 1: Direct file link
    # -------------------------------
    parsed = urlparse(url)
    ext = next((x for x in file_handlers if parsed.path.lower().endswith(x)), None)
    if ext:
        async with aiohttp.ClientSession() as session:
            data = await download_file(session, url)
            if data:
                try:
                    content = file_handlers[ext]["extract"](data)
                    await save_to_db(url, 0, file_handlers[ext]["type"], content)
                    print("✅ Direct file extracted and saved.")
                except Exception as e:
                    print(f"❌ Error extracting {url}: {e}")
        return

    # -------------------------------
    # CASE 2: Normal website crawl
    # -------------------------------
    config = CrawlerRunConfig(
        deep_crawl_strategy=BFSDeepCrawlStrategy(max_depth=max_depth, include_external=False),
        verbose=True,
        check_robots_txt=True,
    )

    async with AsyncWebCrawler() as crawler, aiohttp.ClientSession() as session:
        html = await fetch_html(session, url)
        links = await extract_links_manually(html, url) if html else []

        try:
            results = await crawler.arun(url, config=config)
        except Exception as e:
            print(f"Crawl error: {e}")
            results = []

        # Save HTML pages
        for result in results:
            depth = result.metadata.get("depth", 0)
            await save_to_db(result.url, depth, "HTML", result.markdown or "")

        # Handle file links inside HTML
        for file_url in links:
            parsed = urlparse(file_url)
            ext = next((x for x in file_handlers if parsed.path.lower().endswith(x)), None)
            if not ext:
                continue
            data = await download_file(session, file_url)
            if data:
                try:
                    content = file_handlers[ext]["extract"](data)
                    await save_to_db(file_url, 1, file_handlers[ext]["type"], content)
                except Exception as e:
                    print(f"Error processing {file_url}: {e}")

    print("Crawling completed. All results saved into database.")


if __name__ == "__main__":
    asyncio.run(main())
