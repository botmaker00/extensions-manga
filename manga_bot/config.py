from scrapers.mangadex import MangaDexScraper
from scrapers.mangakakalot import MangakakalotScraper
from scrapers.mangathemesia import MangaThemesiaScraper
from scrapers.madara import MadaraScraper

SCRAPERS = [
    MangaDexScraper(),
    MangakakalotScraper(),
    MangaThemesiaScraper("https://asuracomic.net", "AsuraScans"),
    MangaThemesiaScraper("https://flamecomics.com", "FlameComics"),
    MangaThemesiaScraper("https://luminousscans.com", "LuminousScans"),
    MangaThemesiaScraper("https://reaperscans.com", "ReaperScans"),
    MangaThemesiaScraper("https://void-scans.com", "VoidScans"),
    MangaThemesiaScraper("https://mangaclash.com", "MangaClash"),
    MangaThemesiaScraper("https://manhwa18.cc", "Manhwa18"),
    MangaThemesiaScraper("https://kunmanga.com", "KunManga"),
    MangaThemesiaScraper("https://toonily.com", "Toonily"),
    MangaThemesiaScraper("https://manhwa-freak.com", "ManhwaFreak"),
    MangaThemesiaScraper("https://mangatale.co", "MangaTale"),
    MangaThemesiaScraper("https://kiryuu.id", "Kiryuu"),
    MangaThemesiaScraper("https://mangasushi.org", "MangaSushi"),
    MangaThemesiaScraper("https://ksgroupscans.com", "KSGroupScans"),
    MangaThemesiaScraper("https://xcalibrscans.com", "XCalibrScans"),
    MangaThemesiaScraper("https://immortalupdates.com", "ImmortalUpdates"),
    MangaThemesiaScraper("https://mangapuma.com", "MangaPuma"),
    MadaraScraper("https://1stkissmanga.io", "1stKissManga"),
    MadaraScraper("https://manhwatop.com", "ManhwaTop"),
    MadaraScraper("https://manhuafast.com", "ManhuaFast"),
    MadaraScraper("https://hiperdex.com", "Hiperdex"),
    MadaraScraper("https://manga-scantrad.net", "MangaScantrad"),
    MadaraScraper("https://mangazuki.co", "MangaZuki"),
    MadaraScraper("https://manhuascan.io", "ManhuaScan"),
    MadaraScraper("https://manhwanew.com", "ManhwaNew"),
    MadaraScraper("https://s2manga.com", "S2Manga"),
    MadaraScraper("https://manhuaus.com", "ManhuaUS"),
    MadaraScraper("https://manhuaplus.org", "ManhuaPlus"),
    MadaraScraper("https://topmanhua.com", "TopManhua"),
    MadaraScraper("https://zinmanga.net", "ZinMangaNet"),

    MadaraScraper("https://manhuaus.org", "ManhuaUSOrg"),

    MangaThemesiaScraper("https://asuracomic.net", "AsuraScans2"),


]

def search_all(query):
    results = []
    for scraper in SCRAPERS:
        try:
            results.extend(scraper.search(query))
        except Exception as e:
            print(f"Error searching {getattr(scraper, 'name', scraper.__class__.__name__)}: {e}")
    return results

def get_scraper_by_url(url):
    if "manganato.com" in url or "mangakakalot.com" in url or "chapmanganato.com" in url:
        return MangakakalotScraper()
    if url.startswith("mangadex_"):
        return MangaDexScraper()
    for scraper in SCRAPERS:
        if isinstance(scraper, (MangaThemesiaScraper, MadaraScraper)) and scraper.base_url in url:
            return scraper
    return None
