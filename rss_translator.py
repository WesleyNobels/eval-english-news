import feedparser
import requests

from bs4 import BeautifulSoup
from argostranslate import package, translate


# HLN RSS-feeds
FEEDS = {
    "Belgian News": "https://www.hln.be/nieuws/binnenland/rss.xml",
    "International News": "https://www.hln.be/buitenland/rss.xml",
    "Sports News": "https://www.hln.be/sport/rss.xml"
}


def install_translation_model():
    """Installeer het Nederlandse naar Engelse taalmodel."""

    print("Checking translation model...")

    installed_languages = translate.get_installed_languages()

    for language in installed_languages:
        if language.code == "nl":
            for translation in language.translations_from:
                if translation.to_lang.code == "en":
                    print("Dutch-English model already installed.")
                    return

    print("Downloading Dutch-English translation model...")

    package.update_package_index()

    available_packages = package.get_available_packages()

    matching_packages = [
        p for p in available_packages
        if p.from_code == "nl" and p.to_code == "en"
    ]

    if not matching_packages:
        raise RuntimeError(
            "No Dutch-English translation model available."
        )

    model_path = matching_packages[0].download()

    package.install_from_path(model_path)

    print("Translation model installed successfully.")


def clean_html(text):
    """Verwijder HTML uit de samenvatting."""

    if not text:
        return ""

    soup = BeautifulSoup(text, "html.parser")

    return soup.get_text(
        separator=" ",
        strip=True
    )


def translate_text(text):
    """Vertaal Nederlandse tekst naar Engels."""

    if not text:
        return ""

    return translate.translate(
        text,
        "nl",
        "en"
    )


def get_image(entry):
    """Haal de originele HLN-afbeelding op."""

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

    print("\n" + "=" * 60)
    print(f"CATEGORY: {category}")
    print("=" * 60)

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

        # Test voorlopig slechts 1 artikel
        for entry in feed.entries[:1]:

            original_title = entry.get("title", "")

            original_description = clean_html(
                entry.get("summary", "")
            )

            article_link = entry.get("link", "")

            image_url = get_image(entry)

            print("\nORIGINAL TITLE:")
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

    except Exception as error:
        print(f"Feed processing error: {error}")
        raise


def main():

    print("EVAL Europe - Argos Translation Test")

    # Installeer taalmodel eenmaal
    install_translation_model()

    # Ver
