import tkinter as tk
from tkinter import filedialog, messagebox
import os
from datetime import datetime


class FileExplorer:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("File Explorer - File Management Demo")
        self.window.geometry("800x600")
        self.window.configure(bg="lightsteelblue")

        # State aplikasi
        self.current_file = None
        self.current_directory = os.getcwd()

        self.buat_interface()

    # ============================================================
    #  UI
    # ============================================================
    def buat_interface(self):
        # Header
        header_frame = tk.Frame(self.window, bg="darkblue", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="FILE EXPLORER",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="darkblue",
        ).pack(pady=15)

        # Navigation bar
        nav_frame = tk.Frame(self.window, bg="lightgray", height=40)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)

        tk.Label(
            nav_frame,
            text="Current Directory:",
            font=("Arial", 10, "bold"),
            bg="lightgray",
        ).pack(side=tk.LEFT, padx=10, pady=10)

        self.path_label = tk.Label(
            nav_frame,
            text=self.current_directory,
            font=("Arial", 10),
            bg="lightgray",
            fg="blue",
            anchor="w",
        )
        self.path_label.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=10)

        # Toolbar
        toolbar = tk.Frame(self.window, bg="lightgray", relief=tk.RAISED, bd=1)
        toolbar.pack(fill=tk.X, padx=2, pady=2)

        tombol = [
            ("📁 Open File",      "lightblue",   12, self.open_file),
            ("📂 Open Directory", "lightgreen",  15, self.open_directory),
            ("📄 Create File",    "lightyellow", 12, self.create_file),
            ("🗑️ Delete",        "lightcoral",  10, self.delete_file),
            ("🔄 Refresh",        "lightcyan",   10, self.refresh_view),
        ]
        for text, bg, width, cmd in tombol:
            tk.Button(
                toolbar,
                text=text,
                font=("Arial", 10),
                bg=bg,
                command=cmd,
                width=width,
            ).pack(side=tk.LEFT, padx=2, pady=2)

        # Konten utama
        content_frame = tk.Frame(self.window, bg="lightsteelblue")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Panel kiri: info file / isi direktori
        left_frame = tk.LabelFrame(
            content_frame,
            text="File Information",
            font=("Arial", 12, "bold"),
            bg="lightsteelblue",
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.info_text = tk.Text(
            left_frame, font=("Courier", 10), bg="white", wrap=tk.WORD, height=15
        )
        info_scrollbar = tk.Scrollbar(
            left_frame, orient=tk.VERTICAL, command=self.info_text.yview
        )
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        info_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Panel kanan: preview file
        right_frame = tk.LabelFrame(
            content_frame,
            text="File Preview",
            font=("Arial", 12, "bold"),
            bg="lightsteelblue",
        )
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        self.preview_text = tk.Text(
            right_frame,
            font=("Courier", 9),
            bg="lightyellow",
            wrap=tk.WORD,
            height=15,
            state=tk.DISABLED,
        )
        preview_scrollbar = tk.Scrollbar(
            right_frame, orient=tk.VERTICAL, command=self.preview_text.yview
        )
        self.preview_text.configure(yscrollcommand=preview_scrollbar.set)
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        preview_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    # ============================================================
    #  Aksi tombol
    # ============================================================
    def open_file(self):
        """Buka file via dialog dan tampilkan info + preview."""
        file_types = [
            ("Text files", "*.txt"),
            ("Python files", "*.py"),
            ("JSON files", "*.json"),
            ("CSV files", "*.csv"),
            ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp *.img"),
            ("All files", "*.*"),
        ]

        filename = filedialog.askopenfilename(
            title="Select a file to open",
            filetypes=file_types,
            initialdir=self.current_directory,
        )
        if not filename:
            return

        try:
            self.current_file = filename
            self.current_directory = os.path.dirname(filename)
            self.update_directory_info()
            self.show_file_info(filename)
            self.preview_file(filename)
            messagebox.showinfo(
                "Success", f"File opened: {os.path.basename(filename)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {e}")

    def open_directory(self):
        """Method untuk membuka direktori menggunakan directory dialog."""
        directory = filedialog.askdirectory(
            title="Select a directory",
            initialdir=self.current_directory,
        )

        if directory:
            try:
                self.current_directory = directory
                self.current_file = None
                self.update_directory_info()
                self.show_directory_contents(directory)

                messagebox.showinfo("Success", f"Directory opened: {directory}")

            except Exception as e:
                messagebox.showerror("Error", f"Cannot open directory: {e}")

    def create_file(self):
        """Buat file baru (kosong) di direktori aktif."""
        filepath = filedialog.asksaveasfilename(
            title="Create new file",
            initialdir=self.current_directory,
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("All files", "*.*")],
        )
        if not filepath:
            return

        try:
            with open(filepath, "x", encoding="utf-8"):
                pass  # file kosong
            self.current_file = filepath
            self.current_directory = os.path.dirname(filepath)
            self.update_directory_info()
            self.show_file_info(filepath)
            self.preview_file(filepath)
            messagebox.showinfo(
                "Success", f"File created: {os.path.basename(filepath)}"
            )
        except FileExistsError:
            messagebox.showwarning("Warning", "File already exists.")
        except Exception as e:
            messagebox.showerror("Error", f"Cannot create file: {e}")

    def delete_file(self):
        """Hapus file yang sedang aktif (dengan konfirmasi)."""
        if not self.current_file or not os.path.exists(self.current_file):
            messagebox.showwarning("Warning", "No file selected to delete.")
            return

        nama = os.path.basename(self.current_file)
        if not messagebox.askyesno("Confirm Delete", f"Delete file '{nama}'?"):
            return

        try:
            os.remove(self.current_file)
            messagebox.showinfo("Success", f"File deleted: {nama}")
            self.current_file = None
            self.refresh_view()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot delete file: {e}")

    def refresh_view(self):
        """Muat ulang tampilan info/preview untuk file atau direktori aktif."""
        if self.current_file and os.path.exists(self.current_file):
            self.show_file_info(self.current_file)
            self.preview_file(self.current_file)
        elif os.path.isdir(self.current_directory):
            self.show_directory_contents(self.current_directory)
        self.update_directory_info()

    # ============================================================
    #  Tampilan info
    # ============================================================
    def show_file_info(self, filepath):
        """Tampilkan info detail sebuah file."""
        try:
            stat_info = os.stat(filepath)
            file_size = stat_info.st_size
            modified_time = datetime.fromtimestamp(stat_info.st_mtime)
            created_time = datetime.fromtimestamp(stat_info.st_ctime)

            info = f"""FILE INFORMATION
{'=' * 50}

File Name    : {os.path.basename(filepath)}
Full Path    : {filepath}
Directory    : {os.path.dirname(filepath)}

File Size    : {self.format_file_size(file_size)}
Extension    : {os.path.splitext(filepath)[1] or 'No extension'}

Created      : {created_time.strftime('%Y-%m-%d %H:%M:%S')}
Modified     : {modified_time.strftime('%Y-%m-%d %H:%M:%S')}

Permissions  :
- Readable   : {'Yes' if os.access(filepath, os.R_OK) else 'No'}
- Writable   : {'Yes' if os.access(filepath, os.W_OK) else 'No'}
- Executable : {'Yes' if os.access(filepath, os.X_OK) else 'No'}

File Type    : {self.get_file_type(filepath)}
"""
            self._set_text(self.info_text, info)

        except Exception as e:
            self._set_text(self.info_text, f"Error getting file information: {e}")

    def show_directory_contents(self, directory):
        """Method untuk menampilkan isi direktori."""
        try:
            # Dapatkan daftar file dan folder
            items = os.listdir(directory)

            # Pisahkan folder dan file
            folders = []
            files = []

            for item in items:
                item_path = os.path.join(directory, item)
                if os.path.isdir(item_path):
                    folders.append(item)
                else:
                    files.append(item)

            # Sort alphabetically
            folders.sort()
            files.sort()

            # Format informasi direktori
            dir_info = f"""DIRECTORY CONTENTS
{'=' * 50}

Directory: {directory}
Total Items: {len(items)} ({len(folders)} folders, {len(files)} files)

FOLDERS ({len(folders)}):
{'-' * 30}
"""

            for folder in folders:
                folder_path = os.path.join(directory, folder)
                try:
                    folder_size = self.get_directory_size(folder_path)
                    dir_info += f"📁 {folder} ({self.format_file_size(folder_size)})\n"
                except Exception:
                    dir_info += f"📁 {folder} (Size unknown)\n"

            dir_info += f"\nFILES ({len(files)}):\n{'-' * 30}\n"

            for file in files:
                file_path = os.path.join(directory, file)
                try:
                    file_size = os.path.getsize(file_path)
                    file_ext = os.path.splitext(file)[1]
                    dir_info += (
                        f"📄 {file} ({self.format_file_size(file_size)}) {file_ext}\n"
                    )
                except Exception:
                    dir_info += f"📄 {file} (Size unknown)\n"

            # Tampilkan di info text
            self._set_text(self.info_text, dir_info)

            # Clear preview
            self._set_text(
                self.preview_text,
                "Select a file to preview its contents",
                readonly=True,
            )

        except Exception as e:
            self._set_text(self.info_text, f"Error reading directory: {e}")

    def get_directory_size(self, directory):
        """Method untuk menghitung ukuran total direktori."""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total_size += os.path.getsize(filepath)
                    except Exception:
                        continue
        except Exception:
            pass
        return total_size

    def preview_file(self, filepath):
        """Tampilkan preview isi file (teks atau hex untuk binary)."""
        try:
            file_size = os.path.getsize(filepath)

            if file_size > 1024 * 1024:  # 1 MB
                preview_content = (
                    f"File too large for preview ({self.format_file_size(file_size)})\n"
                    "Please use appropriate application to view this file."
                )
            else:
                try:
                    with open(filepath, "r", encoding="utf-8") as file:
                        content = file.read()
                    if len(content) > 5000:
                        preview_content = (
                            content[:5000] + "\n\n... (Content truncated for preview)"
                        )
                    else:
                        preview_content = content
                except UnicodeDecodeError:
                    with open(filepath, "rb") as file:
                        binary_content = file.read(500)
                    preview_content = (
                        "Binary file detected. Showing first 500 bytes as hex:\n\n"
                        + " ".join(f"{b:02x}" for b in binary_content)
                    )

            self._set_text(self.preview_text, preview_content, readonly=True)

        except Exception as e:
            self._set_text(
                self.preview_text, f"Error previewing file: {e}", readonly=True
            )

    # ============================================================
    #  Utilitas
    # ============================================================
    @staticmethod
    def _set_text(widget, content, readonly=False):
        """Helper untuk mengisi Text widget, mendukung mode readonly."""
        state_sebelumnya = widget.cget("state")
        widget.config(state=tk.NORMAL)
        widget.delete(1.0, tk.END)
        widget.insert(1.0, content)
        widget.config(state=tk.DISABLED if readonly else state_sebelumnya)

    @staticmethod
    def format_file_size(size_bytes):
        """Format ukuran file ke string yang mudah dibaca."""
        if size_bytes < 1024:
            return f"{size_bytes} bytes"
        elif size_bytes < 1024 ** 2:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 ** 3:
            return f"{size_bytes / 1024 ** 2:.1f} MB"
        else:
            return f"{size_bytes / 1024 ** 3:.1f} GB"

    @staticmethod
    def get_file_type(filepath):
        """Tentukan jenis file berdasarkan ekstensi."""
        extension = os.path.splitext(filepath)[1].lower()
        file_types = {
            ".txt": "Text Document",
            ".py": "Python Script",
            ".json": "JSON Data",
            ".csv": "CSV Data",
            ".html": "HTML Document",
            ".css": "CSS Stylesheet",
            ".js": "JavaScript",
            ".jpg": "JPEG Image",
            ".jpeg": "JPEG Image",
            ".png": "PNG Image",
            ".gif": "GIF Image",
            ".bmp": "Bitmap Image",
            ".img": "Disk Image",
            ".pdf": "PDF Document",
            ".docx": "Word Document",
            ".xlsx": "Excel Spreadsheet",
        }
        return file_types.get(extension, "Unknown File Type")

    def update_directory_info(self):
        """Perbarui label direktori di navigation bar."""
        self.path_label.config(text=self.current_directory)
        
    def create_file(self):
        """Method untuk membuat file baru"""
        # Dialog untuk memilih lokasi dan nama file
        filename = filedialog.asksaveasfilename(
            title="Create new file",
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("Python files", "*.py"),
                ("JSON files", "*.json"),
                ("All files", "*.*")
            ],
            initialdir=self.current_directory
        )

        if filename:
            try:
                # Buat file kosong
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write("")  # File kosong

                self.current_file = filename
                self.current_directory = os.path.dirname(filename)
                self.update_directory_info()
                self.show_file_info(filename)

                # Clear preview
                self.preview_text.config(state=tk.NORMAL)
                self.preview_text.delete(1.0, tk.END)
                self.preview_text.insert(1.0, "New empty file created")
                self.preview_text.config(state=tk.DISABLED)

                messagebox.showinfo("Success", f"File created: {os.path.basename(filename)}")

            except Exception as e:
                messagebox.showerror("Error", f"Cannot create file: {str(e)}")


    def delete_file(self):
        """Method untuk menghapus file"""
        if not self.current_file:
            messagebox.showwarning("Warning", "No file selected for deletion!")
            return

        # Konfirmasi penghapusan
        filename = os.path.basename(self.current_file)
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{filename}'?\n\nThis action cannot be undone."):
            try:
                os.remove(self.current_file)

                # Clear displays
                self.info_text.delete(1.0, tk.END)
                self.info_text.insert(1.0, "File deleted successfully")

                self.preview_text.config(state=tk.NORMAL)
                self.preview_text.delete(1.0, tk.END)
                self.preview_text.insert(1.0, "No file selected")
                self.preview_text.config(state=tk.DISABLED)

                self.current_file = None

                messagebox.showinfo("Success", f"File '{filename}' has been deleted")

            except Exception as e:
                messagebox.showerror("Error", f"Cannot delete file: {str(e)}")

    def refresh_view(self):
        """Method untuk refresh tampilan"""
        if self.current_file and os.path.exists(self.current_file):
            self.show_file_info(self.current_file)
            self.preview_file(self.current_file)
        elif os.path.exists(self.current_directory):
            self.show_directory_contents(self.current_directory)
        else:
            # Jika direktori tidak ada, kembali ke home directory
            self.current_directory = os.path.expanduser("~")
            self.update_directory_info()
            self.show_directory_contents(self.current_directory)

        messagebox.showinfo("Refresh", "View refreshed successfully")
        
    # ============================================================
    #  Main loop
    # ============================================================
    def jalankan(self):
        """Jalankan aplikasi."""
        self.window.mainloop()


if __name__ == "__main__":
    app = FileExplorer()
    app.jalankan()