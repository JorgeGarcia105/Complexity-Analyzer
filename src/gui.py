"""
Interfaz gráfica de escritorio para el Analizador de Complejidades.

Universidad de Caldas - Ingeniería de Sistemas y Computación
Análisis y Diseño de Algoritmos
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
import tempfile
import os
import traceback

# Importaciones con manejo de errores
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    from .parser import NaturalLanguageParser
    from .complexity import ComplexityAnalyzer
    from .validator import AlgorithmValidator
    from src.utils.diagram import (
        pseudocode_to_flowchart,
        pseudocode_to_recursion_tree,
        pseudocode_to_flowchart_dot,
        pseudocode_to_recursion_tree_dot
    )
except ImportError as e:
    print(f"Error al importar módulos: {e}")
    raise


class ComplexityApp(tk.Tk):
    """Aplicación principal de escritorio para análisis de complejidades."""
    
    def __init__(self):
        super().__init__()
        self.title("Analizador de Complejidades - Universidad de Caldas")
        self.geometry("900x700")
        self.configure(bg="#f4f6fa")
        
        # Inicializar componentes con manejo de errores
        try:
            self._build_widgets()
            self.parser = NaturalLanguageParser()
            self.analyzer = ComplexityAnalyzer()
            self.validator = AlgorithmValidator()
        except Exception as e:
            messagebox.showerror("Error de inicialización", f"No se pudo inicializar la aplicación:\n{e}")
            raise
        
        self.diagram_image = None
        self.diagram_tree_image = None

    def _build_widgets(self):
        """Construye los widgets de la interfaz."""
        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 11), padding=6)
        style.configure("TLabel", font=("Segoe UI", 12), background="#f4f6fa")
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), background="#f4f6fa")

        # Título
        self.title_label = ttk.Label(self, text="🔎 Analizador de Complejidades Algorítmicas", style="Header.TLabel")
        self.title_label.pack(pady=10)

        self.label = ttk.Label(self, text="Descripción o pseudocódigo:")
        self.label.pack(pady=5)

        self.text_input = scrolledtext.ScrolledText(self, height=10, font=("Consolas", 12), bg="#eaf0fb")
        self.text_input.pack(fill=tk.BOTH, padx=10, pady=5, expand=False)
        
        # Insertar texto de ejemplo
        self.text_input.insert(tk.END, """ALGORITMO suma_arreglo
ENTRADA: arreglo A de n elementos
SALIDA: suma de todos los elementos

INICIO
    suma <- 0
    PARA i <- 1 HASTA n HACER
        suma <- suma + A[i]
    FIN_PARA
    RETORNAR suma
FIN""")

        self.btn_frame = tk.Frame(self, bg="#f4f6fa")
        self.btn_frame.pack(pady=5)

        self.load_btn = ttk.Button(self.btn_frame, text="📂 Cargar archivo", command=self.load_file)
        self.load_btn.pack(side=tk.LEFT, padx=5)

        self.analyze_btn = ttk.Button(self.btn_frame, text="🚀 Analizar", command=self.analyze)
        self.analyze_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(self.btn_frame, text="🗑️ Limpiar", command=self.clear_all)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        self.export_dot_btn = ttk.Button(self, text="📊 Exportar código DOT", command=self.export_dot)
        self.export_dot_btn.pack(pady=5)

        self.result_label = ttk.Label(self, text="Resultado del análisis:")
        self.result_label.pack(pady=5)

        self.result_box = scrolledtext.ScrolledText(self, height=12, font=("Consolas", 11), bg="#eaf0fb", state=tk.DISABLED)
        self.result_box.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)

        self.diagram_label = ttk.Label(self, text="Diagrama de flujo / Árbol de recursión:")
        self.diagram_label.pack(pady=5)

        self.diagram_canvas = tk.Canvas(self, width=400, height=200, bg="#eaf0fb", bd=2, relief=tk.RIDGE)
        self.diagram_canvas.pack(padx=10, pady=5)

        self.load_diagram_btn = ttk.Button(self, text="🖼️ Cargar diagrama externo", command=self.load_diagram)
        self.load_diagram_btn.pack(pady=5)
        
        # Barra de estado
        self.status_var = tk.StringVar(value="Listo para analizar")
        self.status_bar = ttk.Label(self, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=2)

    def load_file(self):
        """Carga un archivo de pseudocódigo."""
        try:
            path = filedialog.askopenfilename(
                title="Selecciona archivo de pseudocódigo",
                filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
            )
            if path:
                with open(path, encoding="utf-8") as f:
                    self.text_input.delete("1.0", tk.END)
                    self.text_input.insert(tk.END, f.read())
                self.status_var.set(f"Archivo cargado: {os.path.basename(path)}")
        except FileNotFoundError:
            messagebox.showerror("Error", "Archivo no encontrado.")
        except PermissionError:
            messagebox.showerror("Error", "Sin permisos para leer el archivo.")
        except UnicodeDecodeError:
            messagebox.showerror("Error", "Error de codificación. Asegúrate de que el archivo sea UTF-8.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo:\n{e}")
    
    def clear_all(self):
        """Limpia todos los campos."""
        self.text_input.delete("1.0", tk.END)
        self.result_box.config(state=tk.NORMAL)
        self.result_box.delete("1.0", tk.END)
        self.result_box.config(state=tk.DISABLED)
        self.diagram_canvas.delete("all")
        self.status_var.set("Campos limpiados")

    def analyze(self):
        """Analiza el pseudocódigo ingresado."""
        texto = self.text_input.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "Ingresa una descripción o pseudocódigo.")
            return
        
        self.status_var.set("Analizando...")
        self.update()
        
        try:
            # Parsear y analizar
            pseudo = self.parser.to_pseudocode(texto)
            complexity = self.analyzer.analyze(pseudo)
            template = self.validator.match_template(pseudo)
            
            # Formatear resultado
            resultado = self._formatear_resultado(pseudo, complexity, template)
            
            # Mostrar resultado
            self.result_box.config(state=tk.NORMAL)
            self.result_box.delete("1.0", tk.END)
            self.result_box.insert(tk.END, resultado)
            self.result_box.config(state=tk.DISABLED)
            
            # Generar diagrama si PIL está disponible
            if PIL_AVAILABLE:
                self._generar_diagrama(pseudo)
            else:
                self.status_var.set("Análisis completado (PIL no disponible para diagramas)")
            
            self.status_var.set("Análisis completado exitosamente")
            
        except Exception as e:
            error_msg = f"Error durante el análisis:\n{str(e)}\n\nDetalles:\n{traceback.format_exc()}"
            messagebox.showerror("Error de análisis", error_msg)
            self.status_var.set("Error durante el análisis")
    
    def _formatear_resultado(self, pseudo: str, complexity: dict, template: str) -> str:
        """Formatea el resultado del análisis para mostrar."""
        lineas = [
            "═" * 60,
            "PSEUDOCÓDIGO PROCESADO:",
            "═" * 60,
            pseudo,
            "",
            "═" * 60,
            "ANÁLISIS DE COMPLEJIDAD:",
            "═" * 60,
            f"  • Big-O (cota superior):  {complexity.get('O', '?')}",
            f"  • Theta (cota ajustada):  {complexity.get('Theta', '?')}",
            f"  • Omega (cota inferior):  {complexity.get('Omega', '?')}",
            f"  • Interpretación:         {complexity.get('Cota_Fuerte', 'N/A')}",
            "",
        ]
        
        if complexity.get('Caso_Mejor'):
            lineas.append(f"  • Mejor caso:    {complexity.get('Caso_Mejor')}")
        if complexity.get('Caso_Promedio'):
            lineas.append(f"  • Caso promedio: {complexity.get('Caso_Promedio')}")
        if complexity.get('Caso_Peor'):
            lineas.append(f"  • Peor caso:     {complexity.get('Caso_Peor')}")
        if complexity.get('Complejidad_Espacial'):
            lineas.append(f"  • Espacio:       {complexity.get('Complejidad_Espacial')}")
        
        lineas.append("")
        
        if complexity.get('Razonamiento'):
            lineas.append("RAZONAMIENTO:")
            for paso in complexity['Razonamiento']:
                lineas.append(f"  {paso}")
            lineas.append("")
        
        if complexity.get('Relacion_Recurrencia'):
            lineas.append(f"RELACIÓN DE RECURRENCIA: {complexity['Relacion_Recurrencia']}")
            lineas.append(f"TÉCNICA APLICADA: {complexity.get('Tecnica_Aplicada', 'N/A')}")
            lineas.append("")
        
        lineas.extend([
            "═" * 60,
            "PATRÓN ALGORÍTMICO:",
            "═" * 60,
            f"  {template if template else 'Ningún patrón conocido detectado'}",
        ])
        
        return "\n".join(lineas)
    
    def _generar_diagrama(self, pseudo: str):
        """Genera y muestra el diagrama de flujo."""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                diagram_path = os.path.join(tmpdir, "flowchart")
                png_path = pseudocode_to_flowchart(pseudo, diagram_path)
                
                if png_path and os.path.exists(png_path):
                    img = Image.open(png_path)
                    img = img.resize((400, 200), Image.Resampling.LANCZOS)
                    self.diagram_image = ImageTk.PhotoImage(img)
                    self.diagram_canvas.delete("all")
                    self.diagram_canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_image)
                
                # Si detecta recursión, muestra árbol de recursión
                if any(word in pseudo.upper() for word in ["LLAMAR", "RETORNAR"]):
                    self._mostrar_arbol_recursion(pseudo, tmpdir)
                    
        except Exception as e:
            self.status_var.set(f"Diagrama no generado: {e}")
    
    def _mostrar_arbol_recursion(self, pseudo: str, tmpdir: str):
        """Muestra el árbol de recursión en una ventana separada."""
        try:
            tree_path = os.path.join(tmpdir, "recursion_tree")
            tree_png = pseudocode_to_recursion_tree(pseudo, tree_path)
            
            if tree_png and os.path.exists(tree_png):
                img_tree = Image.open(tree_png)
                img_tree = img_tree.resize((400, 200), Image.Resampling.LANCZOS)
                self.diagram_tree_image = ImageTk.PhotoImage(img_tree)
                
                tree_win = tk.Toplevel(self)
                tree_win.title("Árbol de Recursión")
                tree_win.geometry("450x280")
                
                label = ttk.Label(tree_win, text="📊 Árbol de Recursión generado:")
                label.pack(pady=5)
                
                canvas = tk.Canvas(tree_win, width=400, height=200, bg="#eaf0fb", bd=2, relief=tk.RIDGE)
                canvas.pack(padx=10, pady=5)
                canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_tree_image)
        except Exception as e:
            print(f"Error al generar árbol de recursión: {e}")

    def load_diagram(self):
        """Carga un diagrama externo."""
        if not PIL_AVAILABLE:
            messagebox.showwarning("Advertencia", "PIL/Pillow no está instalado. No se pueden cargar imágenes.")
            return
            
        try:
            path = filedialog.askopenfilename(
                title="Selecciona diagrama",
                filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.gif"), ("Todos los archivos", "*.*")]
            )
            if path:
                img = Image.open(path)
                img = img.resize((400, 200), Image.Resampling.LANCZOS)
                self.diagram_image = ImageTk.PhotoImage(img)
                self.diagram_canvas.delete("all")
                self.diagram_canvas.create_image(0, 0, anchor=tk.NW, image=self.diagram_image)
                self.status_var.set(f"Diagrama cargado: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el diagrama:\n{e}")

    def export_dot(self):
        """Exporta el código DOT para visualizar en Graphviz Online."""
        texto = self.text_input.get("1.0", tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "Ingresa una descripción o pseudocódigo.")
            return
        
        try:
            pseudo = self.parser.to_pseudocode(texto)
            dot_code = pseudocode_to_flowchart_dot(pseudo)
            dot_tree = None
            
            if any(word in pseudo.upper() for word in ["LLAMAR", "RETORNAR"]):
                dot_tree = pseudocode_to_recursion_tree_dot(pseudo)
            
            # Crear ventana de exportación
            win = tk.Toplevel(self)
            win.title("Código DOT para Graphviz Online")
            win.geometry("750x500")
            
            # Frame con instrucciones
            instr_frame = tk.Frame(win, bg="#e8f4f8", padx=10, pady=5)
            instr_frame.pack(fill=tk.X)
            
            instr_label = ttk.Label(
                instr_frame,
                text="📌 Copia el código DOT y pégalo en https://dreampuf.github.io/GraphvizOnline/",
                background="#e8f4f8",
                font=("Segoe UI", 10)
            )
            instr_label.pack()
            
            # Diagrama de flujo
            label = ttk.Label(win, text="📊 Diagrama de flujo (DOT):")
            label.pack(pady=5)
            
            text_box = scrolledtext.ScrolledText(win, height=10, font=("Consolas", 10))
            text_box.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)
            text_box.insert(tk.END, dot_code)
            
            # Árbol de recursión (si aplica)
            if dot_tree:
                label2 = ttk.Label(win, text="🌳 Árbol de recursión (DOT):")
                label2.pack(pady=5)
                
                text_box2 = scrolledtext.ScrolledText(win, height=10, font=("Consolas", 10))
                text_box2.pack(fill=tk.BOTH, padx=10, pady=5, expand=True)
                text_box2.insert(tk.END, dot_tree)
            
            self.status_var.set("Código DOT exportado")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el código DOT:\n{e}")


if __name__ == "__main__":
    try:
        app = ComplexityApp()
        app.mainloop()
    except Exception as e:
        print(f"Error fatal: {e}")
        traceback.print_exc()
