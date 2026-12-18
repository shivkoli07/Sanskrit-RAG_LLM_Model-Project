import json
import re

# Make sure these match your actual filenames inside frontend/data/
SANSKRIT_TXT = "frontend/data/mahabharata_sanskrit.txt"
ENGLISH_TXT = "frontend/data/mahabharata_english.txt"
OUTPUT_JSON = "frontend/data/mahabharata_shlokas.json"

with open(SANSKRIT_TXT, "r", encoding="utf-8") as f_sa:
    sa_lines = [line.strip() for line in f_sa if line.strip()]

with open(ENGLISH_TXT, "r", encoding="utf-8") as f_en:
    en_lines = [line.strip() for line in f_en if line.strip()]

print(f"Sanskrit non-empty lines: {len(sa_lines)}")
print(f"English non-empty lines:  {len(en_lines)}")

if len(sa_lines) != len(en_lines):
    print("WARNING: Line counts differ! Check for extra headers or blank lines.")

current_parva = 1
parva_pattern = re.compile(r"^(?:BOOK|PARVA|पर्व)\s*(\d+)", re.IGNORECASE)

dataset = []
for idx, (sa, en) in enumerate(zip(sa_lines, en_lines), start=1):
    match = parva_pattern.match(en) or parva_pattern.match(sa)
    if match:
        current_parva = int(match.group(1))
        continue

    dataset.append({
        "verse_id": idx,
        "parva": current_parva,
        "sanskrit": sa,
        "english": en
    })

with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
    json.dump(dataset, out, ensure_ascii=False, indent=2)

print(f"Successfully wrote {len(dataset)} paired verses to {OUTPUT_JSON}")