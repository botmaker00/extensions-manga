import requests

class MangaScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        })

    def search(self, query):
        raise NotImplementedError

    def get_chapters(self, manga_url):
        raise NotImplementedError

    def get_images(self, chapter_url):
        raise NotImplementedError
