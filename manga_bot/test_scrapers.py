from scrapers import SCRAPERS
import sys

def test_all_scrapers():
    query = "leveling"
    working = []
    broken = []

    print(f"Testing {len(SCRAPERS)} scrapers with query: '{query}'")

    for scraper in SCRAPERS:
        name = getattr(scraper, 'name', scraper.__class__.__name__)
        print(f"Testing: {name}...", end=" ", flush=True)
        try:
            results = scraper.search(query)
            if isinstance(results, list):
                print(f"OK ({len(results)} results)")
                working.append(name)
            else:
                print("FAILED (Returned non-list)")
                broken.append(name)
        except Exception as e:
            print(f"ERROR: {e}")
            broken.append(name)

    print("\n--- Summary ---")
    print(f"Working: {len(working)}")
    print(f"Broken/Failed: {len(broken)}")

    if broken:
        print("\nBroken Scrapers:")
        for b in broken:
            print(f"- {b}")

if __name__ == "__main__":
    test_all_scrapers()
