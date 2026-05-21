"""Fix element ordering issues in Creatures.it.xml and PhysicalPhenomena.it.xml."""
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
IT_DIR = ROOT / "ItalianLanguage/languages"


def load_xml(path):
    parser = etree.XMLParser(recover=False)
    return etree.parse(str(path), parser)


def serialize(tree, path):
    """Write tree preserving the existing file encoding header style."""
    content = path.read_text(encoding="utf-8")
    # Detect header
    if content.startswith("<?xml"):
        header_end = content.index("?>") + 2
        header = content[:header_end]
    else:
        header = "<?xml version='1.0' encoding='utf-8'?>"

    raw = etree.tostring(tree.getroot(), encoding="unicode", pretty_print=True)
    path.write_text(header + "\n" + raw, encoding="utf-8")


def move_part_after(root, obj_name, part_name, after_part_name):
    """In the object with Name=obj_name, move the part named part_name to be after after_part_name."""
    for obj in root.iter("object"):
        if obj.get("Name") == obj_name:
            # Find the part to move
            part_elem = None
            after_elem = None
            for child in obj:
                if child.get("Name") == part_name:
                    part_elem = child
                if child.get("Name") == after_part_name:
                    after_elem = child

            if part_elem is None:
                print(f"  {obj_name}: part '{part_name}' not found")
                return False
            if after_elem is None:
                print(f"  {obj_name}: anchor part '{after_part_name}' not found")
                return False

            # Check if already in correct position
            children = list(obj)
            pi = children.index(part_elem)
            ai = children.index(after_elem)
            if pi == ai + 1:
                print(f"  {obj_name}: already in correct order")
                return False

            # Remove and reinsert after anchor
            obj.remove(part_elem)
            after_elem.addnext(part_elem)
            print(f"  {obj_name}: moved '{part_name}' to after '{after_part_name}'")
            return True
    print(f"  Object '{obj_name}' not found")
    return False


def fix_creatures_ordering():
    path = IT_DIR / "Creatures.it.xml"
    tree = load_xml(path)
    root = tree.getroot()
    changed = 0

    # These creatures have Epithets AFTER Description in EN
    epithets_after_desc = ["Shugruith"]
    for obj_name in epithets_after_desc:
        if move_part_after(root, obj_name, "Epithets", "Description"):
            changed += 1

    # These creatures have Memorial AFTER Description in EN
    memorial_after_desc = [
        "Shem -1", "Sparafucile", "Jacobo", "Dardi",
        "Hortensa", "Iseppa", "Neek", "Mafeo", "Aloysius",
    ]
    for obj_name in memorial_after_desc:
        if move_part_after(root, obj_name, "Memorial", "Description"):
            changed += 1

    if changed:
        serialize(tree, path)
        print(f"Creatures: fixed {changed} ordering issues")
    else:
        print("Creatures: no ordering changes needed")


def fix_plasma_ordering():
    path = IT_DIR / "PhysicalPhenomena.it.xml"
    tree = load_xml(path)
    root = tree.getroot()

    # Plasma: GasDamaging must come AFTER Description in EN
    changed = move_part_after(root, "Plasma", "GasDamaging", "Description")

    if changed:
        serialize(tree, path)
        print("PhysicalPhenomena: fixed Plasma GasDamaging ordering")
    else:
        print("PhysicalPhenomena: no ordering changes needed")


if __name__ == "__main__":
    fix_creatures_ordering()
    fix_plasma_ordering()
    print("Done.")
