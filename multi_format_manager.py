import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import csv
import json
import xml.etree.ElementTree as ET
import os
from datetime import datetime


class MultiFormatManager:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Multi-Format File Manager")
        self.window.geometry("1000x700")
        self.window.configure(bg="lightgray")

        # Data storage
        self.current_file = None
        self.current_format = None
        self.data = None

        # Supported formats
        self.supported_formats = {
            '.csv': 'CSV',
            '.json': 'JSON',
            '.xml': 'XML',
            '.txt': 'Text'
        }

        self.buat_interface()

    # ============================================================
    # PRAKTIKUM 3.1 & 3.2 : Interface + Notebook
    # ============================================================
    def buat_interface(self):
        # Header
        header_frame = tk.Frame(self.window, bg="darkblue", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="MULTI-FORMAT FILE MANAGER",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="darkblue"
        ).pack(pady=15)

        # Toolbar
        toolbar = tk.Frame(self.window, bg="lightgray", relief=tk.RAISED, bd=1)
        toolbar.pack(fill=tk.X, padx=2, pady=2)

        tk.Button(
            toolbar, text="📁 Load File", command=self.load_file,
            bg="lightblue", font=("Arial", 10), width=12
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar, text="💾 Save File", command=self.save_file,
            bg="lightgreen", font=("Arial", 10), width=12
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar, text="🔄 Convert", command=self.show_convert_dialog,
            bg="lightyellow", font=("Arial", 10), width=12
        ).pack(side=tk.LEFT, padx=2, pady=2)

        tk.Button(
            toolbar, text="✓ Validate", command=self.validate_file,
            bg="lightcoral", font=("Arial", 10), width=12
        ).pack(side=tk.LEFT, padx=2, pady=2)

        self.file_info_label = tk.Label(
            toolbar, text="No file loaded",
            font=("Arial", 10), bg="lightgray"
        )
        self.file_info_label.pack(side=tk.RIGHT, padx=10)

        # Main content - Notebook
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Tab 1: Raw Data View
        self.raw_frame = tk.Frame(self.notebook)
        self.notebook.add(self.raw_frame, text="Raw Data")

        self.raw_text = tk.Text(self.raw_frame, font=("Courier", 10), wrap=tk.WORD)
        raw_scrollbar = tk.Scrollbar(self.raw_frame, orient=tk.VERTICAL,
                                     command=self.raw_text.yview)
        self.raw_text.configure(yscrollcommand=raw_scrollbar.set)
        self.raw_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        raw_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

        # Tab 2: Structured View
        self.structured_frame = tk.Frame(self.notebook)
        self.notebook.add(self.structured_frame, text="Structured View")

        self.tree = ttk.Treeview(self.structured_frame)
        tree_scrollbar_v = ttk.Scrollbar(self.structured_frame, orient=tk.VERTICAL,
                                         command=self.tree.yview)
        tree_scrollbar_h = ttk.Scrollbar(self.structured_frame, orient=tk.HORIZONTAL,
                                         command=self.tree.xview)
        self.tree.configure(yscrollcommand=tree_scrollbar_v.set,
                            xscrollcommand=tree_scrollbar_h.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        tree_scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        tree_scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X, padx=5)

        # Tab 3: Statistics
        self.stats_frame = tk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="Statistics")

        self.stats_text = tk.Text(self.stats_frame, font=("Courier", 11),
                                  wrap=tk.WORD, state=tk.DISABLED)
        stats_scrollbar = tk.Scrollbar(self.stats_frame, orient=tk.VERTICAL,
                                       command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        stats_scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)

    # ============================================================
    # PRAKTIKUM 3.3 : Load File & Deteksi Format
    # ============================================================
    def load_file(self):
        file_types = [
            ("CSV files", "*.csv"),
            ("JSON files", "*.json"),
            ("XML files", "*.xml"),
            ("Text files", "*.txt"),
            ("All files", "*.*")
        ]
        filename = filedialog.askopenfilename(
            title="Select file to load", filetypes=file_types)
        if not filename:
            return
        try:
            self.current_file = filename
            self.detect_format(filename)
            self.load_file_content(filename)
            self.update_file_info()
            messagebox.showinfo("Success",
                                f"File loaded: {os.path.basename(filename)}")
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load file: {str(e)}")

    def detect_format(self, filename):
        _, ext = os.path.splitext(filename.lower())
        self.current_format = self.supported_formats.get(ext, 'Unknown')

    def load_file_content(self, filename):
        if self.current_format == 'CSV':
            self.load_csv_file(filename)
        elif self.current_format == 'JSON':
            self.load_json_file(filename)
        elif self.current_format == 'XML':
            self.load_xml_file(filename)
        else:
            self.load_text_file(filename)

        # Refresh seluruh view
        self.update_raw_view()
        self.update_structured_view()
        self.update_statistics()

    def load_csv_file(self, filename):
        self.data = {'type': 'csv', 'headers': [], 'rows': [], 'raw_content': ''}
        with open(filename, 'r', encoding='utf-8') as file:
            self.data['raw_content'] = file.read()
            file.seek(0)
            csv_reader = csv.reader(file)
            try:
                self.data['headers'] = next(csv_reader)
            except StopIteration:
                self.data['headers'] = []
            for row in csv_reader:
                self.data['rows'].append(row)

    def load_json_file(self, filename):
        with open(filename, 'r', encoding='utf-8') as file:
            raw_content = file.read()
        self.data = {
            'type': 'json',
            'content': json.loads(raw_content),
            'raw_content': raw_content
        }

    def load_xml_file(self, filename):
        with open(filename, 'r', encoding='utf-8') as file:
            raw_content = file.read()
        tree = ET.parse(filename)
        self.data = {
            'type': 'xml',
            'tree': tree,
            'root': tree.getroot(),
            'raw_content': raw_content
        }

    def load_text_file(self, filename):
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()
        self.data = {'type': 'text', 'content': content, 'raw_content': content}

    def update_file_info(self):
        if self.current_file:
            filename = os.path.basename(self.current_file)
            self.file_info_label.config(text=f"{filename} ({self.current_format})")
        else:
            self.file_info_label.config(text="No file loaded")

    # ============================================================
    # PRAKTIKUM 3.4 : Update Views
    # ============================================================
    def update_raw_view(self):
        if self.data:
            self.raw_text.delete(1.0, tk.END)
            self.raw_text.insert(1.0, self.data['raw_content'])

    def update_structured_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        if not self.data:
            return
        if self.data['type'] == 'csv':
            self.update_csv_tree_view()
        elif self.data['type'] == 'json':
            self.update_json_tree_view()
        elif self.data['type'] == 'xml':
            self.update_xml_tree_view()
        else:
            self.update_text_tree_view()

    def update_csv_tree_view(self):
        if self.data['headers']:
            self.tree["columns"] = self.data['headers']
            self.tree["show"] = "headings"
            for header in self.data['headers']:
                self.tree.heading(header, text=header)
                self.tree.column(header, width=100)
            for row in self.data['rows']:
                padded = row + [''] * (len(self.data['headers']) - len(row))
                self.tree.insert("", tk.END,
                                 values=padded[:len(self.data['headers'])])
        else:
            self.tree["columns"] = ("Data",)
            self.tree["show"] = "headings"
            self.tree.heading("Data", text="Data")
            for row in self.data['rows']:
                self.tree.insert("", tk.END, values=(str(row),))

    def update_json_tree_view(self):
        self.tree["show"] = "tree"
        self.tree["columns"] = ("Value",)
        self.tree.heading("#0", text="Key")
        self.tree.heading("Value", text="Value")

        def add_json_node(parent, key, value):
            if isinstance(value, dict):
                node = self.tree.insert(parent, tk.END, text=key,
                                        values=("Object",))
                for k, v in value.items():
                    add_json_node(node, k, v)
            elif isinstance(value, list):
                node = self.tree.insert(parent, tk.END, text=key,
                                        values=(f"Array ({len(value)} items)",))
                for i, item in enumerate(value):
                    add_json_node(node, f"[{i}]", item)
            else:
                self.tree.insert(parent, tk.END, text=key, values=(str(value),))

        if isinstance(self.data['content'], dict):
            for key, value in self.data['content'].items():
                add_json_node("", key, value)
        elif isinstance(self.data['content'], list):
            for i, item in enumerate(self.data['content']):
                add_json_node("", f"[{i}]", item)
        else:
            self.tree.insert("", tk.END, text="Root",
                             values=(str(self.data['content']),))

    def update_xml_tree_view(self):
        self.tree["show"] = "tree"
        self.tree["columns"] = ("Attributes", "Text")
        self.tree.heading("#0", text="Element")
        self.tree.heading("Attributes", text="Attributes")
        self.tree.heading("Text", text="Text Content")

        def add_xml_node(parent, element):
            attrs = ", ".join([f"{k}={v}" for k, v in element.attrib.items()]) \
                if element.attrib else ""
            text_content = (element.text or "").strip()
            node = self.tree.insert(parent, tk.END, text=element.tag,
                                    values=(attrs, text_content))
            for child in element:
                add_xml_node(node, child)

        add_xml_node("", self.data['root'])

    def update_text_tree_view(self):
        self.tree["show"] = "tree"
        self.tree["columns"] = ("Content",)
        self.tree.heading("#0", text="Line")
        self.tree.heading("Content", text="Content")
        lines = self.data['content'].split('\n')
        for i, line in enumerate(lines, 1):
            self.tree.insert("", tk.END, text=f"Line {i}", values=(line,))

    # ============================================================
    # PRAKTIKUM 3.5 : Statistics
    # ============================================================
    def update_statistics(self):
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        if not self.data:
            self.stats_text.insert(1.0, "No data loaded")
        else:
            self.stats_text.insert(1.0, self.generate_statistics())
        self.stats_text.config(state=tk.DISABLED)

    def generate_statistics(self):
        if self.data['type'] == 'csv':
            return self.generate_csv_statistics()
        elif self.data['type'] == 'json':
            return self.generate_json_statistics()
        elif self.data['type'] == 'xml':
            return self.generate_xml_statistics()
        else:
            return self.generate_text_statistics()

    def generate_csv_statistics(self):
        stats = (f"CSV FILE STATISTICS\n{'='*50}\n\n"
                 f"File: {os.path.basename(self.current_file) if self.current_file else 'Unknown'}\n"
                 f"Format: CSV (Comma Separated Values)\n\n"
                 f"STRUCTURE:\n"
                 f"- Headers: {len(self.data['headers'])}\n"
                 f"- Data Rows: {len(self.data['rows'])}\n\nHEADERS:\n")
        for i, header in enumerate(self.data['headers'], 1):
            stats += f"{i:2d}. {header}\n"

        if self.data['rows']:
            stats += "\nDATA ANALYSIS:\n"
            for i, header in enumerate(self.data['headers']):
                column_data = [row[i].strip() for row in self.data['rows']
                               if i < len(row) and row[i].strip()]
                stats += f"\nColumn '{header}':\n"
                stats += f"  - Non-empty values: {len(column_data)}\n"
                stats += f"  - Empty values: {len(self.data['rows']) - len(column_data)}\n"
                numeric_values = []
                for value in column_data:
                    try:
                        numeric_values.append(float(value))
                    except ValueError:
                        pass
                if numeric_values:
                    stats += f"  - Numeric values: {len(numeric_values)}\n"
                    stats += f"  - Min: {min(numeric_values)}\n"
                    stats += f"  - Max: {max(numeric_values)}\n"
                    stats += f"  - Average: {sum(numeric_values)/len(numeric_values):.2f}\n"
                elif column_data:
                    unique_values = set(column_data)
                    stats += f"  - Unique values: {len(unique_values)}\n"
                    if len(unique_values) <= 10:
                        stats += f"  - Values: {', '.join(sorted(unique_values))}\n"
        return stats

    def generate_json_statistics(self):
        stats = (f"JSON FILE STATISTICS\n{'='*50}\n\n"
                 f"File: {os.path.basename(self.current_file) if self.current_file else 'Unknown'}\n"
                 f"Format: JSON (JavaScript Object Notation)\n\n")

        def analyze_json_structure(obj, path="root", depth=0):
            result = ""
            indent = "  " * depth
            if isinstance(obj, dict):
                result += f"{indent}{path}: Object ({len(obj)} keys)\n"
                for key, value in obj.items():
                    result += analyze_json_structure(value, key, depth + 1)
            elif isinstance(obj, list):
                result += f"{indent}{path}: Array ({len(obj)} items)\n"
                for i, item in enumerate(obj[:3]):
                    result += analyze_json_structure(item, f"[{i}]", depth + 1)
                if len(obj) > 3:
                    result += f"{indent}  ... and {len(obj) - 3} more items\n"
            else:
                value_type = type(obj).__name__
                value_str = str(obj)
                if len(value_str) > 50:
                    value_str = value_str[:47] + "..."
                result += f"{indent}{path}: {value_type} = {value_str}\n"
            return result

        stats += "STRUCTURE:\n" + analyze_json_structure(self.data['content'])

        def count_types(obj, counts=None):
            if counts is None:
                counts = {}
            obj_type = type(obj).__name__
            counts[obj_type] = counts.get(obj_type, 0) + 1
            if isinstance(obj, dict):
                for value in obj.values():
                    count_types(value, counts)
            elif isinstance(obj, list):
                for item in obj:
                    count_types(item, counts)
            return counts

        stats += "\nTYPE DISTRIBUTION:\n"
        for obj_type, count in sorted(count_types(self.data['content']).items()):
            stats += f"- {obj_type}: {count}\n"
        return stats

    def generate_xml_statistics(self):
        stats = (f"XML FILE STATISTICS\n{'='*50}\n\n"
                 f"File: {os.path.basename(self.current_file) if self.current_file else 'Unknown'}\n"
                 f"Format: XML (eXtensible Markup Language)\n\n"
                 f"ROOT ELEMENT: {self.data['root'].tag}\n\n")
        element_counts, attribute_counts = {}, {}
        total_elements = 0
        elements_with_text = 0

        def analyze_element(element):
            nonlocal total_elements, elements_with_text
            total_elements += 1
            element_counts[element.tag] = element_counts.get(element.tag, 0) + 1
            if element.attrib:
                for attr in element.attrib:
                    attribute_counts[attr] = attribute_counts.get(attr, 0) + 1
            if element.text and element.text.strip():
                elements_with_text += 1
            for child in element:
                analyze_element(child)

        analyze_element(self.data['root'])
        stats += "STRUCTURE ANALYSIS:\n"
        stats += f"- Total elements: {total_elements}\n"
        stats += f"- Elements with text: {elements_with_text}\n"
        stats += f"- Unique element types: {len(element_counts)}\n"
        stats += f"- Unique attributes: {len(attribute_counts)}\n"
        stats += "\nELEMENT DISTRIBUTION:\n"
        for el, cnt in sorted(element_counts.items(), key=lambda x: x[1], reverse=True):
            stats += f"- {el}: {cnt}\n"
        if attribute_counts:
            stats += "\nATTRIBUTE DISTRIBUTION:\n"
            for at, cnt in sorted(attribute_counts.items(), key=lambda x: x[1], reverse=True):
                stats += f"- {at}: {cnt}\n"
        return stats

    def generate_text_statistics(self):
        content = self.data['content']
        stats = (f"TEXT FILE STATISTICS\n{'='*50}\n\n"
                 f"File: {os.path.basename(self.current_file) if self.current_file else 'Unknown'}\n"
                 f"Format: Plain Text\n\n"
                 f"BASIC COUNTS:\n"
                 f"- Characters: {len(content)}\n"
                 f"- Characters (no spaces): {len(content.replace(' ', '').replace(chr(10), '').replace(chr(9), ''))}\n"
                 f"- Words: {len(content.split())}\n"
                 f"- Lines: {content.count(chr(10)) + 1}\n"
                 f"- Paragraphs: {len([p for p in content.split(chr(10)*2) if p.strip()])}\n\n"
                 f"CHARACTER ANALYSIS:\n"
                 f"- Spaces: {content.count(' ')}\n"
                 f"- Tabs: {content.count(chr(9))}\n"
                 f"- Newlines: {content.count(chr(10))}\n"
                 f"- Digits: {sum(1 for c in content if c.isdigit())}\n"
                 f"- Letters: {sum(1 for c in content if c.isalpha())}\n"
                 f"- Uppercase: {sum(1 for c in content if c.isupper())}\n"
                 f"- Lowercase: {sum(1 for c in content if c.islower())}\n\n")
        words = content.lower().split()
        word_freq = {}
        for word in words:
            clean = ''.join(c for c in word if c.isalnum())
            if clean:
                word_freq[clean] = word_freq.get(clean, 0) + 1
        if word_freq:
            stats += "MOST FREQUENT WORDS:\n"
            for word, count in sorted(word_freq.items(), key=lambda x: x[1],
                                      reverse=True)[:10]:
                stats += f"- {word}: {count}\n"
        return stats

    # ============================================================
    # PRAKTIKUM 3.6 : Validation
    # ============================================================
    def validate_file(self):
        if not self.data:
            messagebox.showwarning("Warning", "No file loaded!")
            return
        try:
            result = self.perform_validation()
            messagebox.showinfo("Validation Result", result)
        except Exception as e:
            messagebox.showerror("Validation Error", f"Validation failed: {str(e)}")

    def perform_validation(self):
        if self.data['type'] == 'csv':
            return self.validate_csv()
        elif self.data['type'] == 'json':
            return self.validate_json()
        elif self.data['type'] == 'xml':
            return self.validate_xml()
        return self.validate_text()

    def validate_csv(self):
        issues = []
        if self.data['headers']:
            expected = len(self.data['headers'])
            for i, row in enumerate(self.data['rows'], 2):
                if len(row) != expected:
                    issues.append(f"Row {i}: Expected {expected} columns, found {len(row)}")
        empty_cells = sum(1 for row in self.data['rows'] for cell in row
                          if not cell.strip())
        result = ("CSV Validation Results:\n\n"
                  f"✓ File structure: Valid CSV format\n"
                  f"✓ Headers: {len(self.data['headers'])} columns\n"
                  f"✓ Data rows: {len(self.data['rows'])}\n")
        if issues:
            result += "\n⚠ Issues found:\n"
            for issue in issues[:10]:
                result += f"  - {issue}\n"
            if len(issues) > 10:
                result += f"  ... and {len(issues) - 10} more issues\n"
        else:
            result += "✓ Column consistency: All rows have correct columns\n"
        result += (f"⚠ Empty cells: {empty_cells} found\n" if empty_cells
                   else "✓ Data completeness: No empty cells\n")
        return result

    def validate_json(self):
        result = "JSON Validation Results:\n\n✓ Syntax: Valid JSON format\n"
        content = self.data['content']
        if isinstance(content, dict):
            result += f"✓ Root type: Object with {len(content)} keys\n"
        elif isinstance(content, list):
            result += f"✓ Root type: Array with {len(content)} items\n"
        else:
            result += f"✓ Root type: {type(content).__name__}\n"

        def check_json_issues(obj, path=""):
            issues = []
            if isinstance(obj, dict):
                if "" in obj:
                    issues.append(f"Empty key found at {path}")
                for key, value in obj.items():
                    if value is None:
                        issues.append(f"Null value at {path}.{key}")
                    else:
                        issues.extend(check_json_issues(
                            value, f"{path}.{key}" if path else key))
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    issues.extend(check_json_issues(
                        item, f"{path}[{i}]" if path else f"[{i}]"))
            return issues

        issues = check_json_issues(content)
        if issues:
            result += "\n⚠ Potential issues:\n"
            for issue in issues[:10]:
                result += f"  - {issue}\n"
            if len(issues) > 10:
                result += f"  ... and {len(issues) - 10} more issues\n"
        else:
            result += "✓ Structure: No issues detected\n"
        return result

    def validate_xml(self):
        result = ("XML Validation Results:\n\n"
                  "✓ Syntax: Well-formed XML\n"
                  f"✓ Root element: {self.data['root'].tag}\n")
        total, empty, with_attrs = 0, 0, 0

        def check_element(element):
            nonlocal total, empty, with_attrs
            total += 1
            if (not element.text or not element.text.strip()) and len(element) == 0:
                empty += 1
            if element.attrib:
                with_attrs += 1
            for child in element:
                check_element(child)

        check_element(self.data['root'])
        result += (f"✓ Total elements: {total}\n"
                   f"✓ Elements with attributes: {with_attrs}\n")
        result += (f"⚠ Empty elements: {empty} found\n" if empty
                   else "✓ Content: All elements have content or children\n")
        return result

    def validate_text(self):
        content = self.data['content']
        result = ("Text File Validation Results:\n\n"
                  "✓ File readable as text\n"
                  f"✓ Character count: {len(content)}\n"
                  f"✓ Line count: {content.count(chr(10)) + 1}\n")
        try:
            content.encode('utf-8')
            result += "✓ Encoding: UTF-8 compatible\n"
        except UnicodeEncodeError:
            result += "⚠ Encoding: Contains non-UTF-8 characters\n"
        long_lines = [i + 1 for i, line in enumerate(content.split(chr(10)))
                      if len(line) > 200]
        result += (f"⚠ Long lines: {len(long_lines)} lines exceed 200 characters\n"
                   if long_lines else "✓ Line length: All lines under 200 characters\n")
        return result

    # ============================================================
    # PRAKTIKUM 3.6 : Conversion
    # ============================================================
    def show_convert_dialog(self):
        if not self.data:
            messagebox.showwarning("Warning", "No file loaded!")
            return
        dialog = tk.Toplevel(self.window)
        dialog.title("Convert File Format")
        dialog.geometry("400x300")
        dialog.transient(self.window)
        dialog.grab_set()

        tk.Label(dialog, text=f"Convert from {self.current_format}",
                 font=("Arial", 14, "bold")).pack(pady=10)
        tk.Label(dialog, text="Select target format:",
                 font=("Arial", 12)).pack(pady=5)

        format_var = tk.StringVar(value="JSON")
        for fmt in ["CSV", "JSON", "XML", "Text"]:
            if fmt != self.current_format:
                tk.Radiobutton(dialog, text=fmt, variable=format_var,
                               value=fmt, font=("Arial", 11)).pack(
                    anchor="w", padx=50)

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Convert", bg="green", fg="white", width=10,
                  command=lambda: self.perform_conversion(format_var.get(), dialog)
                  ).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", bg="red", fg="white", width=10,
                  command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    def perform_conversion(self, target_format, dialog):
        try:
            if target_format == "CSV":
                data, ext = self.convert_to_csv(), ".csv"
            elif target_format == "JSON":
                data, ext = self.convert_to_json(), ".json"
            elif target_format == "XML":
                data, ext = self.convert_to_xml(), ".xml"
            else:
                data, ext = self.convert_to_text(), ".txt"

            filename = filedialog.asksaveasfilename(
                title=f"Save as {target_format}", defaultextension=ext,
                filetypes=[(f"{target_format} files", f"*{ext}"),
                           ("All files", "*.*")])
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(data)
                dialog.destroy()
                messagebox.showinfo("Success",
                                    f"File converted and saved as {target_format}")
        except Exception as e:
            messagebox.showerror("Conversion Error", f"Cannot convert file: {str(e)}")

    @staticmethod
    def _safe_xml_tag(name):
        tag = ''.join(c if (c.isalnum() or c in '_-') else '_' for c in str(name))
        if not tag or tag[0].isdigit():
            tag = "col_" + tag
        return tag

    def convert_to_csv(self):
        if self.data['type'] == 'csv':
            return self.data['raw_content']
        if self.data['type'] == 'json':
            content = self.data['content']
            if isinstance(content, list) and content and \
                    isinstance(content[0], dict):
                import io
                output = io.StringIO()
                all_keys = set()
                for item in content:
                    if isinstance(item, dict):
                        all_keys.update(item.keys())
                fieldnames = sorted(all_keys)
                writer = csv.DictWriter(output, fieldnames=fieldnames)
                writer.writeheader()
                for item in content:
                    if isinstance(item, dict):
                        writer.writerow(item)
                return output.getvalue()
            # fallback flatten
            lines = ["Key,Value"]
            def flatten(obj, prefix=""):
                if isinstance(obj, dict):
                    for k, v in obj.items():
                        new_key = f"{prefix}.{k}" if prefix else k
                        if isinstance(v, (dict, list)):
                            flatten(v, new_key)
                        else:
                            lines.append(f'"{new_key}","{v}"')
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        new_key = f"{prefix}[{i}]" if prefix else f"[{i}]"
                        if isinstance(item, (dict, list)):
                            flatten(item, new_key)
                        else:
                            lines.append(f'"{new_key}","{item}"')
            flatten(content)
            return "\n".join(lines)
        return "Data,Value\n\"{}\",\"{}\"".format(
            self.current_format, self.data.get('raw_content', '')[:100])

    def convert_to_json(self):
        if self.data['type'] == 'json':
            return self.data['raw_content']
        if self.data['type'] == 'csv':
            result = []
            for row in self.data['rows']:
                result.append({h: (row[i] if i < len(row) else "")
                               for i, h in enumerate(self.data['headers'])})
            return json.dumps(result, indent=2, ensure_ascii=False)
        return json.dumps({
            "format": self.current_format,
            "content": self.data.get('raw_content', ''),
            "converted_at": datetime.now().isoformat()
        }, indent=2)

    def convert_to_xml(self):
        if self.data['type'] == 'xml':
            return self.data['raw_content']
        if self.data['type'] == 'csv':
            lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<data>']
            for row in self.data['rows']:
                lines.append('  <row>')
                for j, header in enumerate(self.data['headers']):
                    tag = self._safe_xml_tag(header)
                    value = row[j] if j < len(row) else ""
                    lines.append(f'    <{tag}>{value}</{tag}>')
                lines.append('  </row>')
            lines.append('</data>')
            return "\n".join(lines)
        if self.data['type'] == 'json':
            def json_to_xml(obj, tag="item"):
                if isinstance(obj, dict):
                    xml = f"<{tag}>\n"
                    for k, v in obj.items():
                        xml += json_to_xml(v, self._safe_xml_tag(k))
                    return xml + f"</{tag}>\n"
                if isinstance(obj, list):
                    xml = f"<{tag}>\n"
                    for i, item in enumerate(obj):
                        xml += json_to_xml(item, f"item_{i}")
                    return xml + f"</{tag}>\n"
                return f"<{tag}>{obj}</{tag}>\n"
            return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                    + json_to_xml(self.data['content'], "root"))
        return ('<?xml version="1.0" encoding="UTF-8"?>\n<data>\n'
                f'  <format>{self.current_format}</format>\n'
                f'  <content>{self.data.get("raw_content", "")}</content>\n'
                '</data>')

    def convert_to_text(self):
        return self.data.get('raw_content', '')

    # ============================================================
    # SAVE
    # ============================================================
    def save_file(self):
        if not self.data:
            messagebox.showwarning("Warning", "No file loaded!")
            return
        current_content = self.raw_text.get(1.0, tk.END).rstrip('\n')
        if self.current_file:
            try:
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(current_content)
                messagebox.showinfo("Success",
                                    f"File saved: {os.path.basename(self.current_file)}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot save file: {str(e)}")
        else:
            self.save_as_file(current_content)

    def save_as_file(self, content=None):
        if content is None:
            if not self.data:
                messagebox.showwarning("Warning", "No file loaded!")
                return
            content = self.raw_text.get(1.0, tk.END).rstrip('\n')
        mapping = {
            'CSV':  ("CSV files", ".csv"),
            'JSON': ("JSON files", ".json"),
            'XML':  ("XML files", ".xml"),
            'Text': ("Text files", ".txt"),
        }
        desc, ext = mapping.get(self.current_format, ("Text files", ".txt"))
        filename = filedialog.asksaveasfilename(
            title="Save File As",
            filetypes=[(desc, f"*{ext}"), ("All files", "*.*")],
            defaultextension=ext)
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.current_file = filename
                self.update_file_info()
                messagebox.showinfo("Success",
                                    f"File saved as: {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Error", f"Cannot save file: {str(e)}")

    def jalankan(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = MultiFormatManager()
    app.jalankan()