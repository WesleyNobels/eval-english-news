import re
import traceback
import sys

import torch

from transformers import MarianMTModel, MarianTokenizer
from argostranslate import translate as argos_translate


MODEL_NAME = "Helsinki-NLP/opus-mt-nl-en"


# Testzinnen uit onze eerdere HLN-resultaten
TEST_SENTENCES = [
    "Bart De Wever heeft de ultieme ondergang of de allerlaatste revival in handen.",

    "Foto's tonen het futuristische tuig in actie.",

    "Het heeft echt niet veel gescheeld.",

    "Sergio Conceição was bijna bondscoach van de Rode Duivels.",

    "De volksjury oordeelt deze week of Yetik schuldig is aan doodslag op een inbreker.",

    "Op de tweede dag van het assisenproces stonden de speurders en experten centraal.",

    "De Portugese trainer bevestigde dat het weinig scheelde of hij had Domenico Tedesco opgevolgd."
]


def load_helsinki_model():

    print("Loading Helsinki translation model...", flush=True)

    tokenizer = MarianTokenizer.from_pretrained(
        MODEL_NAME
    )

    model = MarianMTModel.from_pretrained(
        MODEL_NAME
    )

    model.eval()

    print("Helsinki model loaded successfully.", flush=True)

    return tokenizer, model


def translate_helsinki(text, tokenizer, model):

    inputs = tokenizer(
        [text],
        return_tensors="pt",
        truncation=True,
        max_length=512
    )

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=160,
            num_beams=4
        )

    return tokenizer.decode(
        outputs[0],
        skip_special_tokens=True
    )


def translate_argos(text):

    return argos_translate.translate(
        text,
        "nl",
        "en"
    )


def main():

    print("=" * 65, flush=True)
    print("EVAL EUROPE - TRANSLATION MODEL COMPARISON", flush=True)
    print("=" * 65, flush=True)

    tokenizer, model = load_helsinki_model()

    print("\nChecking Argos model...", flush=True)

    installed_languages = argos_translate.get_installed_languages()

    has_argos = any(
        language.code == "nl"
        and any(
            translation.to_lang.code == "en"
            for translation in language.translations_from
        )
        for language in installed_languages
    )

    if not has_argos:
        print(
            "Argos model not installed. "
            "Comparison will show Helsinki results only.",
            flush=True
        )

    for index, sentence in enumerate(TEST_SENTENCES, start=1):

        print("\n" + "-" * 65, flush=True)
        print(f"TEST {index}", flush=True)
        print("-" * 65, flush=True)

        print("\nORIGINAL:")
        print(sentence)

        if has_argos:
            print("\nARGOS:")
            print(translate_argos(sentence))

        print("\nHELSINKI:")
        print(
            translate_helsinki(
                sentence,
                tokenizer,
                model
            )
        )

    print("\nComparison completed successfully.", flush=True)


if __name__ == "__main__":

    try:
        main()

    except Exception:
        traceback.print_exc()
        sys.exit(1)
