"""
Punto de entrada WSGI para servidores de producción (Gunicorn, PythonAnywhere, Render, etc.)
Uso: gunicorn wsgi:app
"""
from app import app

if __name__ == "__main__":
    app.run()
