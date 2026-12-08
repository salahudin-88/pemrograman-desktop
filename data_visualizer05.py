import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np
import pandas as pd
import time
from datetime import datetime, timedelta
from pathlib import Path

class DataVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title(
            "Data Visualizer - Professional Data Visualization Tool"
        )
        self.root.geometry("1200x800")
        self.root.configure(bg="white")

        self.current_data = None
        self.annotations = []
        self.realtime_data = []
        self.max_points = 50
        self._realtime_timestamp = 0
        self._realtime_after_id = None
        self.use_subplot = tk.BooleanVar(value=False)

        self.setup_ui()
        self.setup_plot()
        self.setup_controls()
        self.setup_data_controls()
        self.setup_export_controls()
        self.setup_interactive_features()
        self.setup_theme_controls()
        self.setup_status_bar()

        self.create_menu_bar()
        self.setup_keyboard_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.update_plot()
        self.update_status("Ready - Load data or use function generator")

    def setup_status_bar(self):
        self.status_bar = tk.Frame(self.root, bg="gray", height=30)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.status_label = tk.Label(
            self.status_bar,
            text="Ready",
            bg="gray",
            fg="white",
            font=("Arial", 10),
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)

        self.perf_label = tk.Label(
            self.status_bar,
            text="",
            bg="gray",
            fg="white",
            font=("Arial", 10),
        )
        self.perf_label.pack(side=tk.RIGHT, padx=10, pady=5)

    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def update_performance_info(self, start_time):
        duration = (time.perf_counter() - start_time) * 1000
        self.perf_label.config(text=f"Render time: {duration:.1f}ms")

    def safe_execute(self, func, error_message="An error occurred"):
        try:
            return func()
        except Exception as error:
            error_details = (
                f"{error_message}\n\nTechnical details:\n{error}"
            )
            messagebox.showerror(
                "Error", error_details, parent=self.root
            )
            self.update_status(f"Error: {error_message}")
            return None

    def validate_data_requirements(self, min_numeric_cols=1):
        if self.current_data is None:
            messagebox.showwarning(
                "Data Required",
                "Please load or generate data first!",
                parent=self.root,
            )
            return False

        numeric_columns = self.current_data.select_dtypes(
            include=[np.number]
        ).columns
        if len(numeric_columns) < min_numeric_cols:
            messagebox.showwarning(
                "Insufficient Data",
                f"At least {min_numeric_cols} numeric column(s) required!",
                parent=self.root,
            )
            return False

        return True

    def setup_ui(self):
        # Frame utama
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame kontrol yang dapat di-scroll
        control_container = tk.Frame(main_frame, bg="lightblue", width=250)
        control_container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        control_container.pack_propagate(False)

        control_canvas = tk.Canvas(
            control_container, bg="lightblue", highlightthickness=0
        )
        control_scrollbar = ttk.Scrollbar(
            control_container, orient=tk.VERTICAL, command=control_canvas.yview
        )
        control_canvas.configure(yscrollcommand=control_scrollbar.set)
        control_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        control_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.control_frame = tk.Frame(control_canvas, bg="lightblue")
        control_window = control_canvas.create_window(
            (0, 0), window=self.control_frame, anchor="nw"
        )
        self.control_frame.bind(
            "<Configure>",
            lambda event: control_canvas.configure(
                scrollregion=control_canvas.bbox("all")
            ),
        )
        control_canvas.bind(
            "<Configure>",
            lambda event: control_canvas.itemconfigure(
                control_window, width=event.width
            ),
        )

        # Frame untuk plot (kanan)
        self.plot_frame = tk.Frame(main_frame, bg="white")
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Judul di control frame
        title_label = tk.Label(
            self.control_frame,
            text="KONTROL VISUALISASI",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        title_label.pack(pady=20)

    def setup_plot(self):
        # Membuat Figure matplotlib
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.axes = [self.ax]

        # Embed plot ke dalam Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Toolbar navigasi
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()

    def _prepare_axes(self, count=1):
        self._reset_annotations_before_redraw()
        count = max(1, count)
        if len(self.axes) == count:
            for axis in self.axes:
                axis.clear()
        else:
            self.fig.clear()
            if count == 1:
                self.axes = [self.fig.add_subplot(111)]
            else:
                rows = (count + 1) // 2
                axes = self.fig.subplots(rows, 2, squeeze=False).flatten()
                self.axes = list(axes[:count])
                for unused_axis in axes[count:]:
                    self.fig.delaxes(unused_axis)

        self.ax = self.axes[0]

    def setup_interactive_features(self):
        self.interactive_mode = tk.BooleanVar(value=False)
        self.click_cid = None

        interactive_check = tk.Checkbutton(
            self.control_frame,
            text="Mode Interaktif (Click to Annotate)",
            variable=self.interactive_mode,
            command=self.toggle_interactive,
            font=("Arial", 10),
            bg="lightblue",
            wraplength=200,
        )
        interactive_check.pack(pady=10)

        clear_btn = tk.Button(
            self.control_frame,
            text="Clear Annotations",
            font=("Arial", 10),
            command=self.clear_annotations,
            bg="gray",
            fg="white",
            width=20,
        )
        clear_btn.pack(pady=5)

    def toggle_interactive(self):
        if self.interactive_mode.get():
            if self.click_cid is None:
                self.click_cid = self.canvas.mpl_connect(
                    "button_press_event", self.on_plot_click
                )
            return

        if self.click_cid is not None:
            self.canvas.mpl_disconnect(self.click_cid)
            self.click_cid = None

    def on_plot_click(self, event):
        if (
            not self.interactive_mode.get()
            or event.inaxes not in self.axes
        ):
            return
        if event.xdata is None or event.ydata is None:
            return

        annotation = event.inaxes.annotate(
            f"({event.xdata:.2f}, {event.ydata:.2f})",
            xy=(event.xdata, event.ydata),
            xytext=(10, 10),
            textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
            arrowprops=dict(
                arrowstyle="->", connectionstyle="arc3,rad=0"
            ),
        )
        self.annotations.append(annotation)
        self.canvas.draw()

    def clear_annotations(self):
        for annotation in self.annotations:
            if annotation.axes is not None:
                annotation.remove()

        self.annotations.clear()
        self.canvas.draw()

    def _reset_annotations_before_redraw(self):
        if hasattr(self, "annotations"):
            self.annotations.clear()

    def setup_theme_controls(self):
        theme_label = tk.Label(
            self.control_frame,
            text="TEMA & STYLE",
            font=("Arial", 14, "bold"),
            bg="lightblue",
        )
        theme_label.pack(pady=(20, 10))

        style_label = tk.Label(
            self.control_frame,
            text="Plot Style:",
            font=("Arial", 10),
            bg="lightblue",
        )
        style_label.pack(pady=(5, 2))

        self.plot_style = tk.StringVar(value="default")
        style_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.plot_style,
            values=["default", "ggplot", "seaborn", "classic", "dark_background"],
            state="readonly",
            width=18,
        )
        style_combo.pack(pady=5)
        style_combo.bind("<<ComboboxSelected>>", self.on_style_change)

        color_scheme_label = tk.Label(
            self.control_frame,
            text="Color Scheme:",
            font=("Arial", 10),
            bg="lightblue",
        )
        color_scheme_label.pack(pady=(10, 2))

        self.color_scheme = tk.StringVar(value="default")
        color_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.color_scheme,
            values=["default", "viridis", "plasma", "inferno", "cool", "warm"],
            state="readonly",
            width=18,
        )
        color_combo.pack(pady=5)
        color_combo.bind(
            "<<ComboboxSelected>>", self.on_color_scheme_change
        )

        self.show_grid = tk.BooleanVar(value=True)
        grid_check = tk.Checkbutton(
            self.control_frame,
            text="Show Grid",
            variable=self.show_grid,
            command=self.update_grid,
            font=("Arial", 10),
            bg="lightblue",
        )
        grid_check.pack(pady=5)

    def _redraw_current_plot(self):
        if self.realtime_active.get():
            self.update_realtime_plot()
        elif self.current_data is not None:
            self.plot_data_advanced()
        else:
            self.update_plot()

    def _apply_plot_style(self):
        selected_style = self.plot_style.get()
        if selected_style == "seaborn":
            seaborn_style = (
                "seaborn-v0_8"
                if "seaborn-v0_8" in plt.style.available
                else "seaborn"
            )
        else:
            seaborn_style = selected_style

        try:
            plt.style.use(seaborn_style)
        except OSError as error:
            self.plot_style.set("default")
            plt.style.use("default")
            messagebox.showerror(
                "Error",
                f"Style '{selected_style}' tidak tersedia:\n{error}",
                parent=self.root,
            )
            return False
        return True

    def on_color_scheme_change(self, event=None):
        self._redraw_current_plot()

    def update_grid(self):
        if hasattr(self, "ax"):
            for axis in self.axes:
                self._apply_grid(axis)
            self.canvas.draw()

    def _apply_grid(self, axis=None):
        if axis is None:
            axis = self.ax
        if self.show_grid.get():
            axis.grid(True, alpha=0.3)
        else:
            axis.grid(False)

    def get_colors(self, n_colors):
        if n_colors <= 0:
            return []

        scheme = self.color_scheme.get()
        if scheme == "default":
            palette = ["blue", "red", "green", "orange", "purple", "brown"]
            return [palette[index % len(palette)] for index in range(n_colors)]

        colormap_name = "autumn" if scheme == "warm" else scheme
        colormap = plt.get_cmap(colormap_name)
        denominator = max(1, n_colors - 1)
        return [
            colormap(index / denominator)
            for index in range(n_colors)
        ]

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(
            label="Load Data CSV",
            command=self.load_data,
            accelerator="Ctrl+O",
        )
        file_menu.add_command(
            label="Generate Sample",
            command=self.generate_sample_data,
            accelerator="Ctrl+G",
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Save Plot", command=self.save_plot, accelerator="Ctrl+S"
        )
        file_menu.add_command(
            label="Export Data",
            command=self.export_data_csv,
            accelerator="Ctrl+E",
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Exit", command=self.on_closing, accelerator="Ctrl+Q"
        )

        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_checkbutton(
            label="Show Grid",
            variable=self.show_grid,
            command=self.update_grid,
        )
        view_menu.add_checkbutton(
            label="Interactive Mode",
            variable=self.interactive_mode,
            command=self.toggle_interactive,
        )
        view_menu.add_checkbutton(
            label="Multiple Subplot",
            variable=self.use_subplot,
            command=self.toggle_subplot,
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="Clear Annotations", command=self.clear_annotations
        )
        view_menu.add_command(label="Reset View", command=self.reset_view)

        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_checkbutton(
            label="Real-time Mode",
            variable=self.realtime_active,
            command=self._sync_realtime_menu,
        )
        tools_menu.add_separator()
        tools_menu.add_command(
            label="Statistics", command=self.show_statistics
        )
        tools_menu.add_command(label="Data Info", command=self.show_data_info)

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(
            label="Keyboard Shortcuts", command=self.show_shortcuts
        )
        help_menu.add_command(label="About", command=self.show_about)

    def setup_keyboard_shortcuts(self):
        shortcuts = {
            "<Control-o>": self.load_data,
            "<Control-g>": self.generate_sample_data,
            "<Control-s>": self.save_plot,
            "<Control-e>": self.export_data_csv,
            "<Control-q>": self.on_closing,
            "<F5>": self.refresh_plot,
            "<Escape>": self.clear_annotations,
        }
        for sequence, command in shortcuts.items():
            self.root.bind(
                sequence,
                lambda event, action=command: self._run_shortcut(action),
            )

    @staticmethod
    def _run_shortcut(action):
        action()
        return "break"

    def toggle_subplot(self):
        self._redraw_current_plot()

    def reset_view(self):
        for axis in getattr(self, "axes", [self.ax]):
            axis.relim()
            axis.autoscale(enable=True)
        self.canvas.draw()

    def refresh_plot(self):
        self._redraw_current_plot()

    def show_statistics(self):
        if self.current_data is None:
            messagebox.showwarning(
                "Peringatan",
                "Tidak ada data untuk ditampilkan statistiknya!",
                parent=self.root,
            )
            return

        numeric_columns = self.current_data.select_dtypes(
            include=[np.number]
        ).columns
        if len(numeric_columns) == 0:
            messagebox.showinfo(
                "Info",
                "Tidak ada kolom numerik dalam data!",
                parent=self.root,
            )
            return

        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistik Data")
        stats_window.geometry("600x400")
        stats_window.configure(bg="white")

        text_frame = tk.Frame(stats_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        stats_text = tk.Text(
            text_frame, wrap=tk.WORD, font=("Courier", 10)
        )
        scrollbar = tk.Scrollbar(text_frame, command=stats_text.yview)
        stats_text.configure(yscrollcommand=scrollbar.set)
        stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        stats_info = (
            "STATISTIK DATA\n"
            + "=" * 50
            + f"\n\nJumlah baris: {len(self.current_data)}\n"
            f"Jumlah kolom: {len(self.current_data.columns)}\n\n"
        )
        for column in numeric_columns:
            data_column = self.current_data[column].dropna()
            stats_info += (
                f"KOLOM: {column}\n"
                + "-" * 30
                + f"\nCount: {len(data_column)}\n"
                f"Mean: {data_column.mean():.4f}\n"
                f"Std: {data_column.std():.4f}\n"
                f"Min: {data_column.min():.4f}\n"
                f"25%: {data_column.quantile(0.25):.4f}\n"
                f"50%: {data_column.median():.4f}\n"
                f"75%: {data_column.quantile(0.75):.4f}\n"
                f"Max: {data_column.max():.4f}\n\n"
            )

        stats_text.insert(tk.END, stats_info)
        stats_text.config(state=tk.DISABLED)

    def show_data_info(self):
        if self.current_data is None:
            messagebox.showwarning(
                "Peringatan",
                "Tidak ada data yang dimuat!",
                parent=self.root,
            )
            return

        rows, columns = self.current_data.shape
        numeric_columns = len(
            self.current_data.select_dtypes(include=[np.number]).columns
        )
        text_columns = len(
            self.current_data.select_dtypes(include=["object"]).columns
        )
        info = (
            "INFORMASI DATA:\n\n"
            f"Dimensi: {rows} baris × {columns} kolom\n"
            f"Kolom numerik: {numeric_columns}\n"
            f"Kolom teks: {text_columns}\n\n"
            "KOLOM YANG TERSEDIA:\n"
            f"{', '.join(self.current_data.columns.tolist())}\n\n"
            "SAMPLE DATA (5 baris pertama):\n"
            f"{self.current_data.head().to_string()}"
        )
        messagebox.showinfo("Informasi Data", info, parent=self.root)

    def show_shortcuts(self):
        shortcuts = """KEYBOARD SHORTCUTS:

Ctrl+O - Load Data CSV
Ctrl+G - Generate Sample Data
Ctrl+S - Save Plot
Ctrl+E - Export Data CSV
Ctrl+Q - Exit Application
F5 - Refresh Plot
Esc - Clear Annotations

MOUSE INTERACTION:
- Click pada plot (saat Interactive Mode aktif) untuk menambah annotation
- Gunakan toolbar untuk zoom, pan, dan navigasi plot"""
        messagebox.showinfo(
            "Keyboard Shortcuts", shortcuts, parent=self.root
        )

    def show_about(self):
        about_text = """DATA VISUALIZER v1.0

Aplikasi visualisasi data interaktif yang dibuat dengan:
- Python 3.x
- Tkinter (GUI Framework)
- Matplotlib (Plotting Library)
- NumPy & Pandas (Data Processing)

Fitur Utama:
- Visualisasi fungsi matematika real-time
- Import dan visualisasi data CSV
- Multiple plot types (line, scatter, bar, histogram, box)
- Real-time data simulation
- Interactive annotations
- Export plot dalam berbagai format
- Multiple themes dan color schemes
- Multiple subplot

Developed for educational purposes."""
        messagebox.showinfo(
            "About Data Visualizer", about_text, parent=self.root
        )

    def on_closing(self):
        if not messagebox.askokcancel(
            "Exit", "Apakah Anda yakin ingin keluar?", parent=self.root
        ):
            return

        self.realtime_active.set(False)
        if self._realtime_after_id is not None:
            self.root.after_cancel(self._realtime_after_id)
            self._realtime_after_id = None
        self.root.destroy()

    def setup_controls(self):
        # Variabel kontrol
        self.frequency = tk.DoubleVar(value=1.0)
        self.amplitude = tk.DoubleVar(value=1.0)
        self.phase = tk.DoubleVar(value=0.0)

        # Kontrol frekuensi
        freq_label = tk.Label(
            self.control_frame,
            text="Frekuensi:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        freq_label.pack(pady=(20, 5))

        freq_scale = tk.Scale(
            self.control_frame,
            from_=0.1,
            to=5.0,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.frequency,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        freq_scale.pack(pady=5)

        # Label untuk menampilkan nilai
        self.freq_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.frequency.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.freq_value_label.pack()

        # Kontrol amplitudo
        amp_label = tk.Label(
            self.control_frame,
            text="Amplitudo:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        amp_label.pack(pady=(20, 5))

        amp_scale = tk.Scale(
            self.control_frame,
            from_=0.1,
            to=3.0,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.amplitude,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        amp_scale.pack(pady=5)

        self.amp_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.amplitude.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.amp_value_label.pack()

        # Kontrol phase
        phase_label = tk.Label(
            self.control_frame,
            text="Phase:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        phase_label.pack(pady=(20, 5))

        phase_scale = tk.Scale(
            self.control_frame,
            from_=0.0,
            to=6.28,  # 2π
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.phase,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        phase_scale.pack(pady=5)

        self.phase_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.phase.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.phase_value_label.pack()

        # Pemilihan jenis fungsi
        func_label = tk.Label(
            self.control_frame,
            text="Jenis Fungsi:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        func_label.pack(pady=(30, 5))

        self.function_type = tk.StringVar(value="sin")
        function_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.function_type,
            values=["sin", "cos", "tan", "exp", "log"],
            state="readonly",
            width=18
        )
        function_combo.pack(pady=5)
        function_combo.bind("<<ComboboxSelected>>", self.on_function_change)

        # Pemilihan warna
        color_label = tk.Label(
            self.control_frame,
            text="Warna Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        color_label.pack(pady=(20, 5))

        self.line_color = tk.StringVar(value="blue")
        color_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.line_color,
            values=["blue", "red", "green", "orange", "purple", "brown", "pink"],
            state="readonly",
            width=18
        )
        color_combo.pack(pady=5)
        color_combo.bind("<<ComboboxSelected>>", self.on_style_change)

        # Pemilihan line style
        style_label = tk.Label(
            self.control_frame,
            text="Style Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        style_label.pack(pady=(15, 5))

        self.line_style = tk.StringVar(value="-")
        style_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.line_style,
            values=["-", "--", "-.", ":", "o-", "s-", "^-"],
            state="readonly",
            width=18
        )
        style_combo.pack(pady=5)
        style_combo.bind("<<ComboboxSelected>>", self.on_style_change)

        # Line width
        width_label = tk.Label(
            self.control_frame,
            text="Ketebalan Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        width_label.pack(pady=(15, 5))

        self.line_width = tk.DoubleVar(value=2.0)
        width_scale = tk.Scale(
            self.control_frame,
            from_=0.5,
            to=5.0,
            resolution=0.5,
            orient=tk.HORIZONTAL,
            variable=self.line_width,
            command=self.on_style_change,
            length=200,
            bg="lightblue"
        )
        width_scale.pack(pady=5)

    def setup_data_controls(self):
        # Separator
        separator = tk.Frame(self.control_frame, height=2, bg="darkblue")
        separator.pack(fill=tk.X, pady=20)

        # Label untuk data section
        data_label = tk.Label(
            self.control_frame,
            text="VISUALISASI DATA",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        data_label.pack(pady=10)

        # Button untuk load data
        load_btn = tk.Button(
            self.control_frame,
            text="Load Data CSV",
            font=("Arial", 11, "bold"),
            command=self.load_data,
            bg="orange",
            fg="white",
            width=20
        )
        load_btn.pack(pady=5)

        # Button untuk generate sample data
        sample_btn = tk.Button(
            self.control_frame,
            text="Generate Sample Data",
            font=("Arial", 11),
            command=self.generate_sample_data,
            bg="green",
            fg="white",
            width=20
        )
        sample_btn.pack(pady=5)

        # Info label untuk status data
        self.data_info_label = tk.Label(
            self.control_frame,
            text="Belum ada data dimuat",
            font=("Arial", 9),
            bg="lightblue",
            wraplength=200
        )
        self.data_info_label.pack(pady=10)

        # Pemilihan jenis plot untuk data
        plot_type_label = tk.Label(
            self.control_frame,
            text="Jenis Plot:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        plot_type_label.pack(pady=(15, 5))

        self.plot_type = tk.StringVar(value="line")
        plot_type_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.plot_type,
            values=["line", "scatter", "bar", "histogram", "box"],
            state="readonly",
            width=18
        )
        plot_type_combo.pack(pady=5)
        plot_type_combo.bind("<<ComboboxSelected>>", self.on_plot_type_change)

        realtime_label = tk.Label(
            self.control_frame,
            text="Real-time Simulation:",
            font=("Arial", 12, "bold"),
            bg="lightblue",
        )
        realtime_label.pack(pady=(20, 5))

        self.realtime_active = tk.BooleanVar(value=False)
        self.realtime_btn = tk.Button(
            self.control_frame,
            text="Start Real-time",
            font=("Arial", 11),
            command=self.toggle_realtime,
            bg="red",
            fg="white",
            width=20,
        )
        self.realtime_btn.pack(pady=5)

        speed_label = tk.Label(
            self.control_frame,
            text="Update Speed (ms):",
            font=("Arial", 10),
            bg="lightblue",
        )
        speed_label.pack(pady=(10, 2))

        self.update_speed = tk.IntVar(value=500)
        speed_scale = tk.Scale(
            self.control_frame,
            from_=100,
            to=2000,
            resolution=100,
            orient=tk.HORIZONTAL,
            variable=self.update_speed,
            length=180,
            bg="lightblue",
        )
        speed_scale.pack(pady=5)

    def setup_export_controls(self):
        export_separator = tk.Frame(
            self.control_frame, height=2, bg="darkblue"
        )
        export_separator.pack(fill=tk.X, pady=20)

        export_label = tk.Label(
            self.control_frame,
            text="EXPORT & SAVE",
            font=("Arial", 14, "bold"),
            bg="lightblue",
        )
        export_label.pack(pady=10)

        save_btn = tk.Button(
            self.control_frame,
            text="Save Plot",
            font=("Arial", 11, "bold"),
            command=self.save_plot,
            bg="purple",
            fg="white",
            width=20,
        )
        save_btn.pack(pady=5)

        format_label = tk.Label(
            self.control_frame,
            text="Format:",
            font=("Arial", 10),
            bg="lightblue",
        )
        format_label.pack(pady=(10, 2))

        self.export_format = tk.StringVar(value="png")
        format_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.export_format,
            values=["png", "jpg", "pdf", "svg", "eps"],
            state="readonly",
            width=18,
        )
        format_combo.pack(pady=5)

        dpi_label = tk.Label(
            self.control_frame,
            text="Resolusi (DPI):",
            font=("Arial", 10),
            bg="lightblue",
        )
        dpi_label.pack(pady=(10, 2))

        self.dpi_setting = tk.IntVar(value=300)
        dpi_scale = tk.Scale(
            self.control_frame,
            from_=100,
            to=600,
            resolution=50,
            orient=tk.HORIZONTAL,
            variable=self.dpi_setting,
            length=180,
            bg="lightblue",
        )
        dpi_scale.pack(pady=5)

        export_data_btn = tk.Button(
            self.control_frame,
            text="Export Data CSV",
            font=("Arial", 11),
            command=self.export_data_csv,
            bg="brown",
            fg="white",
            width=20,
        )
        export_data_btn.pack(pady=5)

    def save_plot(self):
        format_ext = self.export_format.get()
        dpi = self.dpi_setting.get()
        file_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Plot",
            defaultextension=f".{format_ext}",
            filetypes=[
                (f"{format_ext.upper()} files", f"*.{format_ext}"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        try:
            self.fig.savefig(
                file_path,
                dpi=dpi,
                bbox_inches="tight",
                facecolor="white",
                edgecolor="none",
            )
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Error",
                f"Gagal menyimpan plot:\n{error}",
                parent=self.root,
            )
            return

        messagebox.showinfo(
            "Berhasil",
            f"Plot berhasil disimpan ke:\n{file_path}\nResolusi: {dpi} DPI",
            parent=self.root,
        )

    def export_data_csv(self):
        if self.current_data is None:
            messagebox.showwarning(
                "Peringatan",
                "Tidak ada data untuk diekspor!",
                parent=self.root,
            )
            return

        file_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Data ke CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not file_path:
            return

        try:
            self.current_data.to_csv(file_path, index=False)
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Error",
                f"Gagal mengekspor data:\n{error}",
                parent=self.root,
            )
            return

        messagebox.showinfo(
            "Berhasil",
            f"Data berhasil diekspor ke:\n{file_path}",
            parent=self.root,
        )

    def toggle_realtime(self):
        self._set_realtime_active(not self.realtime_active.get())

    def _sync_realtime_menu(self):
        self._set_realtime_active(self.realtime_active.get())

    def _set_realtime_active(self, active):
        self.realtime_active.set(active)
        if active:
            self.realtime_btn.config(text="Stop Real-time", bg="green")
            if self._realtime_after_id is None:
                self._update_realtime_data()
            return

        if self._realtime_after_id is not None:
            self.root.after_cancel(self._realtime_after_id)
            self._realtime_after_id = None
        self.realtime_btn.config(text="Start Real-time", bg="red")

    def _update_realtime_data(self):
        if not self.realtime_active.get():
            return

        timestamp = self._realtime_timestamp
        self._realtime_timestamp += 1
        self.realtime_data.append(
            {
                "timestamp": timestamp,
                "sensor1": 50 + 20 * np.sin(timestamp * 0.1) + np.random.normal(0, 5),
                "sensor2": 30 + 15 * np.cos(timestamp * 0.15) + np.random.normal(0, 3),
                "sensor3": 40 + 10 * np.sin(timestamp * 0.08) + np.random.normal(0, 4),
            }
        )
        if len(self.realtime_data) > self.max_points:
            self.realtime_data.pop(0)

        self.update_realtime_plot()
        delay = max(100, self.update_speed.get())
        self._realtime_after_id = self.root.after(
            delay, self._update_realtime_data
        )

    def update_realtime_plot(self):
        if not self.realtime_data:
            return

        timestamps = [point["timestamp"] for point in self.realtime_data]
        colors = self.get_colors(3)
        use_subplots = self.use_subplot.get()
        self._prepare_axes(3 if use_subplots else 1)

        sensor_keys = ("sensor1", "sensor2", "sensor3")
        for index, (axis, sensor_key) in enumerate(
            zip(self.axes if use_subplots else [self.ax] * 3, sensor_keys)
        ):
            if use_subplots:
                axis.plot(
                    timestamps,
                    [point[sensor_key] for point in self.realtime_data],
                    color=colors[index],
                    linewidth=2,
                )
                axis.set_title(f"Sensor {index + 1}")
            else:
                axis.plot(
                    timestamps,
                    [point[sensor_key] for point in self.realtime_data],
                    color=colors[index],
                    linestyle="-",
                    label=f"Sensor {index + 1}",
                    linewidth=2,
                )
                axis.legend()
            axis.set_xlabel("Time")
            axis.set_ylabel("Value")
            self._apply_grid(axis)
            if len(timestamps) > 1:
                axis.set_xlim(timestamps[0], timestamps[-1])

        if use_subplots:
            self.fig.suptitle("Real-time Sensors")
        else:
            self.ax.set_title("Real-time Sensor Data")

        self.fig.tight_layout()
        self.canvas.draw()

    def load_data(self):
        file_path = filedialog.askopenfilename(
            title="Pilih file CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if not file_path:
            return

        self.update_status("Loading data...")
        try:
            data = pd.read_csv(file_path)
        except (OSError, UnicodeDecodeError, pd.errors.EmptyDataError,
                pd.errors.ParserError) as error:
            self.update_status("Data load failed")
            messagebox.showerror("Error", f"Gagal membaca file:\n{error}")
            return

        self.current_data = data
        rows, cols = data.shape
        self.data_info_label.config(
            text=(
                f"Data dimuat:\n{rows} baris, {cols} kolom\n"
                f"File: {Path(file_path).name}"
            )
        )
        self.plot_data()
        self.update_status(f"Data loaded: {rows} rows")

    def generate_sample_data(self):
        dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="D")

        # Simulasi data penjualan dengan tren dan noise
        trend = np.linspace(100, 200, len(dates))
        seasonal = 30 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
        noise = np.random.normal(0, 15, len(dates))
        sales = trend + seasonal + noise

        # Simulasi data temperature
        temp_base = 25 + 10 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
        temp_noise = np.random.normal(0, 5, len(dates))
        temperature = temp_base + temp_noise

        self.current_data = pd.DataFrame({
            "Date": dates,
            "Sales": sales,
            "Temperature": temperature,
            "Category_A": sales * 0.6 + np.random.normal(0, 10, len(dates)),
            "Category_B": sales * 0.4 + np.random.normal(0, 8, len(dates))
        })

        rows, cols = self.current_data.shape
        self.data_info_label.config(
            text=f"Sample data dibuat:\n{rows} baris, {cols} kolom\n"
                 "Data penjualan tahunan"
        )
        self.plot_data()

    def on_plot_type_change(self, event=None):
        if self.current_data is not None:
            self.plot_data()
        else:
            messagebox.showwarning("Peringatan", "Muat data terlebih dahulu!")

    def plot_data(self):
        self.plot_data_advanced()

    def plot_data_advanced(self):
        self.safe_execute(
            self._plot_data_advanced,
            "Failed to plot data",
        )

    def _plot_data_advanced(self):
        if self.realtime_active.get():
            start_time = time.perf_counter()
            self.update_status("Plotting data...")
            self.update_realtime_plot()
            self.update_performance_info(start_time)
            self.update_status("Plot ready")
            return

        if not self.validate_data_requirements():
            return

        start_time = time.perf_counter()
        self.update_status("Plotting data...")

        numeric_columns = self.current_data.select_dtypes(
            include=[np.number]
        ).columns
        date_columns = self.current_data.select_dtypes(
            include=["datetime64"]
        ).columns
        plot_type = self.plot_type.get()

        if self.use_subplot.get() and len(numeric_columns) > 1:
            self._plot_data_subplots(
                numeric_columns, date_columns, plot_type
            )
            self.update_performance_info(start_time)
            self.update_status("Plot ready")
            return

        self._prepare_axes()
        colors = self.get_colors(len(numeric_columns))

        if plot_type == "line":
            if len(date_columns) > 0 and len(numeric_columns) > 0:
                date_col = date_columns[0]
                for i, col in enumerate(numeric_columns[:3]):
                    self.ax.plot(
                        self.current_data[date_col],
                        self.current_data[col],
                        color=colors[i],
                        label=col,
                        linewidth=2
                    )
                self.ax.set_xlabel("Tanggal")
                self.ax.legend()
            elif len(numeric_columns) >= 1:
                col = numeric_columns[0]
                self.ax.plot(
                    self.current_data[col], color=colors[0], linewidth=2
                )
                self.ax.set_xlabel("Index")
                self.ax.set_ylabel(col)

        elif plot_type == "scatter" and len(numeric_columns) >= 2:
            x_col, y_col = numeric_columns[0], numeric_columns[1]
            self.ax.scatter(
                self.current_data[x_col],
                self.current_data[y_col],
                alpha=0.6,
                s=50,
                c=colors[0],
            )
            self.ax.set_xlabel(x_col)
            self.ax.set_ylabel(y_col)

        elif plot_type == "bar" and len(numeric_columns) >= 1:
            col = numeric_columns[0]
            data_sample = self.current_data[col].head(20)
            self.ax.bar(
                range(len(data_sample)), data_sample, color=colors[0]
            )
            self.ax.set_xlabel("Index")
            self.ax.set_ylabel(col)

        elif plot_type == "histogram" and len(numeric_columns) >= 1:
            col = numeric_columns[0]
            self.ax.hist(
                self.current_data[col].dropna(),
                bins=30,
                alpha=0.7,
                color=colors[0],
                edgecolor="black"
            )
            self.ax.set_xlabel(col)
            self.ax.set_ylabel("Frekuensi")

        elif plot_type == "box" and len(numeric_columns) >= 1:
            data_to_plot = [
                self.current_data[col].dropna()
                for col in numeric_columns[:5]
            ]
            labels = numeric_columns[:5].tolist()
            boxplot = self.ax.boxplot(
                data_to_plot, tick_labels=labels, patch_artist=True
            )
            for box, color in zip(boxplot["boxes"], colors):
                box.set_facecolor(color)
            self.ax.set_ylabel("Nilai")
            plt.setp(self.ax.xaxis.get_majorticklabels(), rotation=45)

        elif plot_type not in {"line", "scatter", "bar", "histogram", "box"}:
            raise ValueError(f"Jenis plot tidak didukung: {plot_type}")

        self.ax.set_title(f"{plot_type.title()} Plot")
        self._apply_grid()
        self.fig.tight_layout()
        self.canvas.draw()
        self.update_performance_info(start_time)
        self.update_status("Plot ready")

    def _plot_data_subplots(self, numeric_columns, date_columns, plot_type):
        columns = list(numeric_columns[:4])
        colors = self.get_colors(len(columns))
        self._prepare_axes(len(columns))
        date_column = date_columns[0] if len(date_columns) else None

        for axis, column, color in zip(self.axes, columns, colors):
            values = self.current_data[column]
            if plot_type == "line":
                if date_column is None:
                    axis.plot(values, color=color, linewidth=2)
                    axis.set_xlabel("Index")
                else:
                    axis.plot(
                        self.current_data[date_column],
                        values,
                        color=color,
                        linewidth=2,
                    )
                    axis.set_xlabel(str(date_column))
            elif plot_type == "scatter":
                axis.scatter(range(len(values)), values, color=color, alpha=0.6)
                axis.set_xlabel("Index")
            elif plot_type == "bar":
                sample = values.head(20)
                axis.bar(range(len(sample)), sample, color=color)
                axis.set_xlabel("Index")
            elif plot_type == "histogram":
                axis.hist(
                    values.dropna(),
                    bins=30,
                    alpha=0.7,
                    color=color,
                    edgecolor="black",
                )
            elif plot_type == "box":
                boxplot = axis.boxplot(
                    values.dropna(), patch_artist=True
                )
                for box in boxplot["boxes"]:
                    box.set_facecolor(color)
            axis.set_title(str(column))
            axis.set_ylabel(str(column))
            self._apply_grid(axis)

        self.fig.tight_layout()
        self.canvas.draw()

    def on_function_change(self, event=None):
        self.update_plot()

    def on_style_change(self, value=None):
        if self._apply_plot_style():
            self._redraw_current_plot()

    def on_parameter_change(self, value=None):
        # Update semua label nilai
        self.freq_value_label.config(text=f"Nilai: {self.frequency.get()}")
        self.amp_value_label.config(text=f"Nilai: {self.amplitude.get()}")
        self.phase_value_label.config(text=f"Nilai: {round(self.phase.get(), 2)}")
        # Update plot
        self.update_plot()

    def update_plot(self):
        if self.realtime_active.get():
            self.update_realtime_plot()
            return

        # Parameter
        x = np.linspace(0, 10, 100)
        freq = self.frequency.get()
        amp = self.amplitude.get()
        phase = self.phase.get()
        func_type = self.function_type.get()
        color = self.line_color.get()
        style = self.line_style.get()
        width = self.line_width.get()

        # Hitung y berdasarkan jenis fungsi
        if func_type == "sin":
            y = amp * np.sin(freq * x + phase)
            title = f"y = {amp} × sin({freq}x + {round(phase, 2)})"
        elif func_type == "cos":
            y = amp * np.cos(freq * x + phase)
            title = f"y = {amp} × cos({freq}x + {round(phase, 2)})"
        elif func_type == "tan":
            y = amp * np.tan(freq * x + phase)
            y = np.clip(y, -10, 10)
            title = f"y = {amp} × tan({freq}x + {round(phase, 2)})"
        elif func_type == "exp":
            y = amp * np.exp(freq * (x - 5) + phase)
            y = np.clip(y, 0, 100)
            title = f"y = {amp} × exp({freq}(x-5) + {round(phase, 2)})"
        elif func_type == "log":
            y = amp * np.log(freq * x + 1) + phase
            title = f"y = {amp} × log({freq}x + 1) + {round(phase, 2)}"
        else:
            raise ValueError(f"Jenis fungsi tidak didukung: {func_type}")

        style_options = {
            "-": {"linestyle": "-"},
            "--": {"linestyle": "--"},
            "-.": {"linestyle": "-."},
            ":": {"linestyle": ":"},
            "o-": {"linestyle": "-", "marker": "o"},
            "s-": {"linestyle": "-", "marker": "s"},
            "^-": {"linestyle": "-", "marker": "^"},
        }
        if style not in style_options:
            raise ValueError(f"Style garis tidak didukung: {style}")

        if self.use_subplot.get():
            functions = [
                ("sin", amp * np.sin(freq * x + phase)),
                ("cos", amp * np.cos(freq * x + phase)),
                ("tan", amp * np.clip(np.tan(freq * x + phase), -10, 10)),
                ("exp", amp * np.clip(np.exp(freq * (x - 5) + phase), 0, 100)),
                ("log", amp * np.log(freq * x + 1) + phase),
            ]
            colors = self.get_colors(len(functions))
            self._prepare_axes(len(functions))
            for axis, (name, values), plot_color in zip(
                self.axes, functions, colors
            ):
                axis.plot(
                    x,
                    values,
                    color=plot_color,
                    linewidth=width,
                    **style_options[style],
                )
                axis.set_title(f"{name.title()} Function")
                axis.set_xlabel("X")
                axis.set_ylabel("Y")
                self._apply_grid(axis)
            self.fig.tight_layout()
            self.canvas.draw()
            return

        self._prepare_axes()
        self.ax.plot(
            x,
            y,
            color=color,
            linewidth=width,
            **style_options[style]
        )
        self.ax.set_title(title, fontsize=14)
        self.ax.set_xlabel("X", fontsize=12)
        self.ax.set_ylabel("Y", fontsize=12)
        self._apply_grid()

        # Refresh canvas
        self.canvas.draw()

# Membuat dan menjalankan aplikasi
if __name__ == "__main__":
    root = tk.Tk()
    app = DataVisualizer(root)
    root.mainloop()