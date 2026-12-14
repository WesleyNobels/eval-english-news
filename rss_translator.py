import feedparser
import requests
from html.parser import HTMLParser

# Onze drie HLN RSS-feeds
FEEDS = {
    "Belgian News": "https://www.hln.be/nieuws/binnenland/rss.xml",
    "International News": "https://www.hln.be/buitenland/rss.xml",
    "Sports News": "https://www.hln.be/sport/rss.xml"
}


def get_image(entry):
    """Zoek de originele afbeelding van het RSS-artikel."""

    # Controleer media:content
    if hasattr(entry, "media_content"):
        for media in entry.media_content:
            if media.get("url"):
                return media["url"]

    # Controleer media:thumbnail
    if hasattr(entry, "media_thumbnail"):
        for media in entry.media_thumbnail:
            if media.get("url"):
                return media["url"]

    # Controleer enclosure
    if hasattr(entry, "enclosures"):
        for enclosure in entry.enclosures:
            if enclosure.get("type", "").startswith("image/"):
                return enclosure.get("href", "")

    return None


def check_feed(category, url):

    print(f"\n--- {category} ---")

    try:
        response = requests.get(
            url,
            timeout=30,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        response.raise_for_status()

        feed = feedparser.parse(response.content)

        print(f"Feed title: {feed.feed.get('title', 'Unknown')}")
        print(f"Articles found: {len(feed.entries)}")

        for entry in feed.entries[:3]:

            title = entry.get("title", "")
            link = entry.get("link", "")
            description = entry.get("summary", "")
            image = get_image(entry)

            print("\nARTICLE")
            print(f"Title: {title}")
            print(f"Link: {link}")
            print(f"Image: {image}")
            print(f"Description available: {bool(description)}")

    except Exception as error:
        print(f"ERROR: {error}")


def main():

    print("EVAL Europe - RSS Feed Test")

    for category, url in FEEDS.items():
        check_feed(category, url)


if __name__ == "__main__":
    main()
