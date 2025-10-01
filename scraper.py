import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json
import csv

def scrape_url(url):
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/91.0.4472.124 Safari/537.36"
            )
        }

        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')

        results = []
        seen = set()

        # Scrape text content
        for tag in soup.find_all(['h1', 'h2', 'p', 'article']):
            text = tag.get_text(strip=True)
            if text and text not in seen:
                results.append({
                    'type': 'text',
                    'title': tag.name.upper(),
                    'content': text
                })
                seen.add(text)

        # Scrape images
        for img in soup.find_all('img'):
            src = img.get('src')
            alt = img.get('alt', 'No description')
            if src:
                full_src = urljoin(url, src)
                if full_src not in seen:
                    results.append({
                        'type': 'image',
                        'title': alt,
                        'src': full_src
                    })
                    seen.add(full_src)

        # Scrape links
        for link in soup.find_all('a', href=True):
            href = urljoin(url, link['href'])
            text = link.get_text(strip=True) or href
            if href not in seen and href.startswith('http'):
                results.append({
                    'type': 'link',
                    'title': text,
                    'href': href
                })
                seen.add(href)

        if not results:
            results.append({
                'type': 'text',
                'title': 'No Content Found',
                'content': 'No useful content was extracted from the page.'
            })

        save_results(results)
        return results

    except Exception as e:
        return [{
            'type': 'error',
            'title': 'Error',
            'content': str(e)
        }]

def save_results(results, filename="scraped_data"):
    # Save to JSON
    with open(f"{filename}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    # Save to CSV (text only to avoid issues)
    with open(f"{filename}.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["type", "title", "content"])
        writer.writeheader()
        for r in results:
            if r["type"] == "text":
                writer.writerow({
                    "type": r["type"],
                    "title": r["title"],
                    "content": r.get("content", "")
                })
