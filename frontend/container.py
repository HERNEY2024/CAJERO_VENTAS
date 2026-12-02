from tkinter import *
from tkinter import ttk
import tkinter as tk
from PIL import Image, ImageTk
from datetime import datetime
import os
from dashboard import Dashboard
from ventas import Ventas
from inventario import Inventario
from clientes import Clientes
from reportes import Reportes


class Container(Frame):

    def __init__(self, padre, controlador, user=None):
        super().__init__(padre)

        self.controlador = controlador
        self.user = user

        self.place(x=0, y=0, width=1100, height=650)

        # Diccionarios
        self.frames = {}
        self.buttons = {}
        self.indicadores = {}

        # Crear interfaz
        self.widgets()

        # Crear módulos
        for modulo in (
            Dashboard,
            Ventas,
            Inventario,
            Clientes,
            Reportes
        ):

            frame = modulo(self)

            self.frames[modulo] = frame

            frame.config(
                bg="#F4F6F9",
                highlightbackground="#DDE2E8",
                highlightthickness=1
            )

            frame.place(
                x=210,
                y=60,
                width=880,
                height=580
            )

        # Dashboard inicial
        self.show_frames(Dashboard)

        # Usuario
        if self.user is not None:
            self.set_user(self.user)

        # Reloj
        self.actualizar_fecha_y_hora()

    # =====================================
    # USUARIO
    # =====================================

    def set_user(self, user):

        self.user = user

        self.label_user.config(
            text=f"Usuario: {self.user}"
        )

    # =====================================
    # NAVEGACIÓN
    # =====================================

    def show_frames(self, container):

        # Ocultar todos los módulos
        for frame in self.frames.values():
            frame.place_forget()

        # Mostrar módulo seleccionado
        frame = self.frames[container]

        frame.place(
            x=210,
            y=60,
            width=880,
            height=580
        )

        # Actualizar botones
        for modulo, boton in self.buttons.items():

            if modulo == container:

                boton.config(
                    bg="#2563EB",
                    fg="#FFFFFF",
                    activebackground="#1D4ED8",
                    activeforeground="#FFFFFF"
                )

                # Indicador azul activo
                self.indicadores[modulo].place(
                    x=3,
                    y=boton.winfo_y(),
                    width=5,
                    height=43
                )

            else:

                boton.config(
                    bg="#1E293B",
                    fg="#CBD5E1",
                    activebackground="#334155",
                    activeforeground="#FFFFFF"
                )

                self.indicadores[modulo].place_forget()

    # =====================================
    # INTERFAZ GRÁFICA
    # =====================================

    def widgets(self):

        color_lateral = "#0F172A"
        color_boton = "#1E293B"
        color_texto = "#FFFFFF"

        # =================================
        # BARRA SUPERIOR
        # =================================

        self.frame1 = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        self.frame1.place(
            x=0,
            y=0,
            width=1100,
            height=50
        )

        # TÍTULO
        Label(
            self.frame1,
            text="sft@ HBT-AYL | MI PUNTO DE VENTA",
            font=("Segoe UI", 13, "bold"),
            bg="#FFFFFF",
            fg="#1E293B"
        ).place(x=15, y=12)

        # VERSIÓN
        Label(
            self.frame1,
            text="VERSIÓN 1.0.0",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#2563EB"
        ).place(x=330, y=15)

        # USUARIO
        self.label_user = Label(
            self.frame1,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#334155"
        )

        self.label_user.place(x=470, y=15)

        # FECHA
        self.label_fecha = Label(
            self.frame1,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#334155"
        )

        self.label_fecha.place(x=750, y=15)

        # HORA
        self.label_hora = Label(
            self.frame1,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#2563EB"
        )

        self.label_hora.place(x=950, y=15)

        # =================================
        # MENÚ LATERAL
        # =================================

        self.frame2 = tk.Frame(
            self,
            bg=color_lateral
        )

        self.frame2.place(
            x=0,
            y=50,
            width=200,
            height=600
        )

        # =================================
        # LOGO ALUCIBO
        # =================================

        ruta_logo = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "logo de ALUCIBO.png"
        )

        try:

            imagen = Image.open(ruta_logo)

            imagen = imagen.resize(
                (170, 117),
                Image.Resampling.LANCZOS
            )

            self.logo = ImageTk.PhotoImage(imagen)

            Label(
                self.frame2,
                image=self.logo,
                bg=color_lateral,
                bd=0
            ).place(
                x=15,
                y=5
            )

        except FileNotFoundError:

            Label(
                self.frame2,
                text="ALUCIBO",
                font=("Segoe UI", 22, "bold"),
                bg=color_lateral,
                fg="#FFFFFF"
            ).place(x=25, y=35)

        # LÍNEA DIVISORIA
        Frame(
            self.frame2,
            bg="#334155",
            height=2
        ).place(
            x=15,
            y=130,
            width=170
        )

        # ENCABEZADO DEL MENÚ
        Label(
            self.frame2,
            text="MENÚ PRINCIPAL",
            font=("Segoe UI", 11, "bold"),
            bg=color_lateral,
            fg="#94A3B8"
        ).place(
            x=20,
            y=145
        )

        # =================================
        # BOTONES DE LOS MÓDULOS
        # =================================

        modulos = [

            ("▦   Dashboard", Dashboard, self.dashboard),

            ("▣   Ventas", Ventas, self.ventas),

            ("▤   Inventario", Inventario, self.inventario),

            ("♙   Clientes", Clientes, self.clientes),

            ("▧   Reportes", Reportes, self.reportes)

        ]

        posicion_y = 180

        for texto, modulo, comando in modulos:

            boton = Button(
                self.frame2,
                text=texto,
                command=comando,
                font=("Segoe UI", 11, "bold"),
                bg=color_boton,
                fg="#CBD5E1",
                activebackground="#334155",
                activeforeground=color_texto,
                relief="flat",
                bd=0,
                anchor="w",
                padx=20,
                cursor="hand2"
            )

            boton.place(
                x=10,
                y=posicion_y,
                width=180,
                height=43
            )

            self.buttons[modulo] = boton

            # Indicador lateral
            indicador = Frame(
                self.frame2,
                bg="#38BDF8"
            )

            self.indicadores[modulo] = indicador

            posicion_y += 52

        # =================================
        # INFORMACIÓN DEL PROYECTO
        # =================================

        Frame(
            self.frame2,
            bg="#334155",
            height=2
        ).place(
            x=15,
            y=485,
            width=170
        )

        Label(
            self.frame2,
            text="MI PUNTO DE VENTA",
            font=("Segoe UI", 9, "bold"),
            bg=color_lateral,
            fg="#94A3B8"
        ).place(
            x=25,
            y=505
        )

        Label(
            self.frame2,
            text="VERSIÓN 1.0.0 sft@",
            font=("Segoe UI", 11, "bold"),
            bg=color_lateral,
            fg="#38BDF8"
        ).place(
            x=55,
            y=530
        )

        Label(
            self.frame2,
            text="Autores: HERNEY BT - ANYELO",
            font=("Segoe UI", 8, "bold"),
            bg=color_lateral,
            fg="#CBD5E1"
        ).place(
            x=10,
            y=560
        )

        Label(
            self.frame2,
            text="Tu aliado en ventas",
            font=("Segoe UI", 9, "italic"),
            bg=color_lateral,
            fg="#64748B"
        ).place(
            x=45,
            y=580
        )

    # =====================================
    # FUNCIONES DE NAVEGACIÓN
    # =====================================

    def dashboard(self):
        self.show_frames(Dashboard)

    def ventas(self):
        self.show_frames(Ventas)

    def inventario(self):
        self.show_frames(Inventario)

    def clientes(self):
        self.show_frames(Clientes)

    def reportes(self):
        self.show_frames(Reportes)

    # =====================================
    # FECHA Y HORA AUTOMÁTICA
    # =====================================

    def actualizar_fecha_y_hora(self):

        fecha = datetime.now().strftime("%d/%m/%Y")

        hora = datetime.now().strftime("%H:%M:%S")

        self.label_fecha.config(text=fecha)

        self.label_hora.config(text=hora)

        if self.winfo_exists():

            self.after(
                1000,
                self.actualizar_fecha_y_hora
            )



