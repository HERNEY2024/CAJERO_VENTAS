import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta


DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")


class Dashboard(tk.Frame):
    """Panel principal del sistema de punto de venta ALUCIBO."""

    def __init__(self, parent):
        super().__init__(parent, bg="#f1f5f9")

        self.colores = {
            "fondo": "#f1f5f9",
            "texto": "#1e293b",
            "secundario": "#64748b",
            "azul": "#2563eb",
            "verde": "#16a34a",
            "naranja": "#d97706",
            "rojo": "#dc2626",
            "blanco": "#ffffff",
            "borde": "#e2e8f0",
        }

        self.crear_estilos()
        self.crear_interfaz()
        self.actualizar_dashboard()

    # --------------------------------------------------
    # BASE DE DATOS
    # --------------------------------------------------

    def conexion(self):
        return sqlite3.connect(DB_NAME)

    def obtener_columnas(self, cursor, tabla):
        cursor.execute(f"PRAGMA table_info({tabla})")
        return [fila[1].lower() for fila in cursor.fetchall()]

    def tabla_existe(self, cursor, tabla):
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (tabla,)
        )
        return cursor.fetchone() is not None

    # --------------------------------------------------
    # ESTILOS
    # --------------------------------------------------

    def crear_estilos(self):
        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure(
            "Dashboard.Treeview",
            background="#ffffff",
            foreground="#334155",
            fieldbackground="#ffffff",
            rowheight=30,
            font=("Segoe UI", 9),
            borderwidth=0
        )
        estilo.configure(
            "Dashboard.Treeview.Heading",
            background="#eaf0f7",
            foreground="#334155",
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        estilo.map(
            "Dashboard.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#1e3a8a")]
        )

    # --------------------------------------------------
    # INTERFAZ
    # --------------------------------------------------

    def crear_interfaz(self):
        encabezado = tk.Frame(self, bg=self.colores["fondo"])
        encabezado.pack(fill="x", padx=22, pady=(18, 10))

        bloque_titulo = tk.Frame(encabezado, bg=self.colores["fondo"])
        bloque_titulo.pack(side="left")

        tk.Label(
            bloque_titulo,
            text="PANEL PRINCIPAL",
            bg=self.colores["fondo"],
            fg=self.colores["texto"],
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            bloque_titulo,
            text="Resumen general de tu negocio",
            bg=self.colores["fondo"],
            fg=self.colores["secundario"],
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 0))

        tk.Button(
            encabezado,
            text="⟳  ACTUALIZAR",
            command=self.actualizar_dashboard,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=9
        ).pack(side="right", pady=5)

        # Tarjetas de indicadores
        tarjetas = tk.Frame(self, bg=self.colores["fondo"])
        tarjetas.pack(fill="x", padx=18, pady=8)

        self.variables = {
            "ventas_hoy": tk.StringVar(value="$ 0"),
            "facturas_hoy": tk.StringVar(value="0"),
            "productos": tk.StringVar(value="0"),
            "stock_bajo": tk.StringVar(value="0"),
            "total_vendido": tk.StringVar(value="$ 0"),
        }

        configuracion = [
            ("VENTAS DE HOY", "ventas_hoy", "Ingresos del día", "#2563eb"),
            ("FACTURAS DE HOY", "facturas_hoy", "Comprobantes realizados", "#0f766e"),
            ("PRODUCTOS", "productos", "Referencias en inventario", "#7c3aed"),
            ("STOCK BAJO", "stock_bajo", "Productos con 5 o menos unidades", "#d97706"),
        ]

        for indice, (titulo, clave, descripcion, color) in enumerate(configuracion):
            tarjeta = tk.Frame(
                tarjetas,
                bg="white",
                highlightbackground=self.colores["borde"],
                highlightthickness=1
            )
            tarjeta.grid(
                row=0, column=indice, sticky="nsew",
                padx=5, pady=4, ipadx=8, ipady=9
            )
            tarjetas.columnconfigure(indice, weight=1)

            franja = tk.Frame(tarjeta, bg=color, height=4)
            franja.pack(fill="x")

            tk.Label(
                tarjeta, text=titulo,
                bg="white", fg=self.colores["secundario"],
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", padx=13, pady=(12, 3))

            tk.Label(
                tarjeta, textvariable=self.variables[clave],
                bg="white", fg=self.colores["texto"],
                font=("Segoe UI", 20, "bold")
            ).pack(anchor="w", padx=13)

            tk.Label(
                tarjeta, text=descripcion,
                bg="white", fg=self.colores["secundario"],
                font=("Segoe UI", 8)
            ).pack(anchor="w", padx=13, pady=(3, 10))

        # Segunda fila: total acumulado
        tarjeta_total = tk.Frame(
            self, bg="#1e3a5f",
            highlightbackground="#1e3a5f",
            highlightthickness=1
        )
        tarjeta_total.pack(fill="x", padx=23, pady=(5, 12))

        tk.Label(
            tarjeta_total,
            text="TOTAL VENDIDO (HISTÓRICO)",
            bg="#1e3a5f", fg="#dbeafe",
            font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=16, pady=12)

        tk.Label(
            tarjeta_total,
            textvariable=self.variables["total_vendido"],
            bg="#1e3a5f", fg="white",
            font=("Segoe UI", 17, "bold")
        ).pack(side="right", padx=18, pady=7)

        # Zona inferior
        inferior = tk.Frame(self, bg=self.colores["fondo"])
        inferior.pack(fill="both", expand=True, padx=22, pady=(0, 18))

        marco_grafico = tk.LabelFrame(
            inferior,
            text=" Ventas de los últimos 7 días ",
            bg="white",
            fg=self.colores["texto"],
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10
        )
        marco_grafico.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.grafico = tk.Canvas(
            marco_grafico,
            bg="white",
            highlightthickness=0,
            height=250
        )
        self.grafico.pack(fill="both", expand=True)
        self.grafico.bind("<Configure>", lambda event: self.dibujar_grafico())

        marco_ventas = tk.LabelFrame(
            inferior,
            text=" Últimas ventas ",
            bg="white",
            fg=self.colores["texto"],
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8
        )
        marco_ventas.pack(side="right", fill="both", expand=True, padx=(8, 0))

        columnas = ("factura", "cliente", "total", "fecha")
        self.tabla_ventas = ttk.Treeview(
            marco_ventas,
            columns=columnas,
            show="headings",
            height=9,
            style="Dashboard.Treeview"
        )

        encabezados = {
            "factura": "Factura",
            "cliente": "Cliente",
            "total": "Total",
            "fecha": "Fecha"
        }
        anchos = {
            "factura": 105,
            "cliente": 135,
            "total": 100,
            "fecha": 90
        }

        for columna in columnas:
            self.tabla_ventas.heading(columna, text=encabezados[columna])
            self.tabla_ventas.column(
                columna,
                width=anchos[columna],
                minwidth=65,
                anchor="center"
            )

        self.tabla_ventas.pack(fill="both", expand=True)

        self.etiqueta_estado = tk.Label(
            self,
            text="",
            bg=self.colores["fondo"],
            fg=self.colores["secundario"],
            font=("Segoe UI", 8)
        )
        self.etiqueta_estado.pack(anchor="w", padx=24, pady=(0, 5))

    # --------------------------------------------------
    # FORMATO
    # --------------------------------------------------

    @staticmethod
    def formato_moneda(valor):
        return "$ {:,.0f}".format(float(valor or 0)).replace(",", ".")

    # --------------------------------------------------
    # ACTUALIZAR INDICADORES
    # --------------------------------------------------

    def actualizar_dashboard(self):
        conexion = None
        try:
            conexion = self.conexion()
            cursor = conexion.cursor()

            if not self.tabla_existe(cursor, "ventas"):
                self.limpiar_indicadores()
                self.etiqueta_estado.config(
                    text="No se encontró la tabla 'ventas' en database.db."
                )
                return

            columnas_ventas = self.obtener_columnas(cursor, "ventas")
            requeridas = {
                "factura", "cliente", "producto", "precio",
                "cantidad", "total", "fecha", "hora", "costo"
            }
            faltantes = requeridas - set(columnas_ventas)

            if faltantes:
                self.limpiar_indicadores()
                self.etiqueta_estado.config(
                    text="La tabla ventas no tiene todos los campos esperados: "
                         + ", ".join(sorted(faltantes))
                )
                return

            hoy = datetime.now().strftime("%Y-%m-%d")

            cursor.execute("""
                SELECT COALESCE(SUM(total), 0)
                FROM ventas
                WHERE substr(fecha, 1, 10) = ?
            """, (hoy,))
            ventas_hoy = cursor.fetchone()[0] or 0

            cursor.execute("""
                SELECT COUNT(DISTINCT factura)
                FROM ventas
                WHERE substr(fecha, 1, 10) = ?
            """, (hoy,))
            facturas_hoy = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COALESCE(SUM(total), 0) FROM ventas")
            total_historico = cursor.fetchone()[0] or 0

            self.variables["ventas_hoy"].set(
                self.formato_moneda(ventas_hoy)
            )
            self.variables["facturas_hoy"].set(str(facturas_hoy))
            self.variables["total_vendido"].set(
                self.formato_moneda(total_historico)
            )

            if self.tabla_existe(cursor, "inventario"):
                columnas_inv = self.obtener_columnas(cursor, "inventario")
                if "id" in columnas_inv:
                    cursor.execute("SELECT COUNT(*) FROM inventario")
                    self.variables["productos"].set(str(cursor.fetchone()[0]))
                else:
                    self.variables["productos"].set("N/D")

                if "stock" in columnas_inv:
                    cursor.execute("""
                        SELECT COUNT(*) FROM inventario
                        WHERE CAST(stock AS INTEGER) <= 5
                    """)
                    self.variables["stock_bajo"].set(str(cursor.fetchone()[0]))
                else:
                    self.variables["stock_bajo"].set("N/D")
            else:
                self.variables["productos"].set("0")
                self.variables["stock_bajo"].set("0")

            # Historial de ventas: una fila por producto vendido.
            self.tabla_ventas.delete(*self.tabla_ventas.get_children())
            cursor.execute("""
                SELECT factura, cliente, SUM(total), MAX(fecha)
                FROM ventas
                GROUP BY factura, cliente
                ORDER BY MAX(fecha) DESC, factura DESC
                LIMIT 10
            """)
            for factura, cliente, total, fecha in cursor.fetchall():
                self.tabla_ventas.insert(
                    "", "end",
                    values=(
                        factura or "",
                        cliente or "",
                        self.formato_moneda(total),
                        str(fecha or "")[:10]
                    )
                )

            self.cargar_datos_grafico(cursor)
            self.etiqueta_estado.config(
                text="Información actualizada: " +
                     datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Error de base de datos",
                f"No se pudo actualizar el Dashboard:\n{error}",
                parent=self
            )
        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Ocurrió un problema al cargar el Dashboard:\n{error}",
                parent=self
            )
        finally:
            if conexion:
                conexion.close()

    def limpiar_indicadores(self):
        for variable in self.variables.values():
            variable.set("0")
        self.tabla_ventas.delete(*self.tabla_ventas.get_children())
        self.datos_grafico = []

    # --------------------------------------------------
    # GRÁFICO DE LOS ÚLTIMOS 7 DÍAS
    # --------------------------------------------------

    def cargar_datos_grafico(self, cursor):
        hoy = datetime.now().date()
        fechas = [
            (hoy - timedelta(days=6 - i))
            for i in range(7)
        ]
        valores = {fecha.strftime("%Y-%m-%d"): 0 for fecha in fechas}

        cursor.execute("""
            SELECT substr(fecha, 1, 10), COALESCE(SUM(total), 0)
            FROM ventas
            WHERE substr(fecha, 1, 10) >= ?
              AND substr(fecha, 1, 10) <= ?
            GROUP BY substr(fecha, 1, 10)
        """, (
            fechas[0].strftime("%Y-%m-%d"),
            fechas[-1].strftime("%Y-%m-%d")
        ))

        for fecha, total in cursor.fetchall():
            if fecha in valores:
                valores[fecha] = float(total or 0)

        self.datos_grafico = [
            (fecha.strftime("%d/%m"), valores[fecha.strftime("%Y-%m-%d")])
            for fecha in fechas
        ]
        self.dibujar_grafico()

    def dibujar_grafico(self):
        if not hasattr(self, "grafico"):
            return

        lienzo = self.grafico
        lienzo.delete("all")

        ancho = max(lienzo.winfo_width(), 300)
        alto = max(lienzo.winfo_height(), 220)
        datos = getattr(self, "datos_grafico", [])

        if not datos:
            lienzo.create_text(
                ancho / 2, alto / 2,
                text="No hay datos de ventas para mostrar",
                fill="#64748b",
                font=("Segoe UI", 10)
            )
            return

        margen_izq = 55
        margen_der = 18
        margen_sup = 25
        margen_inf = 38
        area_ancho = ancho - margen_izq - margen_der
        area_alto = alto - margen_sup - margen_inf

        maximo = max((valor for _, valor in datos), default=0)
        escala = maximo if maximo > 0 else 1

        # Líneas horizontales de referencia.
        for nivel in range(5):
            y = margen_sup + area_alto - (area_alto * nivel / 4)
            valor = escala * nivel / 4
            lienzo.create_line(
                margen_izq, y, ancho - margen_der, y,
                fill="#e2e8f0", dash=(2, 3)
            )
            lienzo.create_text(
                margen_izq - 7, y,
                text=self.formato_eje(valor),
                anchor="e",
                fill="#64748b",
                font=("Segoe UI", 7)
            )

        cantidad = len(datos)
        espacio = area_ancho / cantidad
        ancho_barra = min(34, espacio * 0.55)

        for indice, (etiqueta, valor) in enumerate(datos):
            centro_x = margen_izq + espacio * (indice + 0.5)
            barra_alto = (valor / escala) * area_alto if valor else 0
            x1 = centro_x - ancho_barra / 2
            x2 = centro_x + ancho_barra / 2
            y1 = margen_sup + area_alto - barra_alto
            y2 = margen_sup + area_alto

            lienzo.create_rectangle(
                x1, y1, x2, y2,
                fill="#3b82f6",
                outline=""
            )

            if valor > 0:
                lienzo.create_text(
                    centro_x, max(y1 - 10, 10),
                    text=self.formato_eje(valor),
                    fill="#334155",
                    font=("Segoe UI", 7)
                )

            lienzo.create_text(
                centro_x, alto - margen_inf + 17,
                text=etiqueta,
                fill="#64748b",
                font=("Segoe UI", 8)
            )

    @staticmethod
    def formato_eje(valor):
        valor = float(valor or 0)
        if valor >= 1_000_000:
            return f"{valor / 1_000_000:.1f}M"
        if valor >= 1_000:
            return f"{valor / 1_000:.0f}k"
        return f"{valor:.0f}"
