"""Interfaz gráfica con Tkinter. Solo captura datos y muestra resultados."""
import tkinter as tk
from tkinter import messagebox, ttk

from banco import ErrorBancario, formatear_dinero
from datos import ErrorDatos


class AplicacionBancaria(ttk.Frame):
    """Ventana principal; delega las reglas en ServicioBancario."""
    def __init__(self, raiz, servicio):
        """Construye la ventana y carga las cuentas."""
        super().__init__(raiz, padding=12)
        self._servicio = servicio
        self._numero_activo = None

        raiz.title("Sistema bancario de escritorio")
        raiz.minsize(820, 560)
        self.pack(fill="both", expand=True)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._crear_panel_cuentas()
        self._crear_panel_operaciones()
        self._refrescar_cuentas()

    # ---------- Construcción ----------
    def _crear_panel_cuentas(self):
        """Columna izquierda: apertura, búsqueda y listado."""
        panel = ttk.Frame(self)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        panel.rowconfigure(2, weight=1)

        apertura = ttk.LabelFrame(panel, text="Abrir cuenta", padding=8)
        apertura.grid(row=0, column=0, sticky="ew")
        apertura.columnconfigure(0, weight=1)
        ttk.Label(apertura, text="Nombre completo del titular:").grid(sticky="w")
        self._entrada_titular = ttk.Entry(apertura)
        self._entrada_titular.grid(sticky="ew", pady=4)
        self._entrada_titular.bind("<Return>", lambda _e: self._abrir_cuenta())
        ttk.Button(apertura, text="Abrir cuenta",
                   command=self._abrir_cuenta).grid(sticky="e")

        busqueda = ttk.LabelFrame(panel, text="Buscar por número", padding=8)
        busqueda.grid(row=1, column=0, sticky="ew", pady=8)
        busqueda.columnconfigure(0, weight=1)
        self._entrada_busqueda = ttk.Entry(busqueda)
        self._entrada_busqueda.grid(row=0, column=0, sticky="ew")
        self._entrada_busqueda.bind("<Return>", lambda _e: self._buscar_cuenta())
        ttk.Button(busqueda, text="Buscar",
                   command=self._buscar_cuenta).grid(row=0, column=1, padx=(6, 0))

        listado = ttk.LabelFrame(panel, text="Cuentas (clic para seleccionar)", padding=8)
        listado.grid(row=2, column=0, sticky="nsew")
        listado.rowconfigure(0, weight=1)
        self._tabla_cuentas = self._crear_tabla(
            listado, {"numero": ("Número", 100), "titular": ("Titular", 170)})
        self._tabla_cuentas.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _crear_panel_operaciones(self):
        """Columna derecha: saldo, operaciones e historial."""
        panel = ttk.Frame(self)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(2, weight=1)

        consulta = ttk.LabelFrame(panel, text="Consulta de saldo", padding=8)
        consulta.grid(row=0, column=0, sticky="ew")
        self._texto_cuenta = tk.StringVar(value="Ninguna cuenta seleccionada")
        self._texto_saldo = tk.StringVar(value="—")
        ttk.Label(consulta, textvariable=self._texto_cuenta).pack(anchor="w")
        ttk.Label(consulta, textvariable=self._texto_saldo,
                  font=("TkDefaultFont", 24, "bold")).pack(anchor="w")
        ttk.Button(consulta, text="Consultar saldo",
                   command=self._consultar_saldo).pack(anchor="e")

        operacion = ttk.LabelFrame(panel, text="Depósito o retiro", padding=8)
        operacion.grid(row=1, column=0, sticky="ew", pady=8)
        operacion.columnconfigure(1, weight=1)
        ttk.Label(operacion, text="Importe $").grid(row=0, column=0)
        self._entrada_importe = ttk.Entry(operacion)
        self._entrada_importe.grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(operacion, text="Depositar",
                   command=lambda: self._operar(self._servicio.depositar,
                                                "Depósito")).grid(row=0, column=2)
        ttk.Button(operacion, text="Retirar",
                   command=lambda: self._operar(self._servicio.retirar,
                                                "Retiro")).grid(row=0, column=3, padx=(6, 0))
        self._mensaje = ttk.Label(operacion, text="", wraplength=450)
        self._mensaje.grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))

        historial = ttk.LabelFrame(panel, text="Historial de movimientos", padding=8)
        historial.grid(row=2, column=0, sticky="nsew")
        historial.rowconfigure(0, weight=1)
        historial.columnconfigure(0, weight=1)
        self._tabla_historial = self._crear_tabla(historial, {
            "fecha": ("Fecha", 150), "cuenta": ("Cuenta", 100),
            "tipo": ("Operación", 90), "importe": ("Importe", 120)})

    @staticmethod
    def _crear_tabla(padre, columnas):
        """Crea una tabla con barra de desplazamiento."""
        tabla = ttk.Treeview(padre, columns=list(columnas), show="headings",
                             selectmode="browse")
        for clave, (titulo, ancho) in columnas.items():
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho)
        barra = ttk.Scrollbar(padre, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.grid(row=0, column=0, sticky="nsew")
        barra.grid(row=0, column=1, sticky="ns")
        return tabla

    # ---------- Eventos ----------
    def _ejecutar(self, accion):
        """Ejecuta una acción y traduce los errores a mensajes claros."""
        try:
            accion()
        except ErrorBancario as error:
            self._avisar(str(error), es_error=True)
            messagebox.showwarning("Operación rechazada", str(error))
        except ErrorDatos as error:
            self._avisar("Error en la base de datos.", es_error=True)
            messagebox.showerror("Error de base de datos",
                                 f"No se completó la operación.\n\n{error}")

    def _abrir_cuenta(self):
        """Atiende el botón Abrir cuenta."""
        def accion():
            cuenta = self._servicio.abrir_cuenta(self._entrada_titular.get())
            self._entrada_titular.delete(0, "end")
            self._refrescar_cuentas()
            self._mostrar_cuenta(cuenta)
            self._avisar(f"Cuenta {cuenta.numero} creada para {cuenta.titular}.")
        self._ejecutar(accion)

    def _buscar_cuenta(self):
        """Atiende el botón Buscar."""
        def accion():
            cuenta = self._servicio.buscar_cuenta(self._entrada_busqueda.get())
            self._mostrar_cuenta(cuenta)
            self._avisar(f"Cuenta {cuenta.numero} seleccionada.")
        self._ejecutar(accion)

    def _al_seleccionar(self, _evento):
        """Muestra la cuenta elegida en el listado."""
        seleccion = self._tabla_cuentas.selection()
        if seleccion and seleccion[0] != self._numero_activo:
            def accion():
                self._mostrar_cuenta(self._servicio.buscar_cuenta(seleccion[0]))
                self._avisar("")
            self._ejecutar(accion)

    def _consultar_saldo(self):
        """Vuelve a leer el saldo de la cuenta activa."""
        def accion():
            cuenta = self._servicio.buscar_cuenta(self._exigir_seleccion())
            self._mostrar_cuenta(cuenta)
            self._avisar(f"Saldo disponible: {cuenta.saldo_formateado}")
        self._ejecutar(accion)

    def _operar(self, operacion, nombre):
        """Ejecuta un depósito o retiro sobre la cuenta activa."""
        def accion():
            cuenta = operacion(self._exigir_seleccion(), self._entrada_importe.get())
            self._entrada_importe.delete(0, "end")
            self._mostrar_cuenta(cuenta)
            self._avisar(f"{nombre} realizado. Nuevo saldo: {cuenta.saldo_formateado}")
        self._ejecutar(accion)

    # ---------- Presentación ----------
    def _exigir_seleccion(self):
        """Devuelve el número activo o avisa que falta elegir cuenta."""
        if self._numero_activo is None:
            raise ErrorBancario("Primero selecciona o busca una cuenta.")
        return self._numero_activo

    def _avisar(self, texto, es_error=False):
        """Muestra un mensaje en verde o en rojo."""
        self._mensaje.configure(text=texto,
                                foreground="#b00020" if es_error else "#146c2e")

    def _refrescar_cuentas(self):
        """Recarga el listado de cuentas."""
        self._tabla_cuentas.delete(*self._tabla_cuentas.get_children())
        for cuenta in self._servicio.listar_cuentas():
            self._tabla_cuentas.insert("", "end", iid=cuenta.numero,
                                       values=(cuenta.numero, cuenta.titular))

    def _mostrar_cuenta(self, cuenta):
        """Actualiza saldo, selección e historial."""
        self._numero_activo = cuenta.numero
        self._texto_cuenta.set(f"Cuenta {cuenta.numero} · {cuenta.titular}")
        self._texto_saldo.set(cuenta.saldo_formateado)
        if self._tabla_cuentas.selection() != (cuenta.numero,):
            self._tabla_cuentas.selection_set(cuenta.numero)
        self._tabla_cuentas.see(cuenta.numero)
        self._tabla_historial.delete(*self._tabla_historial.get_children())
        for mov in self._servicio.historial(cuenta.numero):
            self._tabla_historial.insert("", "end", values=(
                mov.fecha, mov.numero_cuenta,
                "Depósito" if mov.tipo == "DEPOSITO" else "Retiro",
                formatear_dinero(mov.importe_centavos)))
