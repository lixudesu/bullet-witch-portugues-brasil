"""Confere os arquivos do jogo e monta a pasta data traduzida ao lado deste script."""
import argparse
import hashlib
import json
from pathlib import Path


def apply(game, package):
    output = package / "data"
    if output.exists():
        raise ValueError("Já existe uma pasta data ao lado do instalador. Extraia o ZIP em outra pasta.")
    entries = json.loads((package / "diferencas.json").read_text(encoding="utf-8"))
    files = []
    for entry in entries:
        rel = Path(entry["file"])
        if rel.is_absolute() or ".." in rel.parts or rel.parts[0] != "data":
            raise ValueError(f"Caminho inválido no pacote: {rel}")
        original = (game / rel).read_bytes()
        if hashlib.sha256(original).hexdigest() != entry["original_sha256"]:
            raise ValueError(f"Arquivo incompatível: {rel}. Use os arquivos originais da Steam 1.0.5.")
        patched = bytearray(original)
        for offset, value in entry["changes"]:
            data = bytes.fromhex(value)
            patched[offset:offset + len(data)] = data
        if hashlib.sha256(patched).hexdigest() != entry["patched_sha256"]:
            raise ValueError(f"Falha na validação do resultado: {rel}")
        files.append((package / rel, patched))
    for target, data in files:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"Patch pronto em {output} ({len(files)} arquivos).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", nargs="?", type=Path, help="Pasta Bullet-Witch da Steam")
    args = parser.parse_args()
    try:
        game = args.game
        if game is None:
            path = input("Cole o caminho da pasta Bullet-Witch e pressione Enter: ").strip().strip('"')
            if not path:
                raise ValueError("Informe o caminho da instalação do jogo.")
            game = Path(path)
        apply(game, Path(__file__).resolve().parent)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Erro: {error}\n")
