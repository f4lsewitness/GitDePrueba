"""
Simulador de Maquina de Turing
Proyecto de Gramatica y Lenguajes Formales

Modos disponibles:
  - a^n b^n            (una cinta)
  - a^n b^n            (multicinta, 2 cintas)
  - a^n b^n c^n        (una cinta)
  - a^n b^n c^n        (multicinta, 3 cintas)
  - Parentesis balanceados
  - (ab)^n             (iteraciones de ab)
  - Palindromos sobre {a, b}
  - Igual numero de a y b

Interfaz grafica en Tkinter (libreria estandar de Python, no requiere instalar nada).
Dibuja la(s) cinta(s), el/los cabezal(es) y muestra cada descripcion instantanea paso a paso.
"""

import tkinter as tk
from tkinter import messagebox

B = "B"
EST_INI_1 = "q0"
ACEPTA = {"qaccept", "pacc"}

# ===========================================================================
#  MAQUINAS DE UNA CINTA   delta: (estado, simbolo) -> (estado', escribe, mueve)
# ===========================================================================
DELTA_AB = {
    ("q0", "a"): ("q1", "X", "R"), ("q0", "Y"): ("q3", "Y", "R"),
    ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "b"): ("q2", "Y", "L"),
    ("q2", "a"): ("q2", "a", "L"), ("q2", "Y"): ("q2", "Y", "L"), ("q2", "X"): ("q0", "X", "R"),
    ("q3", "Y"): ("q3", "Y", "R"), ("q3", "B"): ("qaccept", "B", "R"),
}

DELTA_ABC = {
    ("q0", "a"): ("q1", "X", "R"), ("q0", "Y"): ("q4", "Y", "R"),
    ("q1", "a"): ("q1", "a", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "b"): ("q2", "Y", "R"),
    ("q2", "b"): ("q2", "b", "R"), ("q2", "Z"): ("q2", "Z", "R"), ("q2", "c"): ("q3", "Z", "L"),
    ("q3", "a"): ("q3", "a", "L"), ("q3", "b"): ("q3", "b", "L"), ("q3", "Y"): ("q3", "Y", "L"),
    ("q3", "Z"): ("q3", "Z", "L"), ("q3", "X"): ("q0", "X", "R"),
    ("q4", "Y"): ("q4", "Y", "R"), ("q4", "Z"): ("q4", "Z", "R"), ("q4", "B"): ("qaccept", "B", "R"),
}

# Parentesis balanceados (alfabeto: ( ) )
DELTA_PAR = {
    ("q0", "("): ("q0", "(", "R"), ("q0", "x"): ("q0", "x", "R"),
    ("q0", ")"): ("q1", "x", "L"), ("q0", "B"): ("q2", "B", "L"),
    ("q1", "x"): ("q1", "x", "L"), ("q1", "("): ("q0", "x", "R"),
    ("q2", "x"): ("q2", "x", "L"), ("q2", "B"): ("qaccept", "B", "R"),
}

# (ab)^n  con n >= 1
DELTA_ABN = {
    ("q0", "a"): ("q1", "a", "R"),
    ("q1", "b"): ("q2", "b", "R"),
    ("q2", "a"): ("q1", "a", "R"),
    ("q2", "B"): ("qaccept", "B", "R"),
}

# Palindromos sobre {a, b}
DELTA_PAL = {
    ("q0", "a"): ("qa", "B", "R"), ("q0", "b"): ("qb", "B", "R"), ("q0", "B"): ("qaccept", "B", "R"),
    ("qa", "a"): ("qa", "a", "R"), ("qa", "b"): ("qa", "b", "R"), ("qa", "B"): ("qa2", "B", "L"),
    ("qa2", "a"): ("q3", "B", "L"), ("qa2", "B"): ("qaccept", "B", "R"),
    ("qb", "a"): ("qb", "a", "R"), ("qb", "b"): ("qb", "b", "R"), ("qb", "B"): ("qb2", "B", "L"),
    ("qb2", "b"): ("q3", "B", "L"), ("qb2", "B"): ("qaccept", "B", "R"),
    ("q3", "a"): ("q3", "a", "L"), ("q3", "b"): ("q3", "b", "L"), ("q3", "B"): ("q0", "B", "R"),
}

# Igual numero de a y b (en cualquier orden)
DELTA_EQ = {
    ("q0", "a"): ("q1", "X", "R"), ("q0", "b"): ("q0", "b", "R"), ("q0", "X"): ("q0", "X", "R"),
    ("q0", "B"): ("q3", "B", "L"),
    ("q1", "a"): ("q1", "a", "R"), ("q1", "X"): ("q1", "X", "R"), ("q1", "b"): ("q4", "X", "L"),
    ("q1", "B"): ("q2", "B", "L"),
    ("q2", "a"): ("q2", "a", "L"), ("q2", "X"): ("q2", "X", "L"), ("q2", "b"): ("q4", "X", "L"),
    ("q4", "a"): ("q4", "a", "L"), ("q4", "b"): ("q4", "b", "L"), ("q4", "X"): ("q4", "X", "L"),
    ("q4", "B"): ("q0", "B", "R"),
    ("q3", "X"): ("q3", "X", "L"), ("q3", "B"): ("qaccept", "B", "R"),
}


class MaquinaUnaCinta:
    def __init__(self, cadena, delta):
        self.cinta = list(cadena) if cadena else [B]
        self.pos = 0
        self.estado = EST_INI_1
        self.delta = delta
        self.detenida = False
        self.aceptada = False

    def descripcion_instantanea(self):
        izq = "".join(self.cinta[:self.pos])
        der = "".join(self.cinta[self.pos:]) or B
        return f"{izq} {self.estado} {der}".strip()

    def paso(self):
        if self.detenida:
            return
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True; return
        sim = self.cinta[self.pos] if 0 <= self.pos < len(self.cinta) else B
        clave = (self.estado, sim)
        if clave not in self.delta:
            self.detenida = True; self.aceptada = False; return
        nuevo, escribe, mueve = self.delta[clave]
        if 0 <= self.pos < len(self.cinta):
            self.cinta[self.pos] = escribe
        else:
            self.cinta.append(escribe)
        self.estado = nuevo
        self.pos += 1 if mueve == "R" else -1
        if self.pos < 0:
            self.cinta.insert(0, B); self.pos = 0
        if self.pos >= len(self.cinta):
            self.cinta.append(B)
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True

    def cintas(self):
        return [(self.cinta, self.pos, "Cinta")]


class MaquinaMulti2:
    """a^n b^n multicinta: cinta 1 entrada, cinta 2 contador."""
    def __init__(self, cadena):
        self.c1 = list(cadena) if cadena else [B]
        self.c2 = [B]
        self.p1 = 0; self.p2 = 0
        self.estado = "p0"
        self.detenida = False; self.aceptada = False

    def _delta(self, e, s1, s2):
        if e == "p0":
            if s1 == "a": return ("p0", ("a", "1"), ("R", "R"))
            if s1 == "b": return ("rew", ("b", s2), ("S", "L"))
            return None
        if e == "rew":
            if s2 == "1": return ("rew", (s1, "1"), ("S", "L"))
            if s2 == B:  return ("p1", (s1, B), ("S", "R"))
            return None
        if e == "p1":
            if s1 == "b":
                if s2 == "1": return ("p1", ("b", "1"), ("R", "R"))
                return None
            if s1 == B:
                if s2 == B: return ("pacc", (B, B), ("S", "S"))
                return None
            return None
        return None

    def descripcion_instantanea(self):
        def fmt(c, p):
            izq = "".join(c[:p]); der = "".join(c[p:]) or B
            return f"{izq}[{der[0]}]{der[1:]}"
        return f"estado {self.estado} | c1: {fmt(self.c1,self.p1)}  c2: {fmt(self.c2,self.p2)}"

    def paso(self):
        if self.detenida:
            return
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True; return
        s1 = self.c1[self.p1] if 0 <= self.p1 < len(self.c1) else B
        s2 = self.c2[self.p2] if 0 <= self.p2 < len(self.c2) else B
        r = self._delta(self.estado, s1, s2)
        if r is None:
            self.detenida = True; self.aceptada = False; return
        nuevo, (w1, w2), (m1, m2) = r
        if 0 <= self.p1 < len(self.c1): self.c1[self.p1] = w1
        else: self.c1.append(w1)
        if 0 <= self.p2 < len(self.c2): self.c2[self.p2] = w2
        else: self.c2.append(w2)
        self.estado = nuevo
        self.p1 = _mover(self.c1, self.p1, m1)
        self.p2 = _mover(self.c2, self.p2, m2)
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True

    def cintas(self):
        return [(self.c1, self.p1, "Cinta 1 (entrada)"),
                (self.c2, self.p2, "Cinta 2 (contador)")]


class MaquinaMulti3:
    """a^n b^n c^n multicinta: cinta 1 entrada, cintas 2 y 3 contadores."""
    def __init__(self, cadena):
        self.c1 = list(cadena) if cadena else [B]
        self.c2 = [B]; self.c3 = [B]
        self.p1 = 0; self.p2 = 0; self.p3 = 0
        self.estado = "p0"
        self.detenida = False; self.aceptada = False

    def _delta(self, e, s1, s2, s3):
        if e == "p0":
            if s1 == "a": return ("p0", ("a", "1", s3), ("R", "R", "S"))
            if s1 == "b": return ("rew2", ("b", s2, s3), ("S", "L", "S"))
            return None
        if e == "rew2":
            if s2 == "1": return ("rew2", (s1, "1", s3), ("S", "L", "S"))
            if s2 == B:  return ("p1", (s1, B, s3), ("S", "R", "S"))
            return None
        if e == "p1":
            if s1 == "b": return ("p1", ("b", s2, "1"), ("R", "S", "R"))
            if s1 == "c": return ("rew3", ("c", s2, s3), ("S", "S", "L"))
            return None
        if e == "rew3":
            if s3 == "1": return ("rew3", (s1, s2, "1"), ("S", "S", "L"))
            if s3 == B:  return ("p2", (s1, s2, B), ("S", "S", "R"))
            return None
        if e == "p2":
            if s1 == "c":
                if s2 == "1" and s3 == "1": return ("p2", ("c", "1", "1"), ("R", "R", "R"))
                return None
            if s1 == B:
                if s2 == B and s3 == B: return ("pacc", (B, B, B), ("S", "S", "S"))
                return None
            return None
        return None

    def descripcion_instantanea(self):
        def fmt(c, p):
            izq = "".join(c[:p]); der = "".join(c[p:]) or B
            return f"{izq}[{der[0]}]{der[1:]}"
        return (f"estado {self.estado} | c1: {fmt(self.c1,self.p1)}  "
                f"c2: {fmt(self.c2,self.p2)}  c3: {fmt(self.c3,self.p3)}")

    def paso(self):
        if self.detenida:
            return
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True; return
        s1 = self.c1[self.p1] if 0 <= self.p1 < len(self.c1) else B
        s2 = self.c2[self.p2] if 0 <= self.p2 < len(self.c2) else B
        s3 = self.c3[self.p3] if 0 <= self.p3 < len(self.c3) else B
        r = self._delta(self.estado, s1, s2, s3)
        if r is None:
            self.detenida = True; self.aceptada = False; return
        nuevo, (w1, w2, w3), (m1, m2, m3) = r
        if 0 <= self.p1 < len(self.c1): self.c1[self.p1] = w1
        else: self.c1.append(w1)
        if 0 <= self.p2 < len(self.c2): self.c2[self.p2] = w2
        else: self.c2.append(w2)
        if 0 <= self.p3 < len(self.c3): self.c3[self.p3] = w3
        else: self.c3.append(w3)
        self.estado = nuevo
        self.p1 = _mover(self.c1, self.p1, m1)
        self.p2 = _mover(self.c2, self.p2, m2)
        self.p3 = _mover(self.c3, self.p3, m3)
        if self.estado in ACEPTA:
            self.detenida = True; self.aceptada = True

    def cintas(self):
        return [(self.c1, self.p1, "Cinta 1 (entrada)"),
                (self.c2, self.p2, "Cinta 2 (cuenta a)"),
                (self.c3, self.p3, "Cinta 3 (cuenta b)")]


def _mover(arr, p, mv):
    if mv == "R":
        p += 1
        if p >= len(arr): arr.append(B)
    elif mv == "L":
        p -= 1
        if p < 0:
            arr.insert(0, B); p = 0
    return p


# ===========================================================================
#  Catalogo de modos
# ===========================================================================
MODOS = {
    "a\u207f b\u207f (1 cinta)": {
        "clase": "una", "delta": DELTA_AB, "alfabeto": ("a", "b"),
        "etiqueta": "L = { a\u207f b\u207f | n \u2265 1 }   -   una cinta",
        "ejemplos": ["ab", "aabb", "aaabbb", "aab", "ba"],
    },
    "a\u207f b\u207f (multicinta)": {
        "clase": "multi2", "alfabeto": ("a", "b"),
        "etiqueta": "L = { a\u207f b\u207f | n \u2265 1 }   -   multicinta (2 cintas)",
        "ejemplos": ["ab", "aabb", "aaabbb", "aab", "ba"],
    },
    "a\u207f b\u207f c\u207f (1 cinta)": {
        "clase": "una", "delta": DELTA_ABC, "alfabeto": ("a", "b", "c"),
        "etiqueta": "L = { a\u207f b\u207f c\u207f | n \u2265 1 }   -   una cinta",
        "ejemplos": ["abc", "aabbcc", "aaabbbccc", "aabc", "abcc"],
    },
    "a\u207f b\u207f c\u207f (multicinta)": {
        "clase": "multi3", "alfabeto": ("a", "b", "c"),
        "etiqueta": "L = { a\u207f b\u207f c\u207f | n \u2265 1 }   -   multicinta (3 cintas)",
        "ejemplos": ["abc", "aabbcc", "aaabbbccc", "aabc", "abcc"],
    },
    "Par\u00e9ntesis balanceados": {
        "clase": "una", "delta": DELTA_PAR, "alfabeto": ("(", ")"),
        "etiqueta": "Cadenas de par\u00e9ntesis correctamente balanceados",
        "ejemplos": ["()", "(())", "()()", "(()())", "(()", "())"],
    },
    "(ab)\u207f": {
        "clase": "una", "delta": DELTA_ABN, "alfabeto": ("a", "b"),
        "etiqueta": "L = { (ab)\u207f | n \u2265 1 }   -   ab repetido",
        "ejemplos": ["ab", "abab", "ababab", "aba", "abb"],
    },
    "Pal\u00edndromos {a, b}": {
        "clase": "una", "delta": DELTA_PAL, "alfabeto": ("a", "b"),
        "etiqueta": "Cadenas que se leen igual de izquierda a derecha y al rev\u00e9s",
        "ejemplos": ["aba", "abba", "ababa", "ab", "aabb"],
    },
    "Igual n\u00famero de a y b": {
        "clase": "una", "delta": DELTA_EQ, "alfabeto": ("a", "b"),
        "etiqueta": "Cadenas con la misma cantidad de a y de b (en cualquier orden)",
        "ejemplos": ["ab", "ba", "aabb", "abba", "aab", "aaab"],
    },
}


class Aplicacion:
    COLOR_FONDO = "#f4f4f4"
    COLOR_CELDA = "#ffffff"
    COLOR_CABEZAL = "#cfe3f7"
    COLOR_BORDE = "#333333"
    COLOR_ACEPTA = "#1e7a34"
    COLOR_RECHAZA = "#b02a2a"

    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de M\u00e1quina de Turing")
        self.root.configure(bg=self.COLOR_FONDO)
        self.maquina = None
        self.num_paso = 0
        self.auto = False
        self.modo = tk.StringVar(value="a\u207f b\u207f (1 cinta)")
        self._construir_interfaz()
        self._refrescar_etiqueta()

    def _construir_interfaz(self):
        # Selector de modo: dos filas para que quepan los 8
        cont = tk.Frame(self.root, bg=self.COLOR_FONDO)
        cont.pack(pady=(12, 2), padx=12, fill="x")
        tk.Label(cont, text="Modo:", bg=self.COLOR_FONDO, font=("Arial", 12, "bold")).pack(anchor="w")
        grid = tk.Frame(cont, bg=self.COLOR_FONDO)
        grid.pack(fill="x")
        nombres = list(MODOS.keys())
        for i, nombre in enumerate(nombres):
            r, c = divmod(i, 4)
            tk.Radiobutton(grid, text=nombre, variable=self.modo, value=nombre,
                           bg=self.COLOR_FONDO, font=("Consolas", 10), anchor="w",
                           command=self._cambiar_modo).grid(row=r, column=c, sticky="w", padx=4, pady=1)

        self.lbl_lenguaje = tk.Label(self.root, text="", bg=self.COLOR_FONDO,
                                     font=("Arial", 11, "italic"), fg="#444444")
        self.lbl_lenguaje.pack(pady=(4, 0))

        panel_top = tk.Frame(self.root, bg=self.COLOR_FONDO)
        panel_top.pack(pady=8, padx=12, fill="x")
        tk.Label(panel_top, text="Cadena:", bg=self.COLOR_FONDO, font=("Arial", 12)).pack(side="left")
        self.entrada = tk.Entry(panel_top, font=("Consolas", 14), width=22)
        self.entrada.pack(side="left", padx=8)
        self.entrada.insert(0, "aabb")
        self.entrada.bind("<Return>", lambda e: self.cargar())
        tk.Button(panel_top, text="Cargar", command=self.cargar, font=("Arial", 11)).pack(side="left", padx=4)

        self.panel_ejemplos = tk.Frame(self.root, bg=self.COLOR_FONDO)
        self.panel_ejemplos.pack(pady=4)

        self.canvas = tk.Canvas(self.root, width=820, height=240,
                                bg=self.COLOR_FONDO, highlightthickness=0)
        self.canvas.pack(pady=6)

        self.lbl_estado = tk.Label(self.root, text="Estado: -", bg=self.COLOR_FONDO, font=("Arial", 13, "bold"))
        self.lbl_estado.pack()
        self.lbl_id = tk.Label(self.root, text="ID: -", bg=self.COLOR_FONDO, font=("Consolas", 11))
        self.lbl_id.pack(pady=4)
        self.lbl_resultado = tk.Label(self.root, text="", bg=self.COLOR_FONDO, font=("Arial", 14, "bold"))
        self.lbl_resultado.pack(pady=4)

        panel_bot = tk.Frame(self.root, bg=self.COLOR_FONDO)
        panel_bot.pack(pady=8)
        self.btn_paso = tk.Button(panel_bot, text="Siguiente paso  \u25b6", command=self.siguiente_paso,
                                  font=("Arial", 11), state="disabled")
        self.btn_paso.pack(side="left", padx=4)
        self.btn_auto = tk.Button(panel_bot, text="Ejecutar todo  \u23e9", command=self.ejecutar_auto,
                                  font=("Arial", 11), state="disabled")
        self.btn_auto.pack(side="left", padx=4)
        self.btn_reset = tk.Button(panel_bot, text="Reiniciar  \u21ba", command=self.cargar,
                                   font=("Arial", 11), state="disabled")
        self.btn_reset.pack(side="left", padx=4)

        tk.Label(self.root, text="Historial (descripciones instant\u00e1neas):",
                 bg=self.COLOR_FONDO, font=("Arial", 11, "bold")).pack(anchor="w", padx=14)
        marco = tk.Frame(self.root, bg=self.COLOR_FONDO)
        marco.pack(padx=12, pady=4, fill="both", expand=True)
        scroll = tk.Scrollbar(marco)
        scroll.pack(side="right", fill="y")
        self.historial = tk.Text(marco, height=6, font=("Consolas", 10),
                                 yscrollcommand=scroll.set, wrap="word")
        self.historial.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.historial.yview)

        self._construir_ejemplos()

    def _construir_ejemplos(self):
        for w in self.panel_ejemplos.winfo_children():
            w.destroy()
        tk.Label(self.panel_ejemplos, text="Ejemplos:", bg=self.COLOR_FONDO, font=("Arial", 10)).pack(side="left", padx=(0, 4))
        for ej in MODOS[self.modo.get()]["ejemplos"]:
            tk.Button(self.panel_ejemplos, text=ej, font=("Consolas", 10),
                      command=lambda c=ej: self._cargar_ejemplo(c)).pack(side="left", padx=2)

    def _cargar_ejemplo(self, cadena):
        self.entrada.delete(0, "end")
        self.entrada.insert(0, cadena)
        self.cargar()

    def _refrescar_etiqueta(self):
        self.lbl_lenguaje.config(text=MODOS[self.modo.get()]["etiqueta"])

    def _cambiar_modo(self):
        self._refrescar_etiqueta()
        self._construir_ejemplos()
        self.maquina = None
        self.num_paso = 0
        self.lbl_estado.config(text="Estado: -")
        self.lbl_id.config(text="ID: -")
        self.lbl_resultado.config(text="")
        self.historial.delete("1.0", "end")
        self.canvas.delete("all")
        for b in (self.btn_paso, self.btn_auto, self.btn_reset):
            b.config(state="disabled")
        # sugerir un ejemplo inicial valido en la entrada
        self.entrada.delete(0, "end")
        self.entrada.insert(0, MODOS[self.modo.get()]["ejemplos"][0])

    def cargar(self):
        info = MODOS[self.modo.get()]
        alfabeto = info["alfabeto"]
        cadena = self.entrada.get().strip()
        if any(c not in alfabeto for c in cadena):
            messagebox.showwarning("Entrada inv\u00e1lida",
                                   "Para este modo la cadena solo puede contener: "
                                   + ", ".join("'%s'" % s for s in alfabeto) + ".")
            return
        clase = info["clase"]
        if clase == "una":
            self.maquina = MaquinaUnaCinta(cadena, info["delta"])
        elif clase == "multi2":
            self.maquina = MaquinaMulti2(cadena)
        else:
            self.maquina = MaquinaMulti3(cadena)
        self.num_paso = 0
        self.auto = False
        self.lbl_resultado.config(text="")
        self.historial.delete("1.0", "end")
        for b in (self.btn_paso, self.btn_auto, self.btn_reset):
            b.config(state="normal")
        self._actualizar_vista(inicio=True)

    def siguiente_paso(self):
        if self.maquina is None or self.maquina.detenida:
            return
        self.maquina.paso()
        self.num_paso += 1
        self._actualizar_vista()

    def ejecutar_auto(self):
        self.auto = True
        self._tick_auto()

    def _tick_auto(self):
        if not self.auto or self.maquina is None or self.maquina.detenida:
            return
        self.maquina.paso()
        self.num_paso += 1
        self._actualizar_vista()
        if not self.maquina.detenida:
            self.root.after(650, self._tick_auto)

    def _actualizar_vista(self, inicio=False):
        m = self.maquina
        self.lbl_estado.config(text=f"Estado: {m.estado}    |    Paso: {self.num_paso}")
        idtxt = m.descripcion_instantanea()
        self.lbl_id.config(text=f"ID: {idtxt}")
        self._dibujar_cintas()
        prefijo = "Inicio:  " if inicio else f"Paso {self.num_paso}: "
        self.historial.insert("end", f"{prefijo}{idtxt}\n")
        self.historial.see("end")
        if m.detenida:
            self.btn_paso.config(state="disabled")
            self.btn_auto.config(state="disabled")
            if m.aceptada:
                self.lbl_resultado.config(text="\u2714 CADENA ACEPTADA", fg=self.COLOR_ACEPTA)
            else:
                self.lbl_resultado.config(text="\u2718 CADENA RECHAZADA", fg=self.COLOR_RECHAZA)

    def _dibujar_cintas(self):
        self.canvas.delete("all")
        m = self.maquina
        cintas = m.cintas()
        ancho_celda = 40
        alto_celda = 40
        sep = 70
        y = 30
        for cinta, pos, etiqueta in cintas:
            self.canvas.create_text(10, y + alto_celda / 2, text=etiqueta, font=("Arial", 9), anchor="w")
            x0 = 175
            for i, simbolo in enumerate(cinta):
                x = x0 + i * ancho_celda
                es_cab = (i == pos)
                color = self.COLOR_CABEZAL if es_cab else self.COLOR_CELDA
                self.canvas.create_rectangle(x, y, x + ancho_celda, y + alto_celda,
                                             fill=color, outline=self.COLOR_BORDE, width=2)
                self.canvas.create_text(x + ancho_celda / 2, y + alto_celda / 2,
                                        text=simbolo, font=("Consolas", 15, "bold"))
                if es_cab:
                    cx = x + ancho_celda / 2
                    self.canvas.create_polygon(cx, y - 4, cx - 7, y - 16, cx + 7, y - 16, fill=self.COLOR_BORDE)
            y += sep


def main():
    root = tk.Tk()
    Aplicacion(root)
    root.mainloop()


if __name__ == "__main__":
    main()