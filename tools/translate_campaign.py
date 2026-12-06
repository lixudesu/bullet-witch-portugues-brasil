"""Importa PT-BR de eventos e gera as duas tabelas sem mover offsets."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    table = ROOT / "traducoes/rtevent.csv"
    rows = read_csv(table)
    translations = (ROOT / "traducoes/rtevent_ptbr.txt").read_text(encoding="utf-8").splitlines()
    if len(rows) != len(translations):
        raise ValueError(f"Esperadas {len(rows)} traduções; recebidas {len(translations)}")
    by_voice = {}
    by_japanese = {}
    for row, text in zip(rows, translations):
        if not row["pt_br"].strip():
            row["pt_br"] = text
        by_voice[row["voice"]] = row["pt_br"]
        by_japanese[re.sub(r"\s+", "", row["japanese"])] = row["pt_br"]
    master_path = ROOT / "traducoes/all_text.csv"
    master = read_csv(master_path)
    original = (ROOT / "arquivos/originais/data/text/rtevent.bin").read_bytes()
    patched = bytearray(original)
    errors = []
    applied = 0
    allowed = bytearray(len(original))
    for row in master:
        if row["file"] != "rtevent.bin":
            continue
        text = row["pt_br"].strip() or by_voice.get(row["voice"], "") or by_japanese.get(re.sub(r"\s+", "", row["japanese"]), "")
        if not text or not row["english_offset"]:
            continue
        start = int(row["english_offset"], 16)
        end = original.find(b"\0", start)
        if end < start or original[start:end].decode("utf-8") != row["english"]:
            raise ValueError(f"Original divergente em {start:#x}")
        encoded = text.encode("utf-8")
        if len(encoded) > end-start:
            errors.append(f"{row['voice']} {start:#x}: {len(encoded)} > {end-start}: {text}")
            continue
        patched[start:end] = encoded.ljust(end-start, b" ")
        allowed[start:end] = b"\1" * (end-start)
        row["pt_br"] = text
        row["status"] = "MTL PT-BR; aguarda revisão no jogo"
        applied += 1
    if errors:
        raise ValueError("\n".join(errors))
    assert applied == len(rows)*2, f"Cobertura incompleta: {applied}"
    assert len(patched) == len(original)
    assert all(a == b or allowed[i] for i, (a, b) in enumerate(zip(original, patched)))
    output = ROOT / "patches/data/text/rtevent.bin"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(patched)
    assert output.read_bytes() == patched
    write_csv(table, rows)
    write_csv(master_path, master)
    print(f"{len(rows)} falas PT-BR; {applied} entradas aplicadas às duas tabelas; {len(patched)} bytes.")


if __name__ == "__main__":
    main()
