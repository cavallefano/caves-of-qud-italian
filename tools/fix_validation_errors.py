"""Fix structural validation errors in Italian localization files."""
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
IT_DIR = ROOT / "ItalianLanguage/languages"


def load_xml(path):
    parser = etree.XMLParser(recover=False)
    return etree.parse(str(path), parser)


def save_xml(tree, path):
    tree.write(str(path), encoding="utf-8", xml_declaration=True, pretty_print=False)
    # Restore the UTF-8 declaration format used by the project
    content = path.read_text(encoding="utf-8")
    if not content.startswith("<?xml"):
        content = '<?xml version=\'1.0\' encoding=\'utf-8\'?>\n' + content
    path.write_text(content, encoding="utf-8")


def indent(elem, level=0):
    """Add pretty-print indentation."""
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        if not elem.tail or not elem.tail.strip():
            elem.tail = pad
        for child in elem:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = pad
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = pad
    if not level:
        elem.tail = "\n"


# ─── 1. Options.it.xml — add OptionTextBuilderDebug ───────────────────────────

def fix_options():
    path = IT_DIR / "Options.it.xml"
    content = path.read_text(encoding="utf-8")

    if "OptionTextBuilderDebug" in content:
        print("Options: already fixed")
        return

    insert_after = '  <option ID="OptionHarmonyDebug"'
    insertion = (
        '\n  <option ID="OptionTextBuilderDebug" DisplayText="▶Abilita analisi perdite Text Builder" Category="▶Mod">'
        '\n    <helptext>▶Quando un Text Builder non viene eliminato correttamente, '
        'viene stampato un errore con stack trace che indica dove è avvenuta la mancata eliminazione.</helptext>'
        '\n  </option>'
    )
    # Find end of OptionHarmonyDebug line
    idx = content.find(insert_after)
    if idx == -1:
        print("Options: OptionHarmonyDebug not found")
        return
    end = content.find("\n", idx)
    content = content[:end] + insertion + content[end:]
    path.write_text(content, encoding="utf-8")
    print("Options: fixed OptionTextBuilderDebug")


# ─── 2. Foods.it.xml — add CustomStackerDisplay tag to Preservable ────────────

def fix_foods():
    path = IT_DIR / "Foods.it.xml"
    content = path.read_text(encoding="utf-8")

    if "CustomStackerDisplay" in content:
        print("Foods: already fixed")
        return

    # Insert after <part Name="Description" Short="" /> in Preservable
    target = '<part Name="Description" Short="" />'
    insertion = '\n    <tag Name="CustomStackerDisplay" Value="▶{{y|[{{C|=number=}} porzioni]}}" />'
    idx = content.find(target)
    if idx == -1:
        print("Foods: Description Short not found in Preservable")
        return
    end = content.find("\n", idx)
    content = content[:end] + insertion + content[end:]
    path.write_text(content, encoding="utf-8")
    print("Foods: fixed CustomStackerDisplay")


# ─── 3. Data.it.xml — add BitType objects ─────────────────────────────────────

BIT_TYPES = [
    ("BitType_0_R_Data", "{{R|sistemi di alimentazione di scarto}}", "A"),
    ("BitType_0_G_Data", "{{G|cristallo di scarto}}", "B"),
    ("BitType_0_B_Data", "{{B|metallo di scarto}}", "C"),
    ("BitType_0_C_Data", "{{C|elettronica di scarto}}", "D"),
    ("BitType_1_r_Data", "{{r|sistemi di alimentazione fasici}}", "1"),
    ("BitType_2_g_Data", "{{g|cristallo senza difetti}}", "2"),
    ("BitType_3_b_Data", "{{b|lega pura}}", "3"),
    ("BitType_4_c_Data", "{{c|elettronica integra}}", "4"),
    ("BitType_5_K_Data", "{{K|nanomateriali}}", "5"),
    ("BitType_6_W_Data", "{{W|fotonica}}", "6"),
    ("BitType_7_Y_Data", "{{Y|microcontrollori AI}}", "7"),
    ("BitType_8_M_Data", "{{M|metacristallo}}", "8"),
]


def fix_data():
    path = IT_DIR / "Data.it.xml"
    content = path.read_text(encoding="utf-8")

    if "BitType_0_R_Data" in content:
        print("Data: already fixed")
        return

    # Insert before </objects>
    entries = ""
    for name, display, char in BIT_TYPES:
        entries += (
            f'\n  <object Name="{name}" Load="Merge">'
            f'\n    <tag Name="DisplayName" Value="▶{display}" />'
            f'\n    <tag Name="DisplayCharacter" Value="▶{char}" />'
            f'\n  </object>'
        )
    content = content.replace("</objects>", entries + "\n</objects>")
    path.write_text(content, encoding="utf-8")
    print(f"Data: added {len(BIT_TYPES)} BitType objects")


# ─── 4. Furniture.it.xml — add Container parts + JoppaReshephShrine Epithets ──

FURNITURE_CONTAINER_OBJECTS = [
    "Induction Charging Station",
    "Universal Charging Station",
    "BaseBookshelf",
    "Weapon Rack",
    "CyberneticsRack",
    "CyberneticsStationRack",
    "Table",
    "Low Table",
    "Octagonal Table",
    "Book Table",
]


def fix_furniture():
    path = IT_DIR / "Furniture.it.xml"
    content = path.read_text(encoding="utf-8")
    changed = 0

    for obj_name in FURNITURE_CONTAINER_OBJECTS:
        # Find this object block
        obj_tag = f'<object Name="{obj_name}"'
        idx = content.find(obj_tag)
        if idx == -1:
            print(f"Furniture: {obj_name} not found")
            continue

        # Check if Container already present in this block
        obj_end = content.find("</object>", idx)
        block = content[idx:obj_end]
        if 'Name="Container"' in block:
            continue  # already has Container

        # Find the Description part within this block, insert Container after it
        desc_idx = block.find('<part Name="Description"')
        if desc_idx != -1:
            desc_end = block.find("/>", desc_idx) + 2
            insert_pos = idx + desc_end
        else:
            # No Description: insert after first child's closing
            first_child_end = block.find("/>") + 2
            insert_pos = idx + first_child_end

        content = content[:insert_pos] + "\n    <part Name=\"Container\" Preposition=\"▶su\" />" + content[insert_pos:]
        changed += 1

    # Add Epithets to JoppaReshephShrine if missing
    if 'Name="JoppaReshephShrine"' in content:
        joppa_idx = content.find('Name="JoppaReshephShrine"')
        joppa_end = content.find("</object>", joppa_idx)
        block = content[joppa_idx:joppa_end]
        if 'Name="Epithets"' not in block:
            # Insert after Render part
            render_idx = block.find('<part Name="Render"')
            if render_idx != -1:
                render_end = block.find("/>", render_idx) + 2
                insert_pos = joppa_idx + render_end
                content = (
                    content[:insert_pos]
                    + '\n    <part Name="Epithets" Primary="▶, l\'Ultimo Sultano" />'
                    + content[insert_pos:]
                )
                changed += 1

    path.write_text(content, encoding="utf-8")
    print(f"Furniture: applied {changed} fixes")


# ─── 5. PhysicalPhenomena.it.xml — add GasDamaging parts ─────────────────────

GAS_DAMAGING = {
    "Plasma": "plasma",
    "AcidGas": "acido",
    "NormalityGas": "gas di normalità",
    "DefoliantGas": "defogliante",
    "FungicideGas": "fungicida",
}


def fix_physical_phenomena():
    path = IT_DIR / "PhysicalPhenomena.it.xml"
    content = path.read_text(encoding="utf-8")
    changed = 0

    for obj_name, noun in GAS_DAMAGING.items():
        obj_tag = f'<object Name="{obj_name}"'
        idx = content.find(obj_tag)
        if idx == -1:
            print(f"PhysicalPhenomena: {obj_name} not found")
            continue

        obj_end = content.find("</object>", idx)
        block = content[idx:obj_end]
        if 'Name="GasDamaging"' in block:
            continue

        # Insert after Render part (first child)
        render_idx = block.find('<part Name="Render"')
        if render_idx != -1:
            render_end = block.find("/>", render_idx) + 2
            insert_pos = idx + render_end
        else:
            first_end = block.find("/>") + 2
            insert_pos = idx + first_end

        content = (
            content[:insert_pos]
            + f'\n    <part Name="GasDamaging" Noun="▶{noun}" />'
            + content[insert_pos:]
        )
        changed += 1

    path.write_text(content, encoding="utf-8")
    print(f"PhysicalPhenomena: added {changed} GasDamaging parts")


# ─── 6. ActivatedAbilities.it.xml — fix ToggleHologramEmitter structure ───────

def fix_activated_abilities():
    path = IT_DIR / "ActivatedAbilities.it.xml"
    content = path.read_text(encoding="utf-8")

    old = (
        '<p>Generi <stat Name="DecoyNumber" /> <stat Name="Decoys" /> olografici di te stesso.</p>'
    )
    new = (
        '<p>Generi <gametext>=maxDecoys= decoy olografici</gametext> di te stesso.</p>'
    )

    if old not in content:
        print("ActivatedAbilities: ToggleHologramEmitter pattern not found (may already be fixed)")
        return

    content = content.replace(old, new)
    path.write_text(content, encoding="utf-8")
    print("ActivatedAbilities: fixed ToggleHologramEmitter structure")


# ─── 7. Creatures.it.xml — add missing parts ──────────────────────────────────

CREATURE_EPITHETS = {
    "Troll King 1": ("Primary", "▶, Colui che Divide gli Arti"),
    "Troll King 2": ("Primary", "▶, Colui che Tesse il Gelido Reticolo"),
    "Troll King 3": ("Primary", "▶, Colui che Percorre il Sentiero d'Ombra"),
    "Shugruith": ("Primary", "▶il Scavatore"),
    "Barathrum": ("Primary", "▶il Vecchio"),
    "GolgothaSlog": ("Primary", "▶della Cloaca"),
    "Zothom": ("Primary", "▶il Penitente"),
    "Rainwater Shomer": ("Primary", "▶Shomer"),
}

CREATURE_TITLES = {
    "Tam": ("Ordinary", "▶mercante dromad"),
    "High Priest Eschelstadt": ("Primary", "▶Gran Sacerdote dello Stilt"),
    "Lulihart": ("Ordinary", "▶paria hindren"),
    "Tszappur": ("Primary", "▶discepolo dell'Agnello Avvolto"),
    "Warden Indrix": ("Primary", "▶Paria dei Caprafolci"),
    "Oboroqoru": ("Primary", "▶Dio Scimmia"),
    "Skybear": ("Primary", "▶l'Orso Celeste"),
    "Phinae Hoshaiah": ("Primary", "▶Gran Sacerdote della Rocca"),
    "Asphodel": ("Primary", "▶Conte di Omonporch"),
    "Warden 1-FF": ("Ordinary", "▶conservatore riprogrammato"),
    "Hamilcrab": ("Ordinary", "▶mercante ciclopico"),
    "AoygNoLonger": ("Primary", "▶servitore di Ptoh nel Bosco Cosmico"),
}

CREATURE_MEMORIALS = {
    "Shem -1": "Barathrumites::▶Eri perfetto in ogni iterazione.",
    "Sparafucile": "Barathrumites::▶Hai visto il destino davanti a te e lo hai tenuto stretto. Noi non avevamo la tua vista; ti preghiamo di perdonarci. Ti amiamo così tanto.",
    "Jacobo": "Barathrumites::▶Mentre ti bagni nella Sua luce e poni le tue molte domande, caro amico, affida alla memoria le risposte che ricevi, affinché tu possa dirmele quando ti raggiungerò.",
    "Dardi": "Barathrumites::▶Oggi siamo privi di un artigiano appassionato e di uno scienziato dedito. Ti lodiamo, da casa all'ettagono.",
    "Hortensa": "Barathrumites::▶Madre delle fiale, fonte di soluzioni, il tuo gorgoglio allegro mancherà così tanto.",
    "Iseppa": "Barathrumites::▶Nostro filosofo del tempo libero, sei compianto e celebrato. Possa questo essere il riposo senza sogni di cui parlavi con tale nostalgia.",
    "Neek": "Barathrumites::▶Mai senza un messaggio, eri ascoltato troppo raramente. Ciò che abbiamo colto della tua brillantezza sarà custodito attraverso le generazioni.",
    "Mafeo": "Barathrumites::▶Ci manchi, brillante parente. Ovunque si raccontino storie, sapremo che sei lì con gioia.",
    "Aloysius": "Barathrumites::▶Piango il mio caro amico. Aloysius, se persisti in pallido azzurro a fluttuare attraverso il mondo sottile... dimmelo. Ti aspetto con impazienza.",
}


def add_part_to_creature(content, obj_name, part_name, attr_name, attr_val, after_part="Render"):
    """Insert a part element after the specified sibling part."""
    obj_tag = f'<object Name="{obj_name}"'
    idx = content.find(obj_tag)
    if idx == -1:
        return content, False

    obj_end = content.find("</object>", idx)
    block = content[idx:obj_end]

    if f'Name="{part_name}"' in block:
        return content, False  # already present

    # Find insert position: after the 'after_part' element
    after_tag = f'<part Name="{after_part}"'
    after_idx = block.find(after_tag)
    if after_idx != -1:
        after_end = block.find("/>", after_idx) + 2
        insert_pos = idx + after_end
    else:
        # Fallback: after first child
        first_end = block.find("/>") + 2
        insert_pos = idx + first_end

    new_part = f'\n    <part Name="{part_name}" {attr_name}="{attr_val}" />'
    content = content[:insert_pos] + new_part + content[insert_pos:]
    return content, True


def fix_creatures():
    path = IT_DIR / "Creatures.it.xml"
    content = path.read_text(encoding="utf-8")
    changed = 0

    # Add Epithets
    for obj_name, (attr, val) in CREATURE_EPITHETS.items():
        content, ok = add_part_to_creature(content, obj_name, "Epithets", attr, val, after_part="Render")
        if ok:
            changed += 1

    # Add Titles
    for obj_name, (attr, val) in CREATURE_TITLES.items():
        content, ok = add_part_to_creature(content, obj_name, "Titles", attr, val, after_part="Render")
        if ok:
            changed += 1

    # Add Memorials
    for obj_name, eulogy in CREATURE_MEMORIALS.items():
        content, ok = add_part_to_creature(content, obj_name, "Memorial", "Eulogies", eulogy, after_part="Render")
        if ok:
            changed += 1

    # Add DisplayNameFactionAdjective to Barathrumite Tinker
    obj_name = "Barathrumite Tinker"
    obj_tag = f'<object Name="{obj_name}"'
    idx = content.find(obj_tag)
    if idx != -1:
        obj_end = content.find("</object>", idx)
        block = content[idx:obj_end]
        if 'Name="DisplayNameFactionAdjective"' not in block:
            render_idx = block.find('<part Name="Render"')
            render_end = block.find("/>", render_idx) + 2
            insert_pos = idx + render_end
            content = (
                content[:insert_pos]
                + '\n    <part Name="DisplayNameFactionAdjective" FactionAdjective="▶Barathrumite" NonFactionAdjective="▶urshiib" />'
                + content[insert_pos:]
            )
            changed += 1

    path.write_text(content, encoding="utf-8")
    print(f"Creatures: applied {changed} fixes")


if __name__ == "__main__":
    fix_options()
    fix_foods()
    fix_data()
    fix_furniture()
    fix_physical_phenomena()
    fix_activated_abilities()
    fix_creatures()
    print("Done.")
