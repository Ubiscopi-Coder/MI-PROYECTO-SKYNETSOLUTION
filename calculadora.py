PRODUCTOS = {
    "7000": ("Stickers Personalizados", 7000),
    "8000": ("Tarjeta de Cumpleaños", 8000),
    "1000": ("Impresión Blanco y Negro", 1000),
    "1500": ("Impresión a Color", 1500),
    "5000": ("Anillado de Trabajo", 5000),
}


def formatear_pesos(monto: int) -> str:
    """Formatea un entero al estilo de moneda de la web (ej. $7.000)."""
    return f"${monto:,}".replace(",", ".")


def calcular(producto_valor: str, cantidad: int) -> int:
    """Calcula el total usando el valor del producto definido en index.html."""
    if producto_valor not in PRODUCTOS:
        raise ValueError("El producto seleccionado no existe.")
    if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad < 1:
        raise ValueError("La cantidad debe ser un entero mayor que cero.")

    precio = PRODUCTOS[producto_valor][1]
    return precio * cantidad


def cotizar_pedido(producto_valor: str, cantidad: int) -> dict:
    """Devuelve un resumen listo para consola, WhatsApp o una API."""
    total = calcular(producto_valor, cantidad)
    nombre, precio_unitario = PRODUCTOS[producto_valor]
    return {
        "producto": nombre,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "total": total,
        "total_formateado": formatear_pesos(total),
    }


def main() -> None:
    print("=== Calculadora de precios SkynetSolution ===")
    print("Productos disponibles:")

    valores_productos = list(PRODUCTOS)
    for numero, valor in enumerate(valores_productos, start=1):
        nombre, precio = PRODUCTOS[valor]
        print(f"{numero}. {nombre} - {formatear_pesos(precio)}")

    try:
        opcion = int(input("\nSelecciona un producto (1-5): ").strip())
    except ValueError:
        print("Error: selecciona un número del menú.")
        return

    if not 1 <= opcion <= len(valores_productos):
        print("Error: la opción seleccionada no existe.")
        return

    try:
        cantidad = int(input("Escribe la cantidad: ").strip())
        resumen = cotizar_pedido(valores_productos[opcion - 1], cantidad)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print(f"\nTotal estimado a pagar: {resumen['total_formateado']}")
    print(f"Detalle: {resumen['cantidad']} x {resumen['producto']}")
    print("*Podrás confirmar los detalles finales directamente por WhatsApp.")


if __name__ == "__main__":
    main()
