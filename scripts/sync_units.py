"""Allinea un file italiano (non <strings>) a una nuova versione di ExampleLanguage.

Unità = elemento che in inglese porta il marcatore ▶ (nel testo o in un attributo), col suo sottoalbero.
- unità rimosse dall'inglese: tolte dal file italiano;
- unità nuove: inserite col testo inglese (senza ▶) dopo il fratello precedente già presente;
- unità cambiate: lasciate com'erano, ma finiscono nel todo con inglese vecchio/nuovo e italiano attuale;
  il todo riporta anche l'italiano delle unità rimosse, da riusare dove una nuova unità lo riprende.
Tutto il resto del file italiano resta identico byte per byte.

ponytail: gli elementi omonimi si abbinano per numero d'occorrenza; se il gioco toglie un doppione che non è
l'ultimo, l'unità superstite resta nella posizione sbagliata. Lo segnala validate_translation.py
("Key attribute changed"): spostare a mano il blocco, o abbinare per contenuto se il caso si ripete.

Uso:
  python3 scripts/sync_units.py OLD_EN NEW_EN IT TODO.json          # struttura + todo
  python3 scripts/sync_units.py --apply NEW_EN IT TRADUZIONI.json    # sostituisce le unità
TRADUZIONI.json: [{"path": <come nel todo>, "it": "<frammento XML italiano dell'unità intera>"}]
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from xml.parsers import expat

MARK = "▶"
ID_ATTRS = ("ID", "Name", "Context", "Command", "Type", "Key")
TAG = re.compile(rb"""</?[^\s/>]+(?:\s+[^\s=/>]+\s*=\s*(?:"[^"]*"|'[^']*'))*\s*/?>""")


def identity_attrs(root):
    """Per tag, gli ID_ATTRS mai marcati ▶ in inglese: identificano l'elemento."""
    seen, marked = {}, {}
    for e in root.iter():
        for a in ID_ATTRS:
            if a in e.attrib:
                seen.setdefault(e.tag, set()).add(a)
                if MARK in e.attrib[a]:
                    marked.setdefault(e.tag, set()).add(a)
    return {t: tuple(a for a in ID_ATTRS if a in s and a not in marked.get(t, ())) for t, s in seen.items()}


def locate(data, ids):
    """{percorso: [inizio, fine, marcato]} di ogni elemento sotto la radice, in byte."""
    p = expat.ParserCreate("utf-8")
    p.buffer_text = True
    stack, spans, order = [((), Counter())], {}, []

    def start(tag, attrs):
        path, occ = stack[-1]
        ident = tuple(attrs.get(a, "") for a in ids.get(tag, ()))
        occ[(tag, ident)] += 1
        pp = path + ((tag, ident, occ[(tag, ident)]),)
        spans[pp] = [p.CurrentByteIndex, None, any(MARK in v for v in attrs.values())]
        order.append(pp)
        stack.append((pp, Counter()))

    def end(tag):
        pp, _ = stack.pop()
        head = TAG.match(data, spans[pp][0])
        spans[pp][1] = head.end() if head.group().endswith(b"/>") else TAG.match(data, p.CurrentByteIndex).end()

    def text(t):
        if MARK in t and len(stack) > 1:
            spans[stack[-1][0]][2] = True

    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, text
    p.Parse(data, True)
    root = order[0]
    out = {k[1:]: spans[k] for k in order if k != root}
    out[()] = spans[root]
    return out, [k[1:] for k in order if k != root]


def own(data, spans, order, k):
    """Testo dell'unità con le sotto-unità marcate ridotte a un segnaposto, spazi normalizzati."""
    s, e, _ = spans[k]
    parts, pos = [], s
    for d in order[order.index(k) + 1:]:
        if d[: len(k)] != k:
            break
        ds, de, dm = spans[d]
        if dm and ds >= pos:
            parts += [data[pos:ds], b"<UNIT/>"]
            pos = de
    parts.append(data[pos:e])
    return " ".join(b"".join(parts).decode("utf-8").replace(MARK, "").split())


def sync(old_en, new_en, it):
    ids = identity_attrs(ET.fromstring(new_en))
    o, o_order = locate(old_en, ids)
    n, n_order = locate(new_en, ids)
    i, _ = locate(it, ids)
    units_o = {k: own(old_en, o, o_order, k) for k in o_order if o[k][2]}
    units_n = [k for k in n_order if n[k][2]]
    inside = lambda k, group: any(k[: len(g)] == g and len(k) > len(g) for g in group)

    changed = [k for k in units_n if k in units_o and k in i and units_o[k] != own(new_en, n, n_order, k)]
    removed = []
    for k in units_o:
        root = next((k[:d] for d in range(1, len(k) + 1) if k[:d] not in n), None)
        if root and root in i and root not in removed:
            removed.append(root)
    added_roots = []
    for k in units_n:
        if k in i or k in units_o and k not in i:
            continue
        root = next(k[:d] for d in range(1, len(k) + 1) if k[:d] not in i)
        if root not in added_roots:
            added_roots.append(root)
    # le unità annidate in un'unità cambiata o già inserita/rimossa seguono la sorte del contenitore
    changed = [k for k in changed if not inside(k, changed)]
    removed = [k for k in removed if not inside(k, changed + removed)]
    added_roots = [k for k in added_roots if not inside(k, changed)]

    edits = []
    for k in added_roots:
        parent, pos = k[:-1], n_order.index(k)
        prev = next((x for x in reversed(n_order[:pos]) if x[:-1] == parent and x in i), None)
        if prev:
            at = i[prev][1]
            indent = re.match(rb"[ \t]*", it[it.rfind(b"\n", 0, i[prev][0]) + 1:]).group(0)
        else:
            at = TAG.match(it, i[parent][0]).end()
            indent = b"  " * len(k)
        frag = new_en[n[k][0]:n[k][1]].decode("utf-8").replace(MARK, "").encode("utf-8")
        edits.append((at, at, b"\n" + indent + frag))
    # rimozioni dopo gli inserimenti: a parità di posizione vengono applicate per prime
    for k in removed:
        s, e, _ = i[k]
        line_start = it.rfind(b"\n", 0, s)
        s = line_start if it[line_start + 1:s].strip() == b"" else s
        edits.append((s, e, b""))
    out = it
    # a parità di posizione si applica prima l'ultima modifica: gli inserimenti restano nell'ordine inglese
    for _, (s, e, rep) in sorted(enumerate(edits), key=lambda x: (x[1][0], x[0]), reverse=True):
        out = out[:s] + rep + out[e:]

    i2, _ = locate(out, ids)
    todo = [{"kind": "cambiata", "path": key(k), "en_old": old_en[o[k][0]:o[k][1]].decode().replace(MARK, ""),
             "en_new": new_en[n[k][0]:n[k][1]].decode().replace(MARK, ""), "it": out[i2[k][0]:i2[k][1]].decode()}
            for k in changed]
    todo += [{"kind": "nuova", "path": key(k), "en_new": out[i2[k][0]:i2[k][1]].decode()} for k in added_roots]
    todo += [{"kind": "rimossa", "path": key(k), "it": it[i[k][0]:i[k][1]].decode()} for k in removed]  # spunti per le nuove
    return out, todo, len(removed)


def key(k):
    return [[t, list(ident), n] for t, ident, n in k]


def apply(new_en, it, translations):
    ids = identity_attrs(ET.fromstring(new_en))
    spans, _ = locate(it, ids)
    edits, missing = [], []
    for t in translations:
        k = tuple((tag, tuple(ident), n) for tag, ident, n in t["path"])
        if k not in spans:
            missing.append(t["path"])
            continue
        edits.append((spans[k][0], spans[k][1], t["it"].encode("utf-8")))
    for s, e, rep in sorted(edits, reverse=True):
        it = it[:s] + rep + it[e:]
    ET.fromstring(it)  # il risultato deve restare XML ben formato
    return it, missing


def selftest():
    old = ('<?xml version="1.0"?>\n<!-- <objects><object Name="Key"> -->\n<objects>\n  <object Name="A">\n    <tag Name="X" Value="▶Old" />\n'
           '    <tag Name="Gone" Value="▶Bye" />\n  </object>\n  <object Name="Old">\n    <tag Name="W" Value="▶Was" />\n  </object>\n</objects>').encode()
    new = ('<?xml version="1.0"?>\n<objects>\n  <object Name="A">\n    <tag Name="X" Value="▶New" />\n  </object>\n'
           '  <object Name="B">\n    <tag Name="Y" Value="▶Hi &amp; bye" />\n  </object>\n'
           '  <object Name="C">\n    <tag Name="Z" Value="▶Third" />\n  </object>\n</objects>').encode()
    it = '<?xml version="1.0"?>\n<!-- <objects><object Name="Key"> -->\n<objects Lang="it">\n  <object Name="A">\n    <tag Name="X" Value="Vecchio"/>\n    <tag Name="Gone" Value="Addio"/>\n  </object>\n  <object Name="Old">\n    <tag Name="W" Value="Era"/>\n  </object>\n</objects>'.encode()
    out, todo, removed = sync(old, new, it)
    assert removed == 2 and b"Addio" not in out and b"Old" not in out, out
    assert b'</object>\n  <object Name="B">\n    <tag Name="Y" Value="Hi &amp; bye" />\n  </object>\n  <object Name="C">' in out, out
    assert [t["kind"] for t in todo] == ["cambiata", "nuova", "nuova", "rimossa", "rimossa"] and todo[0]["it"] == '<tag Name="X" Value="Vecchio"/>'
    out, missing = apply(new, out, [{"path": todo[0]["path"], "it": '<tag Name="X" Value="Nuovo"/>'}])
    assert not missing and b'<tag Name="X" Value="Nuovo"/>' in out and out.startswith(b'<?xml version="1.0"?>\n<!-- <objects><object Name="Key"> -->\n<objects Lang="it">')
    assert sync(new, new, out)[0] == out  # idempotente


def main():
    selftest()
    rb = lambda p: open(p, "rb").read()
    if sys.argv[1] == "--apply":
        new_en, it_path, tr = sys.argv[2:5]
        out, missing = apply(rb(new_en), rb(it_path), json.load(open(tr, encoding="utf-8")))
        open(it_path, "wb").write(out)
        print(f"{it_path}: unità senza corrispondenza: {missing or 'nessuna'}")
        return
    old_en, new_en, it_path, todo_path = sys.argv[1:5]
    out, todo, removed = sync(rb(old_en), rb(new_en), rb(it_path))
    open(it_path, "wb").write(out)
    json.dump(todo, open(todo_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kinds = Counter(t["kind"] for t in todo)
    print(f"{it_path}: rimosse {removed}, nuove {kinds['nuova']}, cambiate {kinds['cambiata']}")


if __name__ == "__main__":
    main()
