import time
import traceback
import sys
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

TEST_SENTENCES = [
    "Bart De Wever heeft de ultieme ondergang of de allerlaatste revival in handen.",
    "Foto's tonen het futuristische tuig in actie.",
    "Het heeft echt niet veel gescheeld.",
    "Sergio Conceição was bijna bondscoach van de Rode Duivels.",
    "De volksjury oordeelt deze week of Yetik schuldig is aan doodslag op een inbreker.",
    "Op de tweede dag van het assisenproces stonden de speurders en experten centraal.",
    "De Portugese trainer bevestigde dat het weinig scheelde of hij had Domenico Tedesco opgevolgd."
]


def load_model():
    print("Loading Qwen translation model...", flush=True)

    start = time.time()

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True
    )

    model.eval()

    print(
        f"Model loaded in {time.time() - start:.2f} seconds.",
        flush=True
    )

    return tokenizer, model


def translate_text(text, tokenizer, model):

    messages = [
        {
            "role": "system",
            "content": (
                "You are a professional translator specializing "
                "in Belgian news journalism. "
                "Translate Dutch news headlines and summaries "
                "into natural, fluent British English. "
                "Preserve the exact meaning, facts, names and context. "
                "Do not invent or omit information. "
                "Return only the English translation."
            )
        },
        {
            "role": "user",
            "content": text
        }
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt"
    )

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=100,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    generated_tokens = outputs[0][inputs["input_ids"].shape[1]:]

    translation = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    )

    return translation.strip()


def main():

    print("=" * 65)
    print("EVAL EUROPE - QWEN TRANSLATION QUALITY TEST")
    print("=" * 65)

    tokenizer, model = load_model()

    total_start = time.time()

    for index, sentence in enumerate(TEST_SENTENCES, start=1):

        print("\n" + "-" * 65)
        print(f"TEST {index}")
        print("-" * 65)

        print(f"\nORIGINAL:\n{sentence}")

        start = time.time()

        translation = translate_text(
            sentence,
            tokenizer,
            model
        )

        duration = time.time() - start

        print(f"\nQWEN:\n{translation}")

        print(
            f"\nTranslation time: {duration:.2f} seconds",
            flush=True
        )

    total_duration = time.time() - total_start

    print("\n" + "=" * 65)
    print("TEST COMPLETED")
    print(f"Total translation time: {total_duration:.2f} seconds")
    print("=" * 65)


if __name__ == "__main__":

    try:
        main()

    except Exception:
        traceback.print_exc()
        sys.exit(1)
