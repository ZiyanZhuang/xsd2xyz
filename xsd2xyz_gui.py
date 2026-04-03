#!/usr/bin/env python
from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from xsd2xyz import convert_one


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("XSD to XYZ")
        self.root.geometry("760x520")

        self.files: list[Path] = []
        self.output_dir = tk.StringVar()
        self.force = tk.BooleanVar(value=True)

        self._build()

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer,
            text="Choose one or more XSD files, then choose an output folder.",
        ).pack(anchor="w")

        toolbar = ttk.Frame(outer, padding=(0, 10, 0, 10))
        toolbar.pack(fill="x")

        ttk.Button(toolbar, text="Select XSD Files", command=self.pick_files).pack(
            side="left"
        )
        ttk.Button(toolbar, text="Clear List", command=self.clear_files).pack(
            side="left", padx=(8, 0)
        )
        ttk.Checkbutton(
            toolbar,
            text="Overwrite existing XYZ",
            variable=self.force,
        ).pack(side="right")

        self.file_list = tk.Listbox(outer, height=12)
        self.file_list.pack(fill="both", expand=False)

        out_frame = ttk.Frame(outer, padding=(0, 10, 0, 10))
        out_frame.pack(fill="x")

        ttk.Label(out_frame, text="Output Folder").pack(anchor="w")
        entry_row = ttk.Frame(out_frame)
        entry_row.pack(fill="x", pady=(4, 0))
        ttk.Entry(entry_row, textvariable=self.output_dir).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(entry_row, text="Select Folder", command=self.pick_output_dir).pack(
            side="left", padx=(8, 0)
        )

        ttk.Button(
            outer,
            text="Convert",
            command=self.run_conversion,
        ).pack(anchor="e", pady=(0, 10))

        ttk.Label(outer, text="Log").pack(anchor="w")
        self.log = scrolledtext.ScrolledText(outer, wrap="word", height=12)
        self.log.pack(fill="both", expand=True)
        self.log.configure(state="disabled")

    def pick_files(self) -> None:
        selected = filedialog.askopenfilenames(
            title="Select XSD Files",
            filetypes=[("Materials Studio XSD", "*.xsd"), ("All files", "*.*")],
        )
        if not selected:
            return
        merged = {path.resolve() for path in self.files}
        for item in selected:
            merged.add(Path(item).resolve())
        self.files = sorted(merged)
        self.refresh_files()
        if not self.output_dir.get() and self.files:
            self.output_dir.set(str(self.files[0].parent))

    def clear_files(self) -> None:
        self.files = []
        self.refresh_files()

    def refresh_files(self) -> None:
        self.file_list.delete(0, tk.END)
        for path in self.files:
            self.file_list.insert(tk.END, str(path))

    def pick_output_dir(self) -> None:
        selected = filedialog.askdirectory(title="Select XYZ Output Folder")
        if selected:
            self.output_dir.set(selected)

    def append_log(self, text: str) -> None:
        self.log.configure(state="normal")
        self.log.insert(tk.END, text + "\n")
        self.log.see(tk.END)
        self.log.configure(state="disabled")

    def run_conversion(self) -> None:
        if not self.files:
            messagebox.showwarning("No files selected", "Select at least one .xsd file.")
            return

        output_dir_raw = self.output_dir.get().strip()
        if not output_dir_raw:
            messagebox.showwarning(
                "No output folder",
                "Select an output folder for the generated .xyz files.",
            )
            return

        output_dir = Path(output_dir_raw).expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)

        self.append_log("=== Conversion started ===")
        success = 0
        failed = 0

        for xsd_path in self.files:
            try:
                xyz_path = convert_one(
                    xsd_path=xsd_path,
                    force=self.force.get(),
                    output_dir=output_dir,
                )
                self.append_log(f"[ok] {xsd_path.name} -> {xyz_path.name}")
                success += 1
            except Exception as exc:
                self.append_log(f"[err] {xsd_path.name}: {exc}")
                failed += 1

        self.append_log(f"=== Finished: success={success} failed={failed} ===")
        if failed == 0:
            messagebox.showinfo("Done", f"Converted {success} file(s).")
        else:
            messagebox.showwarning(
                "Partial failure",
                f"Converted {success} file(s), failed {failed}. Check the log for details.",
            )


def main() -> int:
    root = tk.Tk()
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
