import os
import re
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

class AdvancedTextEditor:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Advanced Text Editor")
        self.window.geometry("960x700")

        # Skema Warna Modern (Catppuccin Mocha Palette)
        self.colors = {
            "bg": "#1e1e2e",
            "editor_bg": "#1e1e2e",
            "toolbar_bg": "#181825",
            "surface": "#313244",
            "surface_hover": "#45475a",
            "text": "#cdd6f4",
            "text_muted": "#a6adc8",
            "accent": "#89b4fa",
            "status_bg": "#11111b",
            "border": "#313244"
        }

        self.window.configure(bg=self.colors["bg"])

        # File management variables
        self.current_file = None
        self.is_modified = False
        self.recent_files = []
        self.max_recent_files = 10

        # Editor settings
        self.current_font = ("Consolas", 12)
        self.word_wrap = True
        self.show_line_numbers = True

        self.setup_styles()
        self.buat_interface()
        self.buat_toolbar_buttons()
        self.buat_menu_system()
        self.bind_events()
        self.update_title()
        self.update_status("Ready")

    def setup_styles(self):
        """Konfigurasi style TTK untuk dialog"""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox", 
            fieldbackground=self.colors["surface"], 
            background=self.colors["surface"], 
            foreground=self.colors["text"]
        )

    def buat_button_custom(self, parent, text, command):
        """Membuat tombol flat dengan efek hover"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            relief=tk.FLAT,
            bg=self.colors["surface"],
            fg=self.colors["text"],
            activebackground=self.colors["surface_hover"],
            activeforeground=self.colors["text"],
            font=("Segoe UI", 9),
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=self.colors["surface_hover"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.colors["surface"]))
        return btn

    def buat_interface(self):
        # Toolbar Container
        self.toolbar = tk.Frame(self.window, bg=self.colors["toolbar_bg"], padx=8, pady=6)
        self.toolbar.pack(fill=tk.X)

        # Main editor frame
        editor_frame = tk.Frame(self.window, bg=self.colors["bg"])
        editor_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Text area dengan scrollbar
        self.text_area = scrolledtext.ScrolledText(
            editor_frame,
            wrap=tk.WORD if self.word_wrap else tk.NONE,
            undo=True,
            font=self.current_font,
            bg=self.colors["editor_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["accent"],
            selectbackground=self.colors["surface_hover"],
            selectforeground=self.colors["text"],
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=10
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)

        # Status bar Container
        self.status_bar = tk.Frame(self.window, bg=self.colors["status_bg"], padx=8, pady=4)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)

        # Status bar labels
        self.status_label = tk.Label(
            self.status_bar, 
            text="Ready", 
            anchor=tk.W,
            font=("Segoe UI", 9),
            bg=self.colors["status_bg"],
            fg=self.colors["text_muted"]
        )
        self.status_label.pack(side=tk.LEFT, padx=5)

        self.position_label = tk.Label(
            self.status_bar, 
            text="Line: 1, Column: 1", 
            anchor=tk.E,
            font=("Segoe UI", 9),
            bg=self.colors["status_bg"],
            fg=self.colors["text_muted"]
        )
        self.position_label.pack(side=tk.RIGHT, padx=5)

        self.file_info_label = tk.Label(
            self.status_bar, 
            text="Untitled", 
            anchor=tk.CENTER,
            font=("Segoe UI", 9, "bold"),
            bg=self.colors["status_bg"],
            fg=self.colors["accent"]
        )
        self.file_info_label.pack(side=tk.RIGHT, padx=20)

    def buat_toolbar_buttons(self):
        """Membuat tombol-tombol toolbar yang modern"""
        self.buat_button_custom(self.toolbar, "📄 New", self.new_file).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(self.toolbar, "📁 Open", self.open_file).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(self.toolbar, "💾 Save", self.save_file).pack(side=tk.LEFT, padx=3)

        # Separator 1
        sep1 = tk.Frame(self.toolbar, width=1, bg=self.colors["border"])
        sep1.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=4)

        self.buat_button_custom(self.toolbar, "↶ Undo", self.undo_action).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(self.toolbar, "↷ Redo", self.redo_action).pack(side=tk.LEFT, padx=3)

        # Separator 2
        sep2 = tk.Frame(self.toolbar, width=1, bg=self.colors["border"])
        sep2.pack(side=tk.LEFT, fill=tk.Y, padx=8, pady=4)

        self.buat_button_custom(self.toolbar, "🔍 Find", self.show_find_dialog).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(self.toolbar, "🔤 Font", self.change_font).pack(side=tk.LEFT, padx=3)

    def buat_menu_system(self):
        menubar = tk.Menu(
            self.window, 
            bg=self.colors["toolbar_bg"], 
            fg=self.colors["text"],
            activebackground=self.colors["accent"],
            activeforeground=self.colors["toolbar_bg"],
            bd=0
        )
        self.window.config(menu=menubar)

        # Helper untuk styling dropdown menu
        def create_menu_dropdown(parent):
            return tk.Menu(
                parent, 
                tearoff=0,
                bg=self.colors["toolbar_bg"],
                fg=self.colors["text"],
                activebackground=self.colors["accent"],
                activeforeground=self.colors["toolbar_bg"]
            )

        file_menu = create_menu_dropdown(menubar)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()

        self.recent_menu = create_menu_dropdown(file_menu)
        file_menu.add_cascade(label="Recent Files", menu=self.recent_menu)
        self.update_recent_menu()
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing, accelerator="Ctrl+Q")

        edit_menu = create_menu_dropdown(menubar)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo_action, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo_action, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut_text, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy_text, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste_text, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Select All", command=self.select_all, accelerator="Ctrl+A")
        edit_menu.add_command(label="Find...", command=self.show_find_dialog, accelerator="Ctrl+F")
        edit_menu.add_command(label="Replace...", command=self.show_replace_dialog, accelerator="Ctrl+H")

        view_menu = create_menu_dropdown(menubar)
        menubar.add_cascade(label="View", menu=view_menu)
        self.wrap_var = tk.BooleanVar(value=self.word_wrap)
        view_menu.add_checkbutton(label="Word Wrap", variable=self.wrap_var, command=self.toggle_word_wrap)
        self.line_numbers_var = tk.BooleanVar(value=self.show_line_numbers)
        view_menu.add_checkbutton(label="Show Line Numbers", variable=self.line_numbers_var, command=self.toggle_line_numbers)
        view_menu.add_separator()
        view_menu.add_command(label="Change Font...", command=self.change_font)

        tools_menu = create_menu_dropdown(menubar)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Word Count", command=self.show_word_count)
        tools_menu.add_command(label="Character Count", command=self.show_char_count)
        tools_menu.add_separator()
        tools_menu.add_command(label="Insert Date/Time", command=self.insert_datetime)

        help_menu = create_menu_dropdown(menubar)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def bind_events(self):
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.text_area.bind("<KeyRelease>", self.on_key_release)
        self.text_area.bind("<ButtonRelease-1>", self.on_cursor_move)

        self.window.bind("<Control-n>", lambda e: self.new_file())
        self.window.bind("<Control-o>", lambda e: self.open_file())
        self.window.bind("<Control-s>", lambda e: self.save_file())
        self.window.bind("<Control-S>", lambda e: self.save_as_file())
        self.window.bind("<Control-q>", lambda e: self.on_closing())
        self.window.bind("<Control-f>", lambda e: self.show_find_dialog())
        self.window.bind("<Control-h>", lambda e: self.show_replace_dialog())

    def on_key_release(self, event=None):
        if event and event.keysym in ("Left", "Right", "Up", "Down", "Prior", "Next", "Home", "End"):
            self.on_cursor_move()
        else:
            self.on_text_change()

    def on_text_change(self, event=None):
        if not self.is_modified:
            self.is_modified = True
            self.update_title()

        self.window.after(10, self.update_cursor_position)

    def on_cursor_move(self, event=None):
        self.window.after(10, self.update_cursor_position)

    def update_cursor_position(self):
        try:
            cursor_pos = self.text_area.index(tk.INSERT)
            line, column = cursor_pos.split('.')
            self.position_label.config(text=f"Line: {line}, Column: {int(column)+1}")
        except Exception:
            pass

    def update_title(self):
        title = "Advanced Text Editor - "
        if self.current_file:
            title += os.path.basename(self.current_file)
            self.file_info_label.config(text=os.path.basename(self.current_file))
        else:
            title += "Untitled"
            self.file_info_label.config(text="Untitled")

        if self.is_modified:
            title += " *"

        self.window.title(title)

    def update_status(self, message):
        self.status_label.config(text=message)
        self.window.after(3000, lambda: self.status_label.config(text="Ready"))

    def confirm_save(self):
        if not self.is_modified:
            return True

        response = messagebox.askyesnocancel(
            "Save Changes",
            "Do you want to save changes to the current document?"
        )

        if response:
            return self.save_file()
        elif response is False:
            return True
        else:
            return False

    def on_closing(self):
        if self.confirm_save():
            self.window.destroy()

    def new_file(self):
        if self.is_modified:
            if not self.confirm_save():
                return
        self.text_area.delete(1.0, tk.END)
        self.current_file = None
        self.is_modified = False
        self.update_title()
        self.update_status("New file created")

    def open_file(self):
        if self.is_modified:
            if not self.confirm_save():
                return
        file_types = [
            ("Text files", "*.txt"),
            ("Python files", "*.py"),
            ("JavaScript files", "*.js"),
            ("HTML files", "*.html"),
            ("CSS files", "*.css"),
            ("JSON files", "*.json"),
            ("All files", "*.*")
        ]
        filename = filedialog.askopenfilename(title="Open File", filetypes=file_types)
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(1.0, content)
                self.current_file = filename
                self.is_modified = False
                self.add_to_recent_files(filename)
                self.update_title()
                self.update_status(f"Opened: {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot open file: {str(e)}")

    def save_file(self):
        if self.current_file:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(self.current_file, 'w', encoding='utf-8') as file:
                    file.write(content)
                self.is_modified = False
                self.update_title()
                self.update_status(f"Saved: {os.path.basename(self.current_file)}")
                return True
            except Exception as e:
                messagebox.showerror("Error", f"Cannot save file: {str(e)}")
                return False
        else:
            return self.save_as_file()

    def save_as_file(self):
        file_types = [
            ("Text files", "*.txt"),
            ("Python files", "*.py"),
            ("JavaScript files", "*.js"),
            ("HTML files", "*.html"),
            ("CSS files", "*.css"),
            ("JSON files", "*.json"),
            ("All files", "*.*")
        ]
        filename = filedialog.asksaveasfilename(title="Save As", filetypes=file_types, defaultextension=".txt")
        if filename:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(content)
                self.current_file = filename
                self.is_modified = False
                self.add_to_recent_files(filename)
                self.update_title()
                self.update_status(f"Saved as: {os.path.basename(filename)}")
                return True
            except Exception as e:
                messagebox.showerror("Error", f"Cannot save file: {str(e)}")
                return False
        return False

    def add_to_recent_files(self, filename):
        if filename in self.recent_files:
            self.recent_files.remove(filename)
        self.recent_files.insert(0, filename)
        if len(self.recent_files) > self.max_recent_files:
            self.recent_files = self.recent_files[:self.max_recent_files]
        self.update_recent_menu()

    def update_recent_menu(self):
        self.recent_menu.delete(0, tk.END)
        if not self.recent_files:
            self.recent_menu.add_command(label="No recent files", state=tk.DISABLED)
        else:
            for i, filename in enumerate(self.recent_files):
                display_name = os.path.basename(filename)
                if len(display_name) > 30:
                    display_name = display_name[:27] + "..."
                self.recent_menu.add_command(
                    label=f"{i+1}. {display_name}",
                    command=lambda f=filename: self.open_recent_file(f)
                )
            self.recent_menu.add_separator()
            self.recent_menu.add_command(label="Clear Recent Files", command=self.clear_recent_files)

    def open_recent_file(self, filename):
        if not os.path.exists(filename):
            messagebox.showerror("Error", f"File not found: {filename}")
            self.recent_files.remove(filename)
            self.update_recent_menu()
            return
        if self.is_modified:
            if not self.confirm_save():
                return
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(1.0, content)
            self.current_file = filename
            self.is_modified = False
            self.add_to_recent_files(filename)
            self.update_title()
            self.update_status(f"Opened: {os.path.basename(filename)}")
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {str(e)}")

    def clear_recent_files(self):
        if messagebox.askyesno("Clear Recent Files", "Clear all recent files from the list?"):
            self.recent_files.clear()
            self.update_recent_menu()

    def undo_action(self):
        try:
            self.text_area.edit_undo()
            self.update_status("Undo performed")
        except tk.TclError:
            self.update_status("Nothing to undo")

    def redo_action(self):
        try:
            self.text_area.edit_redo()
            self.update_status("Redo performed")
        except tk.TclError:
            self.update_status("Nothing to redo")

    def cut_text(self):
        try:
            self.text_area.event_generate("<<Cut>>")
            self.update_status("Text cut to clipboard")
        except Exception:
            self.update_status("Cannot cut text")

    def copy_text(self):
        try:
            self.text_area.event_generate("<<Copy>>")
            self.update_status("Text copied to clipboard")
        except Exception:
            self.update_status("Cannot copy text")

    def paste_text(self):
        try:
            self.text_area.event_generate("<<Paste>>")
            self.update_status("Text pasted from clipboard")
        except Exception:
            self.update_status("Cannot paste text")

    def select_all(self):
        self.text_area.tag_add(tk.SEL, "1.0", tk.END)
        self.text_area.mark_set(tk.INSERT, "1.0")
        self.text_area.see(tk.INSERT)
        self.update_status("All text selected")

    def show_find_dialog(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Find")
        dialog.geometry("400x160")
        dialog.configure(bg=self.colors["toolbar_bg"])
        dialog.transient(self.window)
        dialog.grab_set()

        tk.Label(dialog, text="Find:", bg=self.colors["toolbar_bg"], fg=self.colors["text"]).pack(pady=5)
        self.find_entry = tk.Entry(dialog, width=40, bg=self.colors["surface"], fg=self.colors["text"], insertbackground=self.colors["text"])
        self.find_entry.pack(pady=5)
        self.find_entry.focus()

        options_frame = tk.Frame(dialog, bg=self.colors["toolbar_bg"])
        options_frame.pack(pady=5)
        self.case_sensitive_var = tk.BooleanVar()
        tk.Checkbutton(
            options_frame, text="Case sensitive", variable=self.case_sensitive_var,
            bg=self.colors["toolbar_bg"], fg=self.colors["text"], selectcolor=self.colors["surface"]
        ).pack(side=tk.LEFT, padx=5)

        buttons_frame = tk.Frame(dialog, bg=self.colors["toolbar_bg"])
        buttons_frame.pack(pady=10)
        self.buat_button_custom(buttons_frame, "Find Next", self.find_next).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(buttons_frame, "Find All", self.find_all).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(buttons_frame, "Close", dialog.destroy).pack(side=tk.LEFT, padx=3)

        self.find_entry.bind("<Return>", lambda e: self.find_next())

    def find_next(self):
        search_text = self.find_entry.get()
        if not search_text:
            return

        start_pos = self.text_area.index(tk.INSERT)
        case_sensitive = self.case_sensitive_var.get()

        pos = self.text_area.search(search_text, start_pos, tk.END, nocase=not case_sensitive)

        if pos:
            end_pos = f"{pos}+{len(search_text)}c"
            self.text_area.tag_remove(tk.SEL, "1.0", tk.END)
            self.text_area.tag_add(tk.SEL, pos, end_pos)
            self.text_area.mark_set(tk.INSERT, end_pos)
            self.text_area.see(pos)
            self.update_status(f"Found: {search_text}")
        else:
            pos = self.text_area.search(search_text, "1.0", start_pos, nocase=not case_sensitive)
            if pos:
                end_pos = f"{pos}+{len(search_text)}c"
                self.text_area.tag_remove(tk.SEL, "1.0", tk.END)
                self.text_area.tag_add(tk.SEL, pos, end_pos)
                self.text_area.mark_set(tk.INSERT, end_pos)
                self.text_area.see(pos)
                self.update_status(f"Found: {search_text} (wrapped)")
            else:
                messagebox.showinfo("Find", f"'{search_text}' not found")

    def find_all(self):
        search_text = self.find_entry.get()
        if not search_text:
            return

        self.text_area.tag_remove("found", "1.0", tk.END)
        start_pos = "1.0"
        count = 0
        while True:
            pos = self.text_area.search(search_text, start_pos, tk.END, nocase=not self.case_sensitive_var.get())
            if not pos:
                break
            end_pos = f"{pos}+{len(search_text)}c"
            self.text_area.tag_add("found", pos, end_pos)
            count += 1
            start_pos = end_pos

        self.text_area.tag_config("found", background=self.colors["accent"], foreground=self.colors["toolbar_bg"])
        if count > 0:
            self.update_status(f"Found {count} occurrences of '{search_text}'")
        else:
            messagebox.showinfo("Find All", f"'{search_text}' not found")

    def show_replace_dialog(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Replace")
        dialog.geometry("400x210")
        dialog.configure(bg=self.colors["toolbar_bg"])
        dialog.transient(self.window)
        dialog.grab_set()

        tk.Label(dialog, text="Find:", bg=self.colors["toolbar_bg"], fg=self.colors["text"]).pack(pady=3)
        self.replace_find_entry = tk.Entry(dialog, width=40, bg=self.colors["surface"], fg=self.colors["text"], insertbackground=self.colors["text"])
        self.replace_find_entry.pack(pady=3)

        tk.Label(dialog, text="Replace with:", bg=self.colors["toolbar_bg"], fg=self.colors["text"]).pack(pady=3)
        self.replace_with_entry = tk.Entry(dialog, width=40, bg=self.colors["surface"], fg=self.colors["text"], insertbackground=self.colors["text"])
        self.replace_with_entry.pack(pady=3)

        options_frame = tk.Frame(dialog, bg=self.colors["toolbar_bg"])
        options_frame.pack(pady=3)
        self.replace_case_var = tk.BooleanVar()
        tk.Checkbutton(
            options_frame, text="Case sensitive", variable=self.replace_case_var,
            bg=self.colors["toolbar_bg"], fg=self.colors["text"], selectcolor=self.colors["surface"]
        ).pack(side=tk.LEFT, padx=5)

        buttons_frame = tk.Frame(dialog, bg=self.colors["toolbar_bg"])
        buttons_frame.pack(pady=8)
        self.buat_button_custom(buttons_frame, "Replace", self.replace_current).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(buttons_frame, "Replace All", self.replace_all).pack(side=tk.LEFT, padx=3)
        self.buat_button_custom(buttons_frame, "Close", dialog.destroy).pack(side=tk.LEFT, padx=3)

    def replace_current(self):
        find_text = self.replace_find_entry.get()
        replace_text = self.replace_with_entry.get()
        if not find_text:
            return

        try:
            selected_text = self.text_area.get(tk.SEL_FIRST, tk.SEL_LAST)
            if (self.replace_case_var.get() and selected_text == find_text) or \
               (not self.replace_case_var.get() and selected_text.lower() == find_text.lower()):
                self.text_area.delete(tk.SEL_FIRST, tk.SEL_LAST)
                self.text_area.insert(tk.INSERT, replace_text)
                self.update_status(f"Replaced: {find_text} -> {replace_text}")
            else:
                messagebox.showinfo("Replace", "No matching text selected")
        except tk.TclError:
            messagebox.showinfo("Replace", "No text selected")

    def replace_all(self):
        find_text = self.replace_find_entry.get()
        replace_text = self.replace_with_entry.get()
        if not find_text:
            return

        content = self.text_area.get("1.0", tk.END)
        if self.replace_case_var.get():
            new_content = content.replace(find_text, replace_text)
            count = content.count(find_text)
        else:
            pattern = re.compile(re.escape(find_text), re.IGNORECASE)
            new_content = pattern.sub(replace_text, content)
            count = len(pattern.findall(content))

        if count > 0:
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", new_content)
            self.update_status(f"Replaced {count} occurrences")
            messagebox.showinfo("Replace All", f"Replaced {count} occurrences of '{find_text}'")
        else:
            messagebox.showinfo("Replace All", f"'{find_text}' not found")

    def toggle_word_wrap(self):
        self.word_wrap = self.wrap_var.get()
        self.text_area.config(wrap=tk.WORD if self.word_wrap else tk.NONE)
        self.update_status(f"Word wrap {'enabled' if self.word_wrap else 'disabled'}")

    def toggle_line_numbers(self):
        self.show_line_numbers = self.line_numbers_var.get()
        self.update_status(f"Line numbers {'enabled' if self.show_line_numbers else 'disabled'}")

    def change_font(self):
        dialog = tk.Toplevel(self.window)
        dialog.title("Change Font")
        dialog.geometry("300x200")
        dialog.configure(bg=self.colors["toolbar_bg"])
        dialog.transient(self.window)
        dialog.grab_set()

        tk.Label(dialog, text="Font Family:", bg=self.colors["toolbar_bg"], fg=self.colors["text"]).pack(pady=5)
        font_families = ["Consolas", "Courier New", "Arial", "Segoe UI", "Verdana"]
        font_var = tk.StringVar(value=self.current_font[0])
        font_combo = ttk.Combobox(dialog, textvariable=font_var, values=font_families)
        font_combo.pack(pady=5)

        tk.Label(dialog, text="Font Size:", bg=self.colors["toolbar_bg"], fg=self.colors["text"]).pack(pady=5)
        size_var = tk.IntVar(value=self.current_font[1])
        size_spinbox = tk.Spinbox(dialog, from_=8, to=72, textvariable=size_var, bg=self.colors["surface"], fg=self.colors["text"])
        size_spinbox.pack(pady=5)

        def apply_font():
            new_font = (font_var.get(), size_var.get())
            self.current_font = new_font
            self.text_area.config(font=new_font)
            self.update_status(f"Font changed to {new_font[0]} {new_font[1]}")
            dialog.destroy()

        buttons_frame = tk.Frame(dialog, bg=self.colors["toolbar_bg"])
        buttons_frame.pack(pady=15)
        self.buat_button_custom(buttons_frame, "Apply", apply_font).pack(side=tk.LEFT, padx=5)
        self.buat_button_custom(buttons_frame, "Cancel", dialog.destroy).pack(side=tk.LEFT, padx=5)

    def show_word_count(self):
        content = self.text_area.get("1.0", tk.END)
        words = len(content.split())
        lines = len(content.splitlines())
        messagebox.showinfo("Word Count", f"Words: {words}\nLines: {lines}")

    def show_char_count(self):
        content = self.text_area.get("1.0", tk.END)
        chars = len(content) - 1
        chars_no_spaces = len(content.replace(' ', '').replace('\n', '').replace('\t', ''))
        messagebox.showinfo("Character Count", f"Characters: {chars}\nCharacters (no spaces): {chars_no_spaces}")

    def insert_datetime(self):
        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.text_area.insert(tk.INSERT, current_datetime)
        self.update_status("Date/time inserted")

    def show_about(self):
        messagebox.showinfo(
            "About",
            "Advanced Text Editor v1.0\n\n"
            "Aplikasi Text Editor Berbasis Tkinter\n"
            "Pemrograman Platform Desktop - Modul 4"
        )

    def jalankan(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = AdvancedTextEditor()
    app.jalankan()