import os
import requests

UNSPLASH_API_KEY = os.getenv("UNSPLASH_API_KEY")
UNSPLASH_URL = "https://api.unsplash.com/search/photos"

def fetch_unsplash_images(query, count=3):
    headers = {
        "Authorization": f"Client-ID {UNSPLASH_API_KEY}"
    }
    params = {
        "query": query,
        "per_page": count
    }
    try:
        r = requests.get(UNSPLASH_URL, headers=headers, params=params)
        r.raise_for_status()
        data = r.json()
        return [item["urls"]["regular"] for item in data.get("results", [])]
    except Exception as e:
        return []