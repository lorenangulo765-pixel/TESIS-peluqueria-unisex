# Documentación Técnica — Flujo de Reservas y Panel Administrativo

**Proyecto:** TESIS_FINAL2 — "La Peluquería Unisex"  
**Rama de desarrollo:** `feature-flujo-reservas`  
**Tecnologías:** Python 3.14 / Flask 3.1.3 / SQLite3 / Jinja2 / CSS3 Moderno (Vanilla) / JavaScript ES6+  
**Fecha:** Octubre 2026  

---

## 1. Resumen de lo Realizado

En esta etapa se implementó de forma completa, robusta y funcional:
1. **Flujo de reserva para clientes (`/turnos`)**: Asistente de 5 etapas guiadas en una experiencia estática de **una sola vista (100% viewport, `100dvh`, cero scroll)**, diseñada prioritariamente para celulares y adaptable a tablets y computadoras de escritorio.
2. **Catálogo de profesionales**: Cuadrícula 2x2 con las 4 estilistas, aplicando la regla estricta de neutralidad visual sin fotografía para Betiana Villada.
3. **Catálogo de servicios y precios**: Tintura ($20.000), Corte ($12.000) y Corte con barba ($15.000), centralizados en backend Python.
4. **Calendario interactivo inteligente**: Disponibilidad exclusiva de martes a sábado con círculo verde indicador, bloqueo de lunes, domingos y fechas pasadas.
5. **Horarios de atención**: 28 intervalos de 30 minutos (08:00 a 21:30 hs) con verificación dinámica de disponibilidad individual por peluquera.
6. **Confirmación y persistencia**: Registro en base de datos SQLite (`peluqueria.db`) con restricción de unicidad para prevención absoluta de colisiones (doble turno).
7. **Panel de control administrativo (`/admin`)**: Sistema protegido con credenciales, métricas en tiempo real, contador dinámico de dinero recaudado, filtrado por fecha y profesional, edición de turnos con detección de conflictos, eliminación con liberación de turnos y gestión de profesionales.

---

## 2. Archivos Creados y Modificados

| Archivo | Estado | Descripción técnica |
| :--- | :--- | :--- |
| `app.py` | Modificado | Rutas del cliente (`/`, `/turnos`), endpoints API (`/api/turnos/ocupados`, `/api/turnos/confirmar`), rutas administrativas (`/admin/login`, `/admin/logout`, `/admin`, `/admin/turnos/editar`, `/admin/turnos/eliminar`, `/admin/peluqueras/agregar`, `/admin/peluqueras/eliminar`), inicialización y esquemas de SQLite con context manager seguro. |
| `peluqueria.db` | Creado / Migrado | Base de datos SQLite relacional con tablas `peluqueras` (campo `imagen` nullable), `servicios` y `turnos` con clave única `(peluquera_id, fecha, hora)`. |
| `Templates/base.html` | Modificado | Shell HTML5 responsivo con Google Fonts (*Playfair Display*, *Montserrat*), meta tags de viewport e inyección de CSS/JS. |
| `Templates/index.html` | Modificado | Enlace directo del botón "Reserva de turno" hacia la ruta `/turnos`. |
| `Templates/turnos.html` | Creado | Asistente de reservas estructurado en 5 etapas con barra de progreso superior, pills de selección previa, modal de confirmación y pantalla de éxito. |
| `Templates/admin_login.html` | Creado | Vista de autenticación administrativa centrada, con validación de credenciales y mensajes de alerta. |
| `Templates/admin_panel.html` | Creado | Dashboard administrativo con métricas, contador de recaudación, filtros por profesional y por fecha, tabla de turnos con acciones modales (HTML5 `<dialog>`) y CRUD de peluqueras. |
| `Static/css/style.css` | Creado | Hoja de estilos completa con paleta beige/rojos/terracota/bordó, control estricto del viewport (`100dvh`), dimensionamiento exacto de avatares circulares (`avatar-ring`), grillas de horarios y calendario. |
| `Static/js/turnos.js` | Creado | Controlador del wizard del cliente: navegación entre etapas, renderizado del calendario, consulta asíncrona de turnos ocupados y confirmación vía `fetch`. |
| `Static/img/` | Actualizado | Incorporación de las imágenes oficiales: `logo_tesis.png`, `peluquera1.jpeg`, `peluquera3.jpeg`, `peluquera4.jpg` (y mirror `peluquera4.jpeg`). No se incluye imagen alguna de `peluquera2`. |
| `test_app.py` | Creado | Suite de pruebas unitarias automatizadas (6 tests) que verifican el 100% de los flujos críticos. |

---

## 3. Flujo de Reservas Paso a Paso

El usuario ingresa a `/turnos` y avanza a través de una máquina de estados controlada:

1. **Etapa 1 — Selección de Peluquera**:
   - Muestra las 4 profesionales en una cuadrícula compacta 2x2.
   - Al tocar una profesional, la tarjeta se resalta y transiciona suavemente a la Etapa 2.
2. **Etapa 2 — Selección de Servicio**:
   - Cabecera con pastilla (*pill*) que indica la profesional elegida.
   - Pila vertical con los 3 servicios y sus precios formateados en pesos.
   - Al tocar un servicio, pasa a la Etapa 3.
3. **Etapa 3 — Selección de Fecha**:
   - Cabecera con pastilla que resume profesional y servicio.
   - Calendario del mes actual con navegación a meses posteriores.
   - Días disponibles (martes a sábado) destacados con un punto verde de disponibilidad.
   - Al seleccionar un día hábil, se formatea la fecha en español ("Martes 13 de octubre de 2026"), se consulta la disponibilidad al backend y se avanza a la Etapa 4.
4. **Etapa 4 — Selección de Horario**:
   - Encabezado con la fecha en español y selector de 28 turnos (08:00 a 21:30 hs).
   - Los turnos ocupados se muestran deshabilitados y tachados.
   - Al tocar un turno libre, se arma el resumen y se pasa a la Etapa 5.
5. **Etapa 5 — Confirmación Final**:
   - Tarjeta de resumen con: Peluquera, Servicio, Precio destacado, Día y Horario.
   - Botón *"Confirmar turno"* envía la solicitud a `/api/turnos/confirmar`.
   - Si la reserva es exitosa, se oculta la tarjeta y se muestra la pantalla de confirmación exitosa con botón para volver al inicio.
   - Botón *"Modificar datos"* permite regresar a corregir la elección.
   - Botón superior *"Volver"* permite retroceder paso a paso (5→4→3→2→1→Inicio).

---

## 4. Panel Administrativo de Gestión (`/admin`)

- **Autenticación protegida**:
  - Requiere inicio de sesión en `/admin/login` con credenciales:
    - **Usuario:** `peluunisex`
    - **Contraseña:** `lapelu123`
  - Decorador `@login_requerido` en Flask asegura que cualquier intento no autorizado sea redirigido con un mensaje de alerta.
- **Métricas y Contador de Dinero Dinámico**:
  - Tarjeta de **Recaudación Total** (suma de todos los turnos confirmados) y conteo general de citas.
  - Tarjeta de **Recaudación Filtrada** (se recalcula automáticamente al aplicar filtros).
  - Al editar el servicio de un turno (por ejemplo, cambiarlo a un servicio de mayor valor) o eliminarlo, el total se actualiza instantáneamente en la base de datos y en la interfaz.
- **Filtros Dinámicos**:
  - Filtro por peluquera: Pestañas interactivas `[Todas]`, `[Maria Sol Rodriguez]`, `[Betiana Villada]`, etc., cada una con su total individual recaudado entre paréntesis.
  - Filtro por fecha: Selector de día específico.
- **Acciones sobre Turnos**:
  - **Editar**: Modal para modificar fecha, hora, peluquera y servicio, con validación de colisiones para evitar superposiciones con citas existentes.
  - **Eliminar**: Botón con confirmación que borra el registro de SQLite y **libera inmediatamente el horario** para nuevos clientes.
- **Gestión de Peluqueras**:
  - Incorporar nueva profesional (nombre, especialidad, información).
  - Eliminar profesional verificando si posee turnos asignados.

---

## 5. Regla Visual Estricta: Betiana Villada (Peluquera 2)

Por especificación del proyecto, **Betiana Villada NO posee fotografía**:
- En la base de datos, su registro tiene `imagen = NULL`.
- En el directorio de imágenes, **no existe ningún archivo `peluquera2`**.
- En la plantilla `turnos.html`, se evalúa condicionalmente:
  ```jinja2
  {% if p.imagen %}
      <img src="..." class="peluquera-img">
  {% else %}
      <div class="avatar-placeholder-empty">
          <span class="avatar-symbol">✦</span>
      </div>
  {% endif %}
  ```
- En CSS, la clase `.avatar-ring--empty` renderiza un contenedor circular con borde delicado guionado (`dashed`), fondo beige suave y un isotipo estético en terracota (`✦`), logrando una apariencia armónica que no parece un error de carga ni desentona con el resto.

---

## 6. Regla de Pantallas Estáticas (100% Viewport / Cero Scroll)

- **Solución al problema anterior de imágenes gigantes**:
  - Las imágenes originales poseen resoluciones de más de 800 píxeles. Sin reglas CSS específicas en la versión previa, desbordaban la pantalla.
  - Se configuró la clase contenedora `.avatar-ring` con `width: clamp(56px, 12vw, 76px); height: clamp(56px, 12vw, 76px); border-radius: 50%; overflow: hidden;` y la imagen `.peluquera-img` con `width: 100%; height: 100%; object-fit: cover;`.
- **Adaptabilidad 100dvh**:
  - Tanto la pantalla inicial (`.landing-viewport`) como el asistente (`.turnos-wrapper`, `.turnos-container`) utilizan `height: 100dvh; max-height: 100dvh; overflow: hidden;` con técnicas de flexbox y espaciados dinámicos mediante `clamp()`.
  - El contenido cabe completamente en pantalla en dispositivos móviles y de escritorio sin necesidad de scroll vertical.
  - Las secciones inactivas utilizan `.is-hidden { display: none !important; }`, garantizando que únicamente se renderice el paso activo.

---

## 7. Catálogo de Servicios y Precios en Python

Los servicios están modelados y centralizados en `app.py`:

```python
SERVICIOS_INICIALES = [
    {
        "id": 1,
        "codigo": "tintura",
        "nombre": "Tintura",
        "precio": 20000,  # $20.000
        "descripcion": "Coloración completa y asesoramiento personalizado.",
    },
    {
        "id": 2,
        "codigo": "corte",
        "nombre": "Corte",
        "precio": 12000,  # $12.000
        "descripcion": "Corte y peinado según tu estilo y rostro.",
    },
    {
        "id": 3,
        "codigo": "corte_con_barba",
        "nombre": "Corte con barba",
        "precio": 15000,  # $15.000
        "descripcion": "Corte completo y perfilado / cuidado de barba.",
    },
]
```

Filtro Jinja2 personalizado `@app.template_filter("pesos")` asegura el formato de moneda argentino (`$20.000`, `$12.000`, `$15.000`).

---

## 8. Calendario Interactivo y Regla Martes a Sábado

- **Días de atención**:
  - **Habilitados**: Martes a Sábado (5 días semanales).
  - **Deshabilitados**: Lunes y Domingos (no laborables), además de todas las fechas pasadas.
- **Indicador visual**:
  - Cada día disponible contiene un círculo verde esmeralda (`.day-status-dot.available` con color `#2E7D32`), conforme a lo solicitado.
  - Al hacer clic, el día se resalta con el bordó distintivo de la marca (`#7D302C`).

---

## 9. Horarios de Atención y Formato de Fecha

- **Rango horario**: 28 intervalos de media hora desde las **08:00 hs hasta las 21:30 hs**:
  `08:00`, `08:30`, `09:00`, `09:30`, `10:00`, `10:30`, `11:00`, `11:30`, `12:00`, `12:30`, `13:00`, `13:30`, `14:00`, `14:30`, `15:00`, `15:30`, `16:00`, `16:30`, `17:00`, `17:30`, `18:00`, `18:30`, `19:00`, `19:30`, `20:00`, `20:30`, `21:00`, `21:30`.
- **Formato de fecha en la cabecera**:
  - Al ingresar a la Etapa 4, el título principal presenta la fecha en español:  
    *Ejemplo:* **"Martes 13 de octubre de 2026"**.
- **Disponibilidad por profesional**:
  - Los horarios ocupados son específicos de la peluquera elegida. Si María Sol tiene ocupadas las 10:00 hs, Betiana, Lorena o Kris pueden seguir teniendo disponible ese mismo horario.

---

## 10. Persistencia SQLite y Prevención de Doble Reserva

- **Restricción de unicidad a nivel base de datos**:
  ```sql
  CREATE TABLE turnos (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      peluquera_id INTEGER NOT NULL,
      servicio_id INTEGER NOT NULL,
      precio INTEGER NOT NULL,
      fecha TEXT NOT NULL,
      hora TEXT NOT NULL,
      nombre_cliente TEXT DEFAULT 'Cliente',
      telefono TEXT DEFAULT '',
      creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(peluquera_id, fecha, hora),
      FOREIGN KEY(peluquera_id) REFERENCES peluqueras(id) ON DELETE CASCADE,
      FOREIGN KEY(servicio_id) REFERENCES servicios(id) ON DELETE CASCADE
  );
  ```
- **Manejo de concurrencia y conflicto**:
  - Si dos clientes intentan reservar simultáneamente el mismo horario con la misma peluquera, SQLite lanza un `sqlite3.IntegrityError`.
  - El backend captura la excepción y retorna un código HTTP `409 Conflict` con un mensaje claro.
  - El frontend alerta al usuario y refresca los horarios disponibles automáticamente.

---

## 11. Ejecución Local y Acceso a la Administración

### Requisitos
- Python 3.10 o superior (el entorno virtual ya cuenta con Python 3.14).
- Flask instalado (`pip install -r requirements.txt`).

### Iniciar el servidor
Desde la terminal en la raíz del proyecto (`C:\Users\loren\OneDrive\Desktop\TESIS_FINAL2`):

```powershell
# Activar entorno virtual
.\venv\Scripts\activate

# Ejecutar el servidor
python app.py
```

El servidor estará escuchando en `http://127.0.0.1:5000/`.

### Rutas principales
- **Inicio / Landing:** `http://127.0.0.1:5000/`
- **Flujo de Reservas del Cliente:** `http://127.0.0.1:5000/turnos`
- **Ingreso a Administración:** `http://127.0.0.1:5000/admin/login`
  - **Usuario:** `peluunisex`
  - **Contraseña:** `lapelu123`
- **Panel Administrativo:** `http://127.0.0.1:5000/admin`

### Ejecución de Pruebas Automatizadas
Para verificar el funcionamiento integral en cualquier momento:

```powershell
.\venv\Scripts\python.exe test_app.py
```
Resultado esperado: **`Ran 6 tests in ~1s — OK`**.
