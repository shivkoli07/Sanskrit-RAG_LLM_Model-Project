import json
from pathlib import Path

INPUT_PATH = Path("frontend/data/Valmiki_Ramayan_Shlokas.json")
OUTPUT_PATH = Path("data/ramayana_chunks.json")
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

chunks = []
for idx, item in enumerate(raw_data):
    kanda = str(item.get("kanda") or "Unknown Kanda").strip()
    sarga = str(item.get("sarga") or "").strip()
    shloka_no = str(item.get("shloka") or idx + 1).strip()

    sanskrit = (item.get("shloka_text") or "").strip()
    translit = (item.get("transliteration") or "").strip()
    word_meaning = (item.get("translation") or "").strip()
    explanation = (item.get("explanation") or "").strip()
    comments = (item.get("comments") or "").strip()

    if not sanskrit and not explanation:
        continue

    parts = [f"Valmiki Ramayana | {kanda}, Sarga {sarga}, Shloka {shloka_no}"]
    if sanskrit:
        parts.append(f"Sanskrit: {sanskrit}")
    if translit:
        parts.append(f"Transliteration: {translit}")
    if explanation:
        parts.append(f"Explanation: {explanation}")
    if word_meaning:
        parts.append(f"Word Meanings: {word_meaning}")
    if comments:
        parts.append(f"Context: {comments}")

    combined_text = "\n".join(parts)

    chunks.append({
        "chunk_id": f"RAM-{idx+1:05d}",
        "source": "Valmiki Ramayana",
        "kanda": kanda,
        "sarga": sarga,
        "verse": shloka_no,
        "language": "en-sa",
        "content": combined_text,
        "metadata": {
            "text_name": "Valmiki Ramayana",
            "kanda": kanda,
            "sarga": sarga,
            "shloka": shloka_no,
            "sanskrit": sanskrit,
            "transliteration": translit,
            "translation": explanation or word_meaning,
            "comments": comments
        }
    })

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=2)

print(f"Saved {len(chunks)} Ramayana chunks to {OUTPUT_PATH}")