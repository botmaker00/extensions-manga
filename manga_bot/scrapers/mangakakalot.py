from bs4 import BeautifulSoup
from .base import MangaScraper

class MangakakalotScraper(MangaScraper):
    def search(self, query):
        search_query = query.replace(" ", "_")
        url = f"https://manganato.com/search/story/{search_query}"
        response = self.session.get(url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        results = []
        for item in soup.select('.search-story-item'):
            title_elem = item.select_one('.item-title')
            if title_elem:
                results.append({
                    'title': title_elem.text.strip(),
                    'url': title_elem['href'],
                    'source': 'Manganato'
                })
        return results

    def get_chapters(self, manga_url):
        response = self.session.get(manga_url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        chapters = []
        for item in soup.select('ul.row-content-chapter li a'):
            chapters.append({
                'title': item.text.strip(),
                'url': item['href']
            })
        return chapters

    def get_images(self, chapter_url):
        response = self.session.get(chapter_url, headers={"Referer": "https://manganato.com/"}, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        for img in soup.select('.container-chapter-reader img'):
            images.append(img['src'])
        return images
