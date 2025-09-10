# Helper to fetch Pexels images using API key
import requests

def fetch_pexels_images(query, api_key):
    url = f"https://api.pexels.com/v1/search?query={query}&per_page=10"
    headers = {"Authorization": api_key}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return [photo["src"]["large"] for photo in data.get("photos", [])]
        else:
            return []
    except Exception as e:
        return []
