"""
Aplicación Web para Peluquería
Proyecto: TESIS_FINAL2
Sistema integral de turnos para clientes y panel administrativo
"""

import os
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from functools import wraps
from pathlib import Path
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "peluqueria_unisex_tesis_secret_key_2026"

RUTA_BASE = Path(__file__).resolve().parent
RUTA_DB = RUTA_BASE / "peluqueria.db"
RUTA_IMG_STATIC = RUTA_BASE / "static" / "img"
RUTA_DESKTOP_IMG = Path.home() / "OneDrive" / "Desktop" / "imagenes_tesis2"
if not RUTA_DESKTOP_IMG.exists():
    RUTA_DESKTOP_IMG = Path.home() / "Desktop" / "imagenes_tesis2"

# ==============================================================================
# 1. CONFIGURACIÓN GENERAL Y CREDENCIALES
# ==============================================================================
NOMBRE_PELUQUERIA = "La Peluquería Unisex"
FRASE_PRINCIPAL = "Tu belleza, nuestro momento."

ADMIN_USER = "peluunisex"
ADMIN_PASS = "lapelu123"

# ==============================================================================
# 2. CATÁLOGO INICIAL DE PELUQUERAS
# Nota: Betiana Villada (ID 2) NO tiene imagen asignada por especificación estricta.
# ==============================================================================
PELUQUERAS_INICIALES = [
    {
        "id": 1,
        "nombre": "Maria Sol Rodriguez",
        "especialidad": "Especialista en tintura",
        "informacion": "Realiza todos los servicios.",
        "imagen": "peluquera1.jpeg",
    },
    {
        "id": 2,
        "nombre": "Betiana Villada",
        "especialidad": "Especialista en corte",
        "informacion": "Realiza todos los servicios.",
        "imagen": None,  # SIN IMAGEN POR REQUERIMIENTO EXPLICITO
    },
    {
        "id": 3,
        "nombre": "Lorena Angulo",
        "especialidad": "Especialista en corte con barba",
        "informacion": "Realiza todos los servicios.",
        "imagen": "peluquera3.jpeg",
    },
    {
        "id": 4,
        "nombre": "Kris Sotomayor",
        "especialidad": "Especialista en todos los servicios",
        "informacion": "Realiza todos los servicios.",
        "imagen": "peluquera4.jpg",
    },
]

# ==============================================================================
# 3. CATÁLOGO DE SERVICIOS Y PRECIOS DEFINIDOS EN PYTHON
# ==============================================================================
SERVICIOS_INICIALES = [
    {
        "id": 1,
        "codigo": "tintura",
        "nombre": "Tintura",
        "precio": 20000,
        "descripcion": "Coloración completa y asesoramiento personalizado.",
    },
    {
        "id": 2,
        "codigo": "corte",
        "nombre": "Corte",
        "precio": 12000,
        "descripcion": "Corte y peinado según tu estilo y rostro.",
    },
    {
        "id": 3,
        "codigo": "corte_con_barba",
        "nombre": "Corte con barba",
        "precio": 15000,
        "descripcion": "Corte completo y perfilado / cuidado de barba.",
    },
]

# ==============================================================================
# 4. HORARIOS Y DÍAS DISPONIBLES
# Horarios de 08:00 a 21:30 cada 30 minutos (28 intervalos).
# Días disponibles: Martes (1) a Sábado (5). Lunes (0) y Domingo (6) deshabilitados.
# ==============================================================================
HORARIOS_DISPONIBLES = [
    "08:00", "08:30", "09:00", "09:30", "10:00", "10:30",
    "11:00", "11:30", "12:00", "12:30", "13:00", "13:30",
    "14:00", "14:30", "15:00", "15:30", "16:00", "16:30",
    "17:00", "17:30", "18:00", "18:30", "19:00", "19:30",
    "20:00", "20:30", "21:00", "21:30",
]

DIAS_DISPONIBLES = {1, 2, 3, 4, 5}  # Martes=1, Miércoles=2, Jueves=3, Viernes=4, Sábado=5


# ==============================================================================
# 5. SINCRONIZACIÓN DE IMÁGENES
# ==============================================================================
def sincronizar_imagenes():
    """Copia imágenes desde Desktop/imagenes_tesis2 asegurando no usar foto para Betiana."""
    if RUTA_DESKTOP_IMG.exists():
        RUTA_IMG_STATIC.mkdir(parents=True, exist_ok=True)
        for archivo in RUTA_DESKTOP_IMG.iterdir():
            # Regla estricta: NO usar peluquera2
            if "peluquera2" in archivo.name.lower():
                continue
            if archivo.suffix.lower() in [".png", ".jpg", ".jpeg", ".webp"]:
                destino = RUTA_IMG_STATIC / archivo.name
                if not destino.exists() or destino.stat().st_mtime < archivo.stat().st_mtime:
                    try:
                        shutil.copy2(archivo, destino)
                    except Exception:
                        pass


# ==============================================================================
# 6. BASE DE DATOS SQLITE (peluqueria.db)
# ==============================================================================
@contextmanager
def obtener_conexion():
    """Abre conexión SQLite con soporte para nombres de columnas, FKs y cierre automático."""
    conexion = sqlite3.connect(RUTA_DB)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    try:
        yield conexion
        conexion.commit()
    finally:
        conexion.close()


def inicializar_base_datos():
    """Crea las tablas y precarga datos iniciales respetando la estructura."""
    with obtener_conexion() as conexion:
        # 1. Tabla de peluqueras
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS peluqueras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                especialidad TEXT NOT NULL,
                informacion TEXT NOT NULL,
                imagen TEXT,
                activa INTEGER NOT NULL DEFAULT 1
            )
            """
        )

        # Insertar peluqueras iniciales si la tabla está vacía
        conteo_p = conexion.execute("SELECT COUNT(*) FROM peluqueras").fetchone()[0]
        if conteo_p == 0:
            for p in PELUQUERAS_INICIALES:
                conexion.execute(
                    """
                    INSERT INTO peluqueras (id, nombre, especialidad, informacion, imagen, activa)
                    VALUES (?, ?, ?, ?, ?, 1)
                    """,
                    (p["id"], p["nombre"], p["especialidad"], p["informacion"], p["imagen"]),
                )
        else:
            # Asegurar que Betiana Villada nunca tenga imagen asignada
            conexion.execute("UPDATE peluqueras SET imagen = NULL WHERE nombre LIKE '%Betiana%'")

        # 2. Tabla de servicios
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS servicios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                precio INTEGER NOT NULL,
                descripcion TEXT NOT NULL
            )
            """
        )

        for s in SERVICIOS_INICIALES:
            conexion.execute(
                """
                INSERT OR REPLACE INTO servicios (id, codigo, nombre, precio, descripcion)
                VALUES (?, ?, ?, ?, ?)
                """,
                (s["id"], s["codigo"], s["nombre"], s["precio"], s["descripcion"]),
            )

        # 3. Tabla de turnos con restricción de unicidad para evitar doble reserva
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS turnos (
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
            )
            """
        )

        # 4. Turno semilla para demostración de disponibilidad per-peluquera
        # Se programa para el próximo martes a las 10:00 hs con Sol Rodriguez
        hoy = date.today()
        dias_hasta_martes = (1 - hoy.weekday()) % 7
        if dias_hasta_martes == 0:
            dias_hasta_martes = 7
        proximo_martes = (hoy + timedelta(days=dias_hasta_martes)).strftime("%Y-%m-%d")

        try:
            conexion.execute(
                """
                INSERT OR IGNORE INTO turnos (peluquera_id, servicio_id, precio, fecha, hora, nombre_cliente)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (1, 1, 20000, proximo_martes, "10:00", "Turno de Demostración"),
            )
        except Exception:
            pass


sincronizar_imagenes()
inicializar_base_datos()


# ==============================================================================
# 7. FILTROS Y UTILIDADES JINJA2
# ==============================================================================
@app.template_filter("pesos")
def formatear_pesos(precio):
    """Muestra un valor entero con formato de moneda argentino ($XX.XXX)."""
    try:
        return f"${int(precio):,}".replace(",", ".")
    except (ValueError, TypeError):
        return f"${precio}"


def login_requerido(f):
    """Decorador para proteger las rutas del panel administrativo."""
    @wraps(f)
    def decorada(*args, **kwargs):
        if not session.get("admin_autenticado"):
            flash("Debés iniciar sesión para acceder al panel de administración.", "error")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorada


# ==============================================================================
# 8. RUTAS PÚBLICAS Y FLUJO DE RESERVAS
# ==============================================================================
@app.route("/")
def index():
    """Pantalla inicial estática de una sola vista."""
    return render_template(
        "index.html",
        nombre_peluqueria=NOMBRE_PELUQUERIA,
        frase=FRASE_PRINCIPAL,
    )


@app.route("/turnos")
def turnos():
    """Pantalla completa del flujo de reservas con las 5 etapas en una sola vista."""
    sincronizar_imagenes()
    with obtener_conexion() as conexion:
        peluqueras = [
            dict(fila)
            for fila in conexion.execute(
                "SELECT id, nombre, especialidad, informacion, imagen FROM peluqueras WHERE activa = 1 ORDER BY id"
            ).fetchall()
        ]
        servicios = [
            dict(fila)
            for fila in conexion.execute(
                "SELECT id, codigo, nombre, precio, descripcion FROM servicios ORDER BY id"
            ).fetchall()
        ]

    # Formatear precios para Jinja
    for s in servicios:
        s["precio_formateado"] = formatear_pesos(s["precio"])

    return render_template(
        "turnos.html",
        nombre_peluqueria=NOMBRE_PELUQUERIA,
        peluqueras=peluqueras,
        servicios=servicios,
        horarios=HORARIOS_DISPONIBLES,
    )


@app.route("/api/turnos/ocupados")
def turnos_ocupados():
    """Retorna los horarios ocupados para una peluquera y fecha específicas."""
    peluquera_id = request.args.get("peluquera_id", type=int)
    fecha = request.args.get("fecha", "").strip()

    if not peluquera_id or not fecha:
        return jsonify({"error": "Peluquera y fecha requeridas"}), 400

    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT hora FROM turnos WHERE peluquera_id = ? AND fecha = ?",
            (peluquera_id, fecha),
        ).fetchall()

    ocupados = [fila["hora"] for fila in filas]
    return jsonify({
        "peluquera_id": peluquera_id,
        "fecha": fecha,
        "horarios_ocupados": ocupados,
        "ocupados": ocupados,
    })


@app.route("/api/turnos/confirmar", methods=["POST"])
def confirmar_turno_cliente():
    """Registra y confirma el turno seleccionado en la base de datos."""
    datos = request.get_json(silent=True) or {}
    peluquera_id = datos.get("peluquera_id")
    servicio_id = datos.get("servicio_id")
    fecha_str = datos.get("fecha")
    hora = datos.get("hora")

    if not all([peluquera_id, servicio_id, fecha_str, hora]):
        return jsonify({"error": "Faltan datos del turno."}), 400

    try:
        peluquera_id = int(peluquera_id)
        servicio_id = int(servicio_id)
        fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Datos de fecha o IDs inválidos."}), 400

    # Validar día disponible (Martes a Sábado) y fecha no pasada
    if fecha_obj < date.today():
        return jsonify({"error": "No se pueden reservar fechas pasadas."}), 400

    if fecha_obj.weekday() not in DIAS_DISPONIBLES:
        return jsonify({"error": "Atención disponible únicamente de martes a sábado."}), 400

    if hora not in HORARIOS_DISPONIBLES:
        return jsonify({"error": "Horario inválido."}), 400

    with obtener_conexion() as conexion:
        # Obtener información de peluquera y servicio
        peluquera = conexion.execute("SELECT * FROM peluqueras WHERE id = ?", (peluquera_id,)).fetchone()
        servicio = conexion.execute("SELECT * FROM servicios WHERE id = ?", (servicio_id,)).fetchone()

        if not peluquera or not servicio:
            return jsonify({"error": "Peluquera o servicio no encontrado."}), 404

        try:
            cursor = conexion.execute(
                """
                INSERT INTO turnos (peluquera_id, servicio_id, precio, fecha, hora, nombre_cliente)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (peluquera_id, servicio_id, servicio["precio"], fecha_str, hora, "Cliente"),
            )
            turno_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            return jsonify({
                "error": f"El horario {hora} hs ya fue reservado para {peluquera['nombre']} el {fecha_str}."
            }), 409

    return jsonify({
        "success": True,
        "exito": True,
        "turno_id": turno_id,
        "mensaje": f"¡Turno confirmado para {peluquera['nombre']} el {fecha_str} a las {hora} hs!",
        "resumen": {
            "peluquera": peluquera["nombre"],
            "servicio": servicio["nombre"],
            "precio": formatear_pesos(servicio["precio"]),
            "fecha": fecha_str,
            "hora": hora,
        },
    })


# ==============================================================================
# 9. ACCESO Y PANEL ADMINISTRATIVO
# ==============================================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Pantalla de inicio de sesión para el administrador."""
    if session.get("admin_autenticado"):
        return redirect(url_for("admin_panel"))

    error = None
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "").strip()

        if usuario == ADMIN_USER and password == ADMIN_PASS:
            session["admin_autenticado"] = True
            session["admin_usuario"] = usuario
            return redirect(url_for("admin_panel"))
        else:
            error = "Credenciales incorrectas. Verificá tu usuario y contraseña."

    return render_template(
        "admin_login.html",
        nombre_peluqueria=NOMBRE_PELUQUERIA,
        error=error,
    )


@app.route("/admin/logout")
def admin_logout():
    """Cierra la sesión del administrador."""
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("admin_login"))


@app.route("/admin")
@login_requerido
def admin_panel():
    """Panel de administración con turnos, filtros dinámicos y métricas."""
    filtro_peluquera = request.args.get("peluquera_id", "")
    filtro_fecha = request.args.get("fecha", "").strip()

    with obtener_conexion() as conexion:
        peluqueras = [
            dict(f) for f in conexion.execute("SELECT * FROM peluqueras ORDER BY id").fetchall()
        ]
        servicios = [
            dict(f) for f in conexion.execute("SELECT * FROM servicios ORDER BY id").fetchall()
        ]

        # Consulta base de turnos
        query = """
            SELECT t.id, t.peluquera_id, t.servicio_id, t.precio, t.fecha, t.hora,
                   t.nombre_cliente, t.telefono, t.creado_en,
                   p.nombre AS peluquera_nombre, s.nombre AS servicio_nombre
            FROM turnos t
            JOIN peluqueras p ON p.id = t.peluquera_id
            JOIN servicios s ON s.id = t.servicio_id
            WHERE 1=1
        """
        params = []

        if filtro_peluquera and filtro_peluquera != "todas":
            query += " AND t.peluquera_id = ?"
            params.append(int(filtro_peluquera))

        if filtro_fecha:
            query += " AND t.fecha = ?"
            params.append(filtro_fecha)

        query += " ORDER BY t.fecha ASC, t.hora ASC"
        filas_turnos = conexion.execute(query, params).fetchall()
        turnos = [dict(f) for f in filas_turnos]

        # Totales generales y filtrados
        total_general = conexion.execute("SELECT COALESCE(SUM(precio), 0) FROM turnos").fetchone()[0]
        conteo_general = conexion.execute("SELECT COUNT(*) FROM turnos").fetchone()[0]

        total_filtrado = sum(t["precio"] for t in turnos)
        conteo_filtrado = len(turnos)

        # Totales por cada peluquera para botones de filtro
        totales_por_peluquera = {}
        for p in peluqueras:
            tot = conexion.execute(
                "SELECT COALESCE(SUM(precio), 0) FROM turnos WHERE peluquera_id = ?",
                (p["id"],),
            ).fetchone()[0]
            totales_por_peluquera[p["id"]] = tot

    return render_template(
        "admin_panel.html",
        nombre_peluqueria=NOMBRE_PELUQUERIA,
        turnos=turnos,
        peluqueras=peluqueras,
        servicios=servicios,
        horarios=HORARIOS_DISPONIBLES,
        total_general=total_general,
        conteo_general=conteo_general,
        total_filtrado=total_filtrado,
        conteo_filtrado=conteo_filtrado,
        totales_por_peluquera=totales_por_peluquera,
        filtro_peluquera=filtro_peluquera or "todas",
        filtro_fecha=filtro_fecha,
    )


@app.route("/admin/turnos/editar", methods=["POST"])
@login_requerido
def admin_editar_turno():
    """Permite al administrador modificar servicio, fecha, horario o peluquera de un turno."""
    turno_id = request.form.get("turno_id", type=int)
    peluquera_id = request.form.get("peluquera_id", type=int)
    servicio_id = request.form.get("servicio_id", type=int)
    fecha = request.form.get("fecha", "").strip()
    hora = request.form.get("hora", "").strip()

    if not all([turno_id, peluquera_id, servicio_id, fecha, hora]):
        flash("Todos los campos son obligatorios para editar el turno.", "error")
        return redirect(url_for("admin_panel"))

    with obtener_conexion() as conexion:
        # Verificar precio del nuevo servicio
        servicio = conexion.execute("SELECT precio FROM servicios WHERE id = ?", (servicio_id,)).fetchone()
        if not servicio:
            flash("El servicio seleccionado no existe.", "error")
            return redirect(url_for("admin_panel"))

        # Validar si ya existe otro turno para esa peluquera en esa fecha y hora
        existente = conexion.execute(
            "SELECT id FROM turnos WHERE peluquera_id = ? AND fecha = ? AND hora = ? AND id != ?",
            (peluquera_id, fecha, hora, turno_id),
        ).fetchone()

        if existente:
            flash(f"Conflicto: Ya existe un turno programado a las {hora} hs para esa profesional.", "error")
            return redirect(url_for("admin_panel"))

        conexion.execute(
            """
            UPDATE turnos
            SET peluquera_id = ?, servicio_id = ?, precio = ?, fecha = ?, hora = ?
            WHERE id = ?
            """,
            (peluquera_id, servicio_id, servicio["precio"], fecha, hora, turno_id),
        )

    flash("Turno actualizado exitosamente.", "success")
    return redirect(url_for("admin_panel"))


@app.route("/admin/turnos/eliminar", methods=["POST"])
@login_requerido
def admin_eliminar_turno():
    """Elimina un turno y libera automáticamente el horario en la base de datos."""
    turno_id = request.form.get("turno_id", type=int)
    if not turno_id:
        flash("ID de turno inválido.", "error")
        return redirect(url_for("admin_panel"))

    with obtener_conexion() as conexion:
        conexion.execute("DELETE FROM turnos WHERE id = ?", (turno_id,))

    flash("El turno fue eliminado y el horario vuelve a estar disponible.", "success")
    return redirect(url_for("admin_panel"))


@app.route("/admin/peluqueras/agregar", methods=["POST"])
@login_requerido
def admin_agregar_peluquera():
    """Permite al administrador incorporar una nueva peluquera al sistema."""
    nombre = request.form.get("nombre", "").strip()
    especialidad = request.form.get("especialidad", "").strip()
    informacion = request.form.get("informacion", "").strip() or "Realiza todos los servicios."
    imagen = request.form.get("imagen", "").strip() or None

    if not nombre or not especialidad:
        flash("Nombre y especialidad son obligatorios para agregar una peluquera.", "error")
        return redirect(url_for("admin_panel"))

    with obtener_conexion() as conexion:
        conexion.execute(
            """
            INSERT INTO peluqueras (nombre, especialidad, informacion, imagen, activa)
            VALUES (?, ?, ?, ?, 1)
            """,
            (nombre, especialidad, informacion, imagen),
        )

    flash(f"Peluquera '{nombre}' agregada con éxito.", "success")
    return redirect(url_for("admin_panel"))


@app.route("/admin/peluqueras/eliminar", methods=["POST"])
@login_requerido
def admin_eliminar_peluquera():
    """Elimina una peluquera verificando si posee turnos asociados."""
    peluquera_id = request.form.get("peluquera_id", type=int)
    forzar = request.form.get("forzar", "0") == "1"

    if not peluquera_id:
        flash("ID de peluquera inválido.", "error")
        return redirect(url_for("admin_panel"))

    with obtener_conexion() as conexion:
        turnos_asociados = conexion.execute(
            "SELECT COUNT(*) FROM turnos WHERE peluquera_id = ?", (peluquera_id,)
        ).fetchone()[0]

        if turnos_asociados > 0 and not forzar:
            flash(
                f"Esta profesional tiene {turnos_asociados} turnos programados. Confirmá para proceder.",
                "warning",
            )
            return redirect(url_for("admin_panel"))

        conexion.execute("DELETE FROM peluqueras WHERE id = ?", (peluquera_id,))

    flash("Peluquera eliminada del sistema.", "success")
    return redirect(url_for("admin_panel"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
