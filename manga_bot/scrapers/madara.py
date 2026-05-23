from bs4 import BeautifulSoup
from .base import MangaScraper

class MadaraScraper(MangaScraper):
    def __init__(self, base_url, name):
        super().__init__()
        self.base_url = base_url
        self.name = name

    def search(self, query):
        url = f"{self.base_url}/"
        params = {"s": query, "post_type": "wp-manga"}
        response = self.session.get(url, params=params, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        results = []
        for item in soup.select('.c-tabs-item__content'):
            title_elem = item.select_one('.post-title a')
            if title_elem:
                results.append({
                    'title': title_elem.text.strip(),
                    'url': title_elem['href'],
                    'source': self.name
                })
        return results

    def get_chapters(self, manga_url):
        manga_id = None
        response = self.session.get(manga_url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        manga_id_elem = soup.select_one('#manga-chapters-holder')
        if manga_id_elem and manga_id_elem.has_attr('data-id'):
            manga_id = manga_id_elem['data-id']

        chapters = []
        if manga_id:
            ajax_url = f"{self.base_url}/wp-admin/admin-ajax.php"
            data = {"action": "manga_get_chapters", "manga": manga_id}
            chap_response = self.session.post(ajax_url, data=data, timeout=5)
            chap_soup = BeautifulSoup(chap_response.content, 'html.parser')

            for item in chap_soup.select('.wp-manga-chapter a'):
                chapters.append({
                    'title': item.text.strip(),
                    'url': item['href']
                })
        else:
            for item in soup.select('.wp-manga-chapter a'):
                chapters.append({
                    'title': item.text.strip(),
                    'url': item['href']
                })

        return chapters

    def get_images(self, chapter_url):
        response = self.session.get(chapter_url, timeout=5)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        for img in soup.select('.reading-content img'):
            if img.has_attr('data-src'):
                images.append(img['data-src'].strip())
            elif img.has_attr('src') and not img['src'].startswith('data:'):
                images.append(img['src'].strip())
        return images
