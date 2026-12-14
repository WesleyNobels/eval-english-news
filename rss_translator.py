import feedparser
import requests
import time

from bs4 import BeautifulSoup
from deep_translator import GoogleTranslator


# Onze drie HLN RSS-feeds
FEEDS = {
    "Belgian News": "https://www.hln.be/nieuws/binnenland/rss.xml",
    "International News": "https://www.hln.be/buitenland/rss.xml",
    "Sports News": "https://www.hln.be/sport/rss.xml"
}


# Vertaalinstellingen
translator = GoogleTranslator(
    source="nl",
    target="en"
)


def clean_html(text):
    """Verwijder HTML-opmaak uit de samenvatting."""

    if not text:
        return ""

    soup = BeautifulSoup(text, "html.parser")

    return soup.get_text(
        separator=" ",
        strip=True
    )


def translate_text(text):
    """Vertaal Nederlandse tekst naar het Engels."""

    if not text:
        return ""

    try:
        translated = translator.translate(text)

        time.sleep(1)

        return translated

    except Exception as error:
        print(f"Translation error: {error}")

        return None


def get_image(entry):
    """Zoek de originele HLN-afbeelding."""

    if hasattr(entry, "media_content"):
        for media in entry.media_content:
            if media.get("url"):
                return media["url"]

    if hasattr(entry, "media_thumbnail"):
        for media in entry.media_thumbnail:
            if media.get("url"):
                return media["url"]

    if hasattr(entry, "enclosures"):
        for enclosure in entry.enclosures:
            if enclosure.get("type", "").startswith("image/"):
                return enclosure.get("href", "")

    return None


def process_feed(category, url):

    print(f"\n{'=' * 60}")
    print(f"CATEGORY: {category}")
    print(f"{'=' * 60}")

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

        print(f"Feed: {feed.feed.get('title', 'Unknown')}")
        print(f"Articles available: {len(feed.entries)}")

        # Voorlopig maximaal 3 artikelen testen
        for entry in feed.entries[:3]:

            original_title = entry.get("title", "")

            original_description = clean_html(
                entry.get("summary", "")
            )

            article_link = entry.get("link", "")

            image_url = get_image(entry)

            print("\n" + "-" * 60)

            print("ORIGINAL TITLE:")
            print(original_title)

            english_title = translate_text(
                original_title
            )

            print("\nENGLISH TITLE:")
            print(english_title)

            print("\nORIGINAL DESCRIPTION:")
            print(original_description)

            english_description = translate_text(
                original_description
            )

            print("\nENGLISH DESCRIPTION:")
            print(english_description)

            print("\nORIGINAL IMAGE:")
            print(image_url)

            print("\nARTICLE LINK:")
            print(article_link)

            print("-" * 60)

    except Exception as error:
        print(f"Feed processing error: {error}")


def main():

    print("EVAL Europe - English RSS Translation Test")

    for category, url in FEEDS.items():
        process_feed(category, url)

    print("\nTranslation test completed.")


if __name__ == "__main__":
    main()
