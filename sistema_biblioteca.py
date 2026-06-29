import mysql.connector
from tabulate import tabulate
from datetime import datetime

# =========================
# CONEXIÓN
# =========================
def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Rash.romero28",
        database="mydb"
    )

# =========================
# UTILIDAD GENERAL
# =========================
def mostrar(cursor, tabla):
    cursor.execute(f"SELECT * FROM {tabla}")
    datos = cursor.fetchall()

    print("\n" + "="*70)
    print(f"TABLA: {tabla} | Registros: {len(datos)}")
    print("="*70)

    if datos:
        print(tabulate(datos, headers=cursor.column_names, tablefmt="grid"))
    else:
        print("Sin registros")

# =========================
# DASHBOARD 
# =========================    
def datos_completos(cursor):
    tablas = [
        "CLIENTE",
        "LIBRO",
        "EDITORIAL",
        "GENERO",
        "EJEMPLAR",
        "PRESTAMO",
        "DETALLE_PRESTAMO"
    ]

    for t in tablas:
        mostrar(cursor, t)

# =========================
# CLIENTE 
# =========================
def mostrar_clientes(cursor):
    cursor.execute("SELECT * FROM CLIENTE")
    print(tabulate(cursor.fetchall(), headers=cursor.column_names, tablefmt="grid"))

def insertar_cliente(cursor, conn):
    try:
        nombre = input("Nombre: ")
        direccion = input("Dirección: ")
        cedula = input("Cédula: ")
        email = input("Email: ")

        cursor.execute("""
            INSERT INTO CLIENTE VALUES (NULL,%s,%s,%s,%s)
        """, (nombre, direccion, cedula, email))

        conn.commit()
        print("Cliente insertado")
    except mysql.connector.Error as e:
        print("Error:", e)

def actualizar_cliente(cursor, conn):
    mostrar(cursor, "CLIENTE")
    idc = input("ID: ")

    cursor.execute("""
        UPDATE CLIENTE
        SET CLIENT_NOMBRE=%s,
            CLIENT_DIRECCION=%s,
            CLIENT_CEDULA=%s,
            CLIENT_EMAIL=%s
        WHERE CLIENT_ID=%s
    """, (
        input("Nombre: "),
        input("Dirección: "),
        input("Cédula: "),
        input("Email: "),
        idc
    ))

    conn.commit()
    print("Actualizado")

def eliminar_cliente(cursor, conn):
    idc = input("ID cliente: ")
    confirm = input("¿Seguro? (si/no): ")

    if confirm != "si":
        return

    try:
        cursor.execute("DELETE FROM CLIENTE WHERE CLIENT_ID=%s", (idc,))
        conn.commit()
        print("Eliminado")
    except:
        print("Integridad referencial")

# =========================
# LIBRO 
# =========================
def insertar_libro(cursor, conn):
    print("EDITORIALES:")
    cursor.execute("SELECT * FROM EDITORIAL")
    print(tabulate(cursor.fetchall(), headers=cursor.column_names))

    print("GENERO:")
    cursor.execute("SELECT * FROM GENERO")
    print(tabulate(cursor.fetchall(), headers=cursor.column_names))

    titulo = input("Título: ")
    año = input("Año: ")
    precio = input("Precio: ")
    idioma = input("Idioma: ")
    edit = input("Editorial ID: ")
    gen = input("Genero ID: ")

    cursor.execute("""
        INSERT INTO LIBRO VALUES (NULL,%s,%s,%s,%s,%s,%s)
    """, (titulo, año, precio, idioma, edit, gen))

    conn.commit()
    print("Libro insertado")

def mostrar_libros(cursor):
    cursor.execute("""
        SELECT * FROM LIBRO
    """)
    print(tabulate(cursor.fetchall(), headers=cursor.column_names, tablefmt="grid"))

def actualizar_libro(cursor, conn):
    mostrar_libros(cursor)
    idl = input("ID libro: ")

    cursor.execute("""
        UPDATE LIBRO
        SET LIBRO_TITULO=%s,
            LIBRO_AÑO_PUBLI=%s,
            LIBRO_PRECIO=%s
        WHERE LIBRO_ID=%s
    """, (
        input("Título: "),
        input("Año: "),
        input("Precio: "),
        idl
    ))

    conn.commit()
    print("Libro actualizado")

def eliminar_libro(cursor, conn):
    idl = input("ID libro: ")

    try:
        cursor.execute("DELETE FROM LIBRO WHERE LIBRO_ID=%s", (idl,))
        conn.commit()
        print("Eliminado")
    except:
        print("No se puede eliminar")

# =========================
# PRÉSTAMOS
# =========================
def insertar_prestamo(cursor, conn):
    cliente = input("ID cliente: ")
    fecha = datetime.now()

    cursor.execute("""
        INSERT INTO PRESTAMO VALUES (NULL,%s,%s)
    """, (cliente, fecha))

    conn.commit()
    print("Préstamo creado")

# =========================
# MULTAS 
# =========================
def calcular_multas(cursor):
    cursor.execute("""
        SELECT PREST_ID, CLIENT_ID,
        DATEDIFF(CURDATE(), PREST_FECHA_PREST) AS DIAS
        FROM PRESTAMO
    """)

    datos = cursor.fetchall()

    print("\nMULTAS:")
    for d in datos:
        dias = d[2]
        multa = 0

        if dias > 7:
            multa = (dias - 7) * 0.50

        print(f"Préstamo {d[0]} → Multa: ${multa}")

# =========================
# CONSULTAS AVANZADAS
# =========================
def consultas(cursor):

    print("""
1. Top clientes
2. Libros más prestados
3. Préstamos recientes
4. Multas
""")

    op = input("Opción: ")

    if op == "1":
        cursor.execute("""
            SELECT CLIENT_ID, COUNT(*) total
            FROM PRESTAMO
            GROUP BY CLIENT_ID
            ORDER BY total DESC
            LIMIT 3
        """)
        print(tabulate(cursor.fetchall(), headers=cursor.column_names))

    elif op == "2":
        cursor.execute("""
            SELECT L.LIBRO_TITULO, COUNT(*) total
            FROM LIBRO L
            JOIN EJEMPLAR E ON L.LIBRO_ID = E.LIBRO_ID
            JOIN DETALLE_PRESTAMO D ON E.EJEMP_ID = D.EJEMP_ID
            GROUP BY L.LIBRO_ID
        """)
        print(tabulate(cursor.fetchall(), headers=cursor.column_names))

    elif op == "4":
        calcular_multas(cursor)

# =========================
# MENÚ PRINCIPAL
# =========================
def menu():

    conn = conectar()
    cursor = conn.cursor()

    while True:

        print("""
========================
 SISTEMA BIBLIOTECA
========================

1. Datos completos
2. Clientes
3. Libros
4. Préstamos
5. Consultas
6. Salir
""")

        op = input("Opción: ")

        if op == "1":
            datos_completos(cursor)

        elif op == "2":

            print("""
------------------------
 CLIENTES
------------------------
1. Mostrar clientes
2. Insertar cliente
3. Actualizar cliente
4. Eliminar cliente
5. Volver
""")

            op2 = input("Opción: ")

            if op2 == "1":
                mostrar_clientes(cursor)

            elif op2 == "2":
                insertar_cliente(cursor, conn)

            elif op2 == "3":
                actualizar_cliente(cursor, conn)

            elif op2 == "4":
                eliminar_cliente(cursor, conn)

        elif op == "3":
            print("""
------------------------
 LIBROS
------------------------
1. Insertar libro
2. Mostrar libros
3. Actualizar libro
4. Eliminar libro
5. Volver
""")

            op2 = input("Opción: ")

            if op2 == "1":
                insertar_libro(cursor, conn)
            elif op2 == "2":
                mostrar_libros(cursor)
            elif op2 == "3":
                actualizar_libro(cursor, conn)
            elif op2 == "4":
                eliminar_libro(cursor, conn)

        elif op == "4":
            insertar_prestamo(cursor, conn)

        elif op == "5":
            consultas(cursor)

        elif op == "6":
            break

    cursor.close()
    conn.close()
menu ()