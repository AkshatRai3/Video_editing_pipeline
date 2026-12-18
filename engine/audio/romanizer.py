
import re
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate


WORD_FIXES = {
    "tuma": "tum",
    "kyaa": "kya",
    "kara": "kar",
    "rahe": "rahe",
    "yaha": "ye",
    "vidiyo": "video",
    "veeDiyo": "video",
    "bahuta": "bahut",
    "pasamda": "pasand",
    "pasanda": "pasand",
    "aayaa": "aaya",
    "aja": "aaj",
    "aaja": "aaj",
    "dina": "din",
    "achchaa": "accha",
}


def romanize_hindi(text: str) -> str:

    if not text:
        return ""

    try:
        result = transliterate(
            text,
            sanscript.DEVANAGARI,
            sanscript.ITRANS
        )

        # Remove ITRANS nasalization markers.
        result = result.replace("M", "n")
        result = result.replace("~", "")

        # Convert each word independently.
        words = re.findall(
            r"[A-Za-z]+|[^\w\s]+|\s+",
            result
        )

        converted = []

        for word in words:
            if word.isspace() or not word.isalpha():
                converted.append(word)
                continue

            converted.append(
                WORD_FIXES.get(word.lower(), word.lower())
            )

        result = "".join(converted)

        # Normalize whitespace.
        # Remove ITRANS sentence-ending markers
        result = result.replace("|", "")

        # Normalize whitespace
        result = re.sub(r"\s+", " ", result).strip()

        # Conversational spelling
        result = re.sub(r"\bachcha\b", "accha", result, flags=re.IGNORECASE)
        # Capitalize sentence start.
        if result:
            result = result[0].upper() + result[1:]

        return result

    except Exception as error:
        print(f"Romanization warning: {error}")
        return text
