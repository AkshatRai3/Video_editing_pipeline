
from engine.audio.romanizer import romanize_hindi


def test_romanizer():

    examples = [
        "तुम क्या कर रहे हो?",
        "मुझे यह वीडियो बहुत पसंद आया।",
        "आज का दिन बहुत अच्छा है।",
        "यह वीडियो बहुत amazing है।"
    ]

    for sentence in examples:
        print("Original:", sentence)
        print("Roman:   ", romanize_hindi(sentence))
        print("-" * 40)


if __name__ == "__main__":
    test_romanizer()
