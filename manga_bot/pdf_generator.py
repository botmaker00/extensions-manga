import os
import requests
from io import BytesIO
from PIL import Image

def download_image(url, referer=None):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    }
    if referer:
        headers["Referer"] = referer

    response = requests.get(url, headers=headers, stream=True)
    if response.status_code == 200:
        return BytesIO(response.content)
    return None

def create_pdf(images_urls, output_path, chapter_url):
    images = []

    for url in images_urls:
        img_data = download_image(url, referer=chapter_url)
        if img_data:
            try:
                img = Image.open(img_data)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                images.append(img)
            except Exception as e:
                print(f"Error opening image {url}: {e}")

    if not images:
        return False

    try:
        images[0].save(
            output_path, "PDF", resolution=100.0, save_all=True, append_images=images[1:]
        )
        return True
    except Exception as e:
        print(f"Error saving PDF: {e}")
        return False
