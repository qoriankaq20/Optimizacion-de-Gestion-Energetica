
# =============================================================================
#  OPTIMIZACION DE GESTION ENERGETICA EN MICROREDES INTELIGENTES MEDIANTE
#  PROGRAMACION DINAMICA Y ALGORITMO VORAZ
#  Examen Final - Grupo N° 07 
# =============================================================================

import random
import time
import tracemalloc
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# ---------------------------------------------------------
# Datos del problema
# ---------------------------------------------------------
CAPACIDAD_KWH = 140          # Capacidad máxima del sistema de almacenamiento (kWh)
BLOQUES = [                  # (sector, tamaño en kWh, ahorro en USD)
    ("Hospital", 20, 100),
    ("Industria", 30, 140),
    ("Comercio", 50, 200),
    ("Residencial", 40, 170),
    ("Bombeo de agua", 60, 240),
    ("Escuela", 25, 110),
    ("Alumbrado público", 35, 150),
]
REPETICIONES = 200           # Ejecuciones para promediar el tiempo (ms)
TAMANOS_PRUEBA = [10, 50, 200, 500, 1000]   # Número de bloques en la prueba de escalabilidad

# Paleta de la interfaz
COLOR_FONDO = "#f1f5f9"
COLOR_ENCABEZADO = "#063022"
COLOR_ACENTO = "#076c8e"
COLOR_DP = "#3525eb"
COLOR_VORAZ = "#f59e0b"


# =============================================================================
# TÉCNICA 1: PROGRAMACIÓN DINÁMICA 
# =============================================================================
def resolver_dp(pesos, valores, capacidad):
    """Programación Dinámica: tabla dp[i][c] con el máximo ahorro usando
    los primeros i bloques y una capacidad c. Complejidad O(n·W)."""
    n = len(pesos)
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]

    # llenado de la tabla (cada subproblema se resuelve una sola vez)

    for i in range(1, n + 1):
        peso, valor = pesos[i - 1], valores[i - 1]
        for c in range(capacidad + 1):
            dp[i][c] = dp[i - 1][c]                      # No incluir el bloque
            if peso <= c:                                # Incluirlo si cabe
                dp[i][c] = max(dp[i][c], dp[i - 1][c - peso] + valor)

    # recorrido hacia atrás para identificar los bloques elegidos

    c, seleccionados = capacidad, []
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            seleccionados.append(i - 1)
            c -= pesos[i - 1]

    return dp[n][capacidad], sorted(seleccionados)

# =============================================================================
# TÉCNICA 2: ALGORITMO VORAZ
# =============================================================================

def resolver_voraz(pesos, valores, capacidad):
    """Algoritmo Voraz: acepta los bloques por densidad de ahorro (USD/kWh)
    de mayor a menor mientras quepan. Complejidad O(n log n)."""
     # ordenar los bloques por densidad de ahorro, de mayor a menor
    orden = sorted(range(len(pesos)),
                   key=lambda i: valores[i] / pesos[i], reverse=True)
     # aceptar cada bloque que todavía cabe en la capacidad restante
    ahorro, usado, seleccionados = 0, 0, []
    for i in orden:
        if usado + pesos[i] <= capacidad:
            usado += pesos[i]
            ahorro += valores[i]
            seleccionados.append(i)

    return ahorro, sorted(seleccionados)
#----------------------------------------------------------------------------
# EJECUCIÓN PASO A PASO (apoyo didáctico: tabla de la PD y decisiones del voraz)
#----------------------------------------------------------------------------
def construir_tabla_dp(pesos, valores, capacidad):
    """Misma lógica de resolver_dp, pero devuelve la tabla completa para mostrarla."""
    n = len(pesos)
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        peso, valor = pesos[i - 1], valores[i - 1]
        for c in range(capacidad + 1):
            dp[i][c] = dp[i - 1][c]
            if peso <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - peso] + valor)
    return dp


def recorrido_dp(dp, pesos, capacidad):
    """Recorre la tabla hacia atrás. Devuelve (sector i, elegido, c_antes, c_después)."""
    c, pasos = capacidad, []
    for i in range(len(pesos), 0, -1):
        elegido = dp[i][c] != dp[i - 1][c]
        c_antes = c
        if elegido:
            c -= pesos[i - 1]
        pasos.append((i, elegido, c_antes, c))
    return pasos


def pasos_voraz(pesos, valores, capacidad):
    """Devuelve (n.º de paso, índice, acepta, energía usada, ahorro acumulado)."""
    orden = sorted(range(len(pesos)),
                   key=lambda i: valores[i] / pesos[i], reverse=True)
    pasos, usado, ahorro = [], 0, 0
    for k, i in enumerate(orden, start=1):
        acepta = usado + pesos[i] <= capacidad
        if acepta:
            usado += pesos[i]
            ahorro += valores[i]
        pasos.append((k, i, acepta, usado, ahorro))
    return pasos

# ---------------------------------------------------------
# Medición de rendimiento
# ---------------------------------------------------------
@dataclass
class Resultado:
    nombre: str
    ahorro: int
    seleccionados: list
    kwh_usados: int
    tiempo_ms: float
    memoria_kb: float


def medir(nombre, algoritmo, pesos, valores, capacidad):
    """Ejecuta el algoritmo y devuelve su solución, tiempo y memoria pico.
    Tiempo y memoria se miden por separado: tracemalloc ralentiza la ejecución."""
    inicio = time.perf_counter()
    for _ in range(REPETICIONES):
        algoritmo(pesos, valores, capacidad)
    tiempo_ms = (time.perf_counter() - inicio) * 1000 / REPETICIONES

    tracemalloc.start()
    ahorro, seleccionados = algoritmo(pesos, valores, capacidad)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    kwh_usados = sum(pesos[i] for i in seleccionados)
    return Resultado(nombre, ahorro, seleccionados, kwh_usados,
                     tiempo_ms, pico / 1024)


def prueba_escalabilidad(tamanos, capacidad):
    """Compara ambos algoritmos con cantidades crecientes de bloques generados
    al azar (semilla fija para que los resultados se puedan repetir)."""
    azar = random.Random(42)
    filas = []

    for n in tamanos:
        pesos = [azar.randint(10, 60) for _ in range(n)]
        valores = [azar.randint(50, 250) for _ in range(n)]
        repeticiones = max(3, 2000 // n)      # Menos repeticiones si n es grande

        tiempos = []
        for algoritmo in (resolver_dp, resolver_voraz):
            inicio = time.perf_counter()
            for _ in range(repeticiones):
                ahorro, _ = algoritmo(pesos, valores, capacidad)
            tiempos.append((time.perf_counter() - inicio) * 1000 / repeticiones)
            if algoritmo is resolver_dp:
                ahorro_dp = ahorro
        filas.append((n, tiempos[0], tiempos[1], ahorro_dp, ahorro))

    return filas   # (n, tiempo_dp_ms, tiempo_voraz_ms, ahorro_dp, ahorro_voraz)


# ---------------------------------------------------------
# Interfaz gráfica
# ---------------------------------------------------------
class SmartGridApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión energética en microredes inteligentes")
        self.root.geometry("1400x800")
        self.root.minsize(1300, 740)
        self.root.configure(bg=COLOR_FONDO)

        self.nombres = [b[0] for b in BLOQUES]
        self.pesos = [b[1] for b in BLOQUES]
        self.valores = [b[2] for b in BLOQUES]

        self._configurar_estilos()
        self._crear_encabezado()
        self._crear_panel_control()
        self._crear_tablas()
        self._crear_graficos()

    def _configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("TFrame", background=COLOR_FONDO)
        estilo.configure("TLabelframe", background=COLOR_FONDO)
        estilo.configure("TLabelframe.Label", background=COLOR_FONDO,
                         font=("Segoe UI", 10, "bold"))
        estilo.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        estilo.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        estilo.configure("Accent.TButton", font=("Segoe UI", 11, "bold"),
                         background=COLOR_ACENTO, foreground="white", padding=(18, 8))
        estilo.map("Accent.TButton", background=[("active", "#1dacd8")])

    def _crear_encabezado(self):
        marco = tk.Frame(self.root, bg=COLOR_ENCABEZADO, pady=14)
        marco.pack(fill=tk.X)
        tk.Label(marco, text="OPTIMIZACIÓN DE GESTIÓN ENERGÉTICA EN MICROREDES INTELIGENTES",
                 font=("Segoe UI", 14, "bold"), fg="#f8fafc",
                 bg=COLOR_ENCABEZADO).pack()
        tk.Label(marco, text=f"Programación Dinámica vs. Algoritmo Voraz  |  "
                             f"Capacidad del ESS: {CAPACIDAD_KWH} kWh",
                 font=("Segoe UI", 10), fg="#cbd5e1",
                 bg=COLOR_ENCABEZADO).pack(pady=(2, 0))

    def _crear_panel_control(self):
        marco = ttk.Frame(self.root, padding=(0, 14, 0, 4))
        marco.pack()
        ttk.Button(marco, text="VER PASO A PASO", style="Accent.TButton",
                   command=self.ver_paso_a_paso).pack(side=tk.LEFT, padx=6)
        ttk.Button(marco, text="EJECUTAR COMPARATIVA", style="Accent.TButton",
                   command=self.ejecutar_comparativa).pack(side=tk.LEFT, padx=6)
        ttk.Button(marco, text="PRUEBA DE ESCALABILIDAD", style="Accent.TButton",
                   command=self.ejecutar_escalabilidad).pack(side=tk.LEFT, padx=6)
        
        self.lbl_resumen = tk.Label(
            self.root, bg=COLOR_FONDO, fg="#062e18", font=("Segoe UI", 10),
            text="Presione el botón para comparar ambos algoritmos.")
        self.lbl_resumen.pack(pady=(4, 0))

    @staticmethod
    def _crear_tabla(padre, columnas, filas):
        """Crea un Treeview con columnas (id, título, ancho)."""
        tabla = ttk.Treeview(padre, columns=[c[0] for c in columnas],
                             show="headings", height=filas, selectmode="none")
        for id_col, titulo, ancho in columnas:
            tabla.heading(id_col, text=titulo)
            tabla.column(id_col, width=ancho, anchor="center")
        return tabla

    def _crear_tablas(self):
        contenedor = ttk.Frame(self.root, padding=(16, 10))
        contenedor.pack(fill=tk.X)
        contenedor.columnconfigure(1, weight=1)

        # Bloques de energía solicitados
        marco_datos = ttk.LabelFrame(contenedor, text="Bloques de energía solicitados",
                                     padding=8)
        marco_datos.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        tabla_datos = self._crear_tabla(marco_datos, [
            ("bloque", "Sector", 130), ("kwh", "kWh", 60),
            ("ahorro", "Ahorro (USD)", 100), ("densidad", "USD/kWh", 80),
        ], filas=len(BLOQUES))
        tabla_datos.pack()
        for nombre, peso, valor in BLOQUES:
            tabla_datos.insert("", tk.END,
                               values=(nombre, peso, valor, f"{valor / peso:.2f}"))

        # Resultados comparativos
        marco_res = ttk.LabelFrame(contenedor, text="Resultados comparativos", padding=8)
        marco_res.grid(row=0, column=1, sticky="nsew")
        self.tabla_resultados = self._crear_tabla(marco_res, [
            ("metodo", "Método", 170), ("ahorro", "Ahorro (USD)", 100),
            ("kwh", "Uso (kWh)", 80), ("bloques", "Bloques elegidos", 290),
            ("tiempo", "Tiempo (ms)", 95), ("memoria", "Memoria (KB)", 105),
            ("optimalidad", "Optimalidad", 100),
        ], filas=2)
        self.tabla_resultados.pack(fill=tk.X)

    def _crear_graficos(self):
        marco = ttk.Frame(self.root, padding=(16, 0, 16, 12))
        marco.pack(fill=tk.BOTH, expand=True)

        self.figura = Figure(figsize=(10, 3.4), dpi=100, facecolor=COLOR_FONDO)
        self.lienzo = FigureCanvasTkAgg(self.figura, master=marco)
        self.lienzo.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _abrir_ventana(self, titulo):
        self.root.update_idletasks()
        ventana = tk.Toplevel(self.root)
        ventana.title(titulo)
        ventana.configure(bg=COLOR_FONDO)
        ventana.transient(self.root)
        ventana.geometry(f"{self.root.winfo_width()}x{self.root.winfo_height()}"
                         f"+{self.root.winfo_x()}+{self.root.winfo_y()}")
        ttk.Button(ventana, text="VOLVER", style="Accent.TButton",
                   command=ventana.destroy).pack(side=tk.BOTTOM, pady=(0, 12))
        return ventana

    def ver_paso_a_paso(self):
        ventana = self._abrir_ventana("Ejecución paso a paso")

        pestanas = ttk.Notebook(ventana)
        pestanas.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        self._pestana_dp(pestanas)
        self._pestana_voraz(pestanas)

    def _pestana_dp(self, pestanas):
        marco = ttk.Frame(pestanas, padding=12)
        pestanas.add(marco, text="Programación Dinámica")

        n = len(self.pesos)
        dp = construir_tabla_dp(self.pesos, self.valores, CAPACIDAD_KWH)
        pasos = recorrido_dp(dp, self.pesos, CAPACIDAD_KWH)
        ruta = {(i, c_antes) for i, _, c_antes, _ in pasos}
        ruta.add((0, pasos[-1][3]))
        elegidos = {(i, c_antes) for i, elegido, c_antes, _ in pasos if elegido}

        tk.Label(marco, bg=COLOR_FONDO, font=("Segoe UI", 10), anchor="w",
                 text="Tabla dp[i][c]: máximo ahorro (USD) con los primeros i sectores y c kWh. "
                      "Se calcula para cada kWh; aquí se muestra cada 10 kWh.").pack(anchor="w")

        cuadricula = tk.Frame(marco, bg=COLOR_FONDO)
        cuadricula.pack(anchor="w", pady=8)
        columnas = list(range(0, CAPACIDAD_KWH + 1, 10))

        tk.Label(cuadricula, text="Sector \\ kWh", font=("Segoe UI", 9, "bold"),
                 bg="#e2e8f0", width=18, relief="solid", bd=1).grid(row=0, column=0)
        for j, c in enumerate(columnas, start=1):
            tk.Label(cuadricula, text=c, font=("Segoe UI", 9, "bold"), bg="#e2e8f0",
                     width=6, relief="solid", bd=1).grid(row=0, column=j)

        filas = ["Sin sectores"] + self.nombres
        for i, nombre in enumerate(filas):
            tk.Label(cuadricula, text=nombre, font=("Segoe UI", 9), anchor="w",
                     bg="white", width=18, relief="solid", bd=1).grid(row=i + 1, column=0)
            for j, c in enumerate(columnas, start=1):
                fondo = "#86efac" if (i, c) in elegidos else (
                        "#dcfce7" if (i, c) in ruta else "white")
                tk.Label(cuadricula, text=dp[i][c], font=("Segoe UI", 9), bg=fondo,
                         width=6, relief="solid", bd=1).grid(row=i + 1, column=j)

        tk.Label(marco, bg=COLOR_FONDO, font=("Segoe UI", 9), anchor="w",
                 text="Verde intenso: celda donde se elige el sector.  "
                      "Verde claro: camino recorrido al leer la tabla hacia atrás.").pack(anchor="w")

        lineas = [f"Se lee la tabla desde dp[{n}][{CAPACIDAD_KWH}] = ${dp[n][CAPACIDAD_KWH]} hacia atrás:"]
        for i, elegido, c_antes, c_despues in pasos:
            nombre = self.nombres[i - 1]
            if elegido:
                lineas.append(f"  {nombre}: dp[{i}][{c_antes}] = {dp[i][c_antes]} ≠ "
                              f"dp[{i - 1}][{c_antes}] = {dp[i - 1][c_antes]}  →  SE ELIGE "
                              f"(capacidad {c_antes} → {c_despues} kWh)")
            else:
                lineas.append(f"  {nombre}: dp[{i}][{c_antes}] = {dp[i][c_antes]} = "
                              f"dp[{i - 1}][{c_antes}]  →  no se elige")

        texto = tk.Text(marco, height=len(lineas), font=("Consolas", 10), bg="white",
                        relief="solid", bd=1, wrap="none")
        texto.insert("1.0", "\n".join(lineas))
        texto.config(state="disabled")
        texto.pack(fill=tk.X, pady=(10, 0))

    def _pestana_voraz(self, pestanas):
        marco = ttk.Frame(pestanas, padding=12)
        pestanas.add(marco, text="Algoritmo Voraz")

        pasos = pasos_voraz(self.pesos, self.valores, CAPACIDAD_KWH)
        tk.Label(marco, bg=COLOR_FONDO, font=("Segoe UI", 10), anchor="w",
                 text="Sectores ordenados por densidad de ahorro (USD/kWh), de mayor a menor. "
                      "Cada uno se acepta solo si cabe.").pack(anchor="w", pady=(0, 8))

        tabla = self._crear_tabla(marco, [
            ("paso", "Paso", 60), ("sector", "Sector", 150), ("kwh", "kWh", 70),
            ("ahorro", "Ahorro (USD)", 100), ("dens", "USD/kWh", 80),
            ("decision", "Decisión", 250), ("usado", "Energía usada (kWh)", 150),
            ("acum", "Ahorro acumulado (USD)", 170),
        ], filas=len(pasos))
        tabla.tag_configure("acepta", background="#dcfce7")
        tabla.tag_configure("rechaza", background="#fee2e2")
        tabla.pack(fill=tk.X)

        for k, i, acepta, usado, ahorro in pasos:
            peso, valor = self.pesos[i], self.valores[i]
            decision = ("Acepta (cabe)" if acepta else
                        f"Rechaza ({usado + peso} kWh excede {CAPACIDAD_KWH})")
            tabla.insert("", tk.END, tags=("acepta" if acepta else "rechaza",), values=(
                k, self.nombres[i], peso, valor, f"{valor / peso:.2f}",
                decision, usado, ahorro))

        k, i, acepta, usado, ahorro = pasos[-1]
        tk.Label(marco, bg=COLOR_FONDO, font=("Segoe UI", 10, "bold"), anchor="w",
                 text=f"Resultado: ahorro de ${ahorro} usando {usado} kWh de {CAPACIDAD_KWH} kWh "
                      f"({CAPACIDAD_KWH - usado} kWh sin aprovechar).").pack(anchor="w", pady=(10, 0))

    def ejecutar_comparativa(self):
        args = (self.pesos, self.valores, CAPACIDAD_KWH)
        dp = medir("Programación Dinámica", resolver_dp, *args)
        voraz = medir("Algoritmo Voraz", resolver_voraz, *args)

        self._mostrar_resultados(dp, voraz)
        self._dibujar_graficos(dp, voraz)

    def ejecutar_escalabilidad(self):
        self.root.config(cursor="watch")
        self.root.update()                      # Muestra el cursor de espera
        filas = prueba_escalabilidad(TAMANOS_PRUEBA, CAPACIDAD_KWH)
        self.root.config(cursor="")

        ventana = self._abrir_ventana("Prueba de escalabilidad")

        tabla = self._crear_tabla(ventana, [
            ("n", "Bloques (n)", 100), ("t_dp", "Tiempo PD (ms)", 130),
            ("t_vz", "Tiempo Voraz (ms)", 140), ("a_dp", "Ahorro PD (USD)", 130),
            ("a_vz", "Ahorro Voraz (USD)", 140), ("opt", "Optimalidad", 100),
        ], filas=len(filas))
        tabla.pack(padx=16, pady=(16, 8))
        for n, t_dp, t_vz, a_dp, a_vz in filas:
            tabla.insert("", tk.END, values=(
                n, f"{t_dp:.4f}", f"{t_vz:.4f}", f"${a_dp}", f"${a_vz}",
                f"{a_vz / a_dp * 100:.1f}%"))

        figura = Figure(figsize=(7, 3.4), dpi=100, facecolor=COLOR_FONDO)
        eje = figura.add_subplot(1, 1, 1)
        tamanos = [f[0] for f in filas]
        eje.plot(tamanos, [f[1] for f in filas], marker="o", color=COLOR_DP,
                 label="Programación Dinámica")
        eje.plot(tamanos, [f[2] for f in filas], marker="o", color=COLOR_VORAZ,
                 label="Voraz")
        eje.set_yscale("log")                   # Escala logarítmica: los tiempos difieren mucho
        eje.set_xlabel("Número de bloques (n)")
        eje.set_ylabel("Tiempo (ms)")
        eje.set_title("Crecimiento del tiempo de ejecución", fontsize=10, fontweight="bold")
        eje.set_facecolor(COLOR_FONDO)
        eje.grid(True, alpha=0.3)
        eje.legend()
        figura.tight_layout()

        lienzo = FigureCanvasTkAgg(figura, master=ventana)
        lienzo.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))
        lienzo.draw()


    def _mostrar_resultados(self, dp, voraz):
        self.tabla_resultados.delete(*self.tabla_resultados.get_children())

        for r in (dp, voraz):
            optimalidad = r.ahorro / dp.ahorro * 100     # La PD es la referencia óptima
            bloques = ", ".join(self.nombres[i] for i in r.seleccionados)
            self.tabla_resultados.insert("", tk.END, values=(
                r.nombre, f"${r.ahorro}", r.kwh_usados, bloques,
                f"{r.tiempo_ms:.4f}", f"{r.memoria_kb:.1f}", f"{optimalidad:.1f}%"))

        perdida = dp.ahorro - voraz.ahorro
        porcentaje = perdida / dp.ahorro * 100
        self.lbl_resumen.config(
            text=f"El algoritmo voraz deja de ahorrar ${perdida} ({porcentaje:.1f}%) "
                 f"respecto al óptimo de la Programación Dinámica.",
            font=("Segoe UI", 10, "bold"))

    def _dibujar_graficos(self, dp, voraz):
        self.figura.clear()
        metricas = [
            ("Ahorro económico (USD)", dp.ahorro, voraz.ahorro, "{:.0f}"),
            ("Tiempo de ejecución (ms)", dp.tiempo_ms, voraz.tiempo_ms, "{:.4f}"),
            ("Memoria pico (KB)", dp.memoria_kb, voraz.memoria_kb, "{:.1f}"),
        ]

        for pos, (titulo, valor_dp, valor_vz, formato) in enumerate(metricas, start=1):
            eje = self.figura.add_subplot(1, 3, pos)
            barras = eje.bar(["Prog. Dinámica", "Voraz"], [valor_dp, valor_vz],
                             color=[COLOR_DP, COLOR_VORAZ], width=0.55)
            eje.bar_label(barras, labels=[formato.format(valor_dp), formato.format(valor_vz)],
                          padding=3, fontsize=9)
            eje.set_title(titulo, fontsize=10, fontweight="bold")
            eje.tick_params(labelsize=9)
            eje.margins(y=0.18)
            eje.set_facecolor(COLOR_FONDO)
            eje.spines[["top", "right"]].set_visible(False)

        self.figura.tight_layout()
        self.lienzo.draw()


# ---------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------
if __name__ == "__main__":
    ventana = tk.Tk()
    SmartGridApp(ventana)
    ventana.mainloop()