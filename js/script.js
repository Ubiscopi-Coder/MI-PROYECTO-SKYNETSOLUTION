const productoSelect = document.getElementById("producto-calc");
const cantidadInput = document.getElementById("cantidad-calc");
const calcularButton = document.getElementById("calcular");
const montoTotal = document.getElementById("monto-total");
const mensajeCalculo = document.getElementById("calc-mensaje");

const formatoMoneda = new Intl.NumberFormat("es-CO", {
    maximumFractionDigits: 0,
});

function calcularTotal() {
    const precio = Number(productoSelect.value);
    const cantidad = cantidadInput.valueAsNumber;

    if (!productoSelect.value) {
        montoTotal.textContent = "$0";
        mensajeCalculo.textContent = "Selecciona un producto.";
        productoSelect.setAttribute("aria-invalid", "true");
        return;
    }

    productoSelect.removeAttribute("aria-invalid");

    if (!Number.isSafeInteger(cantidad) || cantidad < 1) {
        montoTotal.textContent = "$0";
        mensajeCalculo.textContent = "Ingresa una cantidad entera mayor que cero.";
        cantidadInput.setAttribute("aria-invalid", "true");
        return;
    }

    const total = precio * cantidad;

    if (!Number.isSafeInteger(total)) {
        montoTotal.textContent = "$0";
        mensajeCalculo.textContent = "El total es demasiado grande para calcularlo.";
        cantidadInput.setAttribute("aria-invalid", "true");
        return;
    }

    cantidadInput.removeAttribute("aria-invalid");
    montoTotal.textContent = `$${formatoMoneda.format(total)}`;
    mensajeCalculo.textContent = "";
}

calcularButton.addEventListener("click", calcularTotal);

document.querySelectorAll(".btn-tarjeta[data-producto]").forEach((boton) => {
    boton.addEventListener("click", () => {
        productoSelect.value = boton.dataset.producto;
        calcularTotal();
    });
});

const formularioPedido = document.getElementById("formulario-pedido");

formularioPedido.addEventListener("submit", (evento) => {
    evento.preventDefault();

    const nombre = document.getElementById("nombre").value.trim();
    const whatsappCliente = document.getElementById("whatsapp-cliente").value.trim();
    const correo = document.getElementById("correo").value.trim();
    const detalle = document.getElementById("detalle").value.trim();

    const lineasMensaje = [
        "Hola SkynetSolution, quiero hacer un pedido.",
        `Nombre: ${nombre}`,
        `WhatsApp del cliente: ${whatsappCliente}`,
    ];

    if (correo) {
        lineasMensaje.push(`Correo: ${correo}`);
    }

    if (detalle) {
        lineasMensaje.push(`Detalle del pedido: ${detalle}`);
    }

    const mensaje = encodeURIComponent(lineasMensaje.join("\n"));
    const urlWhatsApp = `https://wa.me/573024102862?text=${mensaje}`;

    window.open(urlWhatsApp, "_blank", "noopener,noreferrer");
});
