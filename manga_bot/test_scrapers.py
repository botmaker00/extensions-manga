import os
import sys

# Ensure imports work regardless of where script is called from
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import SCRAPERS
import socket

# Lower timeout for testing to not hang indefinitely
socket.setdefaulttimeout(5)

def test_all_scrapers():
    query = "leveling"
    working = []
    broken = []

    print(f"Testing {len(SCRAPERS)} scrapers with query: '{query}'")

    for scraper in SCRAPERS:
        name = getattr(scraper, 'name', scraper.__class__.__name__)
        # Also enforce timeout on requests session
        if hasattr(scraper, 'session'):
            scraper.session.timeout = 5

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
            err = str(e).split('Caused by')[0][:50].strip()
            print(f"ERROR: {err}")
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
