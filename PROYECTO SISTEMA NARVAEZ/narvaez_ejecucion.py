"""
Sistema Maquinarias Narvaez - Version Consola
Traduccion directa del pseudocodigo PSeInt a Python.
Incluye persistencia de datos en archivo de texto plano (pedidos.txt).
"""

import os
from datetime import date

ARCHIVO_PEDIDOS = "pedidos.txt"

# Credenciales del sistema (igual que en el pseudocodigo PSeInt)
CREDENCIALES = {
    "secretaria1": {"password": "sec1narvaez", "rol": 1},
    "secretaria2": {"password": "sec2narvaez", "rol": 2},
    "jefe": {"password": "jefenarvaez", "rol": 3},
}

# Lista de pedidos en memoria. Cada pedido es un diccionario.
# Ejemplo: {"pedido": "Ventilador axial", "unidades": 3, "dia": 31, "mes": 12,
#           "anio": 2026, "sede": "Jose Parra", "estado": "Registrado"}
pedidos = []


# ============================================================
# PERSISTENCIA: cargar y guardar pedidos en archivo .txt
# ============================================================

def cargar_pedidos():
    """Lee pedidos.txt al iniciar el programa y los carga en memoria."""
    if not os.path.exists(ARCHIVO_PEDIDOS):
        return

    with open(ARCHIVO_PEDIDOS, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea:
                continue
            campos = linea.split("|")
            if len(campos) != 7:
                continue  # ignora lineas corruptas o mal formadas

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
    """Sobreescribe pedidos.txt con el contenido actual de la lista en memoria."""
    with open(ARCHIVO_PEDIDOS, "w", encoding="utf-8") as archivo:
        for p in pedidos:
            linea = "|".join([
                p["pedido"],
                str(p["unidades"]),
                str(p["dia"]),
                str(p["mes"]),
                str(p["anio"]),
                p["sede"],
                p["estado"],
            ])
            archivo.write(linea + "\n")


# ============================================================
# MODULO DE AUTENTICACION
# ============================================================

def iniciar_sesion():
    """Pide usuario y contrasenia hasta que sean validos. Retorna el rol activo."""
    while True:
        print("\n=====================================")
        print("      MAQUINARIAS NARVAEZ")
        print("=====================================")
        usuario = input("Usuario: ").strip()
        contrasenia = input("Contraseña: ").strip()

        cuenta = CREDENCIALES.get(usuario)
        if cuenta is not None and cuenta["password"] == contrasenia:
            return cuenta["rol"]

        print("\nERROR: Credenciales incorrectas. Intente de nuevo.")


# ============================================================
# FUNCIONES AUXILIARES DE VALIDACION (equivalentes a los
# bucles Repetir...Hasta Que del pseudocodigo)
# ============================================================

def pedir_entero_mayor_a_cero(mensaje):
    while True:
        try:
            valor = int(input(mensaje))
            if valor > 0:
                return valor
            print("ERROR: Debe ingresar un valor mayor a 0.")
        except ValueError:
            print("ERROR: Debe ingresar un numero entero valido.")


def pedir_entero_en_rango(mensaje, minimo, maximo):
    while True:
        try:
            valor = int(input(mensaje))
            if minimo <= valor <= maximo:
                return valor
            print(f"ERROR: Debe ingresar un valor entre {minimo} y {maximo}.")
        except ValueError:
            print("ERROR: Debe ingresar un numero entero valido.")


def pedir_anio_valido(mensaje, anio_minimo=2026):
    while True:
        try:
            valor = int(input(mensaje))
            if valor >= anio_minimo:
                return valor
            print(f"ERROR: Debe ingresar un año igual o mayor a {anio_minimo}.")
        except ValueError:
            print("ERROR: Debe ingresar un numero entero valido.")


# ============================================================
# ORDENAMIENTO POR FECHA (equivalente al burbuja del pseudocodigo)
# ============================================================

def ordenar_pedidos_por_fecha():
    n = len(pedidos)
    for i in range(n - 1):
        for j in range(i + 1, n):
            fecha_i = (pedidos[i]["anio"], pedidos[i]["mes"], pedidos[i]["dia"])
            fecha_j = (pedidos[j]["anio"], pedidos[j]["mes"], pedidos[j]["dia"])
            if fecha_i > fecha_j:
                pedidos[i], pedidos[j] = pedidos[j], pedidos[i]


# ============================================================
# PANEL DE SECRETARIA (rol 1 o 2)
# ============================================================

def panel_secretaria(rol_activo):
    sede_actual = "Jose Parra" if rol_activo == 1 else "America Sur"

    while True:
        print("\n1. Registrar Pedido")
        print("2. Ver Mis Pedidos")
        print("3. Cerrar Sesion")
        print("4. Salir del Sistema")
        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            registrar_pedido(sede_actual)

        elif opcion == "2":
            print("\n========== MIS PEDIDOS ==========")
            encontrados = [p for p in pedidos if p["sede"] == sede_actual]
            if not encontrados:
                print("No tiene pedidos registrados.")
            for idx, p in enumerate(encontrados, start=1):
                print(f"Pedido N° {idx} | Pedido: {p['pedido']} | Unidades: {p['unidades']}")
                print(f"Fecha: {p['dia']}/{p['mes']}/{p['anio']} | Estado: {p['estado']}")
                print("--------------------------------")

        elif opcion == "3":
            return "cerrar_sesion"

        elif opcion == "4":
            return "salir"

        else:
            print("Opcion invalida.")


def registrar_pedido(sede_actual):
    if len(pedidos) >= 100:
        print("\nNo se pueden registrar mas pedidos (limite alcanzado).")
        return

    unidades = pedir_entero_mayor_a_cero("Ingrese cantidad de unidades (mayor a 0): ")
    nombre_pedido = input("Ingrese nombre del pedido: ").strip()
    dia = pedir_entero_en_rango("Ingrese dia (1-31): ", 1, 31)
    mes = pedir_entero_en_rango("Ingrese mes (1-12): ", 1, 12)
    anio = pedir_anio_valido("Ingrese año (2026 o superior): ")

    pedidos.append({
        "pedido": nombre_pedido,
        "unidades": unidades,
        "dia": dia,
        "mes": mes,
        "anio": anio,
        "sede": sede_actual,
        "estado": "Registrado",
    })

    guardar_pedidos()
    print("\nPedido registrado correctamente.")


# ============================================================
# PANEL DEL JEFE DE FABRICACION (rol 3)
# ============================================================

def panel_jefe():
    while True:
        print("\n========== GESTION DE FABRICACION ==========")
        print("1. Ver Todos los Pedidos")
        print("2. Cambiar Estado")
        print("3. Cerrar Sesion")
        print("4. Salir del Sistema")
        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            ordenar_pedidos_por_fecha()
            print("\n===== LISTA GENERAL DE PEDIDOS (ordenados por fecha) =====")
            if not pedidos:
                print("No existen pedidos registrados.")
            for idx, p in enumerate(pedidos, start=1):
                print(f"Pedido N° {idx} | Pedido: {p['pedido']} | Unidades: {p['unidades']}")
                print(f"Fecha: {p['dia']}/{p['mes']}/{p['anio']} | Sede: {p['sede']} | Estado: {p['estado']}")
                print("--------------------------------")

        elif opcion == "2":
            cambiar_estado()

        elif opcion == "3":
            return "cerrar_sesion"

        elif opcion == "4":
            return "salir"

        else:
            print("Opcion invalida.")


def cambiar_estado():
    if not pedidos:
        print("\nNo existen pedidos.")
        return

    print("\nPEDIDOS DISPONIBLES")
    for idx, p in enumerate(pedidos, start=1):
        print(f"{idx}. {p['pedido']} | {p['estado']}")

    try:
        seleccion = int(input("\nSeleccione el numero del pedido: "))
    except ValueError:
        print("Pedido no existe.")
        return

    if 1 <= seleccion <= len(pedidos):
        print("\n1. Registrado")
        print("2. En Proceso")
        print("3. Terminado")
        nuevo_estado = input("Seleccione opcion: ").strip()

        estados = {"1": "Registrado", "2": "En Proceso", "3": "Terminado"}
        if nuevo_estado in estados:
            pedidos[seleccion - 1]["estado"] = estados[nuevo_estado]
            guardar_pedidos()
            print("Estado actualizado correctamente.")
        else:
            print("Opcion invalida.")
    else:
        print("Pedido no existe.")


# ============================================================
# PROGRAMA PRINCIPAL
# ============================================================

def main():
    cargar_pedidos()

    while True:
        rol_activo = iniciar_sesion()

        if rol_activo in (1, 2):
            resultado = panel_secretaria(rol_activo)
        else:
            resultado = panel_jefe()

        if resultado == "salir":
            break
        else:
            print("\nSesion cerrada.")

    print("\nGracias por utilizar el sistema.")


if __name__ == "__main__":
    main()
