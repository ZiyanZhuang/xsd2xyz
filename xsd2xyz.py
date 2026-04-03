#!/usr/bin/env python
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert Materials Studio .xsd files to .xyz for PySCF."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="XSD files or directories. Default: current directory.",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Search directories recursively for .xsd files.",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Overwrite existing .xyz files.",
    )
    return parser.parse_args()


def iter_xsd_files(paths: list[str], recursive: bool) -> list[Path]:
    results: list[Path] = []
    for raw in paths:
        path = Path(raw).expanduser().resolve()
        if path.is_file() and path.suffix.lower() == ".xsd":
            results.append(path)
            continue
        if path.is_dir():
            pattern = "**/*.xsd" if recursive else "*.xsd"
            results.extend(sorted(path.glob(pattern)))
            continue
        print(f"[skip] Not an .xsd file or directory: {path}")
    return sorted({item.resolve() for item in results})


def parse_floats(text: str | None) -> list[float]:
    if not text:
        return []
    return [float(item.strip()) for item in text.split(",")]


def frac_to_cart(frac: list[float], cell: list[list[float]]) -> list[float]:
    ax, ay, az = cell[0]
    bx, by, bz = cell[1]
    cx, cy, cz = cell[2]
    fx, fy, fz = frac
    return [
        fx * ax + fy * bx + fz * cx,
        fx * ay + fy * by + fz * cy,
        fx * az + fy * bz + fz * cz,
    ]


def read_xsd_atoms(path: Path) -> tuple[list[tuple[str, list[float]]], bool]:
    tree = ET.parse(path)
    root = tree.getroot()
    atom_root = root.find("AtomisticTreeRoot")
    if atom_root is None:
        raise ValueError("Invalid XSD: missing AtomisticTreeRoot")

    molecule = atom_root.find("Molecule")
    if molecule is not None:
        atoms: list[tuple[str, list[float]]] = []
        for node in molecule:
            if node.tag != "Atom3d":
                continue
            symbol = node.get("Components")
            coords = parse_floats(node.get("XYZ"))
            if not symbol or len(coords) != 3:
                continue
            atoms.append((symbol, coords))
        return atoms, False

    symmetry = atom_root.find("SymmetrySystem")
    if symmetry is None:
        raise ValueError("Unsupported XSD: no Molecule or SymmetrySystem block found")

    mapping_set = symmetry.find("MappingSet")
    mapping_family = mapping_set.find("MappingFamily") if mapping_set is not None else None
    identity = mapping_family.find("IdentityMapping") if mapping_family is not None else None
    if identity is None:
        raise ValueError("Unsupported periodic XSD: missing IdentityMapping block")

    cell: list[list[float]] = []
    atoms = []
    for node in identity:
        if node.tag == "SpaceGroup":
            cell = [
                parse_floats(node.get("AVector")),
                parse_floats(node.get("BVector")),
                parse_floats(node.get("CVector")),
            ]
        elif node.tag == "Atom3d":
            symbol = node.get("Components")
            frac = parse_floats(node.get("XYZ"))
            if not symbol or len(frac) != 3:
                continue
            atoms.append((symbol, frac))

    if len(cell) != 3 or any(len(vec) != 3 for vec in cell):
        raise ValueError("Unsupported periodic XSD: incomplete lattice vectors")

    cart_atoms = [(symbol, frac_to_cart(frac, cell)) for symbol, frac in atoms]
    return cart_atoms, True


def write_xyz(path: Path, atoms: list[tuple[str, list[float]]]) -> None:
    lines = [str(len(atoms)), ""]
    for symbol, (x, y, z) in atoms:
        lines.append(f"{symbol:<2} {x:18.12f} {y:18.12f} {z:18.12f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def target_xyz_path(xsd_path: Path, output_dir: Path | None = None) -> Path:
    if output_dir is None:
        return xsd_path.with_suffix(".xyz")
    return output_dir / f"{xsd_path.stem}.xyz"


def convert_one(
    xsd_path: Path,
    force: bool,
    output_dir: Path | None = None,
) -> Path:
    xyz_path = target_xyz_path(xsd_path, output_dir)
    if xyz_path.exists() and not force:
        print(f"[skip] Exists: {xyz_path.name} (use --force to overwrite)")
        return xyz_path

    atoms, had_cell = read_xsd_atoms(xsd_path)
    if not atoms:
        raise ValueError("No atoms were found in the XSD file")
    if had_cell:
        print(f"[warn] {xsd_path.name} is periodic; XYZ drops cell information.")
    write_xyz(xyz_path, atoms)
    print(f"[ok] {xsd_path.name} -> {xyz_path.name}")
    return xyz_path


def main() -> int:
    args = parse_args()
    xsd_files = iter_xsd_files(args.paths, args.recursive)
    if not xsd_files:
        print("No .xsd files found.")
        return 1

    failed = 0
    for xsd_path in xsd_files:
        try:
            convert_one(xsd_path, args.force)
        except Exception as exc:
            failed += 1
            print(f"[err] {xsd_path.name}: {exc}")

    converted = len(xsd_files) - failed
    print(f"Done. success={converted} failed={failed}")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
