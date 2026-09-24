# TESIS_FINAL2 — Aplicación Web para Peluquería

Aplicación web desarrollada con Python y Flask para la gestión y reservas de una peluquería.

## Etapa 1: Pantalla Inicial (Home / Landing)

En esta primera etapa se desarrolló la pantalla inicial de una sola vista, minimalista y elegante, con prioridad en la experiencia en dispositivos móviles y adaptación a escritorio.

### Estructura del Proyecto

```text
TESIS_FINAL2/
├── app.py                      # Servidor Flask principal y configuración
├── requirements.txt            # Dependencias del proyecto
├── .gitignore                  # Configuración de exclusiones para Git
├── documentacion/
│   └── pantalla_inicial.md     # Documentación técnica detallada de la etapa
├── static/
│   ├── css/
│   │   └── style.css           # Estilos de diseño, paleta beige/rojo y responsive
│   ├── js/
│   │   └── main.js             # Lógica preliminar del botón de reservas
│   └── img/
│       └── logo_tesis.png      # Logo original de la peluquería
└── templates/
    ├── base.html               # Estructura base HTML5 y tipografías
    └── index.html              # Plantilla Jinja de la pantalla de inicio
```

### Instrucciones de Ejecución

1. Activar el entorno virtual existente:
   - En Windows (PowerShell):
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - En Windows (CMD):
     ```cmd
     .\venv\Scripts\activate.bat
     ```

2. Ejecutar la aplicación:
   ```bash
   python app.py
   ```

3. Abrir en el navegador web:
   ```text
   http://127.0.0.1:5000
   ```
