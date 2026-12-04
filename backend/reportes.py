import os
import csv
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)


DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")


class Reportes(tk.Frame):
    """Módulo de reportes basado en la tabla ventas de nueve columnas."""

    def __init__(self, parent):
        super().__init__(parent, bg="#f1f5f9")

        self.registros = []
        self.resumen = {
            "ventas": 0.0,
            "costos": 0.0,
            "ganancia": 0.0,
            "unidades": 0,
            "facturas": 0
        }

        hoy = date.today()
        self.fecha_inicio_var = tk.StringVar(
            value=hoy.replace(day=1).strftime("%Y-%m-%d")
        )
        self.fecha_fin_var = tk.StringVar(value=hoy.strftime("%Y-%m-%d"))

        self.crear_estilos()
        self.crear_interfaz()
        self.consultar_reportes()

    # --------------------------------------------------
    # BASE DE DATOS
    # --------------------------------------------------

    def conexion(self):
        return sqlite3.connect(DB_NAME)

    def validar_fechas(self):
        try:
            inicio = datetime.strptime(
                self.fecha_inicio_var.get().strip(), "%Y-%m-%d"
            ).date()
            fin = datetime.strptime(
                self.fecha_fin_var.get().strip(), "%Y-%m-%d"
            ).date()
        except ValueError:
            messagebox.showwarning(
                "Fechas inválidas",
                "Ingrese las fechas con el formato AAAA-MM-DD.",
                parent=self
            )
            return None

        if inicio > fin:
            messagebox.showwarning(
                "Rango inválido",
                "La fecha inicial no puede ser posterior a la fecha final.",
                parent=self
            )
            return None

        return inicio.strftime("%Y-%m-%d"), fin.strftime("%Y-%m-%d")

    @staticmethod
    def formato_moneda(valor):
        return "$ {:,.0f}".format(float(valor or 0)).replace(",", ".")

    # --------------------------------------------------
    # ESTILOS E INTERFAZ
    # --------------------------------------------------

    def crear_estilos(self):
        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure(
            "Reportes.Treeview",
            background="white",
            foreground="#334155",
            fieldbackground="white",
            rowheight=29,
            font=("Segoe UI", 9),
            borderwidth=0
        )
        estilo.configure(
            "Reportes.Treeview.Heading",
            background="#eaf0f7",
            foreground="#263445",
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        estilo.map(
            "Reportes.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#1e3a8a")]
        )

    def crear_interfaz(self):
        encabezado = tk.Frame(self, bg="#f1f5f9")
        encabezado.pack(fill="x", padx=20, pady=(16, 8))

        tk.Label(
            encabezado,
            text="REPORTES DE VENTAS",
            bg="#f1f5f9",
            fg="#1e293b",
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        tk.Button(
            encabezado,
            text="⟳  ACTUALIZAR",
            command=self.consultar_reportes,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=14,
            pady=9
        ).pack(side="right")

        filtros = tk.LabelFrame(
            self,
            text=" Filtros del reporte ",
            bg="white",
            fg="#263445",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10
        )
        filtros.pack(fill="x", padx=20, pady=7)

        tk.Label(
            filtros, text="Desde (AAAA-MM-DD):",
            bg="white", font=("Segoe UI", 9, "bold")
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")

        ttk.Entry(
            filtros, textvariable=self.fecha_inicio_var, width=14
        ).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(
            filtros, text="Hasta (AAAA-MM-DD):",
            bg="white", font=("Segoe UI", 9, "bold")
        ).grid(row=0, column=2, padx=5, pady=5, sticky="w")

        ttk.Entry(
            filtros, textvariable=self.fecha_fin_var, width=14
        ).grid(row=0, column=3, padx=5, pady=5)

        tk.Button(
            filtros, text="CONSULTAR",
            command=self.consultar_reportes,
            bg="#0f766e", fg="white",
            activebackground="#115e59", activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=14, pady=7
        ).grid(row=0, column=4, padx=(12, 4), pady=4)

        tk.Button(
            filtros, text="HOY",
            command=self.filtro_hoy,
            bg="#64748b", fg="white",
            activebackground="#475569", activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=13, pady=7
        ).grid(row=0, column=5, padx=4, pady=4)

        tk.Button(
            filtros, text="MES ACTUAL",
            command=self.filtro_mes,
            bg="#64748b", fg="white",
            activebackground="#475569", activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=13, pady=7
        ).grid(row=0, column=6, padx=4, pady=4)

        # Tarjetas de resumen
        resumen_marco = tk.Frame(self, bg="#f1f5f9")
        resumen_marco.pack(fill="x", padx=16, pady=6)

        self.tarjetas = {}
        tarjetas = [
            ("VENTAS", "ventas", "#2563eb"),
            ("COSTO DE PRODUCTOS", "costos", "#d97706"),
            ("GANANCIA BRUTA", "ganancia", "#16a34a"),
            ("FACTURAS", "facturas", "#7c3aed"),
            ("UNIDADES", "unidades", "#0f766e")
        ]

        for indice, (titulo, clave, color) in enumerate(tarjetas):
            tarjeta = tk.Frame(
                resumen_marco,
                bg="white",
                highlightbackground="#e2e8f0",
                highlightthickness=1
            )
            tarjeta.grid(
                row=0, column=indice, sticky="nsew",
                padx=4, pady=4, ipadx=5, ipady=8
            )
            resumen_marco.columnconfigure(indice, weight=1)

            tk.Frame(tarjeta, bg=color, height=4).pack(fill="x")

            tk.Label(
                tarjeta, text=titulo,
                bg="white", fg="#64748b",
                font=("Segoe UI", 8, "bold")
            ).pack(anchor="w", padx=10, pady=(10, 3))

            variable = tk.StringVar(value="$ 0" if clave != "facturas" and clave != "unidades" else "0")
            self.tarjetas[clave] = variable

            tk.Label(
                tarjeta, textvariable=variable,
                bg="white", fg="#1e293b",
                font=("Segoe UI", 15, "bold")
            ).pack(anchor="w", padx=10, pady=(0, 10))

        # Detalle
        marco_tabla = tk.LabelFrame(
            self,
            text=" Detalle de ventas ",
            bg="white",
            fg="#263445",
            font=("Segoe UI", 10, "bold"),
            padx=8,
            pady=8
        )
        marco_tabla.pack(fill="both", expand=True, padx=20, pady=8)

        columnas = (
            "factura", "cliente", "producto", "precio", "cantidad",
            "total", "fecha", "hora", "costo", "ganancia"
        )
        self.tabla = ttk.Treeview(
            marco_tabla,
            columns=columnas,
            show="headings",
            style="Reportes.Treeview"
        )

        titulos = {
            "factura": "Factura",
            "cliente": "Cliente",
            "producto": "Producto",
            "precio": "Precio",
            "cantidad": "Cantidad",
            "total": "Total venta",
            "fecha": "Fecha",
            "hora": "Hora",
            "costo": "Costo unit.",
            "ganancia": "Ganancia"
        }
        anchos = {
            "factura": 105, "cliente": 130, "producto": 145,
            "precio": 95, "cantidad": 75, "total": 105,
            "fecha": 90, "hora": 75, "costo": 95, "ganancia": 105
        }

        for columna in columnas:
            self.tabla.heading(columna, text=titulos[columna])
            self.tabla.column(
                columna,
                width=anchos[columna],
                minwidth=65,
                anchor="center"
            )

        scroll_y = ttk.Scrollbar(
            marco_tabla, orient="vertical", command=self.tabla.yview
        )
        scroll_x = ttk.Scrollbar(
            self, orient="horizontal", command=self.tabla.xview
        )
        self.tabla.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(fill="x", padx=20)

        pie = tk.Frame(self, bg="#f1f5f9")
        pie.pack(fill="x", padx=20, pady=(3, 12))

        self.estado_var = tk.StringVar(value="Seleccione un rango de fechas.")
        tk.Label(
            pie, textvariable=self.estado_var,
            bg="#f1f5f9", fg="#64748b",
            font=("Segoe UI", 8)
        ).pack(side="left")

        tk.Button(
            pie, text="EXPORTAR EXCEL / CSV",
            command=self.exportar_csv,
            bg="#15803d", fg="white",
            activebackground="#166534", activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=13, pady=8
        ).pack(side="right", padx=(6, 0))

        tk.Button(
            pie, text="GENERAR PDF",
            command=self.generar_pdf,
            bg="#b91c1c", fg="white",
            activebackground="#991b1b", activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=13, pady=8
        ).pack(side="right", padx=6)

    # --------------------------------------------------
    # FILTROS RÁPIDOS
    # --------------------------------------------------

    def filtro_hoy(self):
        hoy = date.today().strftime("%Y-%m-%d")
        self.fecha_inicio_var.set(hoy)
        self.fecha_fin_var.set(hoy)
        self.consultar_reportes()

    def filtro_mes(self):
        hoy = date.today()
        self.fecha_inicio_var.set(hoy.replace(day=1).strftime("%Y-%m-%d"))
        self.fecha_fin_var.set(hoy.strftime("%Y-%m-%d"))
        self.consultar_reportes()

    # --------------------------------------------------
    # CONSULTA DE REPORTES
    # --------------------------------------------------

    def consultar_reportes(self):
        rango = self.validar_fechas()
        if not rango:
            return

        inicio, fin = rango
        conexion = self.conexion()

        try:
            cursor = conexion.cursor()
            cursor.execute("""
                SELECT name FROM sqlite_master
                WHERE type='table' AND name='ventas'
            """)
            if not cursor.fetchone():
                messagebox.showerror(
                    "Tabla no encontrada",
                    "No existe la tabla 'ventas' en database.db.",
                    parent=self
                )
                return

            cursor.execute("PRAGMA table_info(ventas)")
            columnas = [fila[1].lower() for fila in cursor.fetchall()]
            requeridas = {
                "factura", "cliente", "producto", "precio",
                "cantidad", "total", "fecha", "hora", "costo"
            }
            faltantes = requeridas - set(columnas)

            if faltantes:
                messagebox.showerror(
                    "Estructura incorrecta",
                    "Faltan columnas en la tabla ventas: "
                    + ", ".join(sorted(faltantes)),
                    parent=self
                )
                return

            cursor.execute("""
                SELECT factura, cliente, producto, precio, cantidad,
                       total, fecha, hora, costo
                FROM ventas
                WHERE substr(fecha, 1, 10) BETWEEN ? AND ?
                ORDER BY fecha DESC, hora DESC, factura DESC
            """, (inicio, fin))

            self.registros = cursor.fetchall()

            ventas = 0.0
            costos = 0.0
            unidades = 0
            facturas = set()

            for registro in self.registros:
                factura, cliente, producto, precio, cantidad, total, fecha, hora, costo = registro
                cantidad = int(cantidad or 0)
                ventas += float(total or 0)
                costos += float(costo or 0) * cantidad
                unidades += cantidad
                if factura:
                    facturas.add(str(factura))

            ganancia = ventas - costos
            self.resumen = {
                "ventas": ventas,
                "costos": costos,
                "ganancia": ganancia,
                "unidades": unidades,
                "facturas": len(facturas)
            }

            self.tarjetas["ventas"].set(self.formato_moneda(ventas))
            self.tarjetas["costos"].set(self.formato_moneda(costos))
            self.tarjetas["ganancia"].set(self.formato_moneda(ganancia))
            self.tarjetas["facturas"].set(str(len(facturas)))
            self.tarjetas["unidades"].set(str(unidades))

            self.tabla.delete(*self.tabla.get_children())

            for registro in self.registros:
                factura, cliente, producto, precio, cantidad, total, fecha, hora, costo = registro
                cantidad = int(cantidad or 0)
                precio = float(precio or 0)
                total = float(total or 0)
                costo = float(costo or 0)
                utilidad = total - (costo * cantidad)

                self.tabla.insert(
                    "", "end",
                    values=(
                        factura or "",
                        cliente or "",
                        producto or "",
                        self.formato_moneda(precio),
                        cantidad,
                        self.formato_moneda(total),
                        fecha or "",
                        hora or "",
                        self.formato_moneda(costo),
                        self.formato_moneda(utilidad)
                    )
                )

            self.estado_var.set(
                f"Periodo: {inicio} al {fin}  |  "
                f"Productos vendidos: {len(self.registros)}"
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Error de consulta",
                f"No se pudo generar el reporte:\n{error}",
                parent=self
            )
        finally:
            conexion.close()

    # --------------------------------------------------
    # EXPORTAR CSV COMPATIBLE CON EXCEL
    # --------------------------------------------------

    def exportar_csv(self):
        if not self.registros:
            messagebox.showwarning(
                "Sin datos",
                "No hay ventas en el periodo seleccionado para exportar.",
                parent=self
            )
            return

        ruta = filedialog.asksaveasfilename(
            parent=self,
            title="Guardar reporte de ventas",
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile="reporte_ventas.csv"
        )
        if not ruta:
            return

        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
                escritor = csv.writer(archivo, delimiter=";")
                escritor.writerow([
                    "Factura", "Cliente", "Producto", "Precio",
                    "Cantidad", "Total", "Fecha", "Hora",
                    "Costo unitario", "Ganancia"
                ])

                for registro in self.registros:
                    factura, cliente, producto, precio, cantidad, total, fecha, hora, costo = registro
                    cantidad = int(cantidad or 0)
                    total = float(total or 0)
                    costo = float(costo or 0)
                    escritor.writerow([
                        factura, cliente, producto, precio, cantidad,
                        total, fecha, hora, costo,
                        total - (costo * cantidad)
                    ])

                escritor.writerow([])
                escritor.writerow(["RESUMEN"])
                escritor.writerow(["Ventas", self.resumen["ventas"]])
                escritor.writerow(["Costos", self.resumen["costos"]])
                escritor.writerow(["Ganancia bruta", self.resumen["ganancia"]])
                escritor.writerow(["Facturas", self.resumen["facturas"]])
                escritor.writerow(["Unidades", self.resumen["unidades"]])

            messagebox.showinfo(
                "Exportación exitosa",
                f"Reporte exportado correctamente:\n{ruta}",
                parent=self
            )
        except OSError as error:
            messagebox.showerror(
                "Error al exportar",
                f"No se pudo guardar el archivo:\n{error}",
                parent=self
            )

    # --------------------------------------------------
    # GENERAR PDF
    # --------------------------------------------------

    def generar_pdf(self):
        """Exporta a PDF el reporte consultado y abre el archivo al terminar."""
        if not self.registros:
            messagebox.showwarning(
                "Sin datos",
                "No hay ventas en el periodo seleccionado para generar el PDF.",
                parent=self
            )
            return

        # Validar nuevamente el rango para evitar exportar fechas inválidas.
        rango = self.validar_fechas()
        if not rango:
            return

        inicio, fin = rango
        ruta = filedialog.asksaveasfilename(
            parent=self,
            title="Guardar reporte PDF",
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
            initialfile=f"reporte_ventas_{inicio}_al_{fin}.pdf"
        )
        if not ruta:
            return

        try:
            documento = SimpleDocTemplate(
                ruta,
                pagesize=landscape(letter),
                rightMargin=10 * mm,
                leftMargin=10 * mm,
                topMargin=17 * mm,
                bottomMargin=17 * mm,
                title="Reporte de ventas - ALUCIBO",
                author="ALUCIBO"
            )

            estilos = getSampleStyleSheet()
            titulo = ParagraphStyle(
                "TituloReporteALUCIBO",
                parent=estilos["Title"],
                alignment=TA_CENTER,
                fontName="Helvetica-Bold",
                fontSize=17,
                leading=21,
                textColor=colors.HexColor("#1e3a5f"),
                spaceAfter=8
            )
            subtitulo = ParagraphStyle(
                "SubtituloReporteALUCIBO",
                parent=estilos["Normal"],
                fontSize=9,
                leading=12,
                textColor=colors.HexColor("#475569"),
                spaceAfter=5
            )

            elementos = [
                Paragraph("REPORTE DE VENTAS - ALUCIBO", titulo),
                Paragraph(
                    f"<b>Periodo:</b> {escape(inicio)} al {escape(fin)}",
                    subtitulo
                ),
                Paragraph(
                    f"<b>Fecha de generación:</b> "
                    f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    subtitulo
                ),
                Spacer(1, 8)
            ]

            resumen_data = [
                ["VENTAS", "COSTO DE PRODUCTOS", "GANANCIA BRUTA",
                 "FACTURAS", "UNIDADES"],
                [
                    self.formato_moneda(self.resumen["ventas"]),
                    self.formato_moneda(self.resumen["costos"]),
                    self.formato_moneda(self.resumen["ganancia"]),
                    str(self.resumen["facturas"]),
                    str(self.resumen["unidades"])
                ]
            ]
            resumen_tabla = Table(
                resumen_data,
                colWidths=[49 * mm, 55 * mm, 49 * mm, 40 * mm, 40 * mm],
                hAlign="LEFT"
            )
            resumen_tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263445")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#1e293b")),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#f1f5f9")]),
                ("PADDING", (0, 0), (-1, -1), 7)
            ]))
            elementos.extend([resumen_tabla, Spacer(1, 12)])

            datos_tabla = [[
                "Factura", "Cliente", "Producto", "Precio",
                "Cant.", "Total", "Fecha", "Hora", "Costo unit.", "Ganancia"
            ]]

            for registro in self.registros:
                (factura, cliente, producto, precio, cantidad,
                 total, fecha, hora, costo) = registro

                cantidad = int(cantidad or 0)
                precio = float(precio or 0)
                total = float(total or 0)
                costo = float(costo or 0)
                utilidad = total - (costo * cantidad)

                datos_tabla.append([
                    escape(str(factura or "")),
                    Paragraph(escape(str(cliente or "")), estilos["BodyText"]),
                    Paragraph(escape(str(producto or "")), estilos["BodyText"]),
                    self.formato_moneda(precio),
                    str(cantidad),
                    self.formato_moneda(total),
                    escape(str(fecha or "")[:10]),
                    escape(str(hora or "")),
                    self.formato_moneda(costo),
                    self.formato_moneda(utilidad)
                ])

            # El ancho total se mantiene dentro del área imprimible horizontal.
            anchos_columnas = [
                22 * mm, 32 * mm, 39 * mm, 24 * mm, 13 * mm,
                27 * mm, 22 * mm, 17 * mm, 26 * mm, 28 * mm
            ]
            tabla = Table(
                datos_tabla,
                colWidths=anchos_columnas,
                repeatRows=1,
                hAlign="LEFT"
            )
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263445")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("LEADING", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.35,
                 colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#f1f5f9")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
            ]))
            elementos.append(tabla)

            def pie_pagina(canvas, doc):
                canvas.saveState()
                ancho, alto = landscape(letter)
                canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
                canvas.line(10 * mm, 12 * mm, ancho - 10 * mm, 12 * mm)
                canvas.setFont("Helvetica", 8)
                canvas.setFillColor(colors.HexColor("#64748b"))
                canvas.drawString(10 * mm, 7 * mm, "ALUCIBO - Sistema Punto de Venta")
                canvas.drawRightString(
                    ancho - 10 * mm, 7 * mm, f"Página {doc.page}"
                )
                canvas.restoreState()

            documento.build(
                elementos,
                onFirstPage=pie_pagina,
                onLaterPages=pie_pagina
            )

            messagebox.showinfo(
                "PDF generado",
                f"El reporte PDF se generó correctamente:\n{ruta}",
                parent=self
            )

            # Abrir el PDF únicamente después de confirmar que fue creado.
            if os.name == "nt":
                try:
                    os.startfile(os.path.abspath(ruta))
                except OSError:
                    pass

        except Exception as error:
            messagebox.showerror(
                "Error PDF",
                f"No se pudo generar el reporte:\n{error}",
                parent=self
            )
