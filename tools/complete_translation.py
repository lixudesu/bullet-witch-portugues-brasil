"""Extração suplementar, rascunho MTL e patch PT-BR com validação de ponteiros."""
import argparse
import concurrent.futures
import csv
import json
import hashlib
import re
import struct
import time
import textwrap
import unicodedata
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

from extract_all_text import FIELDS, IDENTIFIER, is_text_candidate
from translate_campaign import ROOT, read_csv, write_csv

CACHE = ROOT / "traducoes/mtl_cache.json"
EXTRA = ROOT / "traducoes/supplemental.csv"
JP = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uff65-\uff9f]")
TAGS = re.compile(r"<[^>]+>|\*+|□+")


def normalized(s):
    text = unicodedata.normalize("NFKC", s).replace("\r\n", "\n").strip()
    return re.sub(r"(?<!>)\n(?!\n)", " ", text)


def pool(data, base=0):
    assert data[base:base+8] == b"STMANAGE"
    start = base + struct.unpack_from("<I", data, base+28)[0]
    pos = start
    strings = []
    while pos < len(data):
        end = data.find(b"\0", pos)
        if end < 0:
            break
        try:
            s = data[pos:end].decode("utf-8")
        except UnicodeDecodeError:
            break
        if any(ord(c) < 32 and c not in "\t\r\n" for c in s):
            break
        if s:
            strings.append((pos, s))
        pos = end+1
    return strings


def extract(game):
    existing = read_csv(EXTRA) if EXTRA.exists() else []
    edits = {(r["file"], r["english_offset"]): r for r in existing}
    result = []
    master = read_csv(ROOT / "traducoes/all_text.csv")
    covered = {(r["file"], int(r["english_offset"], 16)) for r in master if r["english_offset"]}
    paths = sorted((ROOT / "arquivos/originais/data/text").glob("*.bin"))
    paths += [game / "data/menu" / n for n in ("9950", "9951", "9952")]
    paths += sorted((game / "data/concept").glob("cm*/cm*.cpr"))
    paths += [game / "data/data/stable/script/cm01_00.cpr"]
    for path in paths:
        if path.suffix == ".bin":
            rel = "data/text/"+path.name
            name = path.name
        else:
            rel = path.relative_to(game).as_posix()
            name = rel
        original = ROOT / "arquivos/originais" / rel
        if not original.exists():
            original.parent.mkdir(parents=True, exist_ok=True)
            original.write_bytes(path.read_bytes())
        data = original.read_bytes()
        if path.suffix not in (".cpr", ".bin"):
            n = struct.unpack_from("<I", data)[0]
            offsets = struct.unpack_from("<" + "I"*(n*6), data, 4)
            assert 4+n*24 == min(o for o in offsets if o)
            rows = []
            for i in range(n):
                off = offsets[i*6+1]
                if not off:
                    continue
                en = data[off:data.index(b"\0", off)].decode("utf-8")
                if not en.strip():
                    continue
                rows.append(dict(zip(FIELDS, (rel, str(i+1), "", hex(off), "", "", en, "", "pendente MTL"))))
        else:
            base = data.find(b"STMANAGE")
            if base < 0:
                continue
            rows = []
            h = struct.unpack_from("<6I", data, base+8)
            jp = ""
            for at in range(base+h[3], base+h[4], 16):
                code, offset, kind, attrs = struct.unpack_from("<4I", data, at)
                off = base+h[5]+offset
                s = data[off:data.index(b"\0", off)].decode("utf-8")
                if code == 100:
                    jp = s
                if code != 200:
                    continue
                if not s.strip():
                    # Slots vazios podem ser deliberadamente não utilizados pelo jogo.
                    continue
                if not is_text_candidate(s) or IDENTIFIER.fullmatch(normalized(s)):
                    continue
                if (name, off) in covered:
                    continue
                row = dict(zip(FIELDS, (name, "slot@"+hex(at+4), "", hex(off), "", jp, s, "", "pendente MTL")))
                rows.append(row)
        for row in rows:
            old = edits.get((name, row["english_offset"]))
            if old and old["english"] == row["english"]:
                row["pt_br"] = old["pt_br"]
                row["status"] = old["status"]
        result.extend(rows)
    write_csv(EXTRA, result)
    print("Extração suplementar:", len(result), "entradas", flush=True)


def request_translation(text):
    tags = []
    def protect(m):
        tags.append(m.group())
        return f"ZXQ{len(tags)-1}QXZ"
    protected = TAGS.sub(protect, text)
    glossary = {
        "Ravens Panic": "Pânico dos Corvos", "Ancient Wall": "Muralha Ancestral",
        "Rose Spear": "Lança de Rosas", "Willpower": "Força de Vontade",
        "Element Shot": "Disparo Elemental", "Sacrifice": "Sacrifício",
        "How to Cast": "Como conjurar", "Magic Ring": "Anel Mágico",
        "Clad in Streaming Black": "Vestida de Negro", "The City of Screams": "A Cidade dos Gritos",
        "City of Screams": "Cidade dos Gritos", "Dawn in the Valley": "Amanhecer no Vale",
        "The Bound Soul": "A Alma Acorrentada", "The End of Chaos": "O Fim do Caos",
        "gunrod": "arma mágica", "Alicia": "Alicia", "Maxwell": "Maxwell",
    }
    protected_glossary = []
    for source, target in glossary.items():
        token = f"ZVG{len(protected_glossary)}GVZ"
        protected, count = re.subn(re.escape(source), token, protected, flags=re.I)
        if count:
            protected_glossary.append((token, target))
    query = urllib.parse.urlencode(dict(client="gtx", sl="auto", tl="pt", dt="t", q=protected))
    for attempt in range(4):
        try:
            with urllib.request.urlopen("https://translate.googleapis.com/translate_a/single?"+query, timeout=35) as stream:
                response = json.load(stream)
            translated = "".join(x[0] for x in response[0] if x[0])
            for token, target in protected_glossary:
                if token not in translated:
                    raise ValueError("Termo protegido alterado: "+token)
                translated = translated.replace(token, target)
            for i, tag in enumerate(tags):
                token = f"ZXQ{i}QXZ"
                if token not in translated:
                    raise ValueError("Tag protegida alterada: "+token)
                translated = translated.replace(token, tag)
            assert sorted(TAGS.findall(text)) == sorted(TAGS.findall(translated))
            return text, translated
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2*(attempt+1))


def translate(offline=False):
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    tables = [(ROOT / "traducoes/all_text.csv"), EXTRA]
    contents = [(p, read_csv(p)) for p in tables]
    pending = list(dict.fromkeys(normalized(r["english"] or r["japanese"]) for _, rows in contents for r in rows if (not r["pt_br"].strip() or "MTL Google" in r["status"]) and normalized(r["english"] or r["japanese"])))
    pending = [s for s in pending if s not in cache]
    fixed = {"ON": "LIGADO", "OFF": "DESLIGADO", "JPN": "JPN", "ENG": "ENG", "FRE": "FRE", "GER": "GER", "ITA": "ITA", "SPA": "SPA", "Left stick": "Analógico esquerdo", "Right stick": "Analógico direito", "Ravens Panic": "Pânico dos Corvos", "Ancient Wall": "Muralha Ancestral", "Rose Spear": "Lança de Rosas", "Willpower": "Força de Vontade", "Element Shot": "Disparo Elemental", "Sacrifice": "Sacrifício", "Lightning": "Relâmpago", "Tornado": "Tornado", "Meteor": "Meteoro"}
    for _, rows in contents:
        for r in rows:
            s = normalized(r["english"] or r["japanese"])
            if len(s) == 1 and s.isascii():
                fixed[s] = s
    cache.update(fixed)
    manual_path = ROOT / "traducoes/manual_ptbr.json"
    manual = json.loads(manual_path.read_text(encoding="utf-8")) if manual_path.exists() else {}
    from finish_mtl import finish
    for _, rows in contents:
        for r in rows:
            s = normalized(r["english"] or r["japanese"])
            direct = manual.get(re.sub(r"\s+", " ", s).strip())
            if direct is None:
                direct = finish(s)
            if direct is not None:
                cache[s] = direct
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    pending = [s for s in pending if s not in cache]
    if offline and pending:
        raise ValueError("Ainda faltam:\n"+"\n".join(pending))
    print("Novos textos únicos para MTL:", len(pending), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(request_translation, s): s for s in pending}
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            try:
                source, translation = future.result()
                cache[source] = translation
            except Exception as exc:
                print("FALHA:", repr(futures[future])[:80], str(exc), flush=True)
            if i % 15 == 0 or i == len(pending):
                CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
                print("MTL:", i, "/", len(pending), flush=True)
    for path, rows in contents:
        for r in rows:
            if not r["pt_br"].strip():
                r["pt_br"] = cache.get(normalized(r["english"] or r["japanese"]), "")
                if r["pt_br"]:
                    r["status"] = "MTL Google PT; sem revisão"
            elif "MTL Google" in r["status"]:
                r["pt_br"] = cache.get(normalized(r["english"] or r["japanese"]), r["pt_br"])
            if "MTL Google" in r["status"]:
                for wrong, right in (("Ravens", "corvos"), ("ravens", "corvos"), ("Alícia", "Alicia"), ("do arma mágica", "da arma mágica"), ("o arma mágica", "a arma mágica"), ("Como transmitir", "Como conjurar"), ("até mesmo as probabilidades", "equilibre as chances")):
                    r["pt_br"] = r["pt_br"].replace(wrong, right)
                if "＊" in r["english"]:
                    r["pt_br"] = r["pt_br"].replace("*", "＊")
            if "MTL Google" in r["status"] and "\n" in r["english"]:
                widths = [len(TAGS.sub("", line)) for line in normalized(r["english"]).splitlines()]
                width = min(48, max(20, max(widths, default=42)))
                # Preserva as tags como unidades para não quebrar comandos do jogo.
                text = r["pt_br"]
                protected_tags = []
                def protect_layout(m):
                    protected_tags.append(m.group())
                    return f"ZXQ{len(protected_tags)-1}QXZ"
                text = TAGS.sub(protect_layout, text)
                text = "\n".join(textwrap.fill(line, width=width, break_long_words=False, break_on_hyphens=False) for line in text.splitlines())
                for i, tag in enumerate(protected_tags):
                    text = text.replace(f"ZXQ{i}QXZ", tag)
                r["pt_br"] = text
        write_csv(path, rows)
    print("Tradução salva; vazios:", sum(not r["pt_br"].strip() for _, rows in contents for r in rows), flush=True)


def refs(data, base):
    h = struct.unpack_from("<6I", data, base+8)
    assert 32 <= h[3] <= h[4] <= h[5] <= len(data)-base
    result = defaultdict(list)
    positions = list(range(base+h[3]+4, base+h[4], 16)) + list(range(base+h[4], base+h[5], 4))
    for at in positions:
        target = base+h[5]+struct.unpack_from("<I", data, at)[0]
        assert base+h[5] <= target < len(data)
        result[target].append(at)
    return base+h[5], result


def prepare(game):
    """Importa somente os arquivos exigidos, verificando os hashes do manifesto."""
    manifest = json.loads((ROOT / "docs/patch_validation.json").read_text(encoding="utf-8"))
    validated = []
    for item in manifest["files"]:
        rel = Path(item["file"])
        if rel.is_absolute() or ".." in rel.parts or rel.parts[0] != "data":
            raise ValueError("Caminho inválido no manifesto")
        target = ROOT / "arquivos/originais" / rel
        source = target if target.exists() else game / rel
        data = source.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["original_sha256"]:
            raise ValueError(f"Original incompatível: {rel}. Use a versão base do manifesto.")
        validated.append((target, data))
    for target, data in validated:
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    print("Originais verificados:", len(validated))


def build():
    tables = [(ROOT / "traducoes/all_text.csv"), EXTRA]
    contents = [(p, read_csv(p)) for p in tables]
    groups = defaultdict(list)
    for _, rows in contents:
        for r in rows:
            if r["english_offset"] and r["pt_br"].strip() and r["file"] != "txtsamp.bin":
                groups[r["file"]].append(r)
    report = []
    unresolved = []
    for name, rows in groups.items():
        rel = name if "/" in name else "data/text/"+name
        source = ROOT / "arquivos/originais" / rel
        data = source.read_bytes()
        patched = bytearray(data)
        bases = [m.start() for m in re.finditer(b"STMANAGE", data)]
        is_menu = not bases
        all_refs = {}
        if not is_menu:
            for base in bases:
                stringbase, references = refs(data, base)
                for target, positions in references.items():
                    all_refs[target] = (stringbase, positions)
        runtime_english = set()
        if not is_menu:
            for base in bases:
                h = struct.unpack_from("<6I", data, base+8)
                runtime_english.update(base+h[5]+struct.unpack_from("<I", data, at+4)[0] for at in range(base+h[3], base+h[4], 16) if struct.unpack_from("<I", data, at)[0] == 200)
        changed = []
        expected = []
        for r in rows:
            off = int(r["english_offset"], 16)
            end = data.index(b"\0", off)
            assert data[off:end].decode("utf-8") == r["english"], (name, off)
            if not is_menu and off in all_refs and off not in runtime_english:
                r["status"] = "referência de outro idioma; não aplicada ao inglês"
                continue
            text = r["pt_br"].encode("utf-8")
            if sorted(TAGS.findall(r["english"])) != sorted(TAGS.findall(r["pt_br"])):
                unresolved.append((name, hex(off), "tags divergentes"))
                continue
            if len(text) <= end-off:
                patched[off:end] = text.ljust(end-off, b" ")
                changed.append((off, end))
                target = off
            elif source.suffix == ".cpr":
                unresolved.append((name, hex(off), f"limite {end-off}, PT {len(text)}"))
                continue
            else:
                target = len(patched)
                if is_menu:
                    n = struct.unpack_from("<I", data)[0]
                    positions = [i for i in range(4, 4+n*24, 4) if struct.unpack_from("<I", data, i)[0] == off]
                    assert positions
                    stringbase = 0
                else:
                    stringbase, positions = all_refs.get(off, (0, []))
                if not positions:
                    # Dicionário de importação sem referência em runtime: registrar no CSV.
                    r["status"] += "; cópia sem referência runtime"
                    continue
                patched.extend(text+b"\0")
                for at in positions:
                    struct.pack_into("<I", patched, at, target-stringbase)
                    changed.append((at, at+4))
            r["status"] = "MTL PT-BR aplicado; aguarda teste visual"
            assert patched[target:patched.index(0, target)].decode("utf-8").rstrip() == r["pt_br"].rstrip()
            expected.append((target, r["pt_br"]))
        mask = bytearray(len(data))
        for a, b in changed:
            mask[a:b] = b"\1"*(b-a)
        assert all(a == b or mask[i] for i, (a, b) in enumerate(zip(data, patched)))
        for target, text in expected:
            assert patched[target:patched.index(0, target)].decode("utf-8").rstrip() == text.rstrip(), (name, target, "colisão de traduções")
        if source.suffix == ".cpr":
            assert len(data) == len(patched)
        output = ROOT / "patches" / rel
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(patched)
        assert output.read_bytes() == patched
        report.append(dict(file=rel, original_bytes=len(data), patched_bytes=len(patched), original_sha256=hashlib.sha256(data).hexdigest(), patched_sha256=hashlib.sha256(patched).hexdigest(), replacements=sum(r["status"].startswith("MTL PT-BR aplicado") for r in rows)))
    for p, rows in contents:
        write_csv(p, rows)
    (ROOT / "docs/patch_validation.json").write_text(json.dumps(dict(files=report, unresolved=unresolved), ensure_ascii=False, indent=2), encoding="utf-8")
    print("Arquivos gerados:", len(report), "Pendências de montagem:", len(unresolved), flush=True)
    for problem in unresolved:
        print(problem, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "extract", "translate", "build"))
    parser.add_argument("--game", type=Path, default=Path("G:/SteamLibrary/steamapps/common/Bullet-Witch"))
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.operation == "prepare":
        prepare(args.game)
    elif args.operation == "extract":
        extract(args.game)
    elif args.operation == "translate":
        translate(args.offline)
    else:
        build()
