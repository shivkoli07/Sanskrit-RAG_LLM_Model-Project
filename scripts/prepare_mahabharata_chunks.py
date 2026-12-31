import json
import zipfile
from pathlib import Path

RAW_PATH = Path("data/raw/mahabharata/mahabharata.json")
OUT_JSON = Path("data/mahabharata_chunks.json")
OUT_ZIP = Path("data/mahabharata_chunks.zip")


def main():
    print("Loading Mahabharata dataset...")
    with open(RAW_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    chunks = []
    skipped = 0

    for vol_name, chapters in data.items():
        vol_label = vol_name.upper().replace("-", " ")

        for ch_idx, ch in enumerate(chapters, start=1):
            chapter_num = str(ch.get("chapter") or ch_idx).strip()
            parva_raw = (ch.get("parva") or "Mahabharata").strip()
            # Title-case for cleaner citations (e.g. "ANUKRAMANIKA PARVA" -> "Anukramanika Parva")
            parva_name = parva_raw.title()
            description = (ch.get("description") or "").strip()

            sn_list = ch.get("sn", [])
            en_list = ch.get("en", [])

            for v_idx, (sn, en) in enumerate(zip(sn_list, en_list), start=1):
                sn_text = (sn or "").strip()
                en_text = (en or "").strip()

                if not sn_text and not en_text:
                    skipped += 1
                    continue

                parts = []
                if en_text:
                    parts.append(en_text)
                if sn_text:
                    parts.append(f"Sanskrit: {sn_text}")
                if description and v_idx == 1:
                    parts.append(f"Context: {description}")

                combined_content = "\n".join(parts)

                chunks.append({
                    "chunk_id": f"mb_{vol_name}_ch{chapter_num}_v{v_idx}",
                    "source": "Mahabharata",
                    "chapter": f"{parva_name}, Ch {chapter_num}",
                    "verse": str(v_idx),
                    "language": "English/Sanskrit",
                    "content": combined_content,
                    "metadata": {
                        "text_name": "Mahabharata",
                        "volume": vol_label,
                        "parva": parva_name,
                        "chapter_number": chapter_num,
                        "verse_number": str(v_idx),
                        "translator": "K. M. Ganguli (Itihasa Dataset)",
                        "language": "English/Sanskrit",
                        "description": description,
                    },
                })

    print(f"Total Mahabharata chunks created: {len(chunks)}")
    print(f"Empty pairs skipped             : {skipped}")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)

    size_mb = OUT_JSON.stat().st_size / (1024 * 1024)
    print(f"Saved JSON: {OUT_JSON} ({size_mb:.2f} MB)")

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT_JSON, arcname=OUT_JSON.name)

    zip_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"Saved ZIP : {OUT_ZIP} ({zip_mb:.2f} MB)")


if __name__ == "__main__":
    main()