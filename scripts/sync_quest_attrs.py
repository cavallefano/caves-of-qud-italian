"""Copia nei <step> di Quests.it.xml gli attributi di gioco dei passi di Quests.xml.

Perché: con una lingua attiva il gioco legge Quests.it.xml come un normale file <quests>, e
XMLParsing.HandleQuest (QuestLoader) azzera Quest.StepsByID a ogni <quest>: i passi vengono
ricreati dal file di lingua, quindi senza XP/Optional/Value/Hidden danno 0 XP (issue #5 upstream).

ponytail: workaround per un bug del gioco (lang-experimental 2.0.212.32). Rieseguire a ogni
aggiornamento del gioco; eliminare quando HandleQuest smette di azzerare StepsByID.

Uso: python3 scripts/sync_quest_attrs.py "<CoQ>/StreamingAssets/Base/Quests.xml"
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

IT = Path(__file__).resolve().parent.parent / "ItalianLanguage/languages/Quests.it.xml"
STEP_ATTRS = ("XP", "Optional", "Value", "Hidden")
TAG = re.compile(r"<(quest|step)\b([^>]*?)(\s*/?)>")
ATTR = re.compile(r'([\w:]+)="([^"]*)"')


def key(attrs):
    return attrs.get("ID") or attrs.get("Name")


def patch(text, base_steps):
    """Riscrive solo i tag <step>: toglie e rimette gli STEP_ATTRS presi dal file base."""
    quest, unmatched = None, []

    def repl(m):
        nonlocal quest
        tag, raw, close = m.groups()
        attrs = dict(ATTR.findall(raw))
        if tag == "quest":
            quest = key(attrs)
            return m.group(0)
        if key(attrs) == "Key":  # riga d'esempio nel commento d'intestazione
            return m.group(0)
        src = base_steps.get((quest, key(attrs)))
        if src is None:
            unmatched.append((quest, key(attrs)))
            return m.group(0)
        for a in STEP_ATTRS:
            attrs.pop(a, None)
            if a in src:
                attrs[a] = escape(src[a], {'"': "&quot;"})
        return f"<{tag} " + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + f"{close}>"

    return TAG.sub(repl, text), unmatched


def selftest():
    base = {("Q", "S1"): {"Name": "S1", "XP": "50"}, ("Q", "S2"): {"Name": "S2", "Optional": "true"}}
    src = '<quest ID="Q" Name="Missione">\n<step ID="S1" Name="Passo &amp; uno">\n<step ID="S2" Name="Due" XP="9"/>\n<step ID="S3" Name="Tre">'
    out, unmatched = patch(src, base)
    assert '<step ID="S1" Name="Passo &amp; uno" XP="50">' in out, out
    assert '<step ID="S2" Name="Due" Optional="true"/>' in out, out
    assert unmatched == [("Q", "S3")]
    assert patch(out, base)[0] == out  # idempotente


def main():
    selftest()
    base_root = ET.parse(sys.argv[1]).getroot()
    base_steps = {(key(q.attrib), key(s.attrib)): s.attrib for q in base_root.iter("quest") for s in q.iter("step")}
    text = IT.read_text(encoding="utf-8")
    new, unmatched = patch(text, base_steps)
    IT.write_text(new, encoding="utf-8")
    print(f"Passi senza corrispondenza nel file base: {unmatched or 'nessuno'}")


if __name__ == "__main__":
    main()
