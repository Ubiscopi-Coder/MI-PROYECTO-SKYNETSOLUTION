from html import escape
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote

PRODUCTOS = {
    "7000": ("Stickers Personalizados", 7000),
    "8000": ("Tarjeta de Cumpleaños", 8000),
    "1000": ("Impresión Blanco y Negro", 1000),
    "1500": ("Impresión a Color", 1500),
    "5000": ("Anillado de Trabajo", 5000),
}

FUENTE_POPPINS = (
    "https://fonts.googleapis.com/css2?family=Poppins:"
    "wght@400;600;700;800&display=swap"
)


def formatear_pesos(monto: int) -> str:
    return f"${monto:,}".replace(",", ".")


def calcular(producto_valor: str, cantidad: int) -> int:
    if producto_valor not in PRODUCTOS:
        raise ValueError("El producto seleccionado no existe.")

    if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad < 1:
        raise ValueError("La cantidad debe ser un entero mayor que cero.")

    precio = PRODUCTOS[producto_valor][1]
    return precio * cantidad


def cotizar_pedido(producto_valor: str, cantidad: int) -> dict:
    total = calcular(producto_valor, cantidad)
    nombre, precio_unitario = PRODUCTOS[producto_valor]

    return {
        "producto": nombre,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "total": total,
        "total_formateado": formatear_pesos(total),
    }


def crear_pagina(titulo: str, contenido: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(titulo)} | SkynetSolution</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="{FUENTE_POPPINS}" rel="stylesheet">
    <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
    <main class="seccion-calculadora">
        <section class="calculadora-box">
            <header class="calc-header">
                <span class="etiqueta-seccion">SKYNETSOLUTION</span>
                <h2>{escape(titulo)}</h2>
                <p>Tus ideas, impresas y resueltas</p>
            </header>
            {contenido}
        </section>
    </main>
</body>
</html>
"""


def crear_resultado(resumen: dict) -> str:
    nombre = escape(resumen["producto"])
    cantidad = resumen["cantidad"]
    precio = formatear_pesos(resumen["precio_unitario"])
    total = resumen["total_formateado"]
    mensaje = (
        "Hola, quiero cotizar un pedido en SkynetSolution.\n"
        f"Producto: {resumen['producto']}\n"
        f"Cantidad: {cantidad}\n"
        f"Precio unitario: {precio}\n"
        f"Total estimado: {total}"
    )
    enlace_whatsapp = escape(
        f"https://wa.me/573024102862?text={quote(mensaje)}",
        quote=True,
    )

    return f"""
            <section class="calc-resultado" aria-labelledby="resumen-titulo">
                <h3 id="resumen-titulo">Detalle de la cotización</h3>
                <div class="detalle-cotizacion">
                    <p><span>Producto</span><strong>{nombre}</strong></p>
                    <p><span>Cantidad</span><strong>{cantidad}</strong></p>
                    <p><span>Precio unitario</span><strong>{precio}</strong></p>
                </div>
                <p class="total-etiqueta">Total estimado</p>
                <div class="monto-total">{total}</div>
                <p>Confirma los detalles finales directamente por WhatsApp.</p>
            </section>
            <nav class="resultado-acciones" aria-label="Acciones de cotización">
                <a
                    class="btn-whatsapp"
                    href="{enlace_whatsapp}"
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    Confirmar por WhatsApp
                </a>
                <a class="btn-azul" href="/#calculadora">
                    Volver a la calculadora
                </a>
            </nav>
"""


def crear_error(mensaje: str) -> str:
    return f"""
            <section class="calc-resultado" role="alert">
                <h3>No se pudo realizar el cálculo</h3>
                <p>{escape(mensaje)}</p>
                <div class="resultado-acciones">
                    <a class="btn-azul" href="/#calculadora">
                        Volver e intentarlo
                    </a>
                </div>
            </section>
"""


class handler(BaseHTTPRequestHandler):
    def enviar_respuesta(self, contenido: str, estado: int = 200) -> None:
        respuesta = contenido.encode("utf-8")
        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(respuesta)))
        self.end_headers()
        self.wfile.write(respuesta)

    def do_GET(self) -> None:
        contenido = crear_pagina(
            "Calculadora",
            """
            <section class="calc-resultado">
                <p>Selecciona un producto y una cantidad en la página
                principal para calcular el valor de tu pedido.</p>
                <div class="resultado-acciones">
                    <a class="btn-azul" href="/#calculadora">
                        Volver a la calculadora
                    </a>
                </div>
            </section>
            """,
        )
        self.enviar_respuesta(contenido)

    def do_POST(self) -> None:
        try:
            longitud = int(self.headers.get("Content-Length", "0"))
            formulario = parse_qs(
                self.rfile.read(longitud).decode("utf-8"),
                keep_blank_values=True,
            )
            producto_valor = formulario.get("producto", [""])[0]
            cantidad_texto = formulario.get("cantidad", [""])[0]

            try:
                cantidad = int(cantidad_texto)
            except ValueError:
                raise ValueError("La cantidad debe ser un número entero.") from None

            resumen = cotizar_pedido(producto_valor, cantidad)
            contenido = crear_pagina(
                "Resultado de la cotización",
                crear_resultado(resumen),
            )
            self.enviar_respuesta(contenido)
        except (ValueError, UnicodeDecodeError) as error:
            contenido = crear_pagina(
                "Error en la cotización",
                crear_error(str(error)),
            )
            self.enviar_respuesta(contenido, 400)
