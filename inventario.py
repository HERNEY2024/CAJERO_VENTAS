import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class Inventario(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, bg="#F1F5F9")

        self.db_name = "database.db"
        self.pagina_actual = 0
        self.registros_por_pagina = 16
        self.total_registros = 0
        self.total_pages = 0
        self.busqueda_activa = False
        self.termino_busqueda = ""

        self.configurar_estilos()
        self.widgets()
        self.mostrar()

    # ==================================================
    # CONEXIÓN A BASE DE DATOS
    # ==================================================

    def conectar_db(self):
        return sqlite3.connect(self.db_name)

    # ==================================================
    # ESTILOS
    # ==================================================

    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Inventario.Treeview",
            background="#FFFFFF",
            foreground="#334155",
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10),
            rowheight=38,
            borderwidth=0
        )

        estilo.configure(
            "Inventario.Treeview.Heading",
            background="#1E293B",
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 12),
            relief="flat"
        )

        estilo.map(
            "Inventario.Treeview.Heading",
            background=[("active", "#334155")],
            foreground=[("active", "#FFFFFF")]
        )

        estilo.map(
            "Inventario.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#1E40AF")]
        )

        estilo.configure(
            "Inventario.Vertical.TScrollbar",
            background="#CBD5E1",
            troughcolor="#F1F5F9",
            borderwidth=0,
            arrowsize=14
        )

        estilo.configure(
            "Inventario.Horizontal.TScrollbar",
            background="#CBD5E1",
            troughcolor="#F1F5F9",
            borderwidth=0
        )

        estilo.configure(
            "Inventario.TEntry",
            padding=9,
            font=("Segoe UI", 11)
        )

    # ==================================================
    # BOTÓN PERSONALIZADO
    # ==================================================

    def crear_boton(self, parent, texto, color, hover, comando, ancho=12):
        boton = tk.Button(
            parent,
            text=texto,
            font=("Segoe UI", 10, "bold"),
            bg=color,
            fg="#FFFFFF",
            activebackground=hover,
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=comando
        )
        boton.configure(width=ancho, height=2)
        boton.bind("<Enter>", lambda e: boton.config(bg=hover))
        boton.bind("<Leave>", lambda e: boton.config(bg=color))
        return boton

    # ==================================================
    # INTERFAZ PRINCIPAL
    # ==================================================

    def widgets(self):
        tk.Label(
            self,
            text="GESTIÓN DE INVENTARIO",
            font=("Segoe UI", 19, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).place(x=22, y=12)

        tk.Label(
            self,
            text="Administra, consulta y controla tus productos",
            font=("Segoe UI", 10),
            bg="#F1F5F9",
            fg="#64748B"
        ).place(x=24, y=45)

        # BUSCADOR
        framebuscar = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        framebuscar.place(x=20, y=80, width=500, height=55)

        self.entry_producto = ttk.Entry(
            framebuscar,
            style="Inventario.TEntry"
        )
        self.entry_producto.place(x=10, y=8, width=310, height=38)
        self.entry_producto.bind(
            "<Return>",
            lambda e: self.filtrar_productos(self.entry_producto.get())
        )

        self.crear_boton(
            framebuscar, "Buscar", "#2563EB", "#1D4ED8",
            lambda: self.filtrar_productos(self.entry_producto.get())
        ).place(x=330, y=8, width=80, height=38)

        self.crear_boton(
            framebuscar, "Limpiar", "#64748B", "#475569",
            self.limpiar_busqueda
        ).place(x=415, y=8, width=75, height=38)

        # TABLA
        tabla_frame = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        tabla_frame.place(x=20, y=150, width=850, height=340)

        scroll_y = ttk.Scrollbar(
            tabla_frame,
            orient=tk.VERTICAL,
            style="Inventario.Vertical.TScrollbar"
        )
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        scroll_x = ttk.Scrollbar(
            tabla_frame,
            orient=tk.HORIZONTAL,
            style="Inventario.Horizontal.TScrollbar"
        )
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        columnas = (
            "ID", "PRODUCTO", "PROVEEDOR",
            "PRECIO", "COSTO", "STOCK", "CATEGORIA"
        )

        self.tre = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            style="Inventario.Treeview",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        self.tre.pack(expand=True, fill=tk.BOTH)

        scroll_y.config(command=self.tre.yview)
        scroll_x.config(command=self.tre.xview)

        encabezados = {
            "ID": "ID",
            "PRODUCTO": "PRODUCTO",
            "PROVEEDOR": "PROVEEDOR",
            "PRECIO": "PRECIO VENTA",
            "COSTO": "COSTO",
            "STOCK": "EXISTENCIAS",
            "CATEGORIA": "CATEGORÍA"
        }

        for columna, texto in encabezados.items():
            self.tre.heading(columna, text=texto, anchor="center")

        self.tre.column("ID", width=55, minwidth=45, anchor="center")
        self.tre.column("PRODUCTO", width=190, minwidth=140, anchor="w")
        self.tre.column("PROVEEDOR", width=160, minwidth=120, anchor="w")
        self.tre.column("PRECIO", width=115, minwidth=90, anchor="center")
        self.tre.column("COSTO", width=105, minwidth=90, anchor="center")
        self.tre.column("STOCK", width=95, minwidth=70, anchor="center")
        self.tre.column("CATEGORIA", width=135, minwidth=100, anchor="center")

        self.tre.tag_configure("par", background="#F8FAFC", foreground="#334155")
        self.tre.tag_configure("impar", background="#FFFFFF", foreground="#334155")
        self.tre.bind("<Double-1>", lambda e: self.editar_producto())

        # PANEL DE ADMINISTRACIÓN
        opciones = tk.LabelFrame(
            self,
            text="  ADMINISTRAR PRODUCTOS  ",
            font=("Segoe UI", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155",
            bd=1,
            relief="solid",
            padx=8,
            pady=8
        )
        opciones.place(x=20, y=505, width=450, height=85)

        self.crear_boton(
            opciones, "+ Registrar", "#16A34A", "#15803D",
            self.ventana_agregar
        ).place(x=8, y=12, width=125, height=42)

        self.crear_boton(
            opciones, "✎ Editar", "#2563EB", "#1D4ED8",
            self.editar_producto
        ).place(x=145, y=12, width=110, height=42)

        self.crear_boton(
            opciones, "✖ Eliminar", "#DC2626", "#B91C1C",
            self.eliminar_producto
        ).place(x=265, y=12, width=110, height=42)

        # PAGINACIÓN
        self.frame_paginacion = tk.Frame(self, bg="#F1F5F9")
        self.frame_paginacion.place(x=590, y=515, width=280, height=55)

        self.btn_anterior = tk.Button(
            self.frame_paginacion,
            text="◀",
            font=("Segoe UI", 11, "bold"),
            bg="#1E293B",
            fg="#FFFFFF",
            activebackground="#334155",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.pagina_anterior
        )
        self.btn_anterior.place(x=5, y=5, width=42, height=38)

        self.label_pagina = tk.Label(
            self.frame_paginacion,
            text="Página 1 de 1",
            font=("Segoe UI", 10, "bold"),
            bg="#F1F5F9",
            fg="#334155"
        )
        self.label_pagina.place(x=55, y=13, width=145)

        self.btn_siguiente = tk.Button(
            self.frame_paginacion,
            text="▶",
            font=("Segoe UI", 11, "bold"),
            bg="#1E293B",
            fg="#FFFFFF",
            activebackground="#334155",
            activeforeground="#FFFFFF",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.pagina_siguiente
        )
        self.btn_siguiente.place(x=210, y=5, width=42, height=38)

        self.label_registros = tk.Label(
            self,
            text="Total de productos: 0",
            font=("Segoe UI", 9, "bold"),
            bg="#F1F5F9",
            fg="#64748B"
        )
        self.label_registros.place(x=20, y=475)

    # ==================================================
    # VENTANA REGISTRAR
    # ==================================================

    def ventana_agregar(self):
        ventana = tk.Toplevel(self)
        ventana.title("Registrar producto")
        ventana.geometry("450x570+450+70")
        ventana.config(bg="#F1F5F9")
        ventana.resizable(False, False)
        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()

        tk.Label(
            ventana,
            text="REGISTRAR PRODUCTO",
            font=("Segoe UI", 16, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(pady=15)

        marco = tk.LabelFrame(
            ventana,
            text="Información del producto",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#334155",
            padx=15,
            pady=15
        )
        marco.place(x=25, y=65, width=400, height=470)

        campos = [
            ("Nombre:", "nombre"),
            ("Proveedor:", "proveedor"),
            ("Precio:", "precio"),
            ("Costo:", "costo"),
            ("Stock:", "stock"),
            ("Categoría:", "categoria")
        ]

        entradas = {}
        for i, (texto, clave) in enumerate(campos):
            tk.Label(
                marco,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                bg="#FFFFFF",
                fg="#475569"
            ).place(x=5, y=15 + i * 55)

            entrada = ttk.Entry(marco, font=("Segoe UI", 11))
            entrada.place(x=115, y=12 + i * 55, width=245, height=35)
            entradas[clave] = entrada

        self.crear_boton(
            marco,
            "Guardar producto",
            "#16A34A",
            "#15803D",
            lambda: self.registrar_producto(entradas, ventana)
        ).place(x=65, y=365, width=250, height=45)

    # ==================================================
    # VALIDAR DATOS
    # ==================================================

    def validar_datos(self, nombre, proveedor, precio, costo, stock, categoria):
        valores = [
            nombre.strip(), proveedor.strip(), precio.strip(),
            costo.strip(), stock.strip(), categoria.strip()
        ]

        if not all(valores):
            raise ValueError("Todos los campos son obligatorios.")

        try:
            precio = float(precio.replace(",", "").replace("$", "").strip())
            costo = float(costo.replace(",", "").replace("$", "").strip())
            stock_float = float(stock.strip())

            if not stock_float.is_integer():
                raise ValueError

            stock = int(stock_float)

        except ValueError:
            raise ValueError(
                "Precio y costo deben ser números válidos y el stock debe ser un número entero."
            )

        if precio < 0 or costo < 0 or stock < 0:
            raise ValueError("No se permiten valores negativos.")

        return (
            nombre.strip(),
            proveedor.strip(),
            precio,
            costo,
            stock,
            categoria.strip()
        )

    # ==================================================
    # REGISTRAR PRODUCTO
    # ==================================================

    def registrar_producto(self, entradas, ventana):
        try:
            datos = self.validar_datos(
                entradas["nombre"].get(),
                entradas["proveedor"].get(),
                entradas["precio"].get(),
                entradas["costo"].get(),
                entradas["stock"].get(),
                entradas["categoria"].get()
            )

            with self.conectar_db() as conn:
                conn.execute(
                    """
                    INSERT INTO inventario
                    (nombre, proveedor, precio, costo, stock, categoria)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    datos
                )

            self.busqueda_activa = False
            self.termino_busqueda = ""
            self.entry_producto.delete(0, tk.END)
            self.pagina_actual = 0
            self.mostrar()
            ventana.destroy()

            messagebox.showinfo(
                "Registro exitoso",
                "Producto registrado correctamente."
            )

        except ValueError as e:
            messagebox.showerror("Datos incorrectos", str(e))
        except sqlite3.Error as e:
            messagebox.showerror("Error de base de datos", str(e))

    # ==================================================
    # EDITAR PRODUCTO: OBTENER REGISTRO SELECCIONADO
    # ==================================================

    def editar_producto(self):
        seleccion = self.tre.selection()

        if not seleccion:
            messagebox.showwarning(
                "Editar producto",
                "Seleccione un producto de la tabla."
            )
            return

        item_id = self.tre.item(seleccion[0], "values")[0]

        try:
            with self.conectar_db() as conn:
                producto = conn.execute(
                    """
                    SELECT nombre, proveedor, precio,
                           costo, stock, categoria
                    FROM inventario
                    WHERE id = ?
                    """,
                    (item_id,)
                ).fetchone()

            if producto is None:
                messagebox.showerror("Error", "No se encontró el producto.")
                self.cargar_inventario()
                return

            self.abrir_ventana_editar(item_id, producto)

        except sqlite3.Error as e:
            messagebox.showerror("Error", str(e))

    # ==================================================
    # VENTANA EDITAR
    # ==================================================

    def abrir_ventana_editar(self, item_id, producto):
        ventana = tk.Toplevel(self)
        ventana.title("Actualizar inventario")
        ventana.geometry("450x570+450+70")
        ventana.config(bg="#F1F5F9")
        ventana.resizable(False, False)
        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()

        tk.Label(
            ventana,
            text="ACTUALIZAR INVENTARIO",
            font=("Segoe UI", 16, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(pady=15)

        marco = tk.LabelFrame(
            ventana,
            text="Modificar información del producto",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#334155",
            padx=15,
            pady=15
        )
        marco.place(x=25, y=65, width=400, height=470)

        campos = [
            ("Nombre:", producto[0]),
            ("Proveedor:", producto[1]),
            ("Precio:", producto[2]),
            ("Costo:", producto[3]),
            ("Stock:", producto[4]),
            ("Categoría:", producto[5])
        ]

        entradas = []
        for i, (texto, valor) in enumerate(campos):
            tk.Label(
                marco,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                bg="#FFFFFF",
                fg="#475569"
            ).place(x=5, y=15 + i * 55)

            entrada = ttk.Entry(marco, font=("Segoe UI", 11))
            entrada.place(x=115, y=12 + i * 55, width=245, height=35)
            entrada.insert(0, str(valor))
            entradas.append(entrada)

        self.crear_boton(
            marco,
            "Actualizar inventario",
            "#2563EB",
            "#1D4ED8",
            lambda: self.actualizar_inventario(item_id, entradas, ventana)
        ).place(x=65, y=355, width=250, height=45)

        self.crear_boton(
            marco,
            "Cancelar",
            "#64748B",
            "#475569",
            ventana.destroy
        ).place(x=65, y=410, width=250, height=38)

    # ==================================================
    # ACTUALIZAR INVENTARIO EN BASE DE DATOS
    # ==================================================

    def actualizar_inventario(self, item_id, entradas, ventana):
        try:
            datos = self.validar_datos(
                entradas[0].get(),
                entradas[1].get(),
                entradas[2].get(),
                entradas[3].get(),
                entradas[4].get(),
                entradas[5].get()
            )

            with self.conectar_db() as conn:
                cursor = conn.execute(
                    """
                    UPDATE inventario
                    SET nombre = ?,
                        proveedor = ?,
                        precio = ?,
                        costo = ?,
                        stock = ?,
                        categoria = ?
                    WHERE id = ?
                    """,
                    datos + (item_id,)
                )

                if cursor.rowcount == 0:
                    messagebox.showwarning(
                        "Actualizar inventario",
                        "No se encontró el producto que desea actualizar."
                    )
                    ventana.destroy()
                    self.cargar_inventario()
                    return

            # Conservar la búsqueda activa y volver a la primera página
            self.pagina_actual = 0
            self.cargar_inventario()
            ventana.destroy()

            messagebox.showinfo(
                "Actualización exitosa",
                "El producto y sus existencias se actualizaron correctamente."
            )

        except ValueError as e:
            messagebox.showerror("Datos incorrectos", str(e))
        except sqlite3.Error as e:
            messagebox.showerror("Error de base de datos", str(e))

    # ==================================================
    # ELIMINAR PRODUCTO
    # ==================================================

    def eliminar_producto(self):
        seleccion = self.tre.selection()

        if not seleccion:
            messagebox.showwarning(
                "Eliminar",
                "Seleccione un producto para eliminar."
            )
            return

        producto_id = self.tre.item(seleccion[0], "values")[0]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Desea eliminar el producto ID {producto_id}?"
        )
        if not confirmar:
            return

        try:
            with self.conectar_db() as conn:
                cursor = conn.execute(
                    "DELETE FROM inventario WHERE id = ?",
                    (producto_id,)
                )

                if cursor.rowcount == 0:
                    messagebox.showwarning(
                        "Eliminar",
                        "El producto ya no existe en la base de datos."
                    )

            self.cargar_inventario()

            messagebox.showinfo(
                "Eliminación exitosa",
                "Producto eliminado correctamente."
            )

        except sqlite3.Error as e:
            messagebox.showerror("Error", str(e))

    # ==================================================
    # FORMATO DE FILAS
    # ==================================================

    def formatear_fila(self, row):
        fila = list(row)

        for posicion in (3, 4):
            try:
                fila[posicion] = f"${float(fila[posicion]):,.2f}"
            except (ValueError, TypeError, IndexError):
                fila[posicion] = "$0.00"

        return fila

    # ==================================================
    # INSERTAR FILAS EN TABLA
    # ==================================================

    def insertar_filas(self, rows):
        self.tre.delete(*self.tre.get_children())

        for i, row in enumerate(rows):
            etiqueta = "par" if i % 2 == 0 else "impar"
            self.tre.insert(
                "",
                tk.END,
                values=self.formatear_fila(row),
                tags=(etiqueta,)
            )

    # ==================================================
    # CARGAR INVENTARIO / RESULTADOS DE BÚSQUEDA
    # ==================================================

    def cargar_inventario(self):
        try:
            with self.conectar_db() as conn:
                cursor = conn.cursor()

                if self.busqueda_activa and self.termino_busqueda:
                    condicion = "WHERE nombre LIKE ?"
                    parametros = (f"%{self.termino_busqueda}%",)

                    cursor.execute(
                        f"SELECT COUNT(*) FROM inventario {condicion}",
                        parametros
                    )
                else:
                    condicion = ""
                    parametros = ()
                    cursor.execute("SELECT COUNT(*) FROM inventario")

                self.total_registros = cursor.fetchone()[0]

                self.total_pages = (
                    self.total_registros + self.registros_por_pagina - 1
                ) // self.registros_por_pagina

                if self.total_pages == 0:
                    self.pagina_actual = 0
                elif self.pagina_actual >= self.total_pages:
                    self.pagina_actual = self.total_pages - 1

                offset = self.pagina_actual * self.registros_por_pagina

                consulta = f"""
                    SELECT id, nombre, proveedor, precio,
                           costo, stock, categoria
                    FROM inventario
                    {condicion}
                    ORDER BY id DESC
                    LIMIT ? OFFSET ?
                """

                cursor.execute(
                    consulta,
                    parametros + (self.registros_por_pagina, offset)
                )
                rows = cursor.fetchall()

            self.insertar_filas(rows)
            self.actualizar_botones_navegacion()

            if self.busqueda_activa:
                texto = f"Resultados: {self.total_registros}"
            else:
                texto = f"Total de productos: {self.total_registros}"

            self.label_registros.config(
                text=f"{texto} | Mostrando: {len(rows)}"
            )

        except sqlite3.Error as e:
            messagebox.showerror(
                "Error al cargar inventario",
                str(e)
            )

    # ==================================================
    # MOSTRAR INVENTARIO
    # ==================================================

    def mostrar(self):
        self.cargar_inventario()

    # ==================================================
    # ACTUALIZAR PAGINACIÓN
    # ==================================================

    def actualizar_botones_navegacion(self):
        self.btn_anterior.config(
            state=tk.NORMAL if self.pagina_actual > 0 else tk.DISABLED
        )

        self.btn_siguiente.config(
            state=(
                tk.NORMAL
                if self.pagina_actual < self.total_pages - 1
                else tk.DISABLED
            )
        )

        self.label_pagina.config(
            text=(
                f"Página {self.pagina_actual + 1} "
                f"de {max(1, self.total_pages)}"
            )
        )

    # ==================================================
    # PÁGINA ANTERIOR
    # ==================================================

    def pagina_anterior(self):
        if self.pagina_actual > 0:
            self.pagina_actual -= 1
            self.cargar_inventario()

    # ==================================================
    # PÁGINA SIGUIENTE
    # ==================================================

    def pagina_siguiente(self):
        if self.pagina_actual < self.total_pages - 1:
            self.pagina_actual += 1
            self.cargar_inventario()

    # ==================================================
    # BUSCAR PRODUCTOS
    # ==================================================

    def filtrar_productos(self, nombre_producto):
        nombre_producto = nombre_producto.strip()

        if not nombre_producto:
            self.limpiar_busqueda()
            return

        self.termino_busqueda = nombre_producto
        self.busqueda_activa = True
        self.pagina_actual = 0
        self.cargar_inventario()

        if self.total_registros == 0:
            messagebox.showinfo(
                "Búsqueda",
                "No se encontraron productos."
            )

    # ==================================================
    # LIMPIAR BÚSQUEDA
    # ==================================================

    def limpiar_busqueda(self):
        self.entry_producto.delete(0, tk.END)
        self.termino_busqueda = ""
        self.busqueda_activa = False
        self.pagina_actual = 0
        self.cargar_inventario()


