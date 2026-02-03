import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import sys


def get_links(url):
    """
    Get all links from a web page.
    
    Args:
        url: URL of the web page
        
    Returns:
        All the links found on the page
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        html = response.text
        
        soup = BeautifulSoup(html, "html.parser")
        
        links = soup.find_all("a")
        
        urls = []
        for link in links:
            href = link.get("href")
            if href:
                # Convertir a URL absoluta
                url_completa = urljoin(url, href)
                urls.append(url_completa)
        
        return urls
    
    except requests.exceptions.RequestException as e:
        print(f"Error al descargar la página: {e}", file=sys.stderr)
        return []


def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = "https://es.wikipedia.org/wiki/Wikipedia:Portada"
        print(f"Usando URL por defecto: {url}\n")
    
    print(f"Extrayendo links de: {url}\n")
    
    # Obtener y mostrar los links
    links = clean_links(get_links(url))
    
    if links:
        print(f"Se encontraron {len(links)} links:\n")
        for link in links:
            print(link)
    else:
        print("No se encontraron links.")
        
def clean_links(links):
    """
    Cleaning all the links geting the value word

    Args:
        links: listo of links
    """
    cleaned = []
    for link in links:
        parts = link.rstrip('/').split('/')
        if parts:
            if parts[-1] not in cleaned:
                cleaned.append(parts[-1])
    return cleaned


if __name__ == "__main__":
    main()
