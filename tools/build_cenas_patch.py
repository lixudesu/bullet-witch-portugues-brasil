"""Gera as cenas traduzidas, conferindo os textos e limites dos originais."""
import re
from pathlib import Path
from translate_campaign import ROOT, read_csv, write_csv


def key(text):
    return re.sub(r"\s+", " ", text).strip().casefold()


def main():
    path = ROOT / "traducoes/all_text.csv"
    rows = read_csv(path)
    selected = [r for r in rows if r["file"].startswith("BW") and r["file"] not in ("BW0_0100.bin", "BW1_0100.bin") and r["english"]]
    keys = list(dict.fromkeys(key(r["english"]) for r in selected))
    texts = (ROOT / "traducoes/cenas_ptbr.txt").read_text(encoding="utf-8").splitlines()
    assert len(keys) == len(texts), (len(keys), len(texts))
    translations = dict(zip(keys, texts))
    files = {}
    errors = []
    applied = 0
    for row in selected:
        # Estes oito créditos são franceses; não há string inglesa neste grupo.
        if 267 <= keys.index(key(row["english"])) + 1 <= 274:
            continue
        name = row["file"]
        if name not in files:
            original = (ROOT / "arquivos/originais/data/text" / name).read_bytes()
            files[name] = original, bytearray(original), bytearray(len(original))
        original, patched, allowed = files[name]
        start = int(row["english_offset"], 16)
        end = original.find(b"\0", start)
        assert end > start and original[start:end].decode("utf-8") == row["english"]
        text = row["pt_br"].strip() or translations[key(row["english"])]
        encoded = text.encode("utf-8")
        if row["english"].strip() == "Why?":
            row["status"] = "pendente: PT-BR exige realocar string (4 bytes)"
            continue
        if len(encoded) > end-start:
            errors.append(f"{keys.index(key(row['english']))+1}: {len(encoded)} > {end-start}: {text}")
            continue
        patched[start:end] = encoded.ljust(end-start, b" ")
        allowed[start:end] = b"\1" * (end-start)
        row["pt_br"] = text
        row["status"] = "MTL PT-BR; aguarda revisão no jogo"
        applied += 1
    if errors:
        raise ValueError("\n".join(errors))
    for name, (original, patched, allowed) in files.items():
        assert len(original) == len(patched)
        assert all(a == b or allowed[i] for i, (a, b) in enumerate(zip(original, patched)))
        output = ROOT / "patches/data/text" / name
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(patched)
        assert output.read_bytes() == patched
    write_csv(path, rows)
    print(f"{applied} entradas em {len(files)} arquivos de cenas; tamanhos e offsets preservados.")


if __name__ == "__main__":
    main()
