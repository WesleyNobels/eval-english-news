import sys
import traceback

print("SCRIPT FILE LOADED", flush=True)

import feedparser
import requests

from bs4 import BeautifulSoup
from argostranslate import package, translate


# ============================================================
# CONFIGURATION
# ============================================================

FEEDS = {
    "Belgian News": "https://www.hln.be/nieuws/binnenland/rss.xml",
    "International News": "https://www.hln.be/buitenland/rss.xml",
    "Sports News": "https://www.hln.be/sport/rss.xml"
}

# Voorlopig testen we 1 artikel per categorie
MAX_ARTICLES = 1


# ============================================================
# TRANSLATION MODEL
# ============================================================

def install_translation_model():
    """Controleer en installeer het Nederlands-Engelse taalmodel."""

    print("Checking translation model...", flush=True)

    installed_languages = translate.get_installed_languages()

    for language in installed_languages:
        if language.code == "nl":
            for translation in language.translations_from:
                if translation.to_lang.code == "en":
                    print(
                        "Dutch-English model already installed.",
                        flush=True
                    )
                    return

    print(
        "Downloading Dutch-English translation model...",
        flush=True
    )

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

    print(
        "Translation model installed successfully.",
        flush=True
    )


# ============================================================
# TEXT PROCESSING
# ============================================================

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
    """Vertaal Nederlandse tekst naar Engels."""

    if not text:
        return ""

    print("Starting translation...", flush=True)

    translated = translate.translate(
        text,
        "nl",
        "en"
    )

    if not translated or not translated.strip():
        raise RuntimeError(
            "Translation returned an empty result."
        )

    print("Translation completed.", flush=True)

    return translated


# ============================================================
# IMAGE EXTRACTION
# ============================================================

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


# ============================================================
# RSS PROCESSING
# ============================================================

def process_feed(category, url):

    print("\n" + "=" * 60, flush=True)
    print(f"CATEGORY: {category}", flush=True)
    print("=" * 60, flush=True)

    response = requests.get(
        url,
        timeout=30,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    response.raise_for_status()

    feed = feedparser.parse(response.content)

    if feed.bozo and not feed.entries:
        raise RuntimeError(
            f"Invalid RSS feed for {category}: {feed.bozo_exception}"
        )

    print(
        f"Feed: {feed.feed.get('title', 'Unknown')}",
        flush=True
    )

    print(
        f"Articles available: {len(feed.entries)}",
        flush=True
    )

    if not feed.entries:
        raise RuntimeError(
            f"No articles found for {category}."
        )

    for entry in feed.entries[:MAX_ARTICLES]:

        original_title = entry.get("title", "")

        original_description = clean_html(
            entry.get("summary", "")
        )

        article_link = entry.get("link", "")

        image_url = get_image(entry)

        print("\n" + "-" * 60, flush=True)

        print("\nORIGINAL TITLE:", flush=True)
        print(original_title, flush=True)

        english_title = translate_text(
            original_title
        )

        print("\nENGLISH TITLE:", flush=True)
        print(english_title, flush=True)

        print("\nORIGINAL DESCRIPTION:", flush=True)
        print(original_description, flush=True)

        english_description = translate_text(
            original_description
        )

        print("\nENGLISH DESCRIPTION:", flush=True)
        print(english_description, flush=True)

        print("\nORIGINAL IMAGE:", flush=True)
        print(image_url, flush=True)

        print("\nARTICLE LINK:", flush=True)
        print(article_link, flush=True)

        print("\nARTICLE COMPLETED", flush=True)


# ============================================================
# MAIN
# ============================================================

def main():

    print("SCRIPT STARTED SUCCESSFULLY", flush=True)

    print(
        "EVAL Europe - Argos Translation Test",
        flush=True
    )

    install_translation_model()

    for category, url in FEEDS.items():
        process_feed(category, url)

    print(
        "\nTranslation test completed successfully.",
        flush=True
    )


# ============================================================
# EXECUTION
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except Exception:

        print(
            "\nERROR: Script execution failed!",
            flush=True
        )

        traceback.print_exc()

        sys.exit(1)
