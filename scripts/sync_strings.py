"""Allinea un file <strings> italiano a una nuova versione di ExampleLanguage.

- Voci con la stessa chiave (Context, ID): restano identiche, byte per byte.
- Voci nuove: entrano col testo inglese (senza ▶) e finiscono nel file "todo" da tradurre;
  se somigliano a una voce rimossa con traduzione, il todo porta quella traduzione come spunto.
- Voci sparite dalla nuova versione: rimosse. Le aggiunte manuali (mai esistite nell'inglese
  precedente) restano in coda.
Il file segue l'ordine del nuovo inglese.

Uso:
  python3 scripts/sync_strings.py OLD_EN NEW_EN IT TODO.json      # allinea, scrive i todo
  python3 scripts/sync_strings.py --apply IT TRADUZIONI.json       # inserisce le traduzioni
TRADUZIONI.json: [{"context": ..., "id": ..., "it": ...}]
"""
import difflib
import json
import re
import sys
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ELEM = re.compile(r'[ \t]*<string\b(?:\s+[\w:]+="[^"]*")*\s*(?:/>|>.*?</string>)', re.S)
VALUE_ATTR = re.compile(r'(\sValue=")([^"]*)(")')
INNER = re.compile(r"(?s)^(.*?>)(.*)(</string>)$")


def elements(text):
    """[(chiave, raw)] nell'ordine del file."""
    out = []
    for m in ELEM.finditer(text):
        e = ET.fromstring(m.group(0).strip())
        out.append(((e.get("Context", ""), e.get("ID")), m.group(0)))
    return out


def value(raw):
    """Valore esatto se è l'attributo Value (i bordi contano); il testo dell'elemento senza la formattazione attorno."""
    e = ET.fromstring(raw.strip())
    return e.get("Value") if e.get("Value") is not None else (e.text or "").strip()


def set_value(raw, new_value):
    """Sostituisce il valore (attributo Value o testo) mantenendo spazi e a capo attorno."""
    m = VALUE_ATTR.search(raw)
    if m:
        return raw[:m.start(2)] + escape(new_value, {'"': "&quot;", "\n": "&#xA;"}) + raw[m.end(2):]
    m = INNER.match(raw)
    head, inner, tail = m.groups()
    lead = inner[: len(inner) - len(inner.lstrip())]
    trail = inner[len(inner.rstrip()):]
    return head + lead + escape(new_value) + trail + tail


def sync(old_en, new_en, it_text):
    old = dict(elements(old_en))
    new = elements(new_en)
    it_elems = elements(it_text)
    it = dict(it_elems)
    removed = {k: it[k] for k in old if k in it and k not in dict(new)}
    by_ctx = {}
    for k in removed:
        by_ctx.setdefault(k[0], []).append(k)

    body, todo = [], []
    for k, raw in new:
        if k in it:
            body.append(it[k])
            continue
        body.append(raw.replace("▶", ""))
        # valori esatti: spazi e a capo ai bordi fanno parte della stringa (il gioco concatena i frammenti)
        item = {"context": k[0], "id": k[1], "en": value(raw).replace("▶", "")}
        cands = by_ctx.get(k[0], []) + [r for r in removed if r[1] == k[1]]
        best = difflib.get_close_matches(k[1], [c[1] for c in cands], n=1, cutoff=0.6)
        if best:
            ok = next(c for c in cands if c[1] == best[0])
            item["spunto_en"] = value(old[ok]).replace("▶", "")
            item["spunto_it"] = value(it[ok])
        todo.append(item)
    manual = [raw for k, raw in it_elems if k not in old and k not in dict(new)]

    first, last = ELEM.search(it_text), list(ELEM.finditer(it_text))[-1]
    text = it_text[: first.start()] + "\n".join(body + manual) + it_text[last.end():]
    return text, todo, len(removed)


def apply(it_text, translations):
    want = {(t["context"], t["id"]): t["it"] for t in translations}
    done = set()

    def repl(m):
        e = ET.fromstring(m.group(0).strip())
        k = (e.get("Context", ""), e.get("ID"))
        if k not in want:
            return m.group(0)
        done.add(k)
        return set_value(m.group(0), want[k])

    return ELEM.sub(repl, it_text), set(want) - done


def selftest():
    old = '<strings>\n  <string Context="C" ID="Old one">▶Old one</string>\n  <string ID="Gone">▶Gone</string>\n</strings>'
    new = ('<strings>\n  <string Context="C" ID="Old one!">▶Old one!</string>\n  <string ID=" or " Value="▶ or " />\n  <string ID="Same">▶Same</string>\n'
           '  <string Context="V" ID="a&#xA;b" Value="▶a&#xA;b" />\n</strings>')
    it = ('<strings Lang="it">\n  <string Context="C" ID="Old one">Vecchio</string>\n  <string ID="Gone">Sparito</string>\n'
          '  <string ID="Same">Uguale &amp; fermo</string>\n  <string ID="Manual">Manuale</string>\n  </strings>')
    text, todo, removed = sync(old, new, it)
    assert removed == 2 and "Sparito" not in text and "Vecchio" not in text
    assert '<string ID="Same">Uguale &amp; fermo</string>' in text and "Manuale" in text
    assert todo[0]["spunto_it"] == "Vecchio" and todo[0]["id"] == "Old one!"
    assert todo[1]["en"] == " or "  # bordi conservati
    assert apply('<strings>\n  <string ID="x">\n    Vecchio\n  </string>\n</strings>', [{"context": "", "id": "x", "it": "Nuovo"}])[0] \
        == '<strings>\n  <string ID="x">\n    Nuovo\n  </string>\n</strings>'
    assert value('<string ID="x">\n    a\n  </string>') == "a"
    text, missing = apply(text, [{"context": "C", "id": "Old one!", "it": "Antico & nuovo"},
                                 {"context": "V", "id": "a\nb", "it": 'x\n"y"'}])
    assert not missing
    assert '<string Context="C" ID="Old one!">Antico &amp; nuovo</string>' in text
    assert 'Value="x&#xA;&quot;y&quot;"' in text
    assert text.startswith('<strings Lang="it">') and text.endswith("  </strings>")


def main():
    selftest()
    if sys.argv[1] == "--apply":
        it_path, tr_path = sys.argv[2:4]
        text, missing = apply(open(it_path, encoding="utf-8").read(), json.load(open(tr_path, encoding="utf-8")))
        open(it_path, "w", encoding="utf-8").write(text)
        print(f"Traduzioni senza voce corrispondente: {sorted(missing) or 'nessuna'}")
        return
    old_en, new_en, it_path, todo_path = sys.argv[1:5]
    read = lambda p: open(p, encoding="utf-8-sig").read()
    text, todo, removed = sync(read(old_en), read(new_en), read(it_path))
    open(it_path, "w", encoding="utf-8").write(text)
    json.dump(todo, open(todo_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{it_path}: rimosse {removed}, da tradurre {len(todo)} (con spunto {sum('spunto_it' in t for t in todo)})")


if __name__ == "__main__":
    main()
