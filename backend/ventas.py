import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)


DB_NAME = "database.db"


class Ventas(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, bg="#f4f6f9")

        self.carrito = {}
        self.clientes_map = {}
        self.productos_map = {}

        self.cliente_var = tk.StringVar()
        self.producto_var = tk.StringVar()
        self.cantidad_var = tk.StringVar(value="1")
        self.stock_var = tk.StringVar(value="0")
        self.factura_var = tk.StringVar()
        self.total_var = tk.StringVar(value="$ 0")
        self.subtotal_var = tk.StringVar(value="$ 0")
        self.descuento_var = tk.StringVar(value="0")
        self.metodo_var = tk.StringVar(value="Efectivo")

        self.crear_tablas()
        self.generar_numero_factura()
        self.widgets()
        self.cargar_clientes()
        self.cargar_productos()

    # ------------------------------------------
    # BASE DE DATOS
    # ------------------------------------------

    def conexion(self):
        return sqlite3.connect(DB_NAME)

    def crear_tablas(self):
        """Crea la tabla ventas con la estructura que utiliza la aplicación."""
        conexion = self.conexion()
        cursor = conexion.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                factura TEXT,
                cliente TEXT,
                producto TEXT,
                precio REAL,
                cantidad INTEGER,
                total REAL,
                fecha TEXT,
                hora TEXT,
                costo REAL
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_ventas_factura
            ON ventas (factura)
        """)
        conexion.commit()
        conexion.close()
    def generar_numero_factura(self):
        """Genera una factura nueva contando facturas, no líneas de productos."""
        conexion = self.conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("""
                SELECT DISTINCT factura
                FROM ventas
                WHERE factura IS NOT NULL
            """)
            mayor = 0
            for (valor,) in cursor.fetchall():
                texto = str(valor)
                if texto.upper().startswith("FAC-"):
                    try:
                        mayor = max(mayor, int(texto.split("-")[-1]))
                    except ValueError:
                        pass
            self.factura_var.set(f"FAC-{mayor + 1:06d}")
        finally:
            conexion.close()
    def formato_moneda(self, valor):
        return "$ {:,.0f}".format(valor).replace(",", ".")

    # ------------------------------------------
    # INTERFAZ
    # ------------------------------------------

    def widgets(self):

        # Título
        encabezado = tk.Frame(self, bg="#f4f6f9")
        encabezado.pack(fill="x", padx=15, pady=(12, 8))

        tk.Label(
            encabezado,
            text="GESTIÓN DE VENTAS",
            font=("Segoe UI", 17, "bold"),
            bg="#f4f6f9",
            fg="#263445"
        ).pack(side="left")

        tk.Button(
            encabezado,
            text="VER VENTAS",
            command=self.ver_ventas,
            bg="#0f766e",
            fg="white",
            activebackground="#115e59",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=16,
            pady=9
        ).pack(side="right")

        # Información de la venta
        informacion = tk.LabelFrame(
            self,
            text=" Información de la venta ",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#263445",
            padx=12,
            pady=12
        )
        informacion.pack(fill="x", padx=15, pady=5)

        informacion.columnconfigure(1, weight=1)
        informacion.columnconfigure(4, weight=1)

        tk.Label(
            informacion, text="Cliente:",
            bg="white", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", padx=5, pady=8)

        self.combo_cliente = ttk.Combobox(
            informacion,
            textvariable=self.cliente_var,
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.combo_cliente.grid(
            row=0, column=1, sticky="ew", padx=5, pady=8
        )

        tk.Label(
            informacion, text="Cantidad:",
            bg="white", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=2, padx=5, pady=8)

        self.entry_cantidad = ttk.Entry(
            informacion,
            textvariable=self.cantidad_var,
            width=10,
            font=("Segoe UI", 10)
        )
        self.entry_cantidad.grid(row=0, column=3, padx=5, pady=8)

        tk.Label(
            informacion, text="Factura:",
            bg="white", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=4, padx=5, pady=8)

        tk.Label(
            informacion,
            textvariable=self.factura_var,
            bg="white",
            fg="#2563eb",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=5, padx=5, pady=8)

        tk.Label(
            informacion, text="Producto:",
            bg="white", font=("Segoe UI", 10, "bold")
        ).grid(row=1, column=0, sticky="w", padx=5, pady=8)

        self.combo_producto = ttk.Combobox(
            informacion,
            textvariable=self.producto_var,
            state="readonly",
            font=("Segoe UI", 10)
        )
        self.combo_producto.grid(
            row=1, column=1, sticky="ew", padx=5, pady=8
        )
        self.combo_producto.bind(
            "<<ComboboxSelected>>", self.mostrar_stock
        )

        tk.Label(
            informacion, text="Stock disponible:",
            bg="white", font=("Segoe UI", 10, "bold")
        ).grid(row=1, column=2, columnspan=2, padx=5, pady=8)

        tk.Label(
            informacion,
            textvariable=self.stock_var,
            bg="white",
            fg="#15803d",
            font=("Segoe UI", 11, "bold")
        ).grid(row=1, column=4, padx=5, pady=8)

        # Tabla carrito
        marco_tabla = tk.LabelFrame(
            self,
            text=" Carrito de compras ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#263445",
            padx=10,
            pady=10
        )
        marco_tabla.pack(fill="both", expand=True, padx=15, pady=8)

        columnas = (
            "id", "producto", "precio",
            "cantidad", "total"
        )

        self.tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=10
        )

        encabezados = {
            "id": "ID",
            "producto": "Producto",
            "precio": "Precio",
            "cantidad": "Cantidad",
            "total": "Total"
        }

        anchos = {
            "id": 55,
            "producto": 250,
            "precio": 120,
            "cantidad": 100,
            "total": 140
        }

        for columna in columnas:
            self.tabla.heading(
                columna, text=encabezados[columna]
            )
            self.tabla.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            marco_tabla,
            orient="vertical",
            command=self.tabla.yview
        )
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        # Opciones
        inferior = tk.Frame(self, bg="#f4f6f9")
        inferior.pack(fill="x", padx=15, pady=8)

        opciones = tk.LabelFrame(
            inferior,
            text=" Opciones del carrito ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            padx=8,
            pady=8
        )
        opciones.pack(side="left", fill="y")

        botones = [
            ("Agregar", self.agregar_producto, "#2563eb"),
            ("Editar", self.editar_producto, "#d97706"),
            ("Eliminar", self.eliminar_producto, "#dc2626"),
            ("Limpiar", self.limpiar_carrito, "#64748b")
        ]

        for texto, funcion, color in botones:
            tk.Button(
                opciones,
                text=texto,
                command=funcion,
                bg=color,
                fg="white",
                activebackground=color,
                activeforeground="white",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                cursor="hand2",
                padx=12,
                pady=8
            ).pack(side="left", padx=3)

        # Totales
        totales = tk.LabelFrame(
            inferior,
            text=" Resumen de venta ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            padx=12,
            pady=8
        )
        totales.pack(side="right", fill="y")

        tk.Label(
            totales, text="Subtotal:",
            bg="white", font=("Segoe UI", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=3)

        tk.Label(
            totales,
            textvariable=self.subtotal_var,
            bg="white",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, padx=5)

        tk.Label(
            totales, text="Descuento:",
            bg="white", font=("Segoe UI", 10)
        ).grid(row=1, column=0, sticky="w", padx=5, pady=3)

        self.entry_descuento = ttk.Entry(
            totales,
            textvariable=self.descuento_var,
            width=12
        )
        self.entry_descuento.grid(
            row=1, column=1, padx=5, pady=3
        )
        self.entry_descuento.bind(
            "<KeyRelease>", lambda e: self.actualizar_totales()
        )

        tk.Label(
            totales, text="Método de pago:",
            bg="white", font=("Segoe UI", 10)
        ).grid(row=2, column=0, padx=5, pady=3)

        ttk.Combobox(
            totales,
            textvariable=self.metodo_var,
            values=[
                "Efectivo", "Transferencia", "Tarjeta",
                "Nequi", "Daviplata", "Crédito"
            ],
            state="readonly",
            width=13
        ).grid(row=2, column=1, padx=5, pady=3)

        tk.Label(
            totales, text="TOTAL:",
            bg="white",
            fg="#15803d",
            font=("Segoe UI", 12, "bold")
        ).grid(row=3, column=0, padx=5, pady=5)

        tk.Label(
            totales,
            textvariable=self.total_var,
            bg="white",
            fg="#15803d",
            font=("Segoe UI", 14, "bold")
        ).grid(row=3, column=1, padx=5, pady=5)

        tk.Button(
            inferior,
            text="FINALIZAR VENTA",
            command=self.finalizar_venta,
            bg="#15803d",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=12
        ).pack(side="right", padx=10)

    # ------------------------------------------
    # CARGAR CLIENTES
    # ------------------------------------------

    def cargar_clientes(self):
        conexion = self.conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("SELECT * FROM clientes")
            registros = cursor.fetchall()

            columnas = [
                campo[0].lower()
                for campo in cursor.description
            ]

            indice_id = next(
                (i for i, c in enumerate(columnas)
                 if c == "id"), 0
            )

            indice_nombre = next(
                (i for i, c in enumerate(columnas)
                 if c in ("nombre", "cliente")), None
            )

            if indice_nombre is None:
                raise ValueError(
                    "No se encontró la columna nombre en clientes."
                )

            self.clientes_map.clear()
            nombres = []

            for registro in registros:
                nombre = str(registro[indice_nombre])
                identificador = registro[indice_id]

                self.clientes_map[nombre] = identificador
                nombres.append(nombre)

            nombres.insert(0, "Consumidor final")
            self.combo_cliente["values"] = nombres
            self.cliente_var.set("Consumidor final")

        except sqlite3.Error as error:
            messagebox.showerror(
                "Error", f"No se pudieron cargar los clientes:\n{error}"
            )
        except ValueError as error:
            messagebox.showerror("Error", str(error))

        finally:
            conexion.close()

    # ------------------------------------------
    # CARGAR PRODUCTOS
    # ------------------------------------------

    def cargar_productos(self):
        conexion = self.conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("PRAGMA table_info(inventario)")
            columnas = [fila[1].lower() for fila in cursor.fetchall()]
            campo_costo = "costo" if "costo" in columnas else "0"

            cursor.execute(f"""
                SELECT id, nombre, precio, stock, {campo_costo}
                FROM inventario
                ORDER BY nombre ASC
            """)
            registros = cursor.fetchall()
            self.productos_map.clear()
            nombres = []

            for id_producto, nombre, precio, stock, costo in registros:
                nombre = str(nombre)
                self.productos_map[nombre] = {
                    "id": id_producto,
                    "precio": float(precio or 0),
                    "stock": int(stock or 0),
                    "costo": float(costo or 0)
                }
                nombres.append(nombre)

            self.combo_producto["values"] = nombres
        except sqlite3.Error as error:
            messagebox.showerror(
                "Error", f"No se pudieron cargar los productos:\n{error}"
            )
        finally:
            conexion.close()
    def mostrar_stock(self, event=None):
        producto = self.producto_var.get()

        if producto in self.productos_map:
            stock = self.productos_map[producto]["stock"]
            self.stock_var.set(str(stock))

    # ------------------------------------------
    # AGREGAR PRODUCTOS AL CARRITO
    # ------------------------------------------

    def agregar_producto(self):

        producto = self.producto_var.get()

        if not producto:
            messagebox.showwarning(
                "Atención", "Seleccione un producto."
            )
            return

        try:
            cantidad = int(self.cantidad_var.get())

            if cantidad <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Atención", "Ingrese una cantidad válida."
            )
            return

        datos = self.productos_map[producto]

        cantidad_actual = self.carrito.get(
            datos["id"], {}
        ).get("cantidad", 0)

        nueva_cantidad = cantidad_actual + cantidad

        if nueva_cantidad > datos["stock"]:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Existencias disponibles: {datos['stock']}"
            )
            return

        self.carrito[datos["id"]] = {
            "producto": producto,
            "precio": datos["precio"],
            "costo": datos.get("costo", 0),
            "cantidad": nueva_cantidad,
            "stock": datos["stock"]
        }

        self.actualizar_tabla()
        self.cantidad_var.set("1")
        self.producto_var.set("")
        self.stock_var.set("0")

    # ------------------------------------------
    # ACTUALIZAR TABLA
    # ------------------------------------------

    def actualizar_tabla(self):

        self.tabla.delete(*self.tabla.get_children())

        for id_producto, datos in self.carrito.items():

            total = datos["precio"] * datos["cantidad"]

            self.tabla.insert(
                "",
                "end",
                iid=str(id_producto),
                values=(
                    id_producto,
                    datos["producto"],
                    self.formato_moneda(datos["precio"]),
                    datos["cantidad"],
                    self.formato_moneda(total)
                )
            )

        self.actualizar_totales()

    # ------------------------------------------
    # EDITAR PRODUCTO
    # ------------------------------------------

    def editar_producto(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atención", "Seleccione un producto del carrito."
            )
            return

        id_producto = int(seleccion[0])
        datos = self.carrito[id_producto]

        cantidad = simpledialog.askinteger(
            "Editar cantidad",
            f"Producto: {datos['producto']}\n"
            "Ingrese la nueva cantidad:",
            initialvalue=datos["cantidad"],
            minvalue=1
        )

        if cantidad is None:
            return

        if cantidad > datos["stock"]:
            messagebox.showwarning(
                "Stock insuficiente",
                f"Stock disponible: {datos['stock']}"
            )
            return

        datos["cantidad"] = cantidad
        self.actualizar_tabla()

    # ------------------------------------------
    # ELIMINAR PRODUCTO
    # ------------------------------------------

    def eliminar_producto(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Atención", "Seleccione un producto."
            )
            return

        id_producto = int(seleccion[0])

        del self.carrito[id_producto]

        self.actualizar_tabla()

    # ------------------------------------------
    # LIMPIAR CARRITO
    # ------------------------------------------

    def limpiar_carrito(self):

        if not self.carrito:
            return

        confirmar = messagebox.askyesno(
            "Confirmar",
            "¿Desea eliminar todos los productos del carrito?"
        )

        if confirmar:
            self.carrito.clear()
            self.actualizar_tabla()

    # ------------------------------------------
    # CALCULAR TOTALES
    # ------------------------------------------

    def actualizar_totales(self):

        subtotal = sum(
            datos["precio"] * datos["cantidad"]
            for datos in self.carrito.values()
        )

        try:
            descuento = float(self.descuento_var.get() or 0)

            if descuento < 0 or descuento > subtotal:
                descuento = 0

        except ValueError:
            descuento = 0

        total = subtotal - descuento

        self.subtotal_var.set(
            self.formato_moneda(subtotal)
        )

        self.total_var.set(
            self.formato_moneda(total)
        )

    # ------------------------------------------
    # FINALIZAR VENTA
    # ------------------------------------------

    def finalizar_venta(self):

        if not self.carrito:
            messagebox.showwarning("Atención", "El carrito está vacío.")
            return

        cliente = self.cliente_var.get()
        if not cliente:
            messagebox.showwarning("Atención", "Seleccione un cliente.")
            return

        try:
            descuento = float(self.descuento_var.get() or 0)
        except ValueError:
            messagebox.showerror("Error", "El descuento debe ser un número válido.")
            return

        subtotal = sum(
            datos["precio"] * datos["cantidad"]
            for datos in self.carrito.values()
        )

        if descuento < 0 or descuento > subtotal:
            messagebox.showerror(
                "Error", "El descuento no puede ser negativo ni superar el subtotal."
            )
            return

        total = subtotal - descuento
        factura = self.factura_var.get()
        ahora = datetime.now()
        fecha = ahora.strftime("%Y-%m-%d")
        hora = ahora.strftime("%H:%M:%S")

        confirmar = messagebox.askyesno(
            "Confirmar venta",
            f"Cliente: {cliente}\n"
            f"Factura: {factura}\n"
            f"Fecha: {fecha}\n"
            f"Hora: {hora}\n"
            f"Subtotal: {self.formato_moneda(subtotal)}\n"
            f"Descuento: {self.formato_moneda(descuento)}\n"
            f"TOTAL: {self.formato_moneda(total)}\n\n"
            "¿Desea finalizar la venta?"
        )
        if not confirmar:
            return

        conexion = self.conexion()
        cursor = conexion.cursor()

        try:
            # Verificar todas las existencias antes de guardar.
            cursor.execute("PRAGMA table_info(inventario)")
            columnas_inventario = [fila[1].lower() for fila in cursor.fetchall()]
            consulta_stock = (
                "SELECT stock, costo FROM inventario WHERE id = ?"
                if "costo" in columnas_inventario
                else "SELECT stock, 0 FROM inventario WHERE id = ?"
            )

            lineas = []
            for id_producto, datos in self.carrito.items():
                cursor.execute(consulta_stock, (id_producto,))
                resultado = cursor.fetchone()

                if resultado is None:
                    raise ValueError(
                        f"El producto {datos['producto']} ya no existe en inventario."
                    )

                stock_actual = int(resultado[0] or 0)
                costo_actual = float(
                    resultado[1] if resultado[1] is not None
                    else datos.get("costo", 0)
                )

                if datos["cantidad"] > stock_actual:
                    raise ValueError(
                        f"Stock insuficiente para {datos['producto']}. "
                        f"Disponible: {stock_actual}."
                    )

                importe_bruto = float(datos["precio"]) * int(datos["cantidad"])
                lineas.append((id_producto, datos, costo_actual, importe_bruto))

            # Una fila por producto, usando exactamente las 9 columnas de ventas.
            # El descuento se distribuye proporcionalmente entre los productos.
            for id_producto, datos, costo_unitario, importe_bruto in lineas:
                proporcion = importe_bruto / subtotal if subtotal else 0
                descuento_linea = descuento * proporcion
                total_linea = importe_bruto - descuento_linea

                cursor.execute("""
                    INSERT INTO ventas (
                        factura, cliente, producto, precio,
                        cantidad, total, fecha, hora, costo
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    factura,
                    cliente,
                    datos["producto"],
                    float(datos["precio"]),
                    int(datos["cantidad"]),
                    round(total_linea, 2),
                    fecha,
                    hora,
                    costo_unitario
                ))

                cursor.execute("""
                    UPDATE inventario
                    SET stock = stock - ?
                    WHERE id = ?
                """, (int(datos["cantidad"]), id_producto))

            conexion.commit()

        except Exception as error:
            conexion.rollback()
            messagebox.showerror(
                "Error al guardar",
                f"No se pudo finalizar la venta:\n{error}"
            )
            return
        finally:
            conexion.close()

        datos_factura = {
            "factura": factura,
            "fecha": fecha,
            "hora": hora,
            "cliente": cliente,
            "subtotal": subtotal,
            "descuento": descuento,
            "total": total,
            "metodo": self.metodo_var.get(),
            "productos": [datos.copy() for datos in self.carrito.values()]
        }

        self.cargar_productos()
        self.carrito.clear()
        self.actualizar_tabla()
        self.descuento_var.set("0")
        self.actualizar_totales()
        self.generar_numero_factura()

        generar = messagebox.askyesno(
            "Venta exitosa",
            "¡La venta se registró correctamente!\n\n"
            "¿Desea generar la factura en PDF?"
        )
        if generar:
            self.generar_pdf(datos_factura)

    # ------------------------------------------
    # CONSULTAR / VER VENTAS REGISTRADAS
    # ------------------------------------------

    def ver_ventas(self):
        """Abre una ventana con el historial de ventas guardadas en SQLite."""
        ventana = tk.Toplevel(self)
        ventana.title("Historial de ventas")
        ventana.geometry("1120x590")
        ventana.minsize(850, 450)
        ventana.configure(bg="#f4f6f9")
        ventana.transient(self.winfo_toplevel())

        encabezado = tk.Frame(ventana, bg="#f4f6f9")
        encabezado.pack(fill="x", padx=18, pady=(15, 8))

        tk.Label(
            encabezado,
            text="HISTORIAL DE VENTAS",
            bg="#f4f6f9",
            fg="#263445",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        filtros = tk.LabelFrame(
            ventana,
            text=" Buscar ventas ",
            bg="white",
            fg="#263445",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10
        )
        filtros.pack(fill="x", padx=18, pady=8)

        tk.Label(
            filtros, text="Factura, cliente, producto o fecha:",
            bg="white", font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(3, 8))

        busqueda_var = tk.StringVar()
        entrada_busqueda = ttk.Entry(
            filtros, textvariable=busqueda_var, width=38
        )
        entrada_busqueda.pack(side="left", padx=4)

        marco_tabla = tk.Frame(ventana, bg="white")
        marco_tabla.pack(fill="both", expand=True, padx=18, pady=8)

        columnas = (
            "factura", "cliente", "producto", "precio",
            "cantidad", "total", "fecha", "hora", "costo"
        )
        tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            height=15
        )

        titulos = {
            "factura": "Factura",
            "cliente": "Cliente",
            "producto": "Producto",
            "precio": "Precio",
            "cantidad": "Cantidad",
            "total": "Total",
            "fecha": "Fecha",
            "hora": "Hora",
            "costo": "Costo"
        }
        anchos = {
            "factura": 115, "cliente": 145, "producto": 170,
            "precio": 90, "cantidad": 75, "total": 100,
            "fecha": 95, "hora": 80, "costo": 90
        }

        for columna in columnas:
            tabla.heading(columna, text=titulos[columna])
            tabla.column(
                columna,
                width=anchos[columna],
                minwidth=65,
                anchor="center"
            )

        scroll_y = ttk.Scrollbar(
            marco_tabla, orient="vertical", command=tabla.yview
        )
        scroll_x = ttk.Scrollbar(
            ventana, orient="horizontal", command=tabla.xview
        )
        tabla.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        tabla.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(fill="x", padx=18)

        pie = tk.Frame(ventana, bg="#f4f6f9")
        pie.pack(fill="x", padx=18, pady=(8, 14))

        resumen_var = tk.StringVar(value="Ventas: 0     Total vendido: $ 0")
        tk.Label(
            pie,
            textvariable=resumen_var,
            bg="#f4f6f9",
            fg="#263445",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        def cargar_historial(*_):
            tabla.delete(*tabla.get_children())
            termino = busqueda_var.get().strip().lower()

            conexion = self.conexion()
            try:
                cursor = conexion.cursor()
                cursor.execute("""
                    SELECT factura, cliente, producto, precio,
                           cantidad, total, fecha, hora, costo
                    FROM ventas
                    ORDER BY fecha DESC, hora DESC, factura DESC
                """)
                registros = cursor.fetchall()
            except sqlite3.Error as error:
                messagebox.showerror(
                    "Error",
                    f"No se pudo consultar el historial:\n{error}",
                    parent=ventana
                )
                return
            finally:
                conexion.close()

            total_general = 0.0
            filas_visibles = 0

            for registro in registros:
                factura, cliente, producto, precio, cantidad, total, fecha, hora, costo = registro
                texto_busqueda = " ".join(
                    str(valor or "") for valor in registro
                ).lower()

                if termino and termino not in texto_busqueda:
                    continue

                total_numero = float(total or 0)
                total_general += total_numero
                filas_visibles += 1

                tabla.insert(
                    "",
                    "end",
                    values=(
                        factura or "",
                        cliente or "",
                        producto or "",
                        self.formato_moneda(float(precio or 0)),
                        int(cantidad or 0),
                        self.formato_moneda(total_numero),
                        fecha or "",
                        hora or "",
                        self.formato_moneda(float(costo or 0))
                    )
                )

            resumen_var.set(
                f"Registros: {filas_visibles}     "
                f"Total vendido mostrado: {self.formato_moneda(total_general)}"
            )

        tk.Button(
            filtros,
            text="Buscar",
            command=cargar_historial,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=13,
            pady=6
        ).pack(side="left", padx=5)

        tk.Button(
            filtros,
            text="Mostrar todo",
            command=lambda: (busqueda_var.set(""), cargar_historial()),
            bg="#64748b",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=13,
            pady=6
        ).pack(side="left", padx=5)

        tk.Button(
            pie,
            text="Actualizar",
            command=cargar_historial,
            bg="#0f766e",
            fg="white",
            activebackground="#115e59",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=13,
            pady=7
        ).pack(side="right")

        entrada_busqueda.bind("<Return>", cargar_historial)
        cargar_historial()
        entrada_busqueda.focus_set()

    def generar_pdf(self, datos):

        carpeta = "facturas"

        os.makedirs(carpeta, exist_ok=True)

        ruta = os.path.join(
            carpeta,
            f"{datos['factura']}.pdf"
        )

        documento = SimpleDocTemplate(
            ruta,
            pagesize=letter,
            rightMargin=35,
            leftMargin=35,
            topMargin=35,
            bottomMargin=35
        )

        estilos = getSampleStyleSheet()

        titulo = ParagraphStyle(
            "TituloFactura",
            parent=estilos["Title"],
            alignment=TA_CENTER,
            fontSize=18,
            textColor=colors.HexColor("#1e3a5f")
        )

        elementos = []

        elementos.append(
            Paragraph("MI PUNTO DE VENTA", titulo)
        )

        elementos.append(Spacer(1, 15))

        elementos.append(
            Paragraph(
                f"<b>Factura:</b> {datos['factura']}<br/>"
                f"<b>Fecha:</b> {datos['fecha']}<br/>"
                f"<b>Hora:</b> {datos.get('hora', '')}<br/>"
                f"<b>Cliente:</b> {datos['cliente']}<br/>"
                f"<b>Método de pago:</b> {datos['metodo']}",
                estilos["Normal"]
            )
        )

        elementos.append(Spacer(1, 20))

        tabla_datos = [
            ["Producto", "Precio", "Cantidad", "Total"]
        ]

        for producto in datos["productos"]:

            precio = producto["precio"]
            cantidad = producto["cantidad"]

            tabla_datos.append([
                producto["producto"],
                self.formato_moneda(precio),
                str(cantidad),
                self.formato_moneda(precio * cantidad)
            ])

        tabla = Table(
            tabla_datos,
            colWidths=[250, 90, 80, 100]
        )

        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#263445")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f1f5f9")]),
            ("PADDING", (0, 0), (-1, -1), 8)
        ]))

        elementos.append(tabla)
        elementos.append(Spacer(1, 20))

        resumen = [
            ["Subtotal:", self.formato_moneda(datos["subtotal"])],
            ["Descuento:", self.formato_moneda(datos["descuento"])],
            ["TOTAL:", self.formato_moneda(datos["total"])]
        ]

        tabla_resumen = Table(
            resumen,
            colWidths=[350, 150],
            hAlign="RIGHT"
        )

        tabla_resumen.setStyle(TableStyle([
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 2), (-1, 2),
             colors.HexColor("#15803d")),
            ("FONTSIZE", (0, 2), (-1, 2), 13),
            ("PADDING", (0, 0), (-1, -1), 8)
        ]))

        elementos.append(tabla_resumen)
        elementos.append(Spacer(1, 30))

        elementos.append(
            Paragraph(
                "¡Gracias por su compra!",
                ParagraphStyle(
                    "Gracias",
                    parent=estilos["Normal"],
                    alignment=TA_CENTER,
                    fontSize=12,
                    textColor=colors.HexColor("#2563eb")
                )
            )
        )

        try:
            documento.build(elementos)

            messagebox.showinfo(
                "Factura generada",
                f"Factura creada correctamente:\n{ruta}"
            )

            os.startfile(os.path.abspath(ruta))

        except Exception as error:
            messagebox.showerror(
                "Error PDF",
                f"No se pudo generar la factura:\n{error}"
            )
