import sys
import requests
from bs4 import BeautifulSoup


def clean_link(href):
    """Filter out unwanted links"""
    if not href:
        return False
    
    prefixes_to_exclude = [
        # Spanish
        '/wiki/Especial:', '/wiki/Wikipedia:', '/wiki/Anexo:', 
        '/wiki/Ayuda:', '/wiki/Archivo:', '/wiki/Plantilla:',
        '/wiki/Categoría:', '/wiki/Wikipedia_discusión:',
        # English
        '/wiki/Special:', '/wiki/Help:', '/wiki/File:', '/wiki/Template:',
        '/wiki/Category:', '/wiki/Talk:', '/wiki/Wikipedia_talk:',
        # Common
        '/wiki/MediaWiki:', '/wiki/Wikidata:', '/wiki/Wikifunctions:',
        '/wiki/Legal:', '/wiki/Policy:', '/wiki/Portal:'
    ]
    
    for prefix in prefixes_to_exclude:
        if href.startswith(prefix):
            return False
    
    return True


def get_links_from_page(url):
    """Get all Wikipedia links from a page"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
    print(f"Final URL after redirects: {response.url}")
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Try different selectors (Spanish uses mw-parser-output, English uses mw-content-text)
    main = soup.select_one("div.mw-parser-output")
    if not main or len(main.get_text(strip=True)) == 0:
        main = soup.select_one("div#mw-content-text")
    
    if not main:
        return []
    
    links = []
    seen = set()
    
    for a in main.select("a[href^='/wiki/']"):
        href = a.get("href")
        if not href:
            continue
        if href in seen:
            continue
        if not clean_link(href):
            continue
        
        item = {
            "href": href,
            "text": a.get_text(strip=True),
        }
        
        phrases = a.parent.get_text(strip=False).split(".")
        
        for phrase in phrases:
            if item["text"] in phrase:
                item["context"] = phrase
                break
        
        links.append(item)
        seen.add(href)
    
    return links


def test_page(url):
    """Test and show all links found on a page"""
    print(f"Testing URL: {url}")
    print("-" * 70)
    
    try:
        links = get_links_from_page(url)
        
        print(f"\nTotal links found: {len(links)}\n")
        
        if links:
            print("Links:")
            print("-" * 70)
            for i, link in enumerate(links, 1):
                print(f"{i}. {link['text']}")
                print(f"   https://es.wikipedia.org{link['href']}")
                if 'context' in link:
                    print(f"   Context: {link['context'][:80]}...")
                print()
        else:
            print("No links found!")
            
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = "https://es.wikipedia.org/wiki/Perro"
        print(f"Using default URL: {url}\n")
    
    test_page(url)
