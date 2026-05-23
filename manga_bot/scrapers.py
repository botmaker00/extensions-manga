import requests
from bs4 import BeautifulSoup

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

# Example based on Mangakakalot/Manganato structure
class MangakakalotScraper(MangaScraper):
    def search(self, query):
        # Manganato search
        search_query = query.replace(" ", "_")
        url = f"https://manganato.com/search/story/{search_query}"
        response = self.session.get(url)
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
        response = self.session.get(manga_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        chapters = []
        for item in soup.select('ul.row-content-chapter li a'):
            chapters.append({
                'title': item.text.strip(),
                'url': item['href']
            })
        return chapters

    def get_images(self, chapter_url):
        response = self.session.get(chapter_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        for img in soup.select('.container-chapter-reader img'):
            images.append(img['src'])
        return images

# Example based on MangaThemesia (AsuraScans/FlameComics structure)
class MangaThemesiaScraper(MangaScraper):
    def __init__(self, base_url, name):
        super().__init__()
        self.base_url = base_url
        self.name = name

    def search(self, query):
        url = f"{self.base_url}/?s={query}"
        response = self.session.get(url)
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
        response = self.session.get(manga_url)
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
        response = self.session.get(chapter_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        reader_area = soup.select_one('#readerarea')
        if reader_area:
            for img in reader_area.select('img'):
                if img.has_attr('src') and not img['src'].startswith('data:'):
                    images.append(img['src'])
        return images


# A registry to hold top scrapers
SCRAPERS = [
    MangakakalotScraper(),
    MangaThemesiaScraper("https://asuracomic.net", "AsuraScans"),
    MangaThemesiaScraper("https://flamecomics.com", "FlameComics"),
    MangaThemesiaScraper("https://luminousscans.com", "LuminousScans"),
    MangaThemesiaScraper("https://reaperscans.com", "ReaperScans"),
    MangaThemesiaScraper("https://void-scans.com", "VoidScans"),
    MangaThemesiaScraper("https://drakescans.org", "DrakeScans"),
    MangaThemesiaScraper("https://realmscans.to", "RealmScans"),
    MangaThemesiaScraper("https://surya-scans.com", "SuryaScans"),
    MangaThemesiaScraper("https://demoncomics.org", "DemonComics"),
]

def search_all(query):
    results = []
    for scraper in SCRAPERS:
        try:
            results.extend(scraper.search(query))
        except Exception as e:
            print(f"Error searching {scraper.__class__.__name__}: {e}")
    return results

def get_scraper_by_url(url):
    if "manganato.com" in url or "mangakakalot.com" in url or "chapmanganato.com" in url:
        return MangakakalotScraper()
    for scraper in SCRAPERS:
        if isinstance(scraper, MangaThemesiaScraper) and scraper.base_url in url:
            return scraper
    return None
