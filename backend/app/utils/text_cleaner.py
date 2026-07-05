import re


def fix_spaced_letters(text: str) -> str:
    """
    Fix text like:
    K H U S H A L
    J u n i o r
    into normal readable words.
    """

    def replace_match(match):
        spaced = match.group(0)
        return spaced.replace(" ", "")

    pattern = r"\b(?:[A-Za-z]\s){2,}[A-Za-z]\b"

    return re.sub(pattern, replace_match, text)


def clean_extracted_text(text: str) -> str:
    if not text:
        return ""

    text = fix_spaced_letters(text)

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()