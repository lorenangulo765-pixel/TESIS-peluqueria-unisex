# Documentación — Pantalla Inicial (Home / Landing)

**Proyecto:** TESIS_FINAL2  
**Fecha:** Septiembre 2026  
**Rama de desarrollo:** `feature-pantalla-inicial`

---

## 1. Objetivo de la Etapa

El objetivo principal de esta etapa consistió en construir y pulir de forma exclusiva la **pantalla inicial (Landing / Home)** de la aplicación web para la peluquería, bajo un concepto estático de **una sola vista** (100% viewport), sin desplazamiento vertical (cero scroll innecesario) y priorizando una experiencia visual cuidada en dispositivos móviles con excelente adaptación a computadoras de escritorio.

---

## 2. Archivos Creados y Modificados

| Archivo / Directorio | Estado | Descripción |
| :--- | :--- | :--- |
| `app.py` | Creado | Servidor Flask base con la ruta principal (`/`) y variables centralizadas para el nombre de la peluquería y frase lema. |
| `templates/base.html` | Creado | Plantilla HTML5 base con configuración responsiva (`viewport-fit=cover`), tipografías de Google Fonts y enlaces a estilos y scripts. |
| `templates/index.html` | Creado | Vista principal de la pantalla de inicio con la estructura semántica de una sola vista: logo, nombre, separador delicado, frase y botón de acción. |
| `static/css/style.css` | Creado | Hoja de estilos con la paleta de colores beige y rojos/terracotas/bordó, control estricto del viewport (100dvh), tipografías y adaptación responsive. |
| `static/js/main.js` | Creado | Script JavaScript ligero para interacciones y control preliminar del botón de reserva de turno. |
| `static/img/logo_tesis.png` | Incorporado | Logo original copiado sin alteraciones desde `imagenes_tesis2/logo_tesis.png`. |
| `.gitignore` | Creado | Configuración para excluir de Git el entorno virtual (`venv/`), archivos compilados de Python (`__pycache__/`) y temporales. |
| `requirements.txt` | Creado | Registro de dependencias del proyecto (`Flask==3.1.3`). |
| `documentacion/pantalla_inicial.md` | Creado | Este documento de registro de cambios técnicos y diseño. |

---

## 3. Elementos Implementados en la Pantalla

1. **Logo Oficial (`logo_tesis.png`):**
   - Se utilizó la imagen original provista en la carpeta `imagenes_tesis2` del escritorio, conservando su diseño, formas y colores originales.
   - Se integró visualmente al fondo mediante dimensiones adaptables (`clamp`) y proporciones balanceadas.

2. **Nombre de la Peluquería:**
   - Se configuró como `[NOMBRE DE LA PELUQUERÍA]`, quedando editable de manera centralizada en `app.py` y en la plantilla Jinja `index.html`.
   - Utiliza la tipografía serif elegante `Playfair Display`.

3. **Frase Lema:**
   - Se incorporó `"Tu belleza, nuestro momento."`, editable en el código y con jerarquía secundaria en tipografía `Montserrat` itálica con tono bordó suave.

4. **Botón Principal ("Reserva de turno"):**
   - Ubicado en la zona central/inferior con bordes suavemente redondeados (diseño cápsula), contraste alto con texto blanco sobre degradé terracota/bordó y sombra sutil con transición suave en hover y active.
   - Dejado preparado (`href="#reserva"`) para su posterior conexión con el Paso 1 del flujo de reservas.

5. **Diseño Visual y Paleta Cromática:**
   - Paleta armónica: Beige claro (`#F3E8D3`), Beige cálido (`#E4D1BA` / `#E8D2B8`), Rojo terracota (`#C66A4A`), Rojo apagado (`#A94F3D`), Bordó suave (`#7D302C`) y Marrón rojizo oscuro (`#4A2924`).
   - Cero scroll vertical en pantalla completa mediante alturas fijas relativas (`100dvh`).

---

## 4. Funcionalidades Pendientes para Futuras Etapas

Para respetar estrictamente el alcance delimitado para esta primera fase, las siguientes funcionalidades **NO** fueron desarrolladas todavía y quedan programadas para las próximas etapas:

- Selección y catálogo de peluqueros/as.
- Listado de servicios y definición de precios.
- Calendario interactivo y selección de fechas y horarios disponibles.
- Formulario de datos del cliente para la reserva.
- Lógica de reservas y confirmación de turnos.
- Base de datos (SQLite / tablas de peluqueras, servicios y turnos).
- Autenticación, usuarios y panel de administración.
