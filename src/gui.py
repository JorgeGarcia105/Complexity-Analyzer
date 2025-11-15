"""Interfaz gráfica básica para el Analizador de Complejidades."""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
from PIL import Image, ImageTk
from .parser import NaturalLanguageParser
from .complexity import ComplexityAnalyzer
from .validator import AlgorithmValidator
from src.utils.diagram import (
    pseudocode_to_flowchart,
    pseudocode_to_recursion_tree,
    pseudocode_to_flowchart_dot,
    pseudocode_to_recursion_tree_dot
)
import tempfile
import os

class ComplexityApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Analizador de Complejidades")
        self.geometry("900x600")
        self.configure(bg="#f4f6fa")
        self._build_widgets()
        self.parser = NaturalLanguageParser()
        self.analyzer = ComplexityAnalyzer()
        self.validator = AlgorithmValidator()
        self.diagram_image = None

    def _build_widgets(self):
        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 11), padding=6)
        style.configure("TLabel", font=("Segoe UI", 12), background="#f4f6fa")

        self.label = ttk.Label(self, text="Descripción o pseudocódigo:")
        self.label.pack(pady=5)

        self.text_input = scrolledtext.ScrolledText(self, height=8, font=("Consolas", 12), bg="#eaf0fb")
        self.text_input.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)

        self.btn_frame = tk.Frame(self, bg="#f4f6fa")
        self.btn_frame.pack(pady=5)

        self.load_btn = ttk.Button(self.btn_frame, text="Cargar archivo", command=self.load_file)
        self.load_btn.pack(side=tk.LEFT, padx=5)

        self.analyze_btn = ttk.Button(self.btn_frame, text="Analizar", command=self.analyze)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)

        self.export_dot_btn = ttk.Button(self, text="Exportar código DOT", command=self.export_dot)
        self.export_dot_btn.pack(pady=5)

        self.result_label = ttk.Label(self, text="Resultado:")
        self.result_label.pack(pady=5)

        self.result_box = scrolledtext.ScrolledText(self, height=10, font=("Consolas", 12), bg="#eaf0fb", state=tk.DISABLED)
        self.result_box.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)

        self.diagram_label = ttk.Label(self, text="Diagrama de flujo / Árbol de recursión:")
        self.diagram_label.pack(pady=5)

        self.diagram_canvas = tk.Canvas(self, width=400, height=200, bg="#eaf0fb", bd=2, relief=tk.RIDGE)
        self.diagram_canvas.pack(padx=10, pady=5)

        self.load_diagram_btn = ttk.Button(self, text="Cargar diagrama", command=self.load_diagram)
        self.load_diagram_btn.pack(pady=5)

    def load_file(self):
        path = filedialog.askopenfilename(title="Selecciona archivo de pseudocódigo", filetypes=[("Text Files", "*.txt")])
        if path:
            with open(path, encoding="utf-8") as f:
                self.text_input.delete("1.0", tk.END)
                self.text_input.insert(tk.END, f.read())

    def analyze(self):
        texto = self.text_input.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "Ingresa una descripción o pseudocódigo.")
            return
        pseudo = self.parser.to_pseudocode(texto)
        complexity = self.analyzer.analyze(pseudo)
        template = self.validator.match_template(pseudo)
        resultado = (
            f"Pseudocódigo:\n{pseudo}\n\n"
            f"Complejidad:\n{complexity}\n\n"
            f"Patrón detectado: {template if template else 'Ninguno'}"
        )
        self.result_box.config(state=tk.NORMAL)
        self.result_box.delete("1.0", tk.END)
        self.result_box.insert(tk.END, resultado)
        self.result_box.config(state=tk.DISABLED)
        # Generar y mostrar diagrama de flujo
        with tempfile.TemporaryDirectory() as tmpdir:
            diagram_path = os.path.join(tmpdir, "flowchart")
            png_path = pseudocode_to_flowchart(pseudo, diagram_path)
            img = Image.open(png_path)
            img = img.resize((400, 200), Image.Resampling.LANCZOS)
            self.diagram_image = ImageTk.PhotoImage(img)
            self.diagram_canvas.delete("all")
            self.diagram_canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_image)
            # Si detecta recursión, muestra árbol de recursión debajo
            if any(word in pseudo.upper() for word in ["LLAMAR", "RETORNAR"]):
                tree_path = os.path.join(tmpdir, "recursion_tree")
                tree_png = pseudocode_to_recursion_tree(pseudo, tree_path)
                img_tree = Image.open(tree_png)
                img_tree = img_tree.resize((400, 200), Image.Resampling.LANCZOS)
                self.diagram_tree_image = ImageTk.PhotoImage(img_tree)
                # Crea una segunda ventana para el árbol
                tree_win = tk.Toplevel(self)
                tree_win.title("Árbol de Recursión")
                tree_win.geometry("420x240")
                label = ttk.Label(tree_win, text="Árbol de Recursión generado:")
                label.pack(pady=5)
                canvas = tk.Canvas(tree_win, width=400, height=200, bg="#eaf0fb", bd=2, relief=tk.RIDGE)
                canvas.pack(padx=10, pady=5)
                canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_tree_image)

    def load_diagram(self):
        path = filedialog.askopenfilename(title="Selecciona diagrama", filetypes=[("Imagen", "*.png;*.jpg;*.jpeg;*.gif")])
        if path:
            img = Image.open(path)
            img = img.resize((400, 200), Image.Resampling.LANCZOS)
            self.diagram_image = ImageTk.PhotoImage(img)
            self.diagram_canvas.delete("all")
            self.diagram_canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_image)

    def export_dot(self):
        texto = self.text_input.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "Ingresa una descripción o pseudocódigo.")
            return
        pseudo = self.parser.to_pseudocode(texto)
        dot_code = pseudocode_to_flowchart_dot(pseudo)
        dot_tree = None
        if any(word in pseudo.upper() for word in ["LLAMAR", "RETORNAR"]):
            dot_tree = pseudocode_to_recursion_tree_dot(pseudo)
        win = tk.Toplevel(self)
        win.title("Código DOT para Graphviz Online")
        win.geometry("700x400")
        label = ttk.Label(win, text="Diagrama de flujo (DOT):")
        label.pack(pady=5)
        text_box = scrolledtext.ScrolledText(win, height=10, font=("Consolas", 11))
        text_box.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)
        text_box.insert(tk.END, dot_code)
        if dot_tree:
            label2 = ttk.Label(win, text="Árbol de recursión (DOT):")
            label2.pack(pady=5)
            text_box2 = scrolledtext.ScrolledText(win, height=10, font=("Consolas", 11))
            text_box2.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)
            text_box2.insert(tk.END, dot_tree)

if __name__ == "__main__":
    app = ComplexityApp()
    app.mainloop()
