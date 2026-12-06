"""Empacota somente as diferenças entre os originais e o patch gerado."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def differences(original, patched):
    if len(patched) < len(original):
        raise ValueError("O patch não pode reduzir o arquivo original.")
    changes = []
    start = None
    for offset, (before, after) in enumerate(zip(original, patched)):
        if before != after and start is None:
            start = offset
        elif before == after and start is not None:
            changes.append((start, patched[start:offset].hex()))
            start = None
    if start is not None or len(patched) > len(original):
        start = len(original) if start is None else start
        changes.append((start, patched[start:].hex()))
    return changes


def main():
    manifest = json.loads((ROOT / "docs/patch_validation.json").read_text(encoding="utf-8"))
    entries = []
    for item in manifest["files"]:
        rel = item["file"]
        original = (ROOT / "arquivos/originais" / rel).read_bytes()
        patched = (ROOT / "patches" / rel).read_bytes()
        for data, key in ((original, "original_sha256"), (patched, "patched_sha256")):
            if hashlib.sha256(data).hexdigest() != item[key]:
                raise ValueError(f"Hash divergente em {rel} ({key}).")
        changes = differences(original, patched)
        if changes:
            entries.append({**item, "changes": changes})
    output = ROOT / "patches/Bullet-Witch-PTBR-Instalador.zip"
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as archive:
        archive.write(ROOT / "tools/apply_patch.py", "aplicar.py")
        archive.writestr("diferencas.json", json.dumps(entries, ensure_ascii=False))
        archive.writestr("LER-PRIMEIRO.txt", """Bullet Witch PTBR | versão experimental em revisão

1. Extraia o ZIP em uma pasta separada do jogo. É necessário ter Python 3.
2. Abra o terminal nessa pasta e execute: python aplicar.py
3. Cole o caminho da sua instalação original de Bullet-Witch (Steam 1.0.5).
4. Feche o jogo e copie a pasta data gerada para dentro de Bullet-Witch.
5. Confirme a substituição e selecione inglês no jogo.

Se você já aplicou uma tradução, verifique a integridade pela Steam antes
de gerar o patch. O script confere os originais e só escreve na pasta do ZIP.

Projeto: https://github.com/lixudesu/bullet-witch-portugues-brasil
""")
    print(f"{output} ({len(entries)} arquivos com alterações)")


if __name__ == "__main__":
    main()
