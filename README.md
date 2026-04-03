# XSD to XYZ for PySCF

Small Windows-friendly tools for converting Materials Studio `.xsd` structure files into `.xyz` files that can be used directly with PySCF and other quantum chemistry workflows.

This repository contains:

- a command-line converter
- a simple GUI converter
- batch files for local use on Windows
- build scripts for packaging both tools as single-file `.exe` programs

## Features

- Convert one or many `.xsd` files to `.xyz`
- Preserve atomic symbols and Cartesian coordinates
- Support common Materials Studio `Molecule` and `SymmetrySystem` layouts
- Warn when the source file is periodic, because plain XYZ does not store lattice vectors
- Provide both CLI and GUI workflows
- Package cleanly into standalone Windows executables with PyInstaller

## Repository Layout

- `xsd2xyz.py`: command-line converter
- `xsd2xyz_gui.py`: simple Tkinter GUI
- `convert_here.bat`: run the CLI in the current folder
- `launch_gui.bat`: start the GUI
- `build_exe.bat`: build the CLI `.exe`
- `build_gui_exe.bat`: build the GUI `.exe`
- `requirements.txt`: minimal packaging dependency list

## Requirements

- Windows
- Python 3.10 or newer recommended

For source usage:

```powershell
python -m pip install pyinstaller
```

No third-party parser is required for conversion. The converter reads XSD XML directly with the Python standard library.

## Referenced Tools and Libraries

This project intentionally keeps the dependency chain small. The current implementation uses or targets the following tools:

- Python standard library:
  - `xml.etree.ElementTree` for parsing `.xsd` XML
  - `tkinter` for the GUI
  - `pathlib`, `argparse`, and `sys` for CLI and file handling
- PyInstaller:
  - used to package the CLI and GUI into standalone Windows `.exe` files
- Windows batch scripts:
  - used as simple launchers and build helpers
- Materials Studio:
  - the source `.xsd` files are expected to come from BIOVIA Materials Studio compatible exports
- PySCF:
  - the generated `.xyz` files are designed to be convenient inputs for PySCF workflows

Not used by the converter itself:

- no external chemistry parser is required for conversion
- no cloud API is required for local conversion
- no GitHub access is required to run the tool locally

## Command-Line Usage

Convert all `.xsd` files in the current directory:

```powershell
python xsd2xyz.py .
```

Convert a specific file:

```powershell
python xsd2xyz.py example.xsd
```

Convert multiple files:

```powershell
python xsd2xyz.py a.xsd b.xsd c.xsd
```

Convert recursively:

```powershell
python xsd2xyz.py -r .
```

Overwrite existing output files:

```powershell
python xsd2xyz.py --force example.xsd
```

## GUI Usage

Run the GUI from source:

```powershell
python xsd2xyz_gui.py
```

Or start it with:

```powershell
launch_gui.bat
```

The GUI lets you:

- select one or more `.xsd` files
- choose an output folder
- optionally overwrite existing `.xyz` files
- view conversion logs inside the window

## Build Standalone EXE Files

Build the CLI executable:

```powershell
build_exe.bat
```

Build the GUI executable:

```powershell
build_gui_exe.bat
```

The generated executables will be copied to the repository root:

- `xsd2xyz.exe`
- `xsd2xyz_gui.exe`

Temporary PyInstaller artifacts are written to `build/` and `dist/`.

## Using the Output with PySCF

Example:

```python
from pyscf import gto, dft

mol = gto.M(
    atom="structure.xyz",
    basis="def2-svp",
    charge=0,
    spin=0,
)

mf = dft.RKS(mol)
mf.xc = "b3lyp"
energy = mf.kernel()
print(energy)
```

## Notes and Limitations

- XYZ stores element symbols and Cartesian coordinates only.
- If the source `.xsd` is periodic, cell information is not preserved in the `.xyz` file.
- The converter is intended for structure export, not for preserving full Materials Studio project metadata.
- Very unusual XSD variants may require additional parsing rules.

## Privacy and Sanitization

This repository is prepared to avoid leaking local machine details:

- generated binaries are ignored
- PyInstaller spec files are ignored
- build caches are ignored
- sample files used during local testing are ignored

No personal filesystem paths are required in the source code or README.

## License

MIT. See `LICENSE`.
