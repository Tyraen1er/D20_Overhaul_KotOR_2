"""Recompose the compound prerequisite after the installer merges spells.2da."""

import argparse
from pathlib import Path

from pykotor.resource.formats.twoda import TwoDA, bytes_2da, read_2da


SCAR_LABELS = tuple(f"FORCE_POWER_FORCE_SCAR_{rank}" for rank in ("I", "II", "III"))


def scar_rows(table: TwoDA) -> tuple[int, int, int]:
    indices = {}
    for index in range(len(table)):
        label = table.get_row(index).get_string("label").upper()
        if label not in SCAR_LABELS:
            continue
        if label in indices:
            raise ValueError(f"{label} : libellé en double dans spells.2da")
        indices[label] = index
    missing = set(SCAR_LABELS) - indices.keys()
    if missing:
        raise ValueError(f"Lignes de Cicatrice absentes : {', '.join(sorted(missing))}")
    one, two, three = (indices[label] for label in SCAR_LABELS)
    if table.get_row(one).get_string("prerequisites") or table.get_row(two).get_string("prerequisites") != str(one):
        raise ValueError("Prérequis de Cicatrice I/II incompatibles avec la chaîne attendue")
    return one, two, three


def recompose_scar_prerequisite(source_data: bytes, merged_data: bytes) -> tuple[bytes, str, str]:
    """Return the merged table with only Cicatrice III's original rule relocated."""
    source = read_2da(source_data)
    merged = read_2da(merged_data)
    source_one, source_two, source_three = scar_rows(source)
    old_expression = f"{source_one}_{source_two}"
    if source.get_row(source_three).get_string("prerequisites") != old_expression:
        raise ValueError("Le build source doit exiger Cicatrice I et II au rang III")

    installed_one, installed_two, installed_three = scar_rows(merged)
    new_expression = f"{installed_one}_{installed_two}"
    rank_three = merged.get_row(installed_three)
    previous = rank_three.get_string("prerequisites")
    if previous == new_expression:
        return merged_data, previous, new_expression
    if previous != old_expression:
        raise ValueError(f"Prérequis de Cicatrice III inattendu : {previous!r}")

    rank_three.set_string("prerequisites", new_expression)
    return bytes_2da(merged), previous, new_expression


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="spells.2da du build source utilisé pour le paquet")
    parser.add_argument("merged", type=Path, help="spells.2da après fusion, en lecture seule")
    parser.add_argument("output", type=Path, help="nouveau fichier de sortie dans une copie de test")
    args = parser.parse_args()
    data, previous, expected = recompose_scar_prerequisite(args.source.read_bytes(), args.merged.read_bytes())
    with args.output.open("xb") as output:
        output.write(data)
    print(f"Cicatrice III : {previous} → {expected}")


if __name__ == "__main__":
    main()
