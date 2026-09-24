/**
 * main.js - Peluquería (Landing Page)
 * Proyecto: TESIS_FINAL2
 * 
 * Script ligero y no invasivo.
 * Deja preparada la interacción del botón "Reserva de turno" para su posterior conexión con el Paso 1.
 */

document.addEventListener('DOMContentLoaded', () => {
    const btnReserva = document.getElementById('btnReserva');

    if (btnReserva) {
        btnReserva.addEventListener('click', (event) => {
            // Estructura preparada para el flujo de reservas (Paso 1).
            // Si el href apunta a un ancla '#reserva', evitamos scroll brusco
            // hasta que el flujo de reservas sea implementado en la siguiente etapa.
            const href = btnReserva.getAttribute('href');
            if (href === '#reserva') {
                event.preventDefault();
                console.info('Botón "Reserva de turno" presionado. Listo para conectar con el Paso 1 del flujo de reservas.');
            }
        });
    }
});
