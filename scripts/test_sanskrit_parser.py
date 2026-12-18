import logging
logging.disable(logging.CRITICAL)
from sanskrit_parser import Parser

print("=" * 55)
print(" SANSKRIT PARSER TEST")
print("=" * 55)

parser = Parser()

test_words = [
    "पाण्डवाश्चैव",
    "धर्मक्षेत्रे",
    "कुरुक्षेत्रे"
]

for word in test_words:

    print(f"\nOriginal word: {word}")

    try:
        results = parser.split(word)

        print("Possible splits:")

        if results:
            for result in results:
                print(" -", result)
        else:
            print("No split found.")

    except Exception as error:
        print("Parsing error:", error)

print("\nParser testing completed.")
