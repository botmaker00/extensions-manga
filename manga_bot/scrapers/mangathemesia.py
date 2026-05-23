from bs4 import BeautifulSoup
from .base import MangaScraper

class MangaThemesiaScraper(MangaScraper):
    def __init__(self, base_url, name):
        super().__init__()
        self.base_url = base_url
        self.name = name

    def search(self, query):
        url = f"{self.base_url}/?s={query}"
        response = self.session.get(url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        results = []
        for item in soup.select('.bsx a'):
            results.append({
                'title': item['title'],
                'url': item['href'],
                'source': self.name
            })
        return results

    def get_chapters(self, manga_url):
        response = self.session.get(manga_url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        chapters = []
        for item in soup.select('.eplister ul li a'):
            title_elem = item.select_one('.chapternum')
            title = title_elem.text.strip() if title_elem else item.text.strip()
            chapters.append({
                'title': title,
                'url': item['href']
            })
        return chapters

    def get_images(self, chapter_url):
        response = self.session.get(chapter_url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        reader_area = soup.select_one('#readerarea')
        if reader_area:
            for img in reader_area.select('img'):
                if img.has_attr('src') and not img['src'].startswith('data:'):
                    images.append(img['src'])
        return images
