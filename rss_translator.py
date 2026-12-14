import json
import re
import sys
import traceback

import feedparser
import requests

from bs4 import BeautifulSoup
from argostranslate import package, translate


FEEDS = {
    "Belgian News": "https://www.hln.be/nieuws/binnenland/rss.xml",
    "International News": "https://www.hln.be/buitenland/rss.xml",
    "Sports News": "https://www.hln.be/sport/rss.xml"
}

MAX_ARTICLES = 1


def load_rules():
    with open("translation_rules.json", "r", encoding="utf-8") as f:
        return json.load(f)


def install_translation_model():
    print("Checking translation model...", flush=True)

    installed_languages = translate.get_installed_languages()

    for language in installed_languages:
        if language.code == "nl":
            for translation in language.translations_from:
                if translation.to_lang.code == "en":
                    print("Translation model available.", flush=True)
                    return

    print("Downloading translation model...", flush=True)

    package.update_package_index()

    available = package.get_available_packages()

    matching = [
        p for p in available
        if p.from_code == "nl" and p.to_code == "en"
    ]

    if not matching:
        raise RuntimeError("Dutch-English model unavailable.")

    path = matching[0].download()
    package.install_from_path(path)

    print("Translation model installed.", flush=True)


def clean_html(text):
    if not text:
        return ""

    soup = BeautifulSoup(text, "html.parser")

    return soup.get_text(separator=" ", strip=True)


def protect_terms(text, rules):
    """
    Vervang beschermde namen en vaste vertalingen
    tijdelijk door placeholders.
    """

    protected = {}

    terms = []

    for name in rules.get("protected_names", []):
        terms.append((name, name))

    for source, target in rules.get("replacements", {}).items():
        terms.append((source, target))

    # Langste termen eerst, zodat kortere termen
    # geen delen van langere termen vervangen.
    terms.sort(key=lambda item: len(item[0]), reverse=True)

    counter = 0

    for source, target in terms:
        pattern = re.compile(
            r"(?<!\w)" + re.escape(source) + r"(?!\w)",
            re.IGNORECASE
        )

        def replace_match(match):
            nonlocal counter

            placeholder = f"ZZZTERM{counter}ZZZ"
            counter += 1

            protected[placeholder] = target

            return placeholder

        text = pattern.sub(replace_match, text)

    return text, protected


def restore_terms(text, protected):
    """
    Herstel beschermde termen na de vertaling.
    """

    for placeholder, original in protected.items():
        text = re.sub(
            re.escape(placeholder),
            original,
            text,
            flags=re.IGNORECASE
        )

    return text


def translate_text(text, rules):
    if not text:
        return ""

    protected_text, protected = protect_terms(text, rules)

    translated = translate.translate(
        protected_text,
        "nl",
        "en"
    )

    if not translated or not translated.strip():
        raise RuntimeError("Translation returned empty text.")

    translated = restore_terms(translated, protected)

    # Controleer of alle placeholders verdwenen zijn.
    if re.search(r"ZZZTERM\d+ZZZ", translated, re.IGNORECASE):
        raise RuntimeError(
            "Translation contains unresolved placeholders."
        )

    return translated


def get_image(entry):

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


def check_translation(original, translated):
    """
    Eenvoudige kwaliteitscontrole.
    """

    warnings = []

    if not translated:
        warnings.append("Empty translation")

    if original.strip() == translated.strip():
        warnings.append("Translation identical to original")

    if len(translated) < len(original) * 0.35:
        warnings.append("Translation unusually short")

    if len(translated) > len(original) * 2.5:
        warnings.append("Translation unusually long")

    return warnings


def process_feed(category, url, rules):

    print("\n" + "=" * 60, flush=True)
    print(f"CATEGORY: {category}", flush=True)
    print("=" * 60, flush=True)

    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    response.raise_for_status()

    feed = feedparser.parse(response.content)

    if not feed.entries:
        raise RuntimeError(f"No articles found for {category}")

    print(f"Articles available: {len(feed.entries)}", flush=True)

    for entry in feed.entries[:MAX_ARTICLES]:

        original_title = entry.get("title", "")

        original_description = clean_html(
            entry.get("summary", "")
        )

        english_title = translate_text(
            original_title,
            rules
        )

        english_description = translate_text(
            original_description,
            rules
        )

        title_warnings = check_translation(
            original_title,
            english_title
        )

        description_warnings = check_translation(
            original_description,
            english_description
        )

        print("\nORIGINAL TITLE:", flush=True)
        print(original_title, flush=True)

        print("\nENGLISH TITLE:", flush=True)
        print(english_title, flush=True)

        print("\nORIGINAL DESCRIPTION:", flush=True)
        print(original_description, flush=True)

        print("\nENGLISH DESCRIPTION:", flush=True)
        print(english_description, flush=True)

        print("\nIMAGE:", flush=True)
        print(get_image(entry), flush=True)

        print("\nARTICLE LINK:", flush=True)
        print(entry.get("link", ""), flush=True)

        if title_warnings or description_warnings:
            print("\nQUALITY WARNINGS:", flush=True)

            for warning in title_warnings + description_warnings:
                print(f"- {warning}", flush=True)
        else:
            print(
                "\nBasic quality checks passed.",
                flush=True
            )

        print("\nARTICLE COMPLETED", flush=True)


def main():

    print("EVAL Europe - Translation Quality Test", flush=True)

    rules = load_rules()

    install_translation_model()

    for category, url in FEEDS.items():
        process_feed(category, url, rules)

    print(
        "\nTranslation quality test completed.",
        flush=True
    )


if __name__ == "__main__":
    try:
        main()

    except Exception:
        traceback.print_exc()
        sys.exit(1)
