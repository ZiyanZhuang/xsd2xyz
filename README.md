# XSD to XYZ for PySCF

用于将 Materials Studio 的 `.xsd` 结构文件转换为 `.xyz` 文件的小型 Windows 工具集，便于直接接入 PySCF 及其他量化计算工作流。  
Small Windows-friendly tools for converting Materials Studio `.xsd` structure files into `.xyz` files for PySCF and related quantum chemistry workflows.

## 项目内容 | Contents

- 命令行转换器 `xsd2xyz.py`
- 简单图形界面 `xsd2xyz_gui.py`
- Windows 启动与构建批处理脚本
- 用于打包单文件 `.exe` 的 PyInstaller 构建脚本

- Command-line converter: `xsd2xyz.py`
- Simple GUI: `xsd2xyz_gui.py`
- Windows launcher and build batch scripts
- PyInstaller build scripts for single-file `.exe` packaging

## 功能特性 | Features

- 支持单个或多个 `.xsd` 文件转换为 `.xyz`
- 保留元素符号和笛卡尔坐标
- 支持常见的 Materials Studio `Molecule` 和 `SymmetrySystem` 结构
- 对周期性结构给出提示，因为普通 XYZ 不保存晶胞信息
- 同时提供 CLI 和 GUI 两种使用方式
- 可打包为独立 Windows 可执行文件

- Convert one or many `.xsd` files to `.xyz`
- Preserve atomic symbols and Cartesian coordinates
- Support common Materials Studio `Molecule` and `SymmetrySystem` layouts
- Warn when the source structure is periodic, because plain XYZ does not store lattice vectors
- Provide both CLI and GUI workflows
- Package cleanly into standalone Windows executables

## 文件说明 | Repository Layout

- `xsd2xyz.py`：命令行转换器  
  `xsd2xyz.py`: command-line converter
- `xsd2xyz_gui.py`：Tkinter 图形界面  
  `xsd2xyz_gui.py`: Tkinter-based GUI
- `convert_here.bat`：在当前目录运行命令行转换  
  `convert_here.bat`: run the CLI converter in the current folder
- `launch_gui.bat`：启动 GUI  
  `launch_gui.bat`: start the GUI
- `build_exe.bat`：构建 CLI 的 `.exe`  
  `build_exe.bat`: build the CLI `.exe`
- `build_gui_exe.bat`：构建 GUI 的 `.exe`  
  `build_gui_exe.bat`: build the GUI `.exe`
- `requirements.txt`：最小打包依赖  
  `requirements.txt`: minimal packaging dependency list

## 环境要求 | Requirements

- Windows
- 推荐 Python 3.10 或更高版本

- Windows
- Python 3.10 or newer recommended

源码运行或重新打包时安装依赖：  
Install the dependency below if you want to run from source or rebuild the executables:

```powershell
python -m pip install pyinstaller
```

当前转换逻辑不依赖外部化学解析库，直接使用 Python 标准库解析 XSD XML。  
The converter does not require an external chemistry parser. It reads XSD XML directly with the Python standard library.

## 使用到的工具与库 | Referenced Tools and Libraries

本项目尽量保持依赖简洁，当前实现实际使用或面向以下工具：  
This project intentionally keeps the dependency chain small. The current implementation uses or targets the following tools:

- Python 标准库 / Python standard library
  - `xml.etree.ElementTree`：解析 `.xsd` XML / parse `.xsd` XML
  - `tkinter`：提供 GUI / provide the GUI
  - `pathlib`、`argparse`、`sys`：命令行与文件处理 / CLI and file handling
- `PyInstaller`
  - 用于将 CLI 和 GUI 打包成独立 Windows `.exe`
  - Used to package the CLI and GUI into standalone Windows executables
- Windows 批处理脚本 / Windows batch scripts
  - 用于启动器和构建辅助 / used as launchers and build helpers
- `Materials Studio`
  - 作为 `.xsd` 源文件工作流来源 / expected source of `.xsd` files
- `PySCF`
  - 作为生成 `.xyz` 文件的目标工作流之一 / one intended downstream workflow for generated `.xyz` files

本转换器本身不需要：  
The converter itself does not require:

- 外部化学解析库 / external chemistry parsing libraries
- 云端 API / cloud APIs
- GitHub 访问权限 / GitHub access for local conversion

## 命令行用法 | Command-Line Usage

转换当前目录下全部 `.xsd` 文件：  
Convert all `.xsd` files in the current directory:

```powershell
python xsd2xyz.py .
```

转换单个文件：  
Convert a specific file:

```powershell
python xsd2xyz.py example.xsd
```

转换多个文件：  
Convert multiple files:

```powershell
python xsd2xyz.py a.xsd b.xsd c.xsd
```

递归扫描子目录：  
Convert recursively:

```powershell
python xsd2xyz.py -r .
```

覆盖已存在的输出文件：  
Overwrite existing output files:

```powershell
python xsd2xyz.py --force example.xsd
```

## 图形界面用法 | GUI Usage

从源码启动 GUI：  
Run the GUI from source:

```powershell
python xsd2xyz_gui.py
```

或使用批处理启动：  
Or start it with:

```powershell
launch_gui.bat
```

GUI 支持：  
The GUI lets you:

- 选择一个或多个 `.xsd` 文件
- 选择输出目录
- 选择是否覆盖同名 `.xyz`
- 在窗口中查看转换日志

- Select one or more `.xsd` files
- Choose an output folder
- Overwrite existing `.xyz` files if needed
- View conversion logs inside the window

## 构建独立 EXE | Build Standalone EXE Files

构建命令行版本：  
Build the CLI executable:

```powershell
build_exe.bat
```

构建图形界面版本：  
Build the GUI executable:

```powershell
build_gui_exe.bat
```

生成的可执行文件会复制到仓库根目录：  
The generated executables will be copied to the repository root:

- `xsd2xyz.exe`
- `xsd2xyz_gui.exe`

PyInstaller 的临时构建文件位于 `build/` 和 `dist/`。  
Temporary PyInstaller artifacts are written to `build/` and `dist/`.

## 在 PySCF 中使用输出文件 | Using the Output with PySCF

示例：  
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

## 注意事项与限制 | Notes and Limitations

- XYZ 只保存元素符号和笛卡尔坐标
- 如果源 `.xsd` 是周期性结构，晶胞信息不会保留在 `.xyz` 中
- 本工具面向结构导出，不保留 Materials Studio 工程中的全部元数据
- 对非常规 XSD 变体，可能需要补充解析规则

- XYZ stores element symbols and Cartesian coordinates only
- If the source `.xsd` is periodic, cell information is not preserved in the `.xyz` file
- The converter is intended for structure export, not for preserving full Materials Studio project metadata
- Very unusual XSD variants may require additional parsing rules

## 隐私与脱敏 | Privacy and Sanitization

仓库已按公开发布做脱敏处理：  
This repository is prepared to avoid leaking local machine details:

- 忽略生成的二进制文件 / generated binaries are ignored
- 忽略 PyInstaller `.spec` 文件 / PyInstaller spec files are ignored
- 忽略构建缓存 / build caches are ignored
- 忽略本地测试样例文件 / sample files used during local testing are ignored

源码和 README 中不需要暴露个人本机路径。  
No personal filesystem paths are required in the source code or README.

## 许可证 | License

MIT，详见 `LICENSE`。  
MIT. See `LICENSE`.
