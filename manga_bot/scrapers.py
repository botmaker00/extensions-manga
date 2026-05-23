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


# MangaDex implementation using API
class MangaDexScraper(MangaScraper):
    def search(self, query):
        url = "https://api.mangadex.org/manga"
        params = {
            "title": query,
            "limit": 10,
            "order[relevance]": "desc"
        }
        response = self.session.get(url, params=params)
        data = response.json()

        results = []
        if data.get("result") == "ok":
            for item in data.get("data", []):
                title = item["attributes"]["title"].get("en", "Unknown Title")
                # Fallback if english title is missing
                if title == "Unknown Title" and item["attributes"]["title"]:
                    title = list(item["attributes"]["title"].values())[0]

                results.append({
                    'title': title,
                    'url': f"mangadex_manga_{item['id']}",
                    'source': 'MangaDex'
                })
        return results

    def get_chapters(self, manga_url):
        manga_id = manga_url.split("_")[-1]
        url = f"https://api.mangadex.org/manga/{manga_id}/feed"
        params = {
            "translatedLanguage[]": ["en"],
            "limit": 50,
            "order[chapter]": "desc",
            "includes[]": ["scanlation_group"]
        }
        response = self.session.get(url, params=params)
        data = response.json()

        chapters = []
        if data.get("result") == "ok":
            for item in data.get("data", []):
                chap_num = item["attributes"].get("chapter", "")
                title = item["attributes"].get("title", "")
                chap_title = f"Chapter {chap_num}"
                if title:
                    chap_title += f" - {title}"

                chapters.append({
                    'title': chap_title,
                    'url': f"mangadex_chapter_{item['id']}"
                })
        return chapters

    def get_images(self, chapter_url):
        chapter_id = chapter_url.split("_")[-1]
        url = f"https://api.mangadex.org/at-home/server/{chapter_id}"
        response = self.session.get(url)
        data = response.json()

        images = []
        if data.get("result") == "ok":
            base_url = data["baseUrl"]
            hash_val = data["chapter"]["hash"]
            for img in data["chapter"]["data"]:
                images.append(f"{base_url}/data/{hash_val}/{img}")
        return images

# Example based on Madara structure (very common in Tachiyomi/Keiyoushi)
class MadaraScraper(MangaScraper):
    def __init__(self, base_url, name):
        super().__init__()
        self.base_url = base_url
        self.name = name

    def search(self, query):
        url = f"{self.base_url}/"
        params = {"s": query, "post_type": "wp-manga"}
        response = self.session.get(url, params=params)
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
        # Madara often requires a POST request to get chapters
        manga_id = None
        response = self.session.get(manga_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        manga_id_elem = soup.select_one('#manga-chapters-holder')
        if manga_id_elem and manga_id_elem.has_attr('data-id'):
            manga_id = manga_id_elem['data-id']

        chapters = []
        if manga_id:
            ajax_url = f"{self.base_url}/wp-admin/admin-ajax.php"
            data = {"action": "manga_get_chapters", "manga": manga_id}
            chap_response = self.session.post(ajax_url, data=data)
            chap_soup = BeautifulSoup(chap_response.content, 'html.parser')

            for item in chap_soup.select('.wp-manga-chapter a'):
                chapters.append({
                    'title': item.text.strip(),
                    'url': item['href']
                })
        else:
            # Fallback for some madara themes
            for item in soup.select('.wp-manga-chapter a'):
                chapters.append({
                    'title': item.text.strip(),
                    'url': item['href']
                })

        return chapters

    def get_images(self, chapter_url):
        response = self.session.get(chapter_url)
        soup = BeautifulSoup(response.content, 'html.parser')

        images = []
        for img in soup.select('.reading-content img'):
            if img.has_attr('data-src'):
                images.append(img['data-src'].strip())
            elif img.has_attr('src') and not img['src'].startswith('data:'):
                images.append(img['src'].strip())
        return images

# A registry to hold top scrapers
SCRAPERS = [
    MangakakalotScraper(),
    MangaThemesiaScraper("https://asuracomic.net", "AsuraScans"),
    MangaThemesiaScraper("https://flamecomics.com", "FlameComics"),
    MangaThemesiaScraper("https://luminousscans.com", "LuminousScans"),
    MangaThemesiaScraper("https://reaperscans.com", "ReaperScans"),
    MangaThemesiaScraper("https://void-scans.com", "VoidScans"),

    MangaDexScraper(),
    MangaThemesiaScraper("https://mangaclash.com", "MangaClash"),
    MangaThemesiaScraper("https://manhwa18.cc", "Manhwa18"),
    MangaThemesiaScraper("https://kunmanga.com", "KunManga"),
    MangaThemesiaScraper("https://toonily.com", "Toonily"),
    MangaThemesiaScraper("https://mangatx.com", "MangaTX"),
    MadaraScraper("https://1stkissmanga.io", "1stKissManga"),
    MadaraScraper("https://mangabob.com", "MangaBob"),
    MadaraScraper("https://manhwatop.com", "ManhwaTop"),
    MadaraScraper("https://mangatx.com", "MangaTX (Madara)"),
    MadaraScraper("https://manhuafast.com", "ManhuaFast"),
    MadaraScraper("https://hiperdex.com", "Hiperdex"),
    MadaraScraper("https://manga-scantrad.net", "MangaScantrad"),
    MadaraScraper("https://mangazuki.co", "MangaZuki"),
    MadaraScraper("https://manhuascan.io", "ManhuaScan"),
    MadaraScraper("https://manhwanew.com", "ManhwaNew"),
    MadaraScraper("https://s2manga.com", "S2Manga"),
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
    if url.startswith("mangadex_"):
        return MangaDexScraper()
    for scraper in SCRAPERS:
        if isinstance(scraper, MadaraScraper) and scraper.base_url in url:
            return scraper
    return None
