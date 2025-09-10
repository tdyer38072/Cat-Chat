import requests

def run(payload):
    # Redirected to plugin-style run
    try:
        return generate_elai_video(payload)
    except Exception as e:
        return {'error': str(e)}
    url = "https://api.elai.io/v1/video"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {"script": prompt}
    response = requests.post(url, headers=headers, json=data)
    return response.json()