import sqlite3
from tkinter import *
from tkinter import ttk, messagebox
import tkinter as tk
from container import Container
from PIL import Image, ImageTk


class Login(tk.Frame):
    db_name = "database.db"

    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1100, height=650)
        self.controlador = controlador
        self.logged_user = None
        self.widgets()

    def validacion(self, user, pas):
        return len(user) > 0 and len(pas) > 0

    def login(self):
        user = self.username.get()
        pas = self.password.get()

        if self.validacion(user, pas):
            consulta = """
                SELECT * FROM usuarios
                WHERE username=? AND password=?
            """
            parametros = (user, pas)

            try:
                with sqlite3.connect(self.db_name) as conn:
                    cursor = conn.cursor()
                    cursor.execute(consulta, parametros)
                    result = cursor.fetchall()

                    if result:
                        self.logged_user = user
                        self.control1(user)

                        messagebox.showinfo(
                            title="Exito",
                            message=f"Bienvenido, {user}"
                        )
                    else:
                        self.username.delete(0, 'end')
                        self.password.delete(0, 'end')

                        messagebox.showerror(
                            title="Error",
                            message="Usuario y/o contraseña incorrecta"
                        )

            except sqlite3.Error as e:
                messagebox.showerror(
                    title="Error",
                    message=f"No se conecto a la base de datos: {e}"
                )
        else:
            messagebox.showerror(
                title="Error",
                message="Llene todos los Campos"
            )

    def control1(self, user):
        self.controlador.show_frame(Container, user)

    def control2(self):
        self.controlador.show_frame(Registro)

    def widgets(self):

        fondo = tk.Frame(
            self,
            bg="#a9a9a9",
            highlightbackground="gray",
            highlightthickness=1
        )
        fondo.place(x=0, y=0, width=1100, height=650)

        frame1 = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="black",
            highlightthickness=1
        )
        frame1.place(x=350, y=50, width=400, height=560)

        self.logo_image = Image.open("logo de ALUCIBO.png")
        self.logo_image = self.logo_image.resize((200, 200))
        self.logo_image = ImageTk.PhotoImage(self.logo_image)

        self.logo_label = tk.Label(
            frame1,
            image=self.logo_image,
            background="#ffffff"
        )
        self.logo_label.place(x=100, y=20)

        user = ttk.Label(
            frame1,
            text="Nombre de Usuario",
            font="sans 16 bold",
            background="#ffffff"
        )
        user.place(x=100, y=250)

        self.username = ttk.Entry(frame1, font="sans 16 bold")
        self.username.place(x=80, y=290, width=240, height=40)

        pas = ttk.Label(
            frame1,
            text="Contraseña",
            font="sans 16 bold",
            background="#ffffff"
        )
        pas.place(x=100, y=340)

        self.password = ttk.Entry(
            frame1,
            font="sans 16 bold",
            show="*"
        )
        self.password.place(x=80, y=380, width=240, height=40)

        btn1 = tk.Button(
            frame1,
            text="Iniciar",
            font="sans 16 bold",
            bg="#87fe7d",
            command=self.login
        )
        btn1.place(x=80, y=440, width=240, height=40)

        btn2 = tk.Button(
            frame1,
            text="Registrar",
            font="sans 16 bold",
            bg="#ff4e2a",
            command=self.control2
        )
        btn2.place(x=80, y=500, width=240, height=40)


class Registro(tk.Frame):
    db_name = "database.db"

    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1100, height=650)
        self.controlador = controlador
        self.widgets()

    def validacion(self, user, pas):
        return len(user) > 0 and len(pas) > 0

    def eje_consulta(self, consulta, parametros=()):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute(consulta, parametros)
                conn.commit()
                return True

        except sqlite3.Error as e:
            messagebox.showerror(
                title="Error",
                message=f"Error al ejecutar la consulta: {e}"
            )
            return False

    def registro(self):
        user = self.username.get()
        pas = self.password.get()
        key = self.key.get()

        if self.validacion(user, pas):

            if len(pas) < 6:
                messagebox.showinfo(
                    title="Error",
                    message="Contraseña demasiado corta"
                )
                self.username.delete(0, 'end')
                self.password.delete(0, 'end')

            else:
                if key == "1234":
                    consulta = """
                        INSERT INTO usuarios
                        VALUES (?, ?, ?)
                    """
                    parametros = (None, user, pas)

                    if self.eje_consulta(consulta, parametros):
                        self.control2()

                        messagebox.showinfo(
                            title="Exito",
                            message="Usuario Creado Correctamente"
                        )

                else:
                    messagebox.showerror(
                        title="Registro",
                        message="Error al ingresar el codigo de registro"
                    )

        else:
            messagebox.showerror(
                title="Error",
                message="Llene todos los datos"
            )

    def control1(self):
        self.controlador.show_frame(Container)

    def control2(self):
        self.controlador.show_frame(Login)

    def widgets(self):

        fondo = tk.Frame(
            self,
            bg="#a9a9a9",
            highlightbackground="gray",
            highlightthickness=1
        )
        fondo.place(x=0, y=0, width=1100, height=650)

        frame1 = tk.Frame(
            self,
            bg="#FFFFFF",
            highlightbackground="black",
            highlightthickness=1
        )
        frame1.place(x=350, y=10, width=400, height=630)

        self.logo_image = Image.open("logo de ALUCIBO.png")
        self.logo_image = self.logo_image.resize((200, 200))
        self.logo_image = ImageTk.PhotoImage(self.logo_image)

        self.logo_label = tk.Label(
            frame1,
            image=self.logo_image,
            background="#ffffff"
        )
        self.logo_label.place(x=100, y=20)

        user = ttk.Label(
            frame1,
            text="Nombre de Usuario",
            font="sans 16 bold",
            background="#ffffff"
        )
        user.place(x=100, y=250)

        self.username = ttk.Entry(frame1, font="sans 16 bold")
        self.username.place(x=80, y=290, width=240, height=40)

        pas = ttk.Label(
            frame1,
            text="Contraseña",
            font="sans 16 bold",
            background="#ffffff"
        )
        pas.place(x=100, y=340)

        self.password = ttk.Entry(
            frame1,
            font="sans 16 bold",
            show="*"
        )
        self.password.place(x=80, y=380, width=240, height=40)

        key = ttk.Label(
            frame1,
            text="Codigo Registro",
            font="sans 16 bold",
            background="#ffffff"
        )
        key.place(x=100, y=430)

        self.key = ttk.Entry(
            frame1,
            font="sans 16 bold",
            show="*"
        )
        self.key.place(x=80, y=470, width=240, height=40)

        btn3 = tk.Button(
            frame1,
            text="Registrarse",
            font="sans 16 bold",
            bg="#87fe7d",
            command=self.registro
        )
        btn3.place(x=80, y=520, width=240, height=40)

        btn4 = tk.Button(
            frame1,
            text="Regresar",
            font="sans 16 bold",
            bg="#ff4e2a",
            command=self.control2
        )
        btn4.place(x=80, y=570, width=240, height=40)

        