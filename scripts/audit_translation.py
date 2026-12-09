"""Report di copertura e qualità della traduzione. Sola lettura, solo stdlib.

Ogni campo traducibile nei file ExampleLanguage è marcato con ▶ (attributo o testo).
Per ognuno cerca il campo italiano corrispondente e lo classifica.

Uso:
  python3 scripts/audit_translation.py            # riepilogo per file
  python3 scripts/audit_translation.py --details  # + una riga TSV per problema
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN_DIR = ROOT / "ExampleLanguage"
IT_DIR = ROOT / "ItalianLanguage/languages"
MARK = "▶"
ID_ATTRS = ("ID", "Name", "Context", "Command", "Type", "Key")
TOKEN = re.compile(r"=([^=\n]+)=")
# Template che coniugano/flettono in inglese: in un testo italiano producono parole inglesi.
EN_GRAMMAR = re.compile(r"^(?:[\w.]+\.)?(?:does|verb|are|is|has|have|were|was)(?::|$)|\|pluralize|\.pluralize\b", re.I)
WORD = re.compile(r"[A-Za-z]{2,}")
MARKUP = re.compile(r"\{\{[^|}]*\||\}\}")
# Frammenti di nomi propri generati: restano uguali per scelta, non sono "inglese".
NO_UNTRANSLATED_CHECK = {"Naming.example.xml"}

CHECKS = ("mancante", "inglese", "inglese?", "▶", "verbo_EN", "token_ignoto")


def own_text(e):
    """Testo dell'elemento senza quello dei figli (text + tail dei figli)."""
    return (e.text or "") + "".join(c.tail or "" for c in e)


def identity_attrs(root):
    """Per ogni tag, gli attributi di ID_ATTRS che in EN non sono mai traducibili."""
    seen = defaultdict(set)
    marked = defaultdict(set)
    for e in root.iter():
        for a in ID_ATTRS:
            if a in e.attrib:
                seen[e.tag].add(a)
                if MARK in e.attrib[a]:
                    marked[e.tag].add(a)
    return {t: tuple(a for a in ID_ATTRS if a in seen[t] and a not in marked[t]) for t in seen}


def fields(root, ids):
    """{chiave: valore} per ogni campo traducibile; la chiave è il percorso dell'elemento + campo."""
    out = {}

    def walk(e, path):
        occ = Counter()
        for c in e:
            ident = tuple(c.get(a, "") for a in ids.get(c.tag, ()))
            occ[(c.tag, ident)] += 1
            p = path + ((c.tag, ident, occ[(c.tag, ident)]),)
            for a, v in c.attrib.items():
                out[(p, "@" + a)] = v
            out[(p, "#text")] = own_text(c).strip()
            walk(c, p)

    walk(root, ())
    return out


def label(key):
    path, field = key
    tag, ident, n = path[-1]
    ident = "|".join(x for x in ident if x)[:70]
    return f"{tag}[{ident or n}]{field}"


def classify(en, it, en_heads):
    """Problemi di un singolo campo (it=None se mancante)."""
    if it is None:
        return ["mancante"]
    probs = []
    en_bare, it_bare = en.replace(MARK, "").strip(), it.replace(MARK, "").strip()
    # Parole vere: senza segnaposto né markup colore {{x|...}}; i flag booleani non contano.
    words = WORD.findall(TOKEN.sub(" ", MARKUP.sub(" ", en_bare)))
    if it_bare == en_bare and words and en_bare not in ("true", "false"):
        probs.append("inglese" if len(words) >= 3 else "inglese?")
    if MARK in it:
        probs.append("▶")
    it_tokens = TOKEN.findall(it)
    en_tokens = set(TOKEN.findall(en))
    if any(EN_GRAMMAR.search(t) for t in it_tokens):
        probs.append("verbo_EN")
    if any(t not in en_tokens and head(t) not in en_heads for t in it_tokens):
        probs.append("token_ignoto")
    return probs


def head(token):
    return re.split(r"[:|.]", token, maxsplit=1)[0]


def audit_xml(en_file, it_file, en_heads, rows, details):
    en_root = ET.parse(en_file).getroot()
    it_root = ET.parse(it_file).getroot()
    ids = identity_attrs(en_root)
    en_f, it_f = fields(en_root, ids), fields(it_root, ids)
    counts = Counter()
    for key, en in en_f.items():
        if MARK not in en:
            continue
        counts["campi"] += 1
        probs = classify(en, it_f.get(key), en_heads)
        if en_file.name in NO_UNTRANSLATED_CHECK:
            probs = [p for p in probs if p not in ("inglese", "inglese?")]
        for p in probs:
            counts[p] += 1
            if details:
                rows.append((en_file.name, p, label(key), (it_f.get(key) or en)[:120]))
    return counts


def load_jsonc(path):
    text = path.read_text(encoding="utf-8-sig")
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))


def json_leaves(o, path=()):
    """Foglie stringa; i nomi chiave senza il suffisso '=' (override del merge)."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from json_leaves(v, path + (k.rstrip("="),))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from json_leaves(v, path + (i,))
    else:
        yield path, o


def audit_spice(en_heads, rows, details):
    en = dict(json_leaves(load_jsonc(EN_DIR / "HistorySpice.jsonc")))
    it = dict(json_leaves(load_jsonc(IT_DIR / "HistorySpice.json")))
    en_keys = {p[:-1] if isinstance(p[-1], int) else p for p in en}
    it_keys = {p[:-1] if isinstance(p[-1], int) else p for p in it}
    counts = Counter(campi=len(en))
    for p in sorted(en_keys - it_keys, key=str):
        counts["chiave_mancante"] += 1
        if details:
            rows.append(("HistorySpice.json", "chiave_mancante", ".".join(map(str, p)), ""))
    for p in sorted(it_keys - en_keys - {("lang",)}, key=str):
        counts["chiave_estranea"] += 1
        if details:
            rows.append(("HistorySpice.json", "chiave_estranea", ".".join(map(str, p)), ""))
    for p, v in en.items():
        if not isinstance(v, str):
            continue
        probs = classify(v, it.get(p) if isinstance(it.get(p), str) else None, en_heads)
        # Le liste possono cambiare lunghezza: un elemento mancante non è un errore.
        probs = [x for x in probs if x != "mancante"]
        for x in probs:
            counts[x] += 1
            if details:
                rows.append(("HistorySpice.json", x, ".".join(map(str, p)), it[p][:120]))
    return counts


def all_en_heads():
    heads = set()
    for f in EN_DIR.iterdir():
        heads.update(head(t) for t in TOKEN.findall(f.read_text(encoding="utf-8-sig")))
    return heads


def selftest():
    heads = {"subject", "spice"}
    assert classify("▶Hello there friend", None, heads) == ["mancante"]
    assert classify("▶Hello there friend", "▶Hello there friend", heads) == ["inglese", "▶"]
    assert classify("▶Joppa", "Joppa", heads) == ["inglese?"]
    assert classify("▶=root.adjectify=", "▶=root.adjectify=", heads) == ["▶"]
    assert classify("▶true", "true", heads) == []
    assert classify("▶{{y|kelp}}", "{{y|kelp}}", heads) == ["inglese?"]
    assert classify("▶=subject.Does:have= nothing", "=subject.Does:have= nulla", heads) == ["verbo_EN"]
    assert classify("▶=subject.name= wins", "=soggetto.nome= vince", heads) == ["token_ignoto"]
    assert classify("▶=subject.name= wins", "=subject.name= vince", heads) == []
    assert EN_GRAMMAR.search("number.pluralize:a psychic presence")
    assert not EN_GRAMMAR.search("spice:history.gospels.Celebration.!random")


def main():
    selftest()
    details = "--details" in sys.argv
    en_heads = all_en_heads()
    rows, per_file, problems = [], {}, []
    it_names = {f.name for f in IT_DIR.iterdir()}
    for en_file in sorted(EN_DIR.glob("*.example.xml")):
        it_name = en_file.name.replace(".example.xml", ".it.xml")
        if it_name not in it_names:
            problems.append(f"File italiano mancante: {it_name}")
            continue
        try:
            per_file[it_name] = audit_xml(en_file, IT_DIR / it_name, en_heads, rows, details)
        except ET.ParseError as e:
            problems.append(f"XML non valido: {it_name}: {e}")
    per_file["HistorySpice.json"] = audit_spice(en_heads, rows, details)

    cols = ("campi",) + CHECKS + ("chiave_mancante", "chiave_estranea")
    cols = tuple(c for c in cols if any(c in v for v in per_file.values()))
    w = max(map(len, per_file)) + 1
    print("file".ljust(w) + "".join(c.rjust(14) for c in cols))
    total = Counter()
    for name, c in sorted(per_file.items(), key=lambda kv: -sum(kv[1][x] for x in cols[1:])):
        total.update(c)
        print(name.ljust(w) + "".join(str(c[x] or "").rjust(14) for x in cols))
    print("TOTALE".ljust(w) + "".join(str(total[x]).rjust(14) for x in cols))
    xml_fields = sum(c["campi"] for n, c in per_file.items() if n != "HistorySpice.json")
    xml_done = xml_fields - sum(c["mancante"] + c["inglese"] for n, c in per_file.items() if n != "HistorySpice.json")
    print(f"\nCopertura XML (campi né mancanti né palesemente in inglese): {xml_done}/{xml_fields} = {xml_done / xml_fields:.1%}")
    for p in problems:
        print("!", p)
    if details:
        print("\nfile\tproblema\tchiave\tvalore")
        for r in rows:
            print("\t".join(str(x).replace("\t", " ").replace("\n", "\\n") for x in r))


if __name__ == "__main__":
    main()
