import os
import sys
import time
import requests
from bs4 import BeautifulSoup
import gensim.downloader as api
from gensim.models import KeyedVectors
from urllib.parse import unquote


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


def load_model():
    """Load embedding model from local folder or download"""
    model_path = "models/glove-twitter-25.model"
    
    os.makedirs("models", exist_ok=True)
    
    if os.path.exists(model_path):
        print("Loading model from disk...")
        return KeyedVectors.load(model_path)
    else:
        print("Downloading model...")
        model = api.load("glove-twitter-25")
        model.save(model_path)
        print("Model saved.")
        return model


def find_best_link(links, target, model):
    """Find link most similar to target word"""
    best_link = None
    best_score = -999
    
    for link in links:
        word = link["text"].lower().replace(" ", "_")
        
        try:
            if word in model and target in model:
                score = model.similarity(word, target)
                if score > best_score:
                    best_score = score
                    best_link = link
        except:
            continue
    
    return best_link, best_score


def navigate(start_url, target_word, target_href=None):
    """Navigate from start to target using embeddings
    
    Args:
        start_url: Starting Wikipedia page URL
        target_word: Target word to search for
        target_href: Optional exact href to match (e.g., '/wiki/Cat')
    """
    print(f"Start: {start_url}")
    print(f"Target: {target_word}")
    if target_href:
        print(f"Target href: {target_href}")
    print("-" * 60)
    
    model = load_model()
    
    # Detect Wikipedia language from URL
    if "//en.wikipedia.org" in start_url:
        base = "https://en.wikipedia.org"
    elif "//es.wikipedia.org" in start_url:
        base = "https://es.wikipedia.org"
    else:
        # Default to Spanish
        base = "https://es.wikipedia.org"
    
    current_url = start_url
    path = [start_url]
    visited = set([start_url])
    jump = 0
    
    while True:
        jump += 1
        print(f"\nJump {jump}: {current_url}")
        
        links = get_links_from_page(current_url)
        print(f"Found {len(links)} links")
        
        # Check if target is directly in links
        for link in links:
            # If we have a target href, match it exactly
            if target_href and link["href"] == target_href:
                final = base + link["href"]
                path.append(final)
                print(f"\nFOUND! {link['text']} (exact href match)")
                print(f"\nPath taken ({jump} jumps):")
                for i, p in enumerate(path, 1):
                    print(f"{i}. {p}")
                return path
            
            # Otherwise match by text (exact match or word boundary)
            if not target_href:
                link_lower = link["text"].lower()
                target_lower = target_word.lower()
                
                if link_lower == target_lower or f" {target_lower} " in f" {link_lower} ":
                    final = base + link["href"]
                    path.append(final)
                    print(f"\nFOUND! {link['text']}")
                    print(f"\nPath taken ({jump} jumps):")
                    for i, p in enumerate(path, 1):
                        print(f"{i}. {p}")
                    return path
        
        # Find most similar link
        best, score = find_best_link(links, target_word.lower(), model)
        
        if not best:
            print("No valid links found")
            break
        
        next_url = base + best["href"]
        
        if next_url in visited:
            print("Already visited this page")
            break
        
        print(f"Best: {best['text']} (similarity: {score:.3f})")
        print(f"Going to: {next_url}")
        
        visited.add(next_url)
        path.append(next_url)
        current_url = next_url
        
        time.sleep(0.5)
    
    print(f"\nNot found after {jump} jumps")
    print(f"\nPath taken:")
    for i, p in enumerate(path, 1):
        print(f"{i}. {p}")
    return path


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        start = sys.argv[1]
        target_arg = sys.argv[2]
        
        if target_arg.startswith("http"):
            target_href = "/wiki/" + target_arg.split("/wiki/")[-1]
            # Extract clean title
            target = target_arg.split("/wiki/")[-1]
            target = unquote(target).replace("_", " ")
            print(f"Extracted target from URL: {target}")
            print(f"Target href: {target_href}\n")
        else:
            target = target_arg
            target_href = None
    else:
        start = "https://es.wikipedia.org/wiki/Perro"
        target = "cat"
        target_href = None
        print(f"Using defaults: start={start}, target={target}\n")
    
    navigate(start, target, target_href)
