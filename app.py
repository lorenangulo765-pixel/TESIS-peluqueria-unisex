"""
Aplicación Web para Peluquería
Proyecto: TESIS_FINAL2
Etapa: Pantalla Inicial (Home / Landing)
"""

from flask import Flask, render_template

app = Flask(__name__, static_folder="static", template_folder="templates")

# ==============================================================================
# CONFIGURACIÓN GENERAL DE LA PELUQUERÍA
# Modificar aquí el nombre del salón y la frase lema de forma centralizada.
# ==============================================================================
NOMBRE_PELUQUERIA = "[NOMBRE DE LA PELUQUERÍA]"
FRASE_PRINCIPAL = "Tu belleza, nuestro momento."


@app.route("/")
def index():
    """
    Ruta principal que renderiza la pantalla de inicio estática de una sola vista.
    En futuras etapas, el botón 'Reserva de turno' conectará con el flujo de reservas (Paso 1).
    """
    return render_template(
        "index.html",
        nombre_peluqueria=NOMBRE_PELUQUERIA,
        frase=FRASE_PRINCIPAL,
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
