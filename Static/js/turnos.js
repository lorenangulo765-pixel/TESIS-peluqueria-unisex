/**
 * FLUJO DE RESERVA DE TURNOS — LA PELUQUERÍA UNISEX
 * Gestión de 5 etapas: Peluquera -> Servicio -> Fecha -> Horario -> Confirmación
 */

document.addEventListener('DOMContentLoaded', () => {
    const appEl = document.getElementById('turnos-app');
    if (!appEl) return;

    // Datos inyectados desde el backend Flask
    const peluqueras = JSON.parse(appEl.dataset.peluqueras || '[]');
    const servicios = JSON.parse(appEl.dataset.servicios || '[]');
    const horarios = JSON.parse(appEl.dataset.horarios || '[]');

    // Estado global del asistente
    const state = {
        pasoActual: 1,
        peluquera: null,
        servicio: null,
        fecha: null,       // YYYY-MM-DD
        fechaTexto: '',    // "Martes 13 de octubre de 2026"
        hora: null,        // "10:00"
        mesVisualizado: new Date() // Fecha de navegación del calendario
    };

    // Elementos DOM
    const btnVolver = document.getElementById('btnVolver');
    const stepIndicators = document.querySelectorAll('.step-indicator');

    const pasoPeluquera = document.getElementById('paso-peluquera');
    const pasoServicio = document.getElementById('paso-servicio');
    const pasoFecha = document.getElementById('paso-fecha');
    const pasoHora = document.getElementById('paso-hora');
    const pasoConfirmacion = document.getElementById('paso-confirmacion');

    const pasosElements = [null, pasoPeluquera, pasoServicio, pasoFecha, pasoHora, pasoConfirmacion];

    // Elementos de la etapa 2 y 3 (pills de resumen)
    const pillPeluqueraNombre = document.getElementById('pill-peluquera-nombre');
    const pillDetalleFecha = document.getElementById('pill-detalle-fecha');
    const pillDetalleHora = document.getElementById('pill-detalle-hora');
    const fechaSeleccionadaTexto = document.getElementById('fechaSeleccionadaTexto');

    // Calendario
    const calendarMesTitulo = document.getElementById('calendarMesTitulo');
    const calendarDaysGrid = document.getElementById('calendarDaysGrid');
    const btnMesAnterior = document.getElementById('btnMesAnterior');
    const btnMesSiguiente = document.getElementById('btnMesSiguiente');

    // Horarios
    const gridHorarios = document.getElementById('gridHorarios');

    // Confirmación y Éxito
    const resumenPeluquera = document.getElementById('resumenPeluquera');
    const resumenServicio = document.getElementById('resumenServicio');
    const resumenPrecio = document.getElementById('resumenPrecio');
    const resumenDia = document.getElementById('resumenDia');
    const resumenHorario = document.getElementById('resumenHorario');
    const btnConfirmarTurnoFinal = document.getElementById('btnConfirmarTurnoFinal');
    const btnCambiarDatos = document.getElementById('btnCambiarDatos');
    const cardExito = document.getElementById('cardExito');
    const exitoDetalles = document.getElementById('exitoDetalles');
    const confirmacionCard = document.querySelector('.confirmacion-card');

    // Meses y días en español
    const nombresMeses = [
        'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
        'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
    ];
    const nombresDiasSemana = [
        'Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'
    ];

    /**
     * Cambia la etapa activa del asistente
     */
    function irAlPaso(numeroPaso) {
        if (numeroPaso < 1) {
            window.location.href = '/';
            return;
        }
        if (numeroPaso > 5) return;

        state.pasoActual = numeroPaso;

        // Ocultar todos los pasos y mostrar el activo
        for (let i = 1; i <= 5; i++) {
            if (pasosElements[i]) {
                if (i === numeroPaso) {
                    pasosElements[i].classList.remove('is-hidden');
                } else {
                    pasosElements[i].classList.add('is-hidden');
                }
            }
        }

        // Actualizar barra de progreso (1 a 4)
        stepIndicators.forEach(ind => {
            const stepNum = parseInt(ind.dataset.step, 10);
            ind.classList.remove('is-active', 'is-completed');

            if (stepNum === numeroPaso) {
                ind.classList.add('is-active');
            } else if (stepNum < numeroPaso) {
                ind.classList.add('is-completed');
            }
        });

        // Configurar botón volver
        if (numeroPaso === 1) {
            btnVolver.querySelector('.back-text').textContent = 'Inicio';
        } else {
            btnVolver.querySelector('.back-text').textContent = 'Volver';
        }
    }

    // Botón volver
    btnVolver.addEventListener('click', () => {
        if (state.pasoActual === 1) {
            window.location.href = '/';
        } else if (state.pasoActual === 5) {
            irAlPaso(4);
        } else {
            irAlPaso(state.pasoActual - 1);
        }
    });

    if (btnCambiarDatos) {
        btnCambiarDatos.addEventListener('click', () => {
            irAlPaso(1);
        });
    }

    // =========================================================================
    // ETAPA 1: SELECCIÓN DE PELUQUERA
    // =========================================================================
    const peluqueraCards = document.querySelectorAll('.peluquera-card');
    peluqueraCards.forEach(card => {
        card.addEventListener('click', () => {
            const peluqueraId = parseInt(card.dataset.id, 10);
            const peluqueraObj = peluqueras.find(p => p.id === peluqueraId);
            if (!peluqueraObj) return;

            state.peluquera = peluqueraObj;
            state.servicio = null; // Reiniciar servicio al cambiar de profesional

            peluqueraCards.forEach(c => c.classList.remove('is-selected'));
            card.classList.add('is-selected');

            // Actualizar pill en etapa 2
            if (pillPeluqueraNombre) {
                pillPeluqueraNombre.textContent = peluqueraObj.nombre;
            }

            // Renderizar únicamente los servicios que ofrece esta peluquera con sus precios
            renderServiciosParaPeluquera(peluqueraObj);

            irAlPaso(2);
        });
    });

    // =========================================================================
    // ETAPA 2: SELECCIÓN DE SERVICIO (DINÁMICO POR PROFESIONAL)
    // =========================================================================
    function renderServiciosParaPeluquera(peluquera) {
        const stackContenedor = document.querySelector('.servicios-stack');
        if (!stackContenedor) return;

        stackContenedor.innerHTML = '';

        const listaServicios = (peluquera.servicios && peluquera.servicios.length > 0) 
            ? peluquera.servicios 
            : servicios;

        if (listaServicios.length === 0) {
            stackContenedor.innerHTML = '<p style="text-align:center; padding: 20px; font-size:0.85rem; color:var(--color-text-muted);">Esta profesional no tiene servicios configurados temporalmente.</p>';
            return;
        }

        listaServicios.forEach(s => {
            const article = document.createElement('article');
            article.className = 'servicio-card';
            article.dataset.id = s.id;
            article.dataset.precio = s.precio;
            article.setAttribute('tabindex', '0');
            article.setAttribute('role', 'button');
            article.setAttribute('aria-label', `Seleccionar ${s.nombre} por ${s.precio_formateado}`);

            article.innerHTML = `
                <div class="servicio-left">
                    <h3 class="servicio-name">${s.nombre}</h3>
                    <p class="servicio-desc">${s.descripcion}</p>
                </div>
                <div class="servicio-right">
                    <span class="servicio-price">${s.precio_formateado}</span>
                    <span class="servicio-action">Elegir →</span>
                </div>
            `;

            article.addEventListener('click', () => {
                state.servicio = s;
                document.querySelectorAll('.servicio-card').forEach(c => c.classList.remove('is-selected'));
                article.classList.add('is-selected');

                if (pillDetalleFecha && state.peluquera) {
                    pillDetalleFecha.textContent = `${state.peluquera.nombre} • ${s.nombre}`;
                }

                renderCalendar(state.mesVisualizado);
                irAlPaso(3);
            });

            stackContenedor.appendChild(article);
        });
    }

    // =========================================================================
    // ETAPA 3: CALENDARIO (MARTES A SÁBADO + CÍRCULO VERDE)
    // =========================================================================
    function getTodayString() {
        const hoy = new Date();
        const y = hoy.getFullYear();
        const m = String(hoy.getMonth() + 1).padStart(2, '0');
        const d = String(hoy.getDate()).padStart(2, '0');
        return `${y}-${m}-${d}`;
    }

    function renderCalendar(fechaRef) {
        if (!calendarDaysGrid) return;
        calendarDaysGrid.innerHTML = '';

        const anio = fechaRef.getFullYear();
        const mes = fechaRef.getMonth();

        // Título del mes
        calendarMesTitulo.textContent = `${nombresMeses[mes]} ${anio}`;

        // Primer día del mes y cantidad de días
        const primerDiaMes = new Date(anio, mes, 1);
        const ultimoDiaMes = new Date(anio, mes + 1, 0);
        const totalDias = ultimoDiaMes.getDate();

        // En JS: Domingo = 0, Lunes = 1, Martes = 2, ..., Sábado = 6
        // Ajustamos para que Lunes sea índice 0, Domingo índice 6
        let primerDiaSemanaIndex = primerDiaMes.getDay() - 1;
        if (primerDiaSemanaIndex === -1) primerDiaSemanaIndex = 6;

        // Celdas vacías previas
        for (let i = 0; i < primerDiaSemanaIndex; i++) {
            const emptyCell = document.createElement('div');
            emptyCell.className = 'cal-day-cell is-disabled';
            calendarDaysGrid.appendChild(emptyCell);
        }

        const hoyStr = getTodayString();

        // Días del mes
        for (let d = 1; d <= totalDias; d++) {
            const fechaDia = new Date(anio, mes, d);
            const diaSemana = fechaDia.getDay(); // 0: Dom, 1: Lun, 2: Mar, 3: Mie, 4: Jue, 5: Vie, 6: Sab

            const yStr = anio;
            const mStr = String(mes + 1).padStart(2, '0');
            const dStr = String(d).padStart(2, '0');
            const fechaStringIso = `${yStr}-${mStr}-${dStr}`;

            const cell = document.createElement('button');
            cell.type = 'button';
            cell.className = 'cal-day-cell';
            cell.textContent = d;

            // REGLAS ESTRICTAS DE NEGOCIO:
            // 1. Días laborables: Martes (2) a Sábado (6).
            // 2. Días no laborables: Domingo (0) y Lunes (1).
            // 3. Fechas pasadas deshabilitadas.
            const esLaborable = (diaSemana >= 2 && diaSemana <= 6);
            const esPasado = (fechaStringIso < hoyStr);

            if (esLaborable && !esPasado) {
                cell.classList.add('is-available');
                cell.setAttribute('aria-label', `${d} de ${nombresMeses[mes]}, disponible`);

                // Círculo verde de disponibilidad
                const dot = document.createElement('span');
                dot.className = 'day-status-dot available';
                cell.appendChild(dot);

                if (state.fecha === fechaStringIso) {
                    cell.classList.add('is-selected');
                }

                cell.addEventListener('click', () => {
                    seleccionarFecha(fechaDia, fechaStringIso);
                });
            } else {
                cell.classList.add('is-disabled');
                cell.disabled = true;
                cell.setAttribute('aria-label', `${d} de ${nombresMeses[mes]}, no disponible`);
            }

            calendarDaysGrid.appendChild(cell);
        }
    }

    // Navegación de meses
    btnMesAnterior.addEventListener('click', () => {
        const fechaActual = new Date();
        const mesActualRef = new Date(state.mesVisualizado.getFullYear(), state.mesVisualizado.getMonth() - 1, 1);
        // No retroceder antes del mes en curso
        if (mesActualRef.getFullYear() < fechaActual.getFullYear() || 
           (mesActualRef.getFullYear() === fechaActual.getFullYear() && mesActualRef.getMonth() < fechaActual.getMonth())) {
            return;
        }
        state.mesVisualizado = mesActualRef;
        renderCalendar(state.mesVisualizado);
    });

    btnMesSiguiente.addEventListener('click', () => {
        state.mesVisualizado = new Date(state.mesVisualizado.getFullYear(), state.mesVisualizado.getMonth() + 1, 1);
        renderCalendar(state.mesVisualizado);
    });

    /**
     * Selección de día en el calendario
     */
    async function seleccionarFecha(fechaObj, fechaIso) {
        state.fecha = fechaIso;

        // Formato requerido: Día de la semana + Día + de + Mes + de + Año (en español)
        const diaNombre = nombresDiasSemana[fechaObj.getDay()];
        const mesNombre = nombresMeses[fechaObj.getMonth()].toLowerCase();
        state.fechaTexto = `${diaNombre} ${fechaObj.getDate()} de ${mesNombre} de ${fechaObj.getFullYear()}`;

        if (fechaSeleccionadaTexto) {
            fechaSeleccionadaTexto.textContent = state.fechaTexto;
        }

        if (pillDetalleHora && state.peluquera && state.servicio) {
            pillDetalleHora.textContent = `${state.peluquera.nombre} • ${state.servicio.nombre}`;
        }

        // Cargar horarios y marcar ocupados
        await cargarHorariosParaFecha(fechaIso);

        irAlPaso(4);
    }

    // =========================================================================
    // ETAPA 4: SELECCIÓN DE HORARIOS (08:00 A 21:30 CADA 30 MIN)
    // =========================================================================
    async function cargarHorariosParaFecha(fechaIso) {
        if (!gridHorarios) return;
        gridHorarios.innerHTML = '<p style="grid-column: 1/-1; text-align:center; font-size:0.8rem; color:var(--color-text-muted);">Cargando disponibilidad...</p>';

        let horariosOcupados = [];
        try {
            const resp = await fetch(`/api/turnos/ocupados?peluquera_id=${state.peluquera.id}&fecha=${fechaIso}`);
            if (resp.ok) {
                const data = await resp.json();
                horariosOcupados = data.ocupados || data.horarios_ocupados || [];
            }
        } catch (e) {
            console.error('Error al consultar horarios ocupados:', e);
        }

        gridHorarios.innerHTML = '';

        const ahora = new Date();
        const fechaHoyLocal = [
            ahora.getFullYear(),
            String(ahora.getMonth() + 1).padStart(2, '0'),
            String(ahora.getDate()).padStart(2, '0')
        ].join('-');

        horarios.forEach(horaStr => {
            const btnHora = document.createElement('button');
            btnHora.type = 'button';
            btnHora.className = 'time-slot-btn';
            btnHora.textContent = horaStr;

            const estaOcupado = horariosOcupados.includes(horaStr);
            const [hora, minutos] = horaStr.split(':').map(Number);
            const horarioYaPaso = fechaIso === fechaHoyLocal
                && (hora * 60 + minutos) <= (ahora.getHours() * 60 + ahora.getMinutes());

            if (estaOcupado || horarioYaPaso) {
                btnHora.classList.add('is-occupied');
                btnHora.disabled = true;
                btnHora.title = horarioYaPaso
                    ? 'Horario no disponible porque ya pasó'
                    : 'Horario reservado por otro cliente';
            } else {
                btnHora.addEventListener('click', () => {
                    document.querySelectorAll('.time-slot-btn').forEach(b => b.classList.remove('is-selected'));
                    btnHora.classList.add('is-selected');
                    state.hora = horaStr;
                    prepararConfirmacion();
                });
            }

            gridHorarios.appendChild(btnHora);
        });
    }

    // =========================================================================
    // ETAPA 5: CONFIRMACIÓN FINAL Y PERSISTENCIA SQLITE
    // =========================================================================
    function prepararConfirmacion() {
        if (!state.peluquera || !state.servicio || !state.fecha || !state.hora) return;

        resumenPeluquera.textContent = state.peluquera.nombre;
        resumenServicio.textContent = state.servicio.nombre;
        resumenPrecio.textContent = state.servicio.precio_formateado;
        resumenDia.textContent = state.fechaTexto;
        resumenHorario.textContent = `${state.hora} hs`;

        irAlPaso(5);
    }

    const patronTelefonoArgentina = /^\d{10,11}$/;

    function validarTelefonoCliente(inputTelefono) {
        const telefono = inputTelefono ? inputTelefono.value.trim() : '';
        if (!telefono) return 'Por favor ingresá tu número de teléfono para confirmar el turno.';
        if (!/^\d+$/.test(telefono)) return 'El teléfono solo puede contener números, sin letras ni símbolos.';
        if (!patronTelefonoArgentina.test(telefono)) return 'El teléfono debe tener entre 10 y 11 dígitos.';
        return '';
    }

    const inputTelefonoCliente = document.getElementById('inputTelefonoCliente');
    if (inputTelefonoCliente) {
        inputTelefonoCliente.addEventListener('input', function() {
            const telefonoLimpio = this.value.replace(/\D/g, '');
            if (this.value !== telefonoLimpio) {
                this.value = telefonoLimpio;
                this.setCustomValidity('El teléfono solo puede contener números, sin letras ni símbolos.');
                this.reportValidity();
                return;
            }
            this.setCustomValidity('');
        });
    }

    if (btnConfirmarTurnoFinal) {
        btnConfirmarTurnoFinal.addEventListener('click', async () => {
            // Validar nombre y teléfono obligatorios
            const inputNombre = document.getElementById('inputNombreCliente');
            const inputTelefono = document.getElementById('inputTelefonoCliente');

            const nombreCliente = (inputNombre ? inputNombre.value.trim() : '');
            const telefonoCliente = (inputTelefono ? inputTelefono.value.trim() : '');

            if (!nombreCliente) {
                if (inputNombre) {
                    inputNombre.classList.add('input-error');
                    inputNombre.focus();
                }
                alert('Por favor ingresá tu nombre y apellido para confirmar el turno.');
                return;
            }
            if (inputNombre) inputNombre.classList.remove('input-error');

            const errorTelefono = validarTelefonoCliente(inputTelefono);
            if (errorTelefono) {
                if (inputTelefono) {
                    inputTelefono.classList.add('input-error');
                    inputTelefono.focus();
                }
                alert(errorTelefono);
                return;
            }
            if (inputTelefono) inputTelefono.classList.remove('input-error');

            btnConfirmarTurnoFinal.disabled = true;
            btnConfirmarTurnoFinal.textContent = 'Confirmando reserva...';

            try {
                const payload = {
                    peluquera_id: state.peluquera.id,
                    servicio_id: state.servicio.id,
                    fecha: state.fecha,
                    hora: state.hora,
                    nombre_cliente: nombreCliente,
                    telefono: telefonoCliente
                };

                const resp = await fetch('/api/turnos/confirmar', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(payload)
                });

                // Intentar parsear como JSON; si el servidor devuelve HTML (error 500), manejar graciosamente
                let data = null;
                const contentType = resp.headers.get('content-type') || '';
                if (contentType.includes('application/json')) {
                    data = await resp.json();
                } else {
                    // El servidor devolvió HTML (probablemente un 500)
                    const textoError = await resp.text();
                    console.error('Respuesta no-JSON del servidor:', resp.status, textoError.substring(0, 300));
                    alert(`Error del servidor (${resp.status}). Verificá que el servidor Flask esté funcionando correctamente.`);
                    return;
                }

                if (resp.ok && (data.exito || data.success)) {
                    // Éxito: Mostrar pantalla de confirmación personalizada
                    confirmacionCard.classList.add('is-hidden');
                    cardExito.classList.remove('is-hidden');

                    // Título personalizado con el nombre del cliente
                    const exitoTituloEl = document.querySelector('.exito-title');
                    if (exitoTituloEl) {
                        exitoTituloEl.textContent = `¡Gracias, ${nombreCliente}!`;
                    }

                    exitoDetalles.innerHTML = `
                        <p><strong>Peluquera:</strong> ${state.peluquera.nombre}</p>
                        <p><strong>Servicio:</strong> ${state.servicio.nombre} (${state.servicio.precio_formateado})</p>
                        <p><strong>Fecha:</strong> ${state.fechaTexto}</p>
                        <p><strong>Horario:</strong> ${state.hora} hs</p>
                    `;
                } else if (resp.status === 409) {
                    alert('El horario seleccionado acaba de ser reservado. Por favor elegí otro horario disponible.');
                    await cargarHorariosParaFecha(state.fecha);
                    irAlPaso(4);
                } else {
                    alert(data.error || 'Ocurrió un error al confirmar el turno. Intentá nuevamente.');
                }
            } catch (err) {
                console.error('Error de red al confirmar turno:', err);
                alert('No se pudo establecer conexión con el servidor. Verificá que el servidor Flask esté iniciado en http://127.0.0.1:5000');
            } finally {
                btnConfirmarTurnoFinal.disabled = false;
                btnConfirmarTurnoFinal.textContent = 'Confirmar turno';
            }
        });
    }

    // Inicio en Paso 1
    irAlPaso(1);
});
