import json
from pathlib import Path

DATA_PATH = Path("data/raw/mahabharata/mahabharata.json")  # adjust path if saved elsewhere

with open(DATA_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

print("=" * 65)
print(" MAHABHARATA DATASET VERIFICATION")
print("=" * 65)
print(f"Volumes found: {list(data.keys())}\n")

total_chapters = 0
total_sn = 0
total_en = 0
mismatched_chapters = 0
unique_parvas = set()

for vol_name, chapters in data.items():
    vol_sn = 0
    vol_en = 0
    vol_mismatch = 0

    for ch in chapters:
        total_chapters += 1
        parva = (ch.get("parva") or "UNKNOWN").strip()
        unique_parvas.add(parva)
        sn_list = ch.get("sn", [])
        en_list = ch.get("en", [])
        vol_sn += len(sn_list)
        vol_en += len(en_list)

        if len(sn_list) != len(en_list):
            vol_mismatch += 1
            mismatched_chapters += 1

    total_sn += vol_sn
    total_en += vol_en
    print(f"{vol_name:10s} | Chapters: {len(chapters):4d} | SN: {vol_sn:6d} | EN: {vol_en:6d} | Mismatches: {vol_mismatch}")

print("\n" + "-" * 65)
print(f"TOTAL CHAPTERS      : {total_chapters}")
print(f"UNIQUE PARVAS       : {len(unique_parvas)}")
print(f"TOTAL SANSKRIT (SN) : {total_sn}")
print(f"TOTAL ENGLISH (EN)  : {total_en}")
print(f"MISMATCHED CHAPTERS : {mismatched_chapters}")
print("=" * 65)

# Preview first aligned pair decoded to Devanagari
first_ch = next(iter(data.values()))[0]
print("\nSample Decoded Pair (Vol 1, Ch 1, Verse 1):")
print("PARVA:", first_ch.get("parva"))
print("SN   :", first_ch["sn"][0][:120])
print("EN   :", first_ch["en"][0][:120])