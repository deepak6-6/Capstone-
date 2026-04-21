import json
import re

INPUT_PATH = "datasets/legal_texts/it_act_enriched.json"
OUTPUT_PATH = "datasets/legal_texts/it_act_cleaned.json"


def clean_text(text):
    if not text:
        return ""

    # Remove weird bracket artifacts like ?[electronic signature]
    text = re.sub(r"\?\[.*?\]", "", text)
    text = re.sub(r"!\[.*?\]", "", text)

    # Fix common OCR issues
    text = text.replace("ifit", "if it")
    text = text.replace("Or", "or")
    text = text.replace("  ", " ")

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def main():
    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned_data = []

    for section in data:
        text = clean_text(section.get("text", ""))

        # Skip empty or very small sections
        if len(text) > 30:
            section["text"] = text
            cleaned_data.append(section)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, indent=2)

    print(f"Cleaned dataset saved to {OUTPUT_PATH}")
    print(f"Total sections kept: {len(cleaned_data)}")


if __name__ == "__main__":
    main()
