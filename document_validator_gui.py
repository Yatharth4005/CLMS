import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from tkinter.scrolledtext import ScrolledText

from validate_document import (
    get_file_extension,
    detect_doc_type,
    convert_file_to_base64,
    validate_document,
)


# API passkey: set TSUISL_PASSKEY env var or enter in Settings tab (never commit the key)
DEFAULT_PASSKEY = os.environ.get("TSUISL_PASSKEY", "")


class DocumentValidatorGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Document Validator")
        self.geometry("900x700")

        self.pass_key = tk.StringVar(value=DEFAULT_PASSKEY)

        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Single document tab
        single_doc_frame = ttk.Frame(notebook)
        notebook.add(single_doc_frame, text="Single Document")
        self._build_single_doc_tab(single_doc_frame)

        # Batch processing tab (placeholder using same settings for now)
        batch_frame = ttk.Frame(notebook)
        notebook.add(batch_frame, text="Batch Processing")
        self._build_batch_tab(batch_frame)

        # Settings tab
        settings_frame = ttk.Frame(notebook)
        notebook.add(settings_frame, text="Settings")
        self._build_settings_tab(settings_frame)

    # --- Single document tab ---
    def _build_single_doc_tab(self, parent: ttk.Frame) -> None:
        # Document selection
        selection_group = ttk.LabelFrame(parent, text="Document Selection")
        selection_group.pack(fill=tk.X, padx=5, pady=5)

        self.file_path_var = tk.StringVar()

        file_entry = ttk.Entry(selection_group, textvariable=self.file_path_var)
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 5), pady=10)

        browse_btn = ttk.Button(selection_group, text="Browse", command=self.browse_file)
        browse_btn.pack(side=tk.LEFT, padx=(5, 10), pady=10)

        # Document details
        details_group = ttk.LabelFrame(parent, text="Document Details")
        details_group.pack(fill=tk.X, padx=5, pady=5)

        # Document type
        ttk.Label(details_group, text="Document Type:").grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        self.doc_type_var = tk.StringVar(value="AADHAR")
        doc_type_combo = ttk.Combobox(
            details_group,
            textvariable=self.doc_type_var,
            values=["AADHAR", "PASSBOOK", "PF", "ESI", "WORKMAN"],
            state="readonly",
            width=20,
        )
        doc_type_combo.grid(row=0, column=1, sticky="w", padx=10, pady=(10, 5))

        # Name
        ttk.Label(details_group, text="Name:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.name_var = tk.StringVar()
        name_entry = ttk.Entry(details_group, textvariable=self.name_var, width=40)
        name_entry.grid(row=1, column=1, sticky="w", padx=10, pady=5)

        # Auto-detect checkbox
        self.auto_detect_var = tk.BooleanVar(value=True)
        auto_chk = ttk.Checkbutton(
            details_group,
            text="Auto-detect document type and name from filename",
            variable=self.auto_detect_var,
        )
        auto_chk.grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=(5, 10))

        # Validate button
        validate_btn = ttk.Button(parent, text="Validate Document", command=self.on_validate_clicked)
        validate_btn.pack(pady=(10, 5))

        # Validation results
        results_group = ttk.LabelFrame(parent, text="Validation Results")
        results_group.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 10))

        self.results_text = ScrolledText(results_group, wrap=tk.WORD, height=20)
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.results_text.configure(state="disabled")

    # --- Batch tab (folder selection only, uses CLI batch script) ---
    def _build_batch_tab(self, parent: ttk.Frame) -> None:
        batch_group = ttk.LabelFrame(parent, text="Batch Processing")
        batch_group.pack(fill=tk.X, padx=5, pady=5)

        self.batch_folder_var = tk.StringVar()

        folder_entry = ttk.Entry(batch_group, textvariable=self.batch_folder_var)
        folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 5), pady=10)

        browse_btn = ttk.Button(batch_group, text="Browse Folder", command=self.browse_folder)
        browse_btn.pack(side=tk.LEFT, padx=(5, 10), pady=10)

        run_btn = ttk.Button(parent, text="Run Batch Validation", command=self.on_run_batch_clicked)
        run_btn.pack(pady=(10, 5))

        log_group = ttk.LabelFrame(parent, text="Batch Log (console output)")
        log_group.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 10))

        self.batch_log_text = ScrolledText(log_group, wrap=tk.WORD, height=15)
        self.batch_log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.batch_log_text.configure(state="disabled")

    # --- Settings tab ---
    def _build_settings_tab(self, parent: ttk.Frame) -> None:
        passkey_group = ttk.LabelFrame(parent, text="API Settings")
        passkey_group.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(passkey_group, text="Passkey:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        pass_entry = ttk.Entry(passkey_group, textvariable=self.pass_key, width=50, show="*")
        pass_entry.grid(row=0, column=1, sticky="w", padx=10, pady=10)

    # --- Event handlers ---
    def browse_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select Document",
            filetypes=[
                ("Supported documents", "*.pdf *.jpg *.jpeg *.png"),
                ("PDF files", "*.pdf"),
                ("Image files", "*.jpg *.jpeg *.png"),
                ("All files", "*.*"),
            ],
        )
        if file_path:
            self.file_path_var.set(file_path)

    def browse_folder(self) -> None:
        folder_path = filedialog.askdirectory(title="Select Folder for Batch Processing")
        if folder_path:
            self.batch_folder_var.set(folder_path)

    def on_validate_clicked(self) -> None:
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showerror("Error", "Please select a document file.")
            return

        if not os.path.isfile(file_path):
            messagebox.showerror("Error", f"File not found:\n{file_path}")
            return

        ext = get_file_extension(file_path)
        if ext not in ["pdf", "jpg", "jpeg", "png"]:
            messagebox.showerror("Error", f"Unsupported file type: {ext}")
            return

        auto = self.auto_detect_var.get()
        doc_type = self.doc_type_var.get()
        name = self.name_var.get().strip()

        file_name_without_ext = os.path.splitext(os.path.basename(file_path))[0]

        if auto:
            # Auto-detect type and let validate_document infer name
            doc_type = detect_doc_type(file_name_without_ext)
            name = ""
            self.doc_type_var.set(doc_type)
        else:
            if not name:
                messagebox.showerror("Error", "Please enter a name or enable auto-detect.")
                return

        pass_key = self.pass_key.get().strip()
        if not pass_key:
            messagebox.showerror("Error", "Please enter an API passkey in Settings.")
            return

        # Run the network call in a background thread so the UI stays responsive
        threading.Thread(
            target=self._run_single_validation,
            args=(file_path, ext, doc_type, name, pass_key),
            daemon=True,
        ).start()

    def _run_single_validation(self, file_path, ext, doc_type, name, pass_key) -> None:
        self._set_results_text("Converting file to base64...")
        try:
            base64_string = convert_file_to_base64(file_path)
        except Exception as e:
            self._set_results_text(f"Error while reading or converting file:\n{e}")
            return

        self._set_results_text("Sending document for validation...\n")
        try:
            result = validate_document(base64_string, ext, doc_type, name, pass_key, file_path)
        except Exception as e:
            self._set_results_text(f"Error during validation:\n{e}")
            return

        # Append and also save result next to the document, similar to CLI script
        self._set_results_text(str(result))

        try:
            output_file = os.path.splitext(file_path)[0] + ".txt"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(str(result))
            self._append_results_text(f"\n\nResult saved to: {output_file}")
        except Exception as e:
            self._append_results_text(f"\n\nWarning: could not save result file:\n{e}")

    def on_run_batch_clicked(self) -> None:
        folder = self.batch_folder_var.get().strip()
        if not folder:
            messagebox.showerror("Error", "Please select a folder for batch processing.")
            return

        if not os.path.isdir(folder):
            messagebox.showerror("Error", f"Folder not found:\n{folder}")
            return

        pass_key = self.pass_key.get().strip()
        if not pass_key:
            messagebox.showerror("Error", "Please enter an API passkey in Settings.")
            return

        threading.Thread(
            target=self._run_batch_validation,
            args=(folder, pass_key),
            daemon=True,
        ).start()

    def _run_batch_validation(self, folder: str, pass_key: str) -> None:
        try:
            import glob
            from batch_validate import process_file
        except Exception as e:
            self._set_batch_log(f"Error importing batch utilities:\n{e}")
            return

        patterns = [
            os.path.join(folder, "*.pdf"),
            os.path.join(folder, "*.jpg"),
            os.path.join(folder, "*.jpeg"),
            os.path.join(folder, "*.png"),
        ]
        files = []
        for pattern in patterns:
            files.extend(glob.glob(pattern))
        files.sort()

        if not files:
            self._set_batch_log(f"No document files found in {folder}")
            return

        self._set_batch_log(f"Found {len(files)} document files in {folder}\n")

        success_count = 0
        for i, path in enumerate(files, start=1):
            self._append_batch_log(f"\nProcessing file {i} of {len(files)}: {os.path.basename(path)}\n")
            if process_file(path, pass_key):
                success_count += 1

        self._append_batch_log(f"\nBatch processing complete. Processed {len(files)} files with {success_count} successes.\n")

    # --- Helpers to safely update text widgets from threads ---
    def _set_results_text(self, text: str) -> None:
        def update():
            self.results_text.configure(state="normal")
            self.results_text.delete("1.0", tk.END)
            self.results_text.insert(tk.END, text)
            self.results_text.configure(state="disabled")

        self.results_text.after(0, update)

    def _append_results_text(self, text: str) -> None:
        def update():
            self.results_text.configure(state="normal")
            self.results_text.insert(tk.END, text)
            self.results_text.configure(state="disabled")

        self.results_text.after(0, update)

    def _set_batch_log(self, text: str) -> None:
        def update():
            self.batch_log_text.configure(state="normal")
            self.batch_log_text.delete("1.0", tk.END)
            self.batch_log_text.insert(tk.END, text)
            self.batch_log_text.configure(state="disabled")

        self.batch_log_text.after(0, update)

    def _append_batch_log(self, text: str) -> None:
        def update():
            self.batch_log_text.configure(state="normal")
            self.batch_log_text.insert(tk.END, text)
            self.batch_log_text.configure(state="disabled")

        self.batch_log_text.after(0, update)


def main() -> None:
    app = DocumentValidatorGUI()
    app.mainloop()


if __name__ == "__main__":
    # Ensure the project root (where validate_document.py and batch_validate.py live)
    # is on sys.path when running this script directly.
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    main()

