from .base import MangaScraper

class MangaDexScraper(MangaScraper):
    def search(self, query):
        url = "https://api.mangadex.org/manga"
        params = {
            "title": query,
            "limit": 10,
            "order[relevance]": "desc"
        }
        response = self.session.get(url, params=params, timeout=5)
        data = response.json()

        results = []
        if data.get("result") == "ok":
            for item in data.get("data", []):
                title = item["attributes"]["title"].get("en", "Unknown Title")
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
        response = self.session.get(url, params=params, timeout=5)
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
        response = self.session.get(url, timeout=5)
        data = response.json()

        images = []
        if data.get("result") == "ok":
            base_url = data["baseUrl"]
            hash_val = data["chapter"]["hash"]
            for img in data["chapter"]["data"]:
                images.append(f"{base_url}/data/{hash_val}/{img}")
        return images
