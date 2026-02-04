# Import libraries
import os
import sys
import requests
from bs4 import BeautifulSoup
import gensim.downloader as api
from gensim.models import KeyedVectors
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA

def clean_link(href):
    """
    Filter out unwanted links
    """
    if not href:
        return False
    
    prefixes_to_exclude = [
        '/wiki/Especial:', '/wiki/Wikipedia:', '/wiki/Anexo:', 
        '/wiki/Ayuda:', '/wiki/Archivo:', '/wiki/Plantilla:',
        '/wiki/Categoría:', '/wiki/Wikipedia_discusión:',
        '/wiki/MediaWiki:', '/wiki/Wikidata:', '/wiki/Wikifunctions:',
        '/wiki/Legal:', '/wiki/Policy:', '/wiki/Portal:'
    ]
    
    for prefix in prefixes_to_exclude:
        if href.startswith(prefix):
            return False
    
    return True


def get_all_valid_links(response_text, context=20):
    main = response_text.select_one("div.mw-content-ltr.mw-parser-output")
    if not main:
        return response_text
    
    links = []
    seen = set()  # Remove duplicates links
    
    # Let's get all the links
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

def get_model():
    # Check if model is in local 'models' folder, if not download it
    model_name = "glove-twitter-25"
    models_dir = "models"
    model_path = os.path.join(models_dir, f"{model_name}.model")

    # Create models folder if it doesn't exist
    os.makedirs(models_dir, exist_ok=True)

    # Check if model exists locally
    if os.path.exists(model_path):
        model = KeyedVectors.load(model_path)
        print("Model loaded from local folder!")
    else:
        print("Model not found in local folder.")
        model = api.load(model_name)
        print("Model downloaded!")
        
        model.save(model_path)
        print("Model saved locally!")
    return model

def main():
    
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = "https://es.wikipedia.org/wiki/Wikipedia:Portada"
        print(f"Using default URL: {url}\n")
    
    print(f"Extracting links from: {url}\n")
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        links = get_all_valid_links(soup)
        
        if links:
            print(f"Found {len(links)} links:\n")
            for link in links:
                print(f"{link['text']}")
        else:
            print("Not found links.")
    
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}", file=sys.stderr)
        
def envading_words(words):
    model = Word2Vec(sentences, vector_size=100, window=5, min_count=1, workers=4)
    


if __name__ == "__main__":
    main()
