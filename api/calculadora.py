import logging
import mimetypes
from pathlib import Path
from urllib.parse import parse_qs
from html import escape

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent

PRODUCTOS = {
    "7000": ("Stickers Personalizados", 7000),
    "8000": ("Tarjeta de Cumpleaños", 8000),
    "1000": ("Impresión Blanco y Negro", 1000),
    "1500": ("Impresión a Color", 1500),
    "5000": ("Anillado de Trabajo", 5000),
}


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
    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{escape(titulo)} | SkynetSolution</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f4f4f4;
                margin: 0;
                padding: 30px 15px;
            }}
            .contenedor {{
                max-width: 500px;
                margin: 50px auto;
                background: white;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            }}
            h1 {{ color: #222; }}
            .total {{
                font-size: 32px;
                font-weight: bold;
                color: #d49b00;
                margin: 20px 0;
            }}
            .detalle {{
                line-height: 1.8;
                color: #555;
            }}
            a {{
                display: block;
                text-decoration: none;
                padding: 14px;
                border-radius: 8px;
                margin-top: 15px;
                font-weight: bold;
            }}
            .whatsapp {{
                background: #25D366;
                color: white;
            }}
            .volver {{
                background: #222;
                color: white;
            }}
        </style>
    </head>
    <body>
        <div class="contenedor">
            {contenido}
        </div>
    </body>
    </html>
    """


def responder(start_response, estado: str, contenido: bytes, tipo: str):
    start_response(
        estado,
        [
            ("Content-Type", tipo),
            ("Content-Length", str(len(contenido))),
        ],
    )
    return [contenido]


def responder_texto(start_response, estado: str, contenido: str):
    return responder(
        start_response,
        estado,
        contenido.encode("utf-8"),
        "text/html; charset=utf-8",
    )


def procesar_formulario(cuerpo: bytes) -> str:
    formulario = parse_qs(cuerpo.decode("utf-8"), keep_blank_values=True)
    producto_valor = formulario.get("producto", [""])[0]
    cantidad_texto = formulario.get("cantidad", [""])[0]

    try:
        cantidad = int(cantidad_texto)
    except ValueError:
        raise ValueError("La cantidad debe ser un número entero.") from None

    resumen = cotizar_pedido(producto_valor, cantidad)
    nombre = escape(resumen["producto"])
    precio = formatear_pesos(resumen["precio_unitario"])
    total = resumen["total_formateado"]

    enlace_whatsapp = "https://wa.me/573024102862?text=" + escape(
        "Hola, quiero cotizar un pedido en SkynetSolution.\n"
        f"Producto: {resumen['producto']}\n"
        f"Cantidad: {cantidad}\n"
        f"Precio unitario: {precio}\n"
        f"Total estimado: {total}",
        quote=True,
    )

    return crear_pagina(
        "Resultado de la cotización",
        f"""
        <h1>¡Cotización realizada!</h1>
        <p class="detalle">
            <strong>Producto:</strong> {nombre}<br>
            <strong>Cantidad:</strong> {cantidad}<br>
            <strong>Precio unitario:</strong> {precio}
        </p>
        <p>Total estimado:</p>
        <div class="total">{total}</div>
        <p class="detalle">
            Podrás confirmar los detalles finales
            directamente por WhatsApp.
        </p>
        <a class="whatsapp" href="{enlace_whatsapp}"
           target="_blank" rel="noopener noreferrer">
            Confirmar por WhatsApp
        </a>
        <a class="volver" href="/#calculadora">
            Volver a la calculadora
        </a>
        """,
    )


def servir_archivo(path: str, metodo: str, start_response):
    if path == "/":
        archivo = RAIZ_PROYECTO / "index.html"
    elif path.startswith("/css/") or path.startswith("/img/"):
        archivo = (RAIZ_PROYECTO / path.lstrip("/")).resolve()
        if not archivo.is_relative_to(RAIZ_PROYECTO):
            return responder_texto(start_response, "404 Not Found", "No encontrado")
    else:
        return responder_texto(start_response, "404 Not Found", "No encontrado")

    if not archivo.is_file():
        return responder_texto(start_response, "404 Not Found", "No encontrado")

    contenido = archivo.read_bytes()
    if metodo == "HEAD":
        contenido = b""
    tipo, _ = mimetypes.guess_type(str(archivo))
    tipo = tipo or "application/octet-stream"
    if tipo.startswith("text/"):
        tipo += "; charset=utf-8"
    return responder(start_response, "200 OK", contenido, tipo)


def application(environ, start_response):
    metodo = environ.get("REQUEST_METHOD", "GET").upper()
    path = environ.get("PATH_INFO", "/")

    if path not in ("/api/calculadora", "/"):
        if metodo in ("GET", "HEAD"):
            return servir_archivo(path, metodo, start_response)
        return responder_texto(start_response, "405 Method Not Allowed", "Método no permitido")

    if metodo == "GET":
        contenido = crear_pagina(
            "Calculadora",
            """
            <h1>SkynetSolution</h1>
            <p>Para utilizar la calculadora, selecciona un producto
            y una cantidad desde nuestra página principal.</p>
            <a class="volver" href="/#calculadora">
                Volver a la calculadora
            </a>
            """,
        )
        return responder_texto(start_response, "200 OK", contenido)

    if metodo != "POST":
        return responder_texto(start_response, "405 Method Not Allowed", "Método no permitido")

    try:
        longitud = int(environ.get("CONTENT_LENGTH") or "0")
        cuerpo = environ["wsgi.input"].read(longitud)
        contenido = procesar_formulario(cuerpo)
        return responder_texto(start_response, "200 OK", contenido)
    except (ValueError, UnicodeDecodeError) as error:
        contenido = crear_pagina(
            "Error en la cotización",
            f"""
            <h1>No se pudo realizar el cálculo</h1>
            <p class="detalle">{escape(str(error))}</p>
            <a class="volver" href="/#calculadora">
                Volver e intentarlo nuevamente
            </a>
            """,
        )
        return responder_texto(start_response, "400 Bad Request", contenido)
    except Exception:
        logging.exception("No se pudo procesar la cotización")
        contenido = crear_pagina(
            "Error",
            """
            <h1>Ocurrió un problema</h1>
            <p>No fue posible procesar la solicitud.</p>
            <a class="volver" href="/#calculadora">
                Volver a la calculadora
            </a>
            """,
        )
        return responder_texto(start_response, "500 Internal Server Error", contenido)
