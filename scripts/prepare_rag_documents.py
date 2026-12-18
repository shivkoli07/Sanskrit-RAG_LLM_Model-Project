
import json
import os


SOURCE_FILE = "data/processed/bhagavad_gita_complete.json"

NLP_FILE = (
    "data/processed/nlp/bhagavad_gita_nlp_integrated.json"
)

OUTPUT_FILE = (
    "data/processed/rag/bhagavad_gita_rag_documents.json"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)



def get_translation_text(item):
    """Extract translation text from the merged dataset."""
    if not isinstance(item, dict):
        return str(item)

    return (
        item.get("meaning")
        or item.get("description")
        or item.get("text")
        or ""
    )



def format_translations(translations, language):
    """Format all available translations for one language."""
    items = translations.get(language, [])
    formatted = []

    if not isinstance(items, list):
        items = [items]

    for item in items:
        text = get_translation_text(item)

        if not text.strip():
            continue

        author = (
    item.get("author")
    or item.get("authorName")
    or "Unknown author"
) if isinstance(item, dict) else "Unknown author"

        formatted.append({
            "author": author,
            "text": text.strip()
        })

    return formatted


def build_document(record, nlp_record):
    chapter = record["chapter_number"]
    verse = record["verse_number"]

    sanskrit = record.get("sanskrit", {})
    translations = record.get("translations", {})
    chapter_info = record.get("chapter_information", {})

    nlp = (
        nlp_record.get("original_nlp_data", {})
        if nlp_record
        else {}
    )

    padaccheda_info = (
        nlp_record.get("padaccheda", {})
        if nlp_record
        else {}
    )

    morphology_info = (
        nlp_record.get("morphological_analysis", [])
        if nlp_record
        else []
    )

    hindi = format_translations(translations, "hindi")
    english = format_translations(translations, "english")

    # Build the text that will later be embedded.
    sections = [
        "Book: Bhagavad Gita",
        f"Chapter: {chapter}",
        f"Verse: {verse}",
        f"Chapter Name: {chapter_info.get('name', '')}",
        f"Sanskrit: {sanskrit.get('text', '')}",
        f"Transliteration: {sanskrit.get('transliteration', '')}"
    ]

    if hindi:
        sections.append("Hindi Translations:")
        for item in hindi:
            sections.append(
                f"{item['author']}: {item['text']}"
            )

    if english:
        sections.append("English Translations:")
        for item in english:
            sections.append(
                f"{item['author']}: {item['text']}"
            )

    padaccheda_words = padaccheda_info.get("words", [])

    if padaccheda_words:
        sections.append(
            "Padaccheda: " + " ".join(padaccheda_words)
        )

    # Include chapter summaries as retrieval context.
    if chapter_info.get("chapter_summary"):
        sections.append(
            "Chapter Summary: "
            + chapter_info["chapter_summary"]
        )

    if chapter_info.get("chapter_summary_hindi"):
        sections.append(
            "Chapter Summary Hindi: "
            + chapter_info["chapter_summary_hindi"]
        )

    document_text = "\n".join(
        section for section in sections if section
    )

    return {
        "document_id": f"BG_{chapter}_{verse}",
        "text": document_text,

        "metadata": {
            "book": "Bhagavad Gita",
            "chapter_number": chapter,
            "verse_number": verse,
            "chapter_name": chapter_info.get("name"),
            "language": ["Sanskrit", "Hindi", "English"],

            "sanskrit": sanskrit.get("text"),
            "transliteration": sanskrit.get("transliteration"),

            "hindi_translations": hindi,
            "english_translations": english,

            "padaccheda": padaccheda_words,
            "padaccheda_verified": (
                padaccheda_info.get("verified", False)
            ),

            "morphology": morphology_info,

            "morphology_verified": all(
                item.get("verified", False)
                for item in morphology_info
            ) if morphology_info else False,

            "speaker": nlp.get("speaker"),

            "source_identifiers": record.get(
                "source_identifiers", {}
            )
        }
    }


def main():
    source_data = load_json(SOURCE_FILE)
    nlp_data = load_json(NLP_FILE)

    # Index NLP records by chapter and verse.
    nlp_index = {}

    for item in nlp_data.get("records", []):
        key = (
            item.get("chapter_number"),
            item.get("verse_number")
        )

        nlp_index[key] = item

    documents = []
    missing_nlp = 0

    for record in source_data:

        key = (
            record.get("chapter_number"),
            record.get("verse_number")
        )

        nlp_record = nlp_index.get(key)

        if nlp_record is None:
            missing_nlp += 1

        document = build_document(record, nlp_record)
        documents.append(document)

    output_data = {
        "dataset_name": "Bhagavad Gita RAG Documents",
        "description": (
            "Verse-level retrieval documents prepared from "
            "collected Sanskrit, Hindi and English source data."
        ),
        "total_documents": len(documents),
        "missing_nlp_records": missing_nlp,
        "documents": documents
    }

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("=" * 55)
    print(" BHAGAVAD GITA RAG DOCUMENT PREPARATION")
    print("=" * 55)

    print("Source verses:", len(source_data))
    print("NLP records:", len(nlp_data.get("records", [])))
    print("RAG documents created:", len(documents))
    print("Missing NLP records:", missing_nlp)

    print("\nOutput saved at:")
    print(os.path.abspath(OUTPUT_FILE))

    print("\nRAG document preparation completed.")


if __name__ == "__main__":
    main()
