import sqlite3
from colorama import Fore, Style

# Crear base de datos y realizar conexión a la misma
connection = sqlite3.connect("inventario.db")
# Crear cursor a la base de datos para permitir intercambio de información
cursor = connection.cursor()

# Definición de funciones
def show_menu():
    """ Función que crea un menú de interfaz de usuario """
    while True:
        print("\n --- Menú ---")
        print("1. Registrar producto:")
        print("2. Mostrar productos:")
        print("3. Actualizar Producto:")
        print("4. Eliminar Producto:")
        print("5. Buscar producto:")
        print("6. Reporte de productos por cantidad:")
        print("7. Salir:")

        operacion = input("\nElegí una opción: ")

        if operacion == "1":
            register_products()
        elif operacion == "2":
            list_products()
        elif operacion == "3":
            update_products()
        elif operacion == "4":
            delete_products()
        elif operacion == "5":
            show_search_menu()
        elif operacion == "6":
            show_report()
        elif operacion == "7":
            print(Fore.GREEN + "Saliste!" + Style.RESET_ALL)
            break
        else: 
            print(Fore.RED + "Opción inválida" + Style.RESET_ALL)

def show_search_menu():
    """ Función que muestra las opciones de Búsqueda """
    while True:
        print("\n --- Bucar por ---")
        print("1. ID:")
        print("2. Nombre:")
        print("3. Categoría:")
        print("4. Salir:")

        operacion = input("\nElegí una opción: ")

        if operacion == "1":
            search_products_by_id()
        elif operacion == "2":
            search_products_by_name()
        elif operacion == "3":
            search_products_by_category()
        elif operacion == "4":
            print(Fore.GREEN + "Saliste!" + Style.RESET_ALL)
            break
        else: 
            print(Fore.RED + "Opción inválida" + Style.RESET_ALL)

def show_table_fields(table: str):
    """ Obtenemos todos los campos de la tabla menos el primero (ID) """
    cursor.execute(f"SELECT name FROM pragma_table_info('{table}')")
    columns = [row[0] for row in cursor.fetchall()]
    return columns[1:]

def list_table_cols(options: list[str]):
    """ Listamos todos los valores de una lista y los convertimos en un menú. """
    while True:
        print("\n--- Editar campo ---")
        
        # Enumeramos los valores de la lista y los devolvemos en un menú enumerado.
        for i, name in enumerate(options, start=1):
            print(f"{i}. {name.capitalize()}")

        # La última opción será Salir, no importa cuántas opciones tenga la lista.
        print(f"{len(options)+1}. Salir")

        # Le pedimos al usuario que elija una opción (campo a editar)
        op = input("Elegí un campo para editar: ")

        # Realizamos validaciones para asegurarnos que sea un número y esté en el rango de opciones
        if not op.isdigit():
            print("Opción inválida.")
            continue

        op = int(op)

        if 1 <= op <= len(options):
            return options[op-1] 
        
        elif op == len(options) + 1:
            print("Saliste.")
            return None

        print("Opción inválida.")

def validate_products_fields(field: str, new_value: str | int | float):
    if field == "nombre":
        if not new_value:
            print(Fore.RED + "El nombre no puede estar vacío." + Style.RESET_ALL)
            return False

    # Descripción o Categoría: texto nullable (si vacío -> None)
    elif field in ("descripcion", "descripción", "categoria"):
        new_value = new_value if new_value else None

    # Cantidad: entero obligatorio
    elif field == "cantidad":
        if not new_value.isdigit():
            print(Fore.RED + "La cantidad debe ser un número entero." + Style.RESET_ALL)
            return False
        new_value = int(new_value)

    # Precio: real obligatorio
    elif field == "precio":
        try:
            new_value = float(new_value)
        except ValueError:
            print(Fore.RED + "El precio debe ser un número real." + Style.RESET_ALL)
            return False
    # Retornar valor validado
    return new_value

def create_products_table():
    """ Esta función crea la tabla productos y la guarda """

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    cantidad INTEGER NOT NULL,
    precio REAL NOT NULL,
    categoria TEXT
    )
    """)

    connection.commit()

def register_products():
    """ Función que registra productos en la base de datos, previo validarlos para asegurarnos que la información sea consistente. """
    print(Fore.BLUE + "\nRegistrar productos" + Style.RESET_ALL)

    #Nombre con validación
    nombre = input("Nombre del producto: ").strip()
    if nombre == "":
        print(Fore.RED + "Error el nombre no puede ir vacío." + Style.RESET_ALL)
        return
    
    # Descripción
    descripcion = input("Ingresá la descripción del producto: ")

    # Validar cantidad
    try:
        cantidad = int(input("Ingresá la cantidad de este producto: "))
    except ValueError:
        print(Fore.RED + "Error: la cantidad debe ser un número entero" + Style.RESET_ALL)

    #Validar precio
    try:
        precio = float(input("Precio: "))
        if precio < 1:
            print(Fore.RED + "El precio debe ser mayor que 0" + Style.RESET_ALL)
            return
    except ValueError:
        print(Fore.RED + "Error: el precio debe ser un número válido" + Style.RESET_ALL)

    #Categoría        
    categoria = input("Ingresá la categoría del producto: ")
    
    # Creamos y ejecutamos la query para guardar los datos
    cursor.execute("INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria) VALUES (?, ?, ?, ?, ?)", (nombre, descripcion, cantidad, precio, categoria,))

    # Confirmamos el guardado de los datos
    connection.commit()

    print(Fore.GREEN + "Producto registrado correctamente" + Style.RESET_ALL)

def list_products():
    """ Función que devuelve la lista de productos de la base de datos """

    # Ejecutamos la query para obtener todos los productos
    cursor.execute("SELECT * FROM productos")
    # Traemos todas las filas que nos devolvió
    filas = cursor.fetchall()

    # Validamos que haya devuelto por lo menos 1 fila
    if len(filas) == 0:
        print(Fore.YELLOW + "No hay productos para mostrar" + Style.RESET_ALL)
        return
    
    # Hacemos un bucle para mostrar todos los productos que devolvió la query
    for fila in filas:
        print(Fore.GREEN + f"ID: {fila[0]} | Nombre: {fila[1]} | Descripción: {fila[2]} | Cantidad: {fila[3]} | Precio: {fila[4]} | Categoría: {fila[5]}" + Style.RESET_ALL)

def update_products():
    """ Función que actualiza un producto mediante id """
    
    print(Fore.GREEN + "\n--- Actualizar Producto ---" + Style.RESET_ALL)
    
    # Listamos todos los productos
    list_products()

    # Buscar productos por ID
    prod_id = None
    producto = search_products_by_id()
    if producto:
        prod_id = producto[0]
    
    # Buscamos los valores posibles a editar y los listamos
    cols = show_table_fields("productos")
    # Mostramos los campos en un menú para que el usuario seleccione el campo a editar
    field = list_table_cols(cols)

    # Si no existe el campo retornamos al menú principal
    if not field:
            return
    
    print(Fore.CYAN + f"Campo elegido: {field}" + Style.RESET_ALL)

    # Le pedimos al usuario que ingrese un nuevo valor para el campo seleccionado.
    new_value = input("Ingresa el nuevo valor: ").strip()

    # Validamos que el nuevo valor pase las validaciones del campo. Si no las pasa retornamos al menú principal.
    validated_value = validate_products_fields(field, new_value)

    if validated_value == False:
         return

    # Le pedimos al usuario que confirme el producto, campo y valor a actualizar
    print(Fore.YELLOW + f"Vas a actualizar {producto[1]} - (id: {producto[0]})" + Style.RESET_ALL)
    print(f"Nuevo valor para {field}: {validated_value}")
    confirm = input("Confirmar? (s/n): ").lower()
    if confirm != "s":
        print("Cancelado.")
        return
    
    # Actualizamos el producto y realizamos el commit para guardar los cambios
    cursor.execute(
        f"UPDATE productos SET {field} = ? WHERE id = ?",
        (new_value, prod_id)
    )
    connection.commit()

    print(Fore.GREEN + "Producto actualizado correctamente!" + Style.RESET_ALL)

def delete_products():
    print(Fore.GREEN + "\n--- Eliminar Producto ---" + Style.RESET_ALL)

    # Listar productos
    list_products()

    # Buscar productos por ID
    prod_id = None
    producto = search_products_by_id()
    if producto:
        prod_id = producto[0]
        
    print(Fore.YELLOW + f"Vas a eliminar {producto[1]} - (id: {producto[0]})" + Style.RESET_ALL)

    confirm = input("Confirmas esta acción? (S/N)").lower().strip()
    if confirm != "s":
        print(Fore.BLUE + "Operación cancelada")
        return
    
    cursor.execute("DELETE FROM productos WHERE id = ?", (prod_id,))
    connection.commit()

    print(Fore.GREEN + "PRODUCTO ELIMINADO CON ÉXITO" + Style.RESET_ALL) 

def search_products_by_id():
    """ Función que busca productos por ID """

    try:
        prod_id = int(input("Ingresá el ID del producto: "))
    except ValueError:
        print(Fore.RED + "El ID debe ser un número." + Style.RESET_ALL)
        return
    
    #verificar si existe el id
    cursor.execute("SELECT * FROM productos WHERE id = ?", (prod_id,))
    producto = cursor.fetchone()
    
    if not producto:
        print(Fore.RED + "Error: No existe un producto con ese ID." + Style.RESET_ALL)
        return
    print(f"\nProducto encontrado: \n")
    print(Fore.GREEN + f"ID: {producto[0]} | Nombre: {producto[1]} | Descripción: {producto[2]} | Cantidad: {producto[3]} | Precio: {producto[4]} | Categoría: {producto[5]}" + Style.RESET_ALL)
    return producto

def search_products_by_name():
    """ Función que busca productos por NOMBRE (case-insensitive) """
    prod_name = input("Ingresá el NOMBRE del producto: ").strip()
    if not prod_name:
        print(Fore.RED + "El NOMBRE no puede estar vacío." + Style.RESET_ALL)
        return
    cursor.execute("SELECT * FROM productos WHERE lower(nombre) = ?", (prod_name.lower(),))

    producto = cursor.fetchone()
    
    if not producto:
        print(Fore.RED + "Error: No existe un producto con ese NOMBRE." + Style.RESET_ALL)
        return

    print(f"\nProducto encontrado: \n")
    print(Fore.GREEN + f"ID: {producto[0]} | Nombre: {producto[1]} | Descripción: {producto[2]} | Cantidad: {producto[3]} | Precio: {producto[4]} | Categoría: {producto[5]}" + Style.RESET_ALL)
    return producto

def search_products_by_category():
    """ Función que busca productos por CATEGORÍA (case-insensitive) """
    prod_cat = input("Ingresá la CATEGORÍA del producto: ").strip()
    if not prod_cat:
        print(Fore.RED + "La CATEGORÍA no puede estar vacía." + Style.RESET_ALL)
        return

    cursor.execute("SELECT * FROM productos WHERE lower(categoria) = ?", (prod_cat.lower(),))
    productos = cursor.fetchall()
    
    if not productos:
        print(Fore.RED + "Error: No existe un producto con esa CATEGORÍA." + Style.RESET_ALL)
        return

    print(f"\nProducto encontrado: \n")
    for fila in productos:
        print(Fore.GREEN + f"ID: {fila[0]} | Nombre: {fila[1]} | Descripción: {fila[2]} | Cantidad: {fila[3]} | Precio: {fila[4]} | Categoría: {fila[5]}" + Style.RESET_ALL)

def show_report():
    print(Fore.GREEN + "\n--- Reporte de Productos ---" + Style.RESET_ALL)

    # Solicitamos al usuario la cantidad mínima
    cantidad_minima = int(input("Ingresá la cantidad mínima: "))

    # Ejecutamos la consulta
    cursor.execute(
        "SELECT * FROM productos WHERE cantidad <= ?",
        (cantidad_minima,)
    )

    # Obtenemos los resultados
    filas = cursor.fetchall()

    # Mostramos los resultados
    for fila in filas:
        print(Fore.GREEN + f"ID: {fila[0]} | Nombre: {fila[1]} | Descripción: {fila[2]} | Cantidad: {fila[3]} | Precio: {fila[4]} | Categoría: {fila[5]}" + Style.RESET_ALL)


# Llamada a la función que crea la tabla productos
create_products_table()
# Invocamos la función para mostar el menú
show_menu()
# Cerramos la conexión a la base de datos
connection.close()        

