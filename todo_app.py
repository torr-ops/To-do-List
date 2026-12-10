import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

RUTA_JSON = Path("tareas.json")
PESO_PRIORIDAD = {"Alta": 1, "Media": 2, "Baja": 3}
COLOR_PRIORIDAD = {
    "Alta": "#c62828",
    "Media": "#ef6c00",
    "Baja": "#59ae5d",
}


def cargar_tareas() -> list[dict]:
    if not RUTA_JSON.exists():
        return []
    try:
        with RUTA_JSON.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
            return datos if isinstance(datos, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def guardar_tareas(tareas: list[dict]) -> None:
    with RUTA_JSON.open("w", encoding="utf-8") as archivo:
        json.dump(tareas, archivo, indent=2, ensure_ascii=False)


class TodoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("To-Do List — Prioridades, Fechas & JSON")
        self.root.geometry("640x540")
        self.root.minsize(520, 380)

        self.tareas = cargar_tareas()
        self.vars_estado: list[tk.BooleanVar] = []
        self._construir_interfaz()
        self.refrescar_lista()

    def _construir_interfaz(self):
        # Barra superior: tarea, prioridad, fecha y botón agregar
        top_frame = ttk.Frame(self.root, padding=12)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text="Tarea:").grid(row=0, column=0, sticky="w")
        self.entrada_titulo = ttk.Entry(top_frame)
        self.entrada_titulo.grid(row=1, column=0, padx=(0, 8), sticky="ew")
        self.entrada_titulo.bind("<Return>", lambda _event: self.agregar_tarea())

        ttk.Label(top_frame, text="Prioridad:").grid(row=0, column=1, sticky="w")
        self.combo_prioridad = ttk.Combobox(
            top_frame,
            values=["Alta", "Media", "Baja"],
            state="readonly",
            width=9,
        )
        self.combo_prioridad.set("Media")
        self.combo_prioridad.grid(row=1, column=1, padx=(0, 8))

        ttk.Label(top_frame, text="Fecha (AAAA-MM-DD):").grid(row=0, column=2, sticky="w")
        self.entrada_fecha = ttk.Entry(top_frame, width=14)
        self.entrada_fecha.grid(row=1, column=2, padx=(0, 8))
        self.entrada_fecha.bind("<Return>", lambda _event: self.agregar_tarea())

        btn_agregar = ttk.Button(top_frame, text="Agregar", command=self.agregar_tarea)
        btn_agregar.grid(row=1, column=3)

        top_frame.columnconfigure(0, weight=1)

        # Contenedor scrollable
        contenedor = ttk.Frame(self.root, padding=(12, 0, 12, 12))
        contenedor.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(contenedor, highlightthickness=0)
        scrollbar = ttk.Scrollbar(contenedor, orient="vertical", command=self.canvas.yview)
        self.frame_items = ttk.Frame(self.canvas)

        self.frame_items.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.ventana_canvas = self.canvas.create_window(
            (0, 0), window=self.frame_items, anchor="nw"
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.ventana_canvas, width=e.width),
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def agregar_tarea(self):
        titulo = self.entrada_titulo.get().strip()
        prioridad = self.combo_prioridad.get() or "Media"
        fecha = self.entrada_fecha.get().strip()

        if not titulo:
            messagebox.showwarning("Campo vacío", "Escribe una tarea antes de agregar.")
            return

        self.tareas.append({
            "titulo": titulo,
            "prioridad": prioridad,
            "fecha": fecha,
            "completada": False,
        })
        guardar_tareas(self.tareas)

        self.entrada_titulo.delete(0, "end")
        self.entrada_fecha.delete(0, "end")
        self.refrescar_lista()

    def alternar_completada(self, tarea: dict, var_estado: tk.BooleanVar):
        tarea["completada"] = bool(var_estado.get())
        guardar_tareas(self.tareas)
        self.refrescar_lista()

    def eliminar_tarea(self, tarea: dict):
        self.tareas.remove(tarea)
        guardar_tareas(self.tareas)
        self.refrescar_lista()

    def _dibujar_fila(self, tarea: dict, completada: bool):
        fila = ttk.Frame(self.frame_items, padding=(4, 6))
        fila.pack(fill="x")

        prioridad = tarea.get("prioridad", "Media")
        fecha = tarea.get("fecha", "").strip()

        var_estado = tk.BooleanVar(value=completada, master=self.root)
        self.vars_estado.append(var_estado)

        fuente = ("TkDefaultFont", 10, "overstrike") if completada else ("TkDefaultFont", 10)
        color_texto = "#888888" if completada else "#111111"

        chk = tk.Checkbutton(
            fila,
            text=tarea.get("titulo", ""),
            variable=var_estado,
            font=fuente,
            fg=color_texto,
            anchor="w",
            command=lambda t=tarea, v=var_estado: self.alternar_completada(t, v),
        )
        chk.pack(side="left", fill="x", expand=True)

        if fecha:
            lbl_fecha = tk.Label(
                fila,
                text=f"📅 {fecha}",
                fg="#888888" if completada else "#455a64",
                font=("TkDefaultFont", 9),
            )
            lbl_fecha.pack(side="left", padx=(0, 8))

        lbl_prio = tk.Label(
            fila,
            text=f"[{prioridad}]",
            fg="#888888" if completada else COLOR_PRIORIDAD.get(prioridad, "#333333"),
            font=("TkDefaultFont", 9, "bold"),
        )
        lbl_prio.pack(side="left", padx=(0, 8))

        btn_borrar = ttk.Button(
            fila,
            text="✕",
            width=3,
            command=lambda t=tarea: self.eliminar_tarea(t),
        )
        btn_borrar.pack(side="right")

        ttk.Separator(self.frame_items, orient="horizontal").pack(fill="x")

    def refrescar_lista(self):
        for widget in self.frame_items.winfo_children():
            widget.destroy()
        self.vars_estado.clear()

        pendientes = sorted(
            [t for t in self.tareas if not t.get("completada", False)],
            key=lambda t: (
                PESO_PRIORIDAD.get(t.get("prioridad", "Media"), 2),
                t.get("fecha", "") or "9999-99-99",
            ),
        )
        completadas = sorted(
            [t for t in self.tareas if t.get("completada", False)],
            key=lambda t: (
                PESO_PRIORIDAD.get(t.get("prioridad", "Media"), 2),
                t.get("fecha", "") or "9999-99-99",
            ),
        )

        # Sección de Pendientes
        ttk.Label(
            self.frame_items,
            text=f"Pendientes ({len(pendientes)})",
            font=("TkDefaultFont", 10, "bold"),
        ).pack(anchor="w", pady=(4, 4))

        if not pendientes:
            ttk.Label(
                self.frame_items,
                text="No tienes tareas pendientes.",
                foreground="#666666",
            ).pack(anchor="w", pady=(0, 10))
        else:
            for tarea in pendientes:
                self._dibujar_fila(tarea, completada=False)

        # Apartado de Tareas Completadas
        ttk.Label(
            self.frame_items,
            text=f"Tareas Completadas ({len(completadas)})",
            font=("TkDefaultFont", 10, "bold"),
            foreground="#2e7d32",
        ).pack(anchor="w", pady=(14, 4))

        if not completadas:
            ttk.Label(
                self.frame_items,
                text="Aún no has completado ninguna tarea.",
                foreground="#666666",
            ).pack(anchor="w", pady=(0, 8))
        else:
            for tarea in completadas:
                self._dibujar_fila(tarea, completada=True)


if __name__ == "__main__":
    ventana = tk.Tk()
    app = TodoApp(ventana)
    ventana.mainloop()