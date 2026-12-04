import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox


class Clientes(tk.Frame):

    DB_NAME = "database.db"
    REGISTROS_POR_PAGINA = 16

    def __init__(self, parent):
        super().__init__(parent, bg="#F4F6F9")

        self.pagina_actual = 0
        self.total_registros = 0
        self.total_pages = 0
        self.busqueda_activa = ""

        self.widgets()
        self.cargar_registros()

    # ==================================================
    # CONEXION BASE DE DATOS
    # ==================================================

    def conectar(self):
        return sqlite3.connect(self.DB_NAME)

    # ==================================================
    # INTERFAZ PRINCIPAL
    # ==================================================

    def widgets(self):

        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Clientes.Treeview",
            background="#FFFFFF",
            foreground="#34495E",
            rowheight=35,
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10)
        )

        estilo.configure(
            "Clientes.Treeview.Heading",
            background="#263B55",
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )

        estilo.map(
            "Clientes.Treeview",
            background=[("selected", "#3498DB")],
            foreground=[("selected", "white")]
        )

        estilo.map(
            "Clientes.Treeview.Heading",
            background=[("active", "#344F70")]
        )

        # TITULO

        tk.Label(
            self,
            text="GESTIÓN DE CLIENTES",
            font=("Segoe UI", 19, "bold"),
            bg="#F4F6F9",
            fg="#263B55"
        ).place(x=20, y=12)

        tk.Label(
            self,
            text="Administra, consulta y actualiza la información de tus clientes",
            font=("Segoe UI", 9),
            bg="#F4F6F9",
            fg="#7F8C8D"
        ).place(x=22, y=48)

        # BUSQUEDA

        framebuscar = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="#E0E6ED",
            highlightthickness=1
        )

        framebuscar.place(
            x=20, y=85,
            width=650, height=55
        )

        tk.Label(
            framebuscar,
            text="Buscar:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#34495E"
        ).place(x=12, y=16)

        self.entry_cliente = ttk.Entry(
            framebuscar,
            font=("Segoe UI", 11)
        )

        self.entry_cliente.place(
            x=85, y=10,
            width=330, height=35
        )

        self.entry_cliente.bind(
            "<Return>",
            lambda event: self.buscar()
        )

        tk.Button(
            framebuscar,
            text="Buscar",
            font=("Segoe UI", 9, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.buscar
        ).place(x=425, y=10, width=95, height=35)

        tk.Button(
            framebuscar,
            text="Limpiar",
            font=("Segoe UI", 9, "bold"),
            bg="#E9EEF3",
            fg="#34495E",
            activebackground="#D5DDE5",
            relief="flat",
            cursor="hand2",
            command=self.limpiar_busqueda
        ).place(x=530, y=10, width=90, height=35)

        # TABLA

        treFrame = tk.Frame(
            self,
            bg="white",
            highlightbackground="#DCE2E8",
            highlightthickness=1
        )

        treFrame.place(
            x=20, y=155,
            width=850, height=355
        )

        scrol_y = ttk.Scrollbar(
            treFrame,
            orient=tk.VERTICAL
        )

        scrol_y.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

        scrol_x = ttk.Scrollbar(
            treFrame,
            orient=tk.HORIZONTAL
        )

        scrol_x.pack(
            side=tk.BOTTOM,
            fill=tk.X
        )

        # ORDEN EXACTO DE LOS CAMPOS
        # Celular es el ultimo campo.

        columnas = (
            "ID",
            "Nombre",
            "Cedula",
            "Direccion",
            "Correo",
            "Celular"
        )

        self.tre = ttk.Treeview(
            treFrame,
            columns=columnas,
            show="headings",
            style="Clientes.Treeview",
            yscrollcommand=scrol_y.set,
            xscrollcommand=scrol_x.set
        )

        self.tre.pack(
            expand=True,
            fill=tk.BOTH
        )

        scrol_y.config(command=self.tre.yview)
        scrol_x.config(command=self.tre.xview)

        encabezados = {
            "ID": "ID",
            "Nombre": "NOMBRE COMPLETO",
            "Cedula": "CÉDULA",
            "Direccion": "DIRECCIÓN",
            "Correo": "CORREO ELECTRÓNICO",
            "Celular": "CELULAR"
        }

        anchos = {
            "ID": 55,
            "Nombre": 180,
            "Cedula": 110,
            "Direccion": 190,
            "Correo": 200,
            "Celular": 110
        }

        for columna in columnas:

            self.tre.heading(
                columna,
                text=encabezados[columna]
            )

            self.tre.column(
                columna,
                width=anchos[columna],
                minwidth=50,
                anchor="center"
            )

        # COLORES DE FILAS

        self.tre.tag_configure(
            "par",
            background="#FFFFFF"
        )

        self.tre.tag_configure(
            "impar",
            background="#F0F4F8"
        )

        # ACCIONES

        opciones = tk.LabelFrame(
            self,
            text=" ACCIONES ",
            bg="#FFFFFF",
            fg="#263B55",
            font=("Segoe UI", 10, "bold"),
            bd=1,
            relief="solid"
        )

        opciones.place(
            x=20, y=520,
            width=400, height=75
        )

        tk.Button(
            opciones,
            text="+ Registrar",
            font=("Segoe UI", 9, "bold"),
            bg="#27AE60",
            fg="white",
            activebackground="#219150",
            relief="flat",
            cursor="hand2",
            command=self.ventana_registrar
        ).place(x=10, y=12, width=110, height=38)

        tk.Button(
            opciones,
            text="Editar",
            font=("Segoe UI", 9, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            relief="flat",
            cursor="hand2",
            command=self.modificar
        ).place(x=135, y=12, width=100, height=38)

        tk.Button(
            opciones,
            text="Eliminar",
            font=("Segoe UI", 9, "bold"),
            bg="#E74C3C",
            fg="white",
            activebackground="#C0392B",
            relief="flat",
            cursor="hand2",
            command=self.eliminar
        ).place(x=250, y=12, width=110, height=38)

        # PAGINACION

        paginacion = tk.Frame(
            self,
            bg="#F4F6F9"
        )

        paginacion.place(
            x=440, y=525,
            width=430, height=65
        )

        self.btn_primera = self.crear_boton_pagina(
            paginacion, "«", 0, 5
        )

        self.btn_anterior = self.crear_boton_pagina(
            paginacion, "‹", 42, 5
        )

        self.lbl_pagina = tk.Label(
            paginacion,
            text="Página 1 de 1",
            font=("Segoe UI", 10, "bold"),
            bg="#F4F6F9",
            fg="#263B55"
        )

        self.lbl_pagina.place(
            x=95, y=10,
            width=140, height=30
        )

        self.btn_siguiente = self.crear_boton_pagina(
            paginacion, "›", 245, 5
        )

        self.btn_ultima = self.crear_boton_pagina(
            paginacion, "»", 287, 5
        )

        self.lbl_registros = tk.Label(
            self,
            text="Total de registros: 0",
            font=("Segoe UI", 9, "bold"),
            bg="#F4F6F9",
            fg="#7F8C8D"
        )

        self.lbl_registros.place(
            x=20, y=605
        )

    # ==================================================
    # BOTONES PAGINACION
    # ==================================================

    def crear_boton_pagina(self, parent, texto, x, y):

        boton = tk.Button(
            parent,
            text=texto,
            font=("Segoe UI", 14, "bold"),
            bg="#263B55",
            fg="white",
            activebackground="#3498DB",
            activeforeground="white",
            relief="flat",
            cursor="hand2"
        )

        boton.place(
            x=x, y=y,
            width=36, height=32
        )

        return boton

    # ==================================================
    # CARGAR REGISTROS
    # ==================================================

    def cargar_registros(self):

        try:

            with self.conectar() as conn:

                cursor = conn.cursor()

                condicion = ""
                parametros = ()

                # BUSQUEDA EN TODOS LOS CAMPOS

                if self.busqueda_activa:

                    condicion = """
                        WHERE CAST(nombre AS TEXT) LIKE ?
                        OR CAST(cedula AS TEXT) LIKE ?
                        OR CAST(direccion AS TEXT) LIKE ?
                        OR CAST(correo AS TEXT) LIKE ?
                        OR CAST(celular AS TEXT) LIKE ?
                    """

                    texto = f"%{self.busqueda_activa}%"

                    parametros = (
                        texto,
                        texto,
                        texto,
                        texto,
                        texto
                    )

                # TOTAL REGISTROS

                cursor.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM clientes
                    {condicion}
                    """,
                    parametros
                )

                self.total_registros = cursor.fetchone()[0]

                # CALCULAR PAGINAS

                self.total_pages = (
                    (self.total_registros +
                     self.REGISTROS_POR_PAGINA - 1)
                    // self.REGISTROS_POR_PAGINA
                )

                if self.total_pages == 0:

                    self.pagina_actual = 0

                else:

                    self.pagina_actual = min(
                        max(0, self.pagina_actual),
                        self.total_pages - 1
                    )

                offset = (
                    self.pagina_actual *
                    self.REGISTROS_POR_PAGINA
                )

                # CONSULTA CON ORDEN DEFINIDO
                # CELULAR SIEMPRE AL FINAL

                cursor.execute(
                    f"""
                    SELECT
                        ID,
                        nombre,
                        cedula,
                        direccion,
                        correo,
                        celular
                    FROM clientes
                    {condicion}
                    ORDER BY ID ASC
                    LIMIT ? OFFSET ?
                    """,
                    parametros + (
                        self.REGISTROS_POR_PAGINA,
                        offset
                    )
                )

                registros = cursor.fetchall()

            # LIMPIAR TABLA

            self.tre.delete(
                *self.tre.get_children()
            )

            # MOSTRAR REGISTROS

            for indice, registro in enumerate(registros):

                etiqueta = (
                    "par" if indice % 2 == 0
                    else "impar"
                )

                self.tre.insert(
                    "",
                    tk.END,
                    values=registro,
                    tags=(etiqueta,)
                )

            self.actualizar_botones_navegacion()

        except sqlite3.Error as e:

            messagebox.showerror(
                "Error de base de datos",
                f"No se pudieron cargar los clientes:\n{e}"
            )

    # ==================================================
    # ACTUALIZAR PAGINACION
    # ==================================================

    def actualizar_botones_navegacion(self):

        pagina = self.pagina_actual + 1

        total = max(1, self.total_pages)

        self.lbl_pagina.config(
            text=f"Página {pagina} de {total}"
        )

        self.lbl_registros.config(
            text=(
                f"Total de registros: {self.total_registros}  |  "
                f"Mostrando: {len(self.tre.get_children())}"
            )
        )

        self.btn_primera.config(
            command=self.primera_pagina,
            state=(
                tk.NORMAL
                if self.pagina_actual > 0
                else tk.DISABLED
            )
        )

        self.btn_anterior.config(
            command=self.pagina_anterior,
            state=(
                tk.NORMAL
                if self.pagina_actual > 0
                else tk.DISABLED
            )
        )

        self.btn_siguiente.config(
            command=self.pagina_siguiente,
            state=(
                tk.NORMAL
                if self.pagina_actual < self.total_pages - 1
                else tk.DISABLED
            )
        )

        self.btn_ultima.config(
            command=self.ultima_pagina,
            state=(
                tk.NORMAL
                if self.pagina_actual < self.total_pages - 1
                else tk.DISABLED
            )
        )

    # ==================================================
    # NAVEGACION
    # ==================================================

    def primera_pagina(self):

        self.pagina_actual = 0
        self.cargar_registros()

    def pagina_anterior(self):

        if self.pagina_actual > 0:

            self.pagina_actual -= 1
            self.cargar_registros()

    def pagina_siguiente(self):

        if self.pagina_actual < self.total_pages - 1:

            self.pagina_actual += 1
            self.cargar_registros()

    def ultima_pagina(self):

        if self.total_pages > 0:

            self.pagina_actual = self.total_pages - 1
            self.cargar_registros()

    # ==================================================
    # BUSCAR CLIENTES
    # ==================================================

    def buscar(self):

        self.busqueda_activa = (
            self.entry_cliente.get().strip()
        )

        self.pagina_actual = 0

        self.cargar_registros()

    def limpiar_busqueda(self):

        self.entry_cliente.delete(0, tk.END)

        self.busqueda_activa = ""

        self.pagina_actual = 0

        self.cargar_registros()

    # ==================================================
    # VENTANA REGISTRAR CLIENTE
    # ==================================================

    def ventana_registrar(self):

        ventana = tk.Toplevel(self)

        ventana.title("Registrar Cliente")
        ventana.geometry("460x530+450+100")
        ventana.config(bg="#F4F6F9")
        ventana.resizable(False, False)
        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()
        ventana.focus_set()
        ventana.lift()

        tk.Label(
            ventana,
            text="NUEVO CLIENTE",
            font=("Segoe UI", 19, "bold"),
            bg="#F4F6F9",
            fg="#263B55"
        ).pack(pady=20)

        formulario = tk.LabelFrame(
            ventana,
            text="Información del cliente",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#263B55",
            padx=15,
            pady=15
        )

        formulario.pack(
            padx=20,
            fill="both",
            expand=True
        )

        # ORDEN: CELULAR ULTIMO

        campos = [
            ("Nombre completo:", "nombre"),
            ("Cédula:", "cedula"),
            ("Dirección:", "direccion"),
            ("Correo:", "correo"),
            ("Celular:", "celular")
        ]

        entradas = {}

        for fila, (texto, clave) in enumerate(campos):

            tk.Label(
                formulario,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg="#34495E"
            ).grid(
                row=fila,
                column=0,
                sticky="w",
                padx=5,
                pady=12
            )

            entrada = ttk.Entry(
                formulario,
                font=("Segoe UI", 10)
            )

            entrada.grid(
                row=fila,
                column=1,
                padx=10,
                pady=12,
                sticky="ew",
                ipady=5
            )

            entradas[clave] = entrada

        formulario.columnconfigure(
            1,
            weight=1
        )

        # GUARDAR CLIENTE

        def guardar():

            datos = {
                clave: entrada.get().strip()
                for clave, entrada in entradas.items()
            }

            if not all(datos.values()):

                messagebox.showwarning(
                    "Campos incompletos",
                    "Por favor complete todos los campos.",
                    parent=ventana
                )

                return

            try:

                with self.conectar() as conn:

                    cursor = conn.cursor()

                    cursor.execute(
                        """
                        INSERT INTO clientes
                        (
                            nombre,
                            cedula,
                            direccion,
                            correo,
                            celular
                        )
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            datos["nombre"],
                            datos["cedula"],
                            datos["direccion"],
                            datos["correo"],
                            datos["celular"]
                        )
                    )

                messagebox.showinfo(
                    "Registro exitoso",
                    "Cliente registrado correctamente.",
                    parent=ventana
                )

                self.busqueda_activa = ""

                self.entry_cliente.delete(
                    0,
                    tk.END
                )

                self.pagina_actual = 0

                self.cargar_registros()

                ventana.destroy()

            except sqlite3.Error as e:

                messagebox.showerror(
                    "Error",
                    f"No se pudo registrar el cliente:\n{e}",
                    parent=ventana
                )

        tk.Button(
            ventana,
            text="GUARDAR CLIENTE",
            font=("Segoe UI", 11, "bold"),
            bg="#27AE60",
            fg="white",
            activebackground="#219150",
            relief="flat",
            cursor="hand2",
            command=guardar
        ).pack(
            pady=15,
            ipadx=45,
            ipady=10
        )

        entradas["nombre"].focus_set()

    # ==================================================
    # ELIMINAR CLIENTE
    # ==================================================

    def eliminar(self):

        seleccion = self.tre.selection()

        if not seleccion:

            messagebox.showwarning(
                "Seleccionar cliente",
                "Seleccione un cliente de la tabla."
            )

            return

        item = seleccion[0]

        valores = self.tre.item(
            item,
            "values"
        )

        id_cliente = valores[0]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar al cliente {valores[1]}?"
        )

        if not confirmar:
            return

        try:

            with self.conectar() as conn:

                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM clientes WHERE ID = ?",
                    (id_cliente,)
                )

            messagebox.showinfo(
                "Eliminación exitosa",
                "Cliente eliminado correctamente."
            )

            self.cargar_registros()

        except sqlite3.Error as e:

            messagebox.showerror(
                "Error",
                f"No se pudo eliminar el cliente:\n{e}"
            )

    # ==================================================
    # MODIFICAR CLIENTE
    # ==================================================

    def modificar(self):

        seleccion = self.tre.selection()

        if not seleccion:

            messagebox.showwarning(
                "Seleccionar cliente",
                "Seleccione un cliente para modificar."
            )

            return

        item = seleccion[0]

        valores = self.tre.item(
            item,
            "values"
        )

        id_cliente = valores[0]

        top = tk.Toplevel(self)

        top.title("Modificar Cliente")
        top.geometry("460x530+450+100")
        top.config(bg="#F4F6F9")
        top.resizable(False, False)
        top.transient(self.winfo_toplevel())
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(
            top,
            text="EDITAR CLIENTE",
            font=("Segoe UI", 19, "bold"),
            bg="#F4F6F9",
            fg="#263B55"
        ).pack(pady=20)

        formulario = tk.LabelFrame(
            top,
            text="Actualizar información",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#263B55",
            padx=15,
            pady=15
        )

        formulario.pack(
            padx=20,
            fill="both",
            expand=True
        )

        # ORDEN IGUAL AL TREEVIEW

        campos = [
            ("Nombre completo:", valores[1]),
            ("Cédula:", valores[2]),
            ("Dirección:", valores[3]),
            ("Correo:", valores[4]),
            ("Celular:", valores[5])
        ]

        entradas = []

        for fila, (texto, valor) in enumerate(campos):

            tk.Label(
                formulario,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                bg="white",
                fg="#34495E"
            ).grid(
                row=fila,
                column=0,
                sticky="w",
                padx=5,
                pady=12
            )

            entrada = ttk.Entry(
                formulario,
                font=("Segoe UI", 10)
            )

            entrada.grid(
                row=fila,
                column=1,
                padx=10,
                pady=12,
                sticky="ew",
                ipady=5
            )

            entrada.insert(0, valor)

            entradas.append(entrada)

        formulario.columnconfigure(
            1,
            weight=1
        )

        # ACTUALIZAR CLIENTE

        def actualizar_cliente():

            datos = [
                entrada.get().strip()
                for entrada in entradas
            ]

            if not all(datos):

                messagebox.showwarning(
                    "Campos incompletos",
                    "Complete todos los campos.",
                    parent=top
                )

                return

            try:

                with self.conectar() as conn:

                    cursor = conn.cursor()

                    cursor.execute(
                        """
                        UPDATE clientes
                        SET
                            nombre = ?,
                            cedula = ?,
                            direccion = ?,
                            correo = ?,
                            celular = ?
                        WHERE ID = ?
                        """,
                        (
                            datos[0],
                            datos[1],
                            datos[2],
                            datos[3],
                            datos[4],
                            id_cliente
                        )
                    )

                messagebox.showinfo(
                    "Actualización exitosa",
                    "Cliente modificado correctamente.",
                    parent=top
                )

                top.destroy()

                # CONSERVAR BUSQUEDA Y PAGINA

                self.cargar_registros()

            except sqlite3.Error as e:

                messagebox.showerror(
                    "Error",
                    f"No se pudo modificar el cliente:\n{e}",
                    parent=top
                )

        tk.Button(
            top,
            text="GUARDAR CAMBIOS",
            font=("Segoe UI", 11, "bold"),
            bg="#3498DB",
            fg="white",
            activebackground="#2980B9",
            relief="flat",
            cursor="hand2",
            command=actualizar_cliente
        ).pack(
            pady=15,
            ipadx=45,
            ipady=10
        )

        entradas[0].focus_set()


             
         

             
        

        

        



