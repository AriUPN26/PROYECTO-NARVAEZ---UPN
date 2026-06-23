"""
Sistema Maquinarias Narvaez - Version con interfaz grafica CustomTkinter
Reutiliza la misma logica de negocio que main_consola.py (login, validaciones,
ordenamiento por fecha, persistencia en pedidos.txt) pero con ventanas en
lugar de texto en consola.
"""

import os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

ARCHIVO_PEDIDOS = "pedidos.txt"
ARCHIVO_LOGO = "logo_narvaez.png"

def cargar_logo(tamano=(220, 92)):
    if not os.path.exists(ARCHIVO_LOGO):
        return None
    try:
        imagen = Image.open(ARCHIVO_LOGO)
        return ctk.CTkImage(light_image=imagen, dark_image=imagen, size=tamano)
    except Exception:
        return None

CREDENCIALES = {
    "secretaria1": {"password": "sec1narvaez", "rol": 1},
    "secretaria2": {"password": "sec2narvaez", "rol": 2},
    "jefe": {"password": "jefenarvaez", "rol": 3},
}

pedidos = []  # misma estructura que en la version consola


# ============================================================
# PERSISTENCIA (identica a la version consola)
# ============================================================

def cargar_pedidos():
    if not os.path.exists(ARCHIVO_PEDIDOS):
        return
    with open(ARCHIVO_PEDIDOS, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea:
                continue
            campos = linea.split("|")
            if len(campos) != 7:
                continue
            pedidos.append({
                "pedido": campos[0],
                "unidades": int(campos[1]),
                "dia": int(campos[2]),
                "mes": int(campos[3]),
                "anio": int(campos[4]),
                "sede": campos[5],
                "estado": campos[6],
            })


def guardar_pedidos():
    with open(ARCHIVO_PEDIDOS, "w", encoding="utf-8") as archivo:
        for p in pedidos:
            linea = "|".join([
                p["pedido"], str(p["unidades"]), str(p["dia"]),
                str(p["mes"]), str(p["anio"]), p["sede"], p["estado"],
            ])
            archivo.write(linea + "\n")


def ordenar_pedidos_por_fecha():
    n = len(pedidos)
    for i in range(n - 1):
        for j in range(i + 1, n):
            fecha_i = (pedidos[i]["anio"], pedidos[i]["mes"], pedidos[i]["dia"])
            fecha_j = (pedidos[j]["anio"], pedidos[j]["mes"], pedidos[j]["dia"])
            if fecha_i > fecha_j:
                pedidos[i], pedidos[j] = pedidos[j], pedidos[i]


# ============================================================
# COLORES PARA EL ESTADO (mencionado en el informe: Pendiente
# en amarillo / Terminado en verde)
# ============================================================

COLOR_ESTADO = {
    "Registrado": "#E0E0E0",
    "En Proceso": "#FFD54F",
    "Terminado": "#81C784",
}


# ============================================================
# VENTANA PRINCIPAL DE LA APLICACION
# ============================================================

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Maquinarias Narvaez")
        self.geometry("520x520")
        self.resizable(False, False)

        self.rol_activo = None
        self.sede_actual = None

        cargar_pedidos()
        self.mostrar_login()

    # ---------- utilidades para cambiar de pantalla ----------

    def limpiar_pantalla(self):
        for widget in self.winfo_children():
            widget.destroy()

    # ---------- PANTALLA: LOGIN ----------

    def mostrar_login(self):
        self.limpiar_pantalla()
        self.geometry("400x420")

        logo = cargar_logo()
        if logo is not None:
            ctk.CTkLabel(self, image=logo, text="").pack(pady=(25, 5))

        ctk.CTkLabel(self, text="Usuario").pack()
        self.entry_usuario = ctk.CTkEntry(self, width=220)
        self.entry_usuario.pack(pady=(0, 10))

        ctk.CTkLabel(self, text="Contraseña").pack()
        self.entry_contrasenia = ctk.CTkEntry(self, width=220, show="*")
        self.entry_contrasenia.pack(pady=(0, 20))

        ctk.CTkButton(
            self, text="Iniciar Sesion", command=self.validar_login
        ).pack()

        # Enter dentro de los campos tambien dispara el login
        self.entry_contrasenia.bind("<Return>", lambda e: self.validar_login())

    def validar_login(self):
        usuario = self.entry_usuario.get().strip()
        contrasenia = self.entry_contrasenia.get().strip()

        cuenta = CREDENCIALES.get(usuario)
        if cuenta is not None and cuenta["password"] == contrasenia:
            self.rol_activo = cuenta["rol"]
            if self.rol_activo in (1, 2):
                self.sede_actual = "Jose Parra" if self.rol_activo == 1 else "America Sur"
                self.mostrar_panel_secretaria()
            else:
                self.mostrar_panel_jefe()
        else:
            messagebox.showerror("Error", "Credenciales incorrectas. Intente de nuevo.")

    # ---------- PANTALLA: PANEL SECRETARIA ----------

    def mostrar_panel_secretaria(self):
        self.limpiar_pantalla()
        self.geometry("560x520")

        ctk.CTkLabel(
            self, text=f"Panel Secretaria - {self.sede_actual}",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(15, 10))

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=(0, 10))

        ctk.CTkButton(
            botones, text="Agregar Pedido", command=self.abrir_formulario_pedido
        ).grid(row=0, column=0, padx=5)
        ctk.CTkButton(
            botones, text="Cerrar Sesion", command=self.mostrar_login
        ).grid(row=0, column=1, padx=5)
        ctk.CTkButton(
            botones, text="Salir del Sistema", fg_color="#B71C1C",
            hover_color="#7F0000", command=self.destroy
        ).grid(row=0, column=2, padx=5)

        self.lista_pedidos_frame = ctk.CTkScrollableFrame(self, width=520, height=380)
        self.lista_pedidos_frame.pack(padx=15, pady=10, fill="both", expand=True)

        self.refrescar_lista_secretaria()

    def refrescar_lista_secretaria(self):
        for widget in self.lista_pedidos_frame.winfo_children():
            widget.destroy()

        propios = [p for p in pedidos if p["sede"] == self.sede_actual]

        if not propios:
            ctk.CTkLabel(self.lista_pedidos_frame, text="No tiene pedidos registrados.").pack(pady=20)
            return

        for idx, p in enumerate(propios, start=1):
            color = COLOR_ESTADO.get(p["estado"], "#E0E0E0")
            tarjeta = ctk.CTkFrame(self.lista_pedidos_frame, fg_color=color, corner_radius=8)
            tarjeta.pack(fill="x", padx=5, pady=5)

            texto = (
                f"N° {idx}  |  {p['pedido']}  |  Unidades: {p['unidades']}\n"
                f"Fecha: {p['dia']:02d}/{p['mes']:02d}/{p['anio']}  |  Estado: {p['estado']}"
            )
            ctk.CTkLabel(tarjeta, text=texto, justify="left", text_color="black").pack(
                anchor="w", padx=10, pady=8
            )

    # ---------- FORMULARIO: AGREGAR PEDIDO ----------

    def abrir_formulario_pedido(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Agregar Pedido")
        ventana.geometry("360x420")
        ventana.grab_set()  # bloquea la ventana principal mientras esta abierta

        ctk.CTkLabel(ventana, text="Nombre del pedido").pack(pady=(20, 0))
        entry_nombre = ctk.CTkEntry(ventana, width=220)
        entry_nombre.pack(pady=(0, 10))

        ctk.CTkLabel(ventana, text="Unidades").pack()
        entry_unidades = ctk.CTkEntry(ventana, width=220)
        entry_unidades.pack(pady=(0, 10))

        ctk.CTkLabel(ventana, text="Dia (1-31)").pack()
        entry_dia = ctk.CTkEntry(ventana, width=220)
        entry_dia.pack(pady=(0, 10))

        ctk.CTkLabel(ventana, text="Mes (1-12)").pack()
        entry_mes = ctk.CTkEntry(ventana, width=220)
        entry_mes.pack(pady=(0, 10))

        ctk.CTkLabel(ventana, text="Año (2026 o superior)").pack()
        entry_anio = ctk.CTkEntry(ventana, width=220)
        entry_anio.pack(pady=(0, 15))

        def guardar_click():
            nombre = entry_nombre.get().strip()

            if len(pedidos) >= 100:
                messagebox.showwarning("Limite alcanzado", "No se pueden registrar mas pedidos.")
                return

            if not nombre:
                messagebox.showwarning("Dato invalido", "El nombre del pedido no puede estar vacio.")
                return

            try:
                unidades = int(entry_unidades.get())
                if unidades <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Dato invalido", "Las unidades deben ser un entero mayor a 0.")
                return

            try:
                dia = int(entry_dia.get())
                if not (1 <= dia <= 31):
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Dato invalido", "El dia debe ser un entero entre 1 y 31.")
                return

            try:
                mes = int(entry_mes.get())
                if not (1 <= mes <= 12):
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Dato invalido", "El mes debe ser un entero entre 1 y 12.")
                return

            try:
                anio = int(entry_anio.get())
                if anio < 2026:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Dato invalido", "El año debe ser 2026 o superior.")
                return

            pedidos.append({
                "pedido": nombre,
                "unidades": unidades,
                "dia": dia,
                "mes": mes,
                "anio": anio,
                "sede": self.sede_actual,
                "estado": "Registrado",
            })
            guardar_pedidos()
            messagebox.showinfo("Exito", "Pedido registrado correctamente.")
            ventana.destroy()
            self.refrescar_lista_secretaria()

        ctk.CTkButton(ventana, text="Guardar Pedido", command=guardar_click).pack(pady=10)

    # ---------- PANTALLA: PANEL JEFE ----------

    def mostrar_panel_jefe(self):
        self.limpiar_pantalla()
        self.geometry("600x560")

        ctk.CTkLabel(
            self, text="Panel Jefe de Fabricacion",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(15, 10))

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=(0, 10))

        ctk.CTkButton(
            botones, text="Actualizar Lista", command=self.refrescar_lista_jefe
        ).grid(row=0, column=0, padx=5)
        ctk.CTkButton(
            botones, text="Cerrar Sesion", command=self.mostrar_login
        ).grid(row=0, column=1, padx=5)
        ctk.CTkButton(
            botones, text="Salir del Sistema", fg_color="#B71C1C",
            hover_color="#7F0000", command=self.destroy
        ).grid(row=0, column=2, padx=5)

        self.lista_jefe_frame = ctk.CTkScrollableFrame(self, width=560, height=400)
        self.lista_jefe_frame.pack(padx=15, pady=10, fill="both", expand=True)

        self.refrescar_lista_jefe()

    def refrescar_lista_jefe(self):
        ordenar_pedidos_por_fecha()

        for widget in self.lista_jefe_frame.winfo_children():
            widget.destroy()

        if not pedidos:
            ctk.CTkLabel(self.lista_jefe_frame, text="No existen pedidos registrados.").pack(pady=20)
            return

        for idx, p in enumerate(pedidos, start=1):
            color = COLOR_ESTADO.get(p["estado"], "#E0E0E0")
            tarjeta = ctk.CTkFrame(self.lista_jefe_frame, fg_color=color, corner_radius=8)
            tarjeta.pack(fill="x", padx=5, pady=5)

            texto = (
                f"N° {idx}  |  {p['pedido']}  |  Sede: {p['sede']}\n"
                f"Fecha: {p['dia']:02d}/{p['mes']:02d}/{p['anio']}  |  Estado: {p['estado']}"
            )
            ctk.CTkLabel(tarjeta, text=texto, justify="left", text_color="black").pack(
                side="left", anchor="w", padx=10, pady=8
            )

            ctk.CTkButton(
                tarjeta, text="Cambiar Estado", width=120,
                command=lambda pedido=p: self.abrir_cambio_estado(pedido)
            ).pack(side="right", padx=10, pady=8)

    def abrir_cambio_estado(self, pedido):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Cambiar Estado")
        ventana.geometry("300x220")
        ventana.grab_set()

        ctk.CTkLabel(ventana, text=f"Pedido: {pedido['pedido']}").pack(pady=(20, 10))

        def cambiar(nuevo_estado):
            pedido["estado"] = nuevo_estado
            guardar_pedidos()
            ventana.destroy()
            self.refrescar_lista_jefe()

        ctk.CTkButton(ventana, text="Registrado", command=lambda: cambiar("Registrado")).pack(pady=5)
        ctk.CTkButton(ventana, text="En Proceso", command=lambda: cambiar("En Proceso")).pack(pady=5)
        ctk.CTkButton(ventana, text="Terminado", command=lambda: cambiar("Terminado")).pack(pady=5)


if __name__ == "__main__":
    app = App()
    app.mainloop()
