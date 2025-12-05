import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import re
from pathlib import Path
import threading

class AnalizadorLexicoGUI:
    """
    Interfaz Gráfica para el Analizador Léxico en Español
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Analizador Léxico - Español")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        self.diccionario_palabras_validas = set()
        self.tokens_clasificados = []
        self.estadisticas = {
            'PALABRA_VALIDA_ESPANOL': 0,
            'PUNTUACION': 0,
            'DIGITO': 0,
            'ERROR_ORTOGRAFICO': 0
        }
        
        self.ER_PALABRA_BASICA = re.compile(r'^[a-záéíóúüñ]+$')
        self.ER_PUNTUACION = re.compile(r'^[.,;:¿?¡!]+$')
        self.ER_DIGITO = re.compile(r'^\d+$')
        
        self.crear_interfaz()
        
    def crear_interfaz(self):
        """Crea todos los componentes de la interfaz"""
        
        frame_header = tk.Frame(self.root, bg='#2c3e50', height=80)
        frame_header.pack(fill=tk.X, padx=0, pady=0)
        
        tk.Label(
            frame_header,
            text="🔍 ANALIZADOR LÉXICO PARA ESPAÑOL",
            font=('Arial', 18, 'bold'),
            bg='#2c3e50',
            fg='white'
        ).pack(pady=10)
        
        tk.Label(
            frame_header,
            text="Universidad Politécnica de Chiapas - Lenguajes y Autómatas",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#ecf0f1'
        ).pack()
        
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        frame_izquierdo = tk.LabelFrame(
            main_frame,
            text="📝 Entrada de Texto",
            font=('Arial', 11, 'bold'),
            bg='white',
            padx=10,
            pady=10
        )
        frame_izquierdo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        frame_botones_entrada = tk.Frame(frame_izquierdo, bg='white')
        frame_botones_entrada.pack(fill=tk.X, pady=(0, 10))
        
        tk.Button(
            frame_botones_entrada,
            text="📂 Cargar Diccionario",
            command=self.cargar_diccionario,
            bg='#3498db',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            frame_botones_entrada,
            text="📄 Cargar Texto",
            command=self.cargar_texto,
            bg='#9b59b6',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            frame_botones_entrada,
            text="🗑️ Limpiar",
            command=self.limpiar_entrada,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        self.label_diccionario = tk.Label(
            frame_izquierdo,
            text="❌ Diccionario no cargado",
            font=('Arial', 9),
            bg='white',
            fg='#e74c3c'
        )
        self.label_diccionario.pack(anchor=tk.W, pady=(0, 5))
        
        self.texto_entrada = scrolledtext.ScrolledText(
            frame_izquierdo,
            wrap=tk.WORD,
            font=('Courier New', 10),
            height=25
        )
        self.texto_entrada.pack(fill=tk.BOTH, expand=True)
        
        self.btn_analizar = tk.Button(
            frame_izquierdo,
            text="▶️ ANALIZAR TEXTO",
            command=self.analizar_texto_thread,
            bg='#27ae60',
            fg='white',
            font=('Arial', 12, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            state=tk.DISABLED
        )
        self.btn_analizar.pack(fill=tk.X, pady=(10, 0))
        
        frame_derecho = tk.Frame(main_frame, bg='#f0f0f0')
        frame_derecho.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        frame_stats = tk.LabelFrame(
            frame_derecho,
            text="📊 Estadísticas",
            font=('Arial', 11, 'bold'),
            bg='white',
            padx=10,
            pady=10
        )
        frame_stats.pack(fill=tk.X, pady=(0, 10))
        
        stats_grid = tk.Frame(frame_stats, bg='white')
        stats_grid.pack(fill=tk.X)
        
        self.stats_widgets = {}
        colores = {
            'PALABRA_VALIDA_ESPANOL': '#27ae60',
            'ERROR_ORTOGRAFICO': '#e74c3c',
            'PUNTUACION': '#3498db',
            'DIGITO': '#f39c12'
        }
        
        etiquetas = {
            'PALABRA_VALIDA_ESPANOL': 'Válidas',
            'ERROR_ORTOGRAFICO': 'Errores',
            'PUNTUACION': 'Puntuación',
            'DIGITO': 'Dígitos'
        }
        
        for i, (tipo, color) in enumerate(colores.items()):
            frame_stat = tk.Frame(stats_grid, bg='white')
            frame_stat.grid(row=0, column=i, padx=5, pady=5, sticky='ew')
            stats_grid.columnconfigure(i, weight=1)
            
            tk.Label(
                frame_stat,
                text=etiquetas[tipo],
                font=('Arial', 9),
                bg='white',
                fg='#7f8c8d'
            ).pack()
            
            label_valor = tk.Label(
                frame_stat,
                text="0",
                font=('Arial', 20, 'bold'),
                bg='white',
                fg=color
            )
            label_valor.pack()
            
            label_porcentaje = tk.Label(
                frame_stat,
                text="0%",
                font=('Arial', 8),
                bg='white',
                fg='#95a5a6'
            )
            label_porcentaje.pack()
            
            self.stats_widgets[tipo] = {
                'valor': label_valor,
                'porcentaje': label_porcentaje
            }
        
        frame_total = tk.Frame(frame_stats, bg='#ecf0f1', relief=tk.RIDGE, bd=2)
        frame_total.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(
            frame_total,
            text="TOTAL TOKENS:",
            font=('Arial', 10, 'bold'),
            bg='#ecf0f1'
        ).pack(side=tk.LEFT, padx=10)
        
        self.label_total = tk.Label(
            frame_total,
            text="0",
            font=('Arial', 14, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        self.label_total.pack(side=tk.RIGHT, padx=10)
        
        frame_tokens = tk.LabelFrame(
            frame_derecho,
            text="🔢 Tokens Clasificados",
            font=('Arial', 11, 'bold'),
            bg='white',
            padx=10,
            pady=10
        )
        frame_tokens.pack(fill=tk.BOTH, expand=True)
        
        frame_botones_salida = tk.Frame(frame_tokens, bg='white')
        frame_botones_salida.pack(fill=tk.X, pady=(0, 10))
        
        tk.Button(
            frame_botones_salida,
            text="💾 Guardar Resultados",
            command=self.guardar_resultados,
            bg='#16a085',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            frame_botones_salida,
            text="🗑️ Limpiar Resultados",
            command=self.limpiar_resultados,
            bg='#95a5a6',
            fg='white',
            font=('Arial', 9, 'bold'),
            cursor='hand2',
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        frame_tabla = tk.Frame(frame_tokens, bg='white')
        frame_tabla.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_y = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL)
        scrollbar_x = ttk.Scrollbar(frame_tabla, orient=tk.HORIZONTAL)
        
        self.tabla_tokens = ttk.Treeview(
            frame_tabla,
            columns=('numero', 'tipo', 'lexema'),
            show='headings',
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set,
            height=20
        )
        
        scrollbar_y.config(command=self.tabla_tokens.yview)
        scrollbar_x.config(command=self.tabla_tokens.xview)
        
        self.tabla_tokens.heading('numero', text='#')
        self.tabla_tokens.heading('tipo', text='Tipo de Token')
        self.tabla_tokens.heading('lexema', text='Lexema')
        
        self.tabla_tokens.column('numero', width=50, anchor=tk.CENTER)
        self.tabla_tokens.column('tipo', width=200, anchor=tk.W)
        self.tabla_tokens.column('lexema', width=150, anchor=tk.W)
        
        self.tabla_tokens.tag_configure('PALABRA_VALIDA_ESPANOL', background='#d5f4e6')
        self.tabla_tokens.tag_configure('ERROR_ORTOGRAFICO', background='#fadbd8')
        self.tabla_tokens.tag_configure('PUNTUACION', background='#d6eaf8')
        self.tabla_tokens.tag_configure('DIGITO', background='#fdebd0')
        
        self.tabla_tokens.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.barra_estado = tk.Label(
            self.root,
            text="Listo. Cargue un diccionario para comenzar.",
            bg='#34495e',
            fg='white',
            font=('Arial', 9),
            anchor=tk.W,
            padx=10
        )
        self.barra_estado.pack(side=tk.BOTTOM, fill=tk.X)
        
    def cargar_diccionario(self):
        """Carga el diccionario desde un archivo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar Diccionario",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            try:
                self.diccionario_palabras_validas.clear()
                with open(archivo, 'r', encoding='utf-8') as f:
                    for linea in f:
                        palabra = linea.strip().lower()
                        if palabra:
                            self.diccionario_palabras_validas.add(palabra)
                
                self.label_diccionario.config(
                    text=f"✅ Diccionario cargado: {len(self.diccionario_palabras_validas)} palabras",
                    fg='#27ae60'
                )
                self.btn_analizar.config(state=tk.NORMAL)
                self.barra_estado.config(text=f"Diccionario cargado: {len(self.diccionario_palabras_validas)} palabras")
                messagebox.showinfo("Éxito", f"Diccionario cargado correctamente\n{len(self.diccionario_palabras_validas)} palabras")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar diccionario:\n{str(e)}")
                self.barra_estado.config(text="Error al cargar diccionario")
    
    def cargar_texto(self):
        """Carga texto desde un archivo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar Texto de Entrada",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            try:
                with open(archivo, 'r', encoding='utf-8') as f:
                    texto = f.read()
                self.texto_entrada.delete(1.0, tk.END)
                self.texto_entrada.insert(1.0, texto)
                self.barra_estado.config(text=f"Texto cargado: {len(texto)} caracteres")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar texto:\n{str(e)}")
    
    def limpiar_entrada(self):
        """Limpia el área de texto de entrada"""
        self.texto_entrada.delete(1.0, tk.END)
        self.barra_estado.config(text="Área de entrada limpiada")
    
    def limpiar_resultados(self):
        """Limpia la tabla de resultados y estadísticas"""
        self.tabla_tokens.delete(*self.tabla_tokens.get_children())
        self.tokens_clasificados.clear()
        for tipo in self.estadisticas:
            self.estadisticas[tipo] = 0
        self.actualizar_estadisticas()
        self.barra_estado.config(text="Resultados limpiados")
    
    def preprocesar_texto(self, texto):
        """Preprocesa el texto y devuelve lista de lexemas"""
        texto = texto.lower()
        patron_tokenizacion = r'[a-záéíóúüñ]+|\d+|[.,;:¿?¡!]'
        lexemas = re.findall(patron_tokenizacion, texto)
        return lexemas
    
    def clasificar_lexema(self, lexema):
        """Clasifica un lexema según las reglas del AFD"""
        if lexema in self.diccionario_palabras_validas:
            return 'PALABRA_VALIDA_ESPANOL'
        
        if self.ER_PUNTUACION.match(lexema):
            return 'PUNTUACION'
        
        if self.ER_DIGITO.match(lexema):
            return 'DIGITO'
        
        return 'ERROR_ORTOGRAFICO'
    
    def analizar_texto_thread(self):
        """Ejecuta el análisis en un hilo separado"""
        if not self.diccionario_palabras_validas:
            messagebox.showwarning("Advertencia", "Debe cargar un diccionario primero")
            return
        
        texto = self.texto_entrada.get(1.0, tk.END).strip()
        if not texto:
            messagebox.showwarning("Advertencia", "No hay texto para analizar")
            return
        
        self.btn_analizar.config(state=tk.DISABLED, text="⏳ Analizando...")
        self.barra_estado.config(text="Analizando texto...")
        
        thread = threading.Thread(target=self.analizar_texto)
        thread.daemon = True
        thread.start()
    
    def analizar_texto(self):
        """Analiza el texto y muestra resultados"""
        try:
            texto = self.texto_entrada.get(1.0, tk.END).strip()
            
            self.tokens_clasificados.clear()
            for tipo in self.estadisticas:
                self.estadisticas[tipo] = 0
            
            lexemas = self.preprocesar_texto(texto)
            
            for lexema in lexemas:
                tipo_token = self.clasificar_lexema(lexema)
                self.tokens_clasificados.append((tipo_token, lexema))
                self.estadisticas[tipo_token] += 1
            
            self.root.after(0, self.mostrar_resultados)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Error durante el análisis:\n{str(e)}"))
        finally:
            self.root.after(0, lambda: self.btn_analizar.config(state=tk.NORMAL, text="▶️ ANALIZAR TEXTO"))
    
    def mostrar_resultados(self):
        """Muestra los resultados en la tabla"""
        self.tabla_tokens.delete(*self.tabla_tokens.get_children())
        
        for i, (tipo, lexema) in enumerate(self.tokens_clasificados, 1):
            self.tabla_tokens.insert(
                '',
                tk.END,
                values=(i, tipo, lexema),
                tags=(tipo,)
            )
        
        self.actualizar_estadisticas()
        
        total = len(self.tokens_clasificados)
        errores = self.estadisticas['ERROR_ORTOGRAFICO']
        self.barra_estado.config(
            text=f"Análisis completado: {total} tokens procesados, {errores} errores encontrados"
        )
        
        messagebox.showinfo("Análisis Completado", 
                           f"Tokens procesados: {total}\n"
                           f"Palabras válidas: {self.estadisticas['PALABRA_VALIDA_ESPANOL']}\n"
                           f"Errores ortográficos: {errores}\n"
                           f"Signos de puntuación: {self.estadisticas['PUNTUACION']}\n"
                           f"Dígitos: {self.estadisticas['DIGITO']}")
    
    def actualizar_estadisticas(self):
        """Actualiza los widgets de estadísticas"""
        total = sum(self.estadisticas.values())
        
        for tipo, widgets in self.stats_widgets.items():
            cantidad = self.estadisticas[tipo]
            porcentaje = (cantidad / total * 100) if total > 0 else 0
            
            widgets['valor'].config(text=str(cantidad))
            widgets['porcentaje'].config(text=f"{porcentaje:.1f}%")
        
        self.label_total.config(text=str(total))
    
    def guardar_resultados(self):
        """Guarda los resultados en un archivo"""
        if not self.tokens_clasificados:
            messagebox.showwarning("Advertencia", "No hay resultados para guardar")
            return
        
        archivo = filedialog.asksaveasfilename(
            title="Guardar Resultados",
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            try:
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write(f"{'Token':<30} {'Lexema':<20}\n")
                    f.write("=" * 50 + "\n")
                    
                    for tipo_token, lexema in self.tokens_clasificados:
                        f.write(f"{tipo_token:<30} {lexema:<20}\n")
                    
                    f.write("\n" + "=" * 50 + "\n")
                    f.write("ESTADÍSTICAS DEL ANÁLISIS\n")
                    f.write("=" * 50 + "\n")
                    for tipo, cantidad in self.estadisticas.items():
                        f.write(f"{tipo:<30} {cantidad}\n")
                    f.write(f"{'TOTAL':<30} {sum(self.estadisticas.values())}\n")
                
                messagebox.showinfo("Éxito", f"Resultados guardados en:\n{archivo}")
                self.barra_estado.config(text=f"Resultados guardados: {archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar archivo:\n{str(e)}")


def main():
    """Función principal"""
    root = tk.Tk()
    app = AnalizadorLexicoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()