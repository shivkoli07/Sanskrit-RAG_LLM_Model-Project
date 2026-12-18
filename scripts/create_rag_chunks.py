
import json
import os
import re

INPUT_FILE = (
    "data/processed/rag/bhagavad_gita_rag_documents.json"
)

OUTPUT_FILE = (
    "data/processed/rag/bhagavad_gita_rag_chunks.json"
)


def safe_id(value):
    value = re.sub(r"[^a-zA-Z0-9]+", "_", value)
    return value.strip("_").lower()


with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

chunks = []

for document in data["documents"]:

    metadata = document["metadata"]

    chapter = metadata["chapter_number"]
    verse = metadata["verse_number"]

    sanskrit = metadata.get("sanskrit") or ""
    transliteration = metadata.get("transliteration") or ""
    chapter_name = metadata.get("chapter_name") or ""

    # 1. Sanskrit document: one per verse
    sanskrit_text = "\n".join([
        "Book: Bhagavad Gita",
        f"Chapter: {chapter}",
        f"Chapter Name: {chapter_name}",
        f"Verse: {verse}",
        f"Sanskrit: {sanskrit}",
        f"Transliteration: {transliteration}"
    ])

    chunks.append({
        "chunk_id": f"BG_{chapter}_{verse}_SA",
        "text": sanskrit_text,
        "metadata": {
            "book": "Bhagavad Gita",
            "chapter_number": chapter,
            "verse_number": verse,
            "language": "Sanskrit",
            "document_type": "original_verse",
            "source": "bhagavad_gita_verses.json"
        }
    })

    # 2. Separate English translation documents
    for index, translation in enumerate(
        metadata.get("english_translations", [])
    ):

        author = translation.get("author", "Unknown")
        translation_text = translation.get("text", "")

        if not translation_text.strip():
            continue

        chunk_text = "\n".join([
            "Book: Bhagavad Gita",
            f"Chapter: {chapter}",
            f"Chapter Name: {chapter_name}",
            f"Verse: {verse}",
            f"Language: English",
            f"Original Sanskrit: {sanskrit}",
            f"Translator: {author}",
            f"Translation: {translation_text}"
        ])

        chunks.append({
            "chunk_id": (
                f"BG_{chapter}_{verse}_EN_"
                f"{index}_{safe_id(author)}"
            ),
            "text": chunk_text,
            "metadata": {
                "book": "Bhagavad Gita",
                "chapter_number": chapter,
                "verse_number": verse,
                "language": "English",
                "document_type": "translation",
                "translator": author,
                "source": "bhagavad_gita_translations.json"
            }
        })

    # 3. Separate Hindi translation documents
    for index, translation in enumerate(
        metadata.get("hindi_translations", [])
    ):

        author = translation.get("author", "Unknown")
        translation_text = translation.get("text", "")

        if not translation_text.strip():
            continue

        chunk_text = "\n".join([
            "Book: Bhagavad Gita",
            f"Chapter: {chapter}",
            f"Chapter Name: {chapter_name}",
            f"Verse: {verse}",
            f"Language: Hindi",
            f"Original Sanskrit: {sanskrit}",
            f"Translator: {author}",
            f"Translation: {translation_text}"
        ])

        chunks.append({
            "chunk_id": (
                f"BG_{chapter}_{verse}_HI_"
                f"{index}_{safe_id(author)}"
            ),
            "text": chunk_text,
            "metadata": {
                "book": "Bhagavad Gita",
                "chapter_number": chapter,
                "verse_number": verse,
                "language": "Hindi",
                "document_type": "translation",
                "translator": author,
                "source": "bhagavad_gita_translations.json"
            }
        })


output_data = {
    "dataset_name": "Bhagavad Gita RAG Chunks",
    "description": (
        "Separate Sanskrit verses and individual Hindi "
        "and English translations for retrieval."
    ),
    "total_chunks": len(chunks),
    "chunks": chunks
}

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        output_data,
        file,
        ensure_ascii=False,
        indent=4
    )

# Count chunks by language
language_counts = {}

for chunk in chunks:
    language = chunk["metadata"]["language"]
    language_counts[language] = (
        language_counts.get(language, 0) + 1
    )

print("=" * 55)
print(" BHAGAVAD GITA RAG CHUNKING")
print("=" * 55)

print("Total chunks:", len(chunks))

for language, count in language_counts.items():
    print(f"{language} chunks:", count)

print("\nOutput saved at:")
print(os.path.abspath(OUTPUT_FILE))

print("\nRAG chunking completed.")
