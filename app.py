from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from controllers.videollamada_controller import videollamada_bp 
import os
import sys
from flask_cors import CORS
from config import Config
from controllers.social_controller import social_controller
from controllers.oportunidades_controller import oportunidades_controller
from controllers.ventas_controller import ventas_controller


# ================= CREAR APP PRIMERO =================

app = Flask(__name__, template_folder="views/templates")
app.secret_key = 'tu_clave_secreta_aqui_cambiala_en_produccion'

# Configuración
app.config.from_object(Config)
CORS(app)

# ================= CONFIGURACIÓN BASE =================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

# ================= IMPORTAR MODELOS Y  BLUEPRINTS =================

from models.alumno_model import registrar_alumno, buscar_alumno_por_matricula, buscar_laboratorista
from models.herramienta_model import obtener_herramientas, agregar_herramienta, editar_herramienta, eliminar_herramienta, obtener_herramientas_disponibles
from models.solicitud_model import (
    crear_solicitud, 
    obtener_solicitudes_alumno,
    obtener_solicitudes_pendientes,
    obtener_solicitudes_aprobadas,
    validar_solicitud,
    obtener_detalle_solicitud,
    contar_solicitudes_por_estado,
    marcar_como_entregada,
    marcar_como_devuelta
)
from models.prestamo_model import crear_prestamos_desde_solicitud, obtener_prestamos_activos, devolver_prestamo, obtener_prestamos_devueltos, obtener_historial_movimientos
from models.dano_model import registrar_dano, obtener_danos_alumno, obtener_todos_danos, marcar_dano_pagado

from controllers.mapa_controller import mapa_bp
from controllers.videos_controller import videos_bp
from controllers.pagos_controller import pagos_bp
from controllers.herramientas_controller import herramientas_bp 
from services.youtube_service import YouTubeService

app.register_blueprint(videos_bp)
app.register_blueprint(mapa_bp)
app.register_blueprint(pagos_bp)
app.register_blueprint(herramientas_bp)
app.register_blueprint(social_controller)
app.register_blueprint(oportunidades_controller)
app.register_blueprint(ventas_controller)
# Videollamada
app.register_blueprint(videollamada_bp)


# ================= RUTAS GENERALES =================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return redirect(url_for('index'))

    usuario    = request.form.get('usuario', '').strip()
    contrasena = request.form.get('contrasena', '').strip()

    if not usuario or not contrasena:
        flash('Por favor completa todos los campos.', 'danger')
        return redirect(url_for('index'))

    lab = buscar_laboratorista(usuario)
    if lab and check_password_hash(lab['contrasena_hash'], contrasena):
        session['usuario'] = lab['usuario']
        session['nombre']  = lab['nombre_completo']
        session['rol']     = 'laboratorista'
        return redirect(url_for('dashboard_laboratorista'))

    alumno = buscar_alumno_por_matricula(usuario)
    if alumno and check_password_hash(alumno['contrasena_hash'], contrasena):
        session['usuario'] = alumno['matricula']
        session['nombre']  = alumno['nombre_completo']
        session['rol']     = 'alumno'
        return redirect(url_for('dashboard_alumno'))

    flash('Usuario o contraseña incorrectos.', 'danger')
    return redirect(url_for('index'))

# ================= DASHBOARD ALUMNO =================

@app.route("/dashboard-alumno")
def dashboard_alumno():
    if 'usuario' not in session or session.get('rol') != 'alumno':
        return redirect(url_for('index'))

    mis_solicitudes = obtener_solicitudes_alumno(session['usuario'])

    return render_template(
        "dashboard_alumno.html",
        usuario=session['nombre'],
        solicitudes=mis_solicitudes
    )

# ================= SOLICITAR HERRAMIENTA =================
@app.route("/solicitar-herramienta", methods=['GET', 'POST'])
def solicitar_herramienta():
    if 'usuario' not in session or session.get('rol') != 'alumno':
        return redirect(url_for('index'))

    if request.method == 'POST':
        import json

        herramientas_json = request.form.get('herramientas_json')
        grupo = request.form.get('grupo')
        fecha_solicitud = request.form.get('fecha_solicitud')

        if not herramientas_json or not grupo or not fecha_solicitud:
            flash('Por favor complete todos los campos', 'error')
            return redirect(url_for('solicitar_herramienta'))

        try:
            herramientas = json.loads(herramientas_json)
        except:
            flash('Error al procesar las herramientas', 'error')
            return redirect(url_for('solicitar_herramienta'))

        # Crear solicitud en MySQL
        resultado = crear_solicitud(
            alumno_matricula=session['usuario'],
            grupo=grupo,
            fecha_solicitud=datetime.now(),
            herramientas=herramientas
        )

        if resultado['ok']:
            flash(f'Solicitud #{resultado["id_solicitud"]} creada exitosamente', 'success')
            return redirect(url_for('dashboard_alumno'))
        else:
            flash(f'Error al crear solicitud: {resultado["error"]}', 'error')
            return redirect(url_for('solicitar_herramienta'))

    herramientas_disponibles = obtener_herramientas_disponibles()
    return render_template("solicitar_herramienta.html", herramientas=herramientas_disponibles)

# ================= DASHBOARD LABORATORISTA =================

@app.route("/dashboard-laboratorista")
def dashboard_laboratorista():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))

    # Obtener estadísticas desde MySQL
    conteo = contar_solicitudes_por_estado()
    total_herramientas = len(obtener_herramientas())

    return render_template(
        "dashboard_laboratorista.html",
        usuario=session['nombre'],
        solicitudes_pendientes=conteo.get('Pendiente', 0),
        prestamos_activos=conteo.get('Entregada', 0),
        total_herramientas=total_herramientas
    )

# ================= OTRAS VISTAS =================

@app.route("/validar-solicitudes")
def validar_solicitudes():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    solicitudes = obtener_solicitudes_pendientes()
    aprobadas   = obtener_solicitudes_aprobadas()
    return render_template("validar_solicitudes.html",
                           solicitudes=solicitudes,
                           aprobadas=aprobadas)

@app.route("/api/validar-solicitud", methods=['POST'])
def api_validar_solicitud():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return jsonify({"ok": False, "error": "No autorizado"}), 401
    
    id_solicitud = request.form.get('id_solicitud')
    accion = request.form.get('accion')  # 'aprobar' o 'rechazar'
    comentarios = request.form.get('comentarios', '')
    
    estado = 'Aprobada' if accion == 'aprobar' else 'Rechazada'
    
    resultado = validar_solicitud(
        id_solicitud=id_solicitud,
        estado=estado,
        laboratorista_usuario=session['usuario'],
        comentarios=comentarios
    )
    
    return jsonify(resultado)

# ================= PRÉSTAMOS ACTIVOS =================

@app.route("/prestamos-activos")
def prestamos_activos():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    prestamos = obtener_prestamos_activos()
    return render_template("prestamos_activos.html", prestamos=prestamos)

@app.route("/api/devolver-prestamo", methods=['POST'])
def api_devolver_prestamo():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    id_prestamo = request.form.get('id_prestamo')
    resultado = devolver_prestamo(id_prestamo)
    flash('Devolución registrada correctamente' if resultado['ok'] else f'Error: {resultado["error"]}')
    return redirect(url_for('prestamos_activos'))

@app.route("/api/registrar-dano", methods=['POST'])
def api_registrar_dano():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    id_prestamo      = request.form.get('id_prestamo')
    alumno_matricula = request.form.get('alumno_matricula')
    descripcion      = request.form.get('descripcion')
    costo            = request.form.get('costo')
    resultado = registrar_dano(id_prestamo, alumno_matricula, descripcion, float(costo))
    flash('Daño registrado correctamente' if resultado['ok'] else f'Error: {resultado["error"]}')
    return redirect(url_for('prestamos_activos'))

@app.route("/api/entregar-solicitud", methods=['POST'])
def api_entregar_solicitud():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return jsonify({"ok": False, "error": "No autorizado"}), 401
    id_solicitud     = request.form.get('id_solicitud')
    alumno_matricula = request.form.get('alumno_matricula')
    resultado = marcar_como_entregada(id_solicitud)
    if not resultado['ok']:
        return jsonify(resultado)
    resultado2 = crear_prestamos_desde_solicitud(id_solicitud, alumno_matricula)
    return jsonify(resultado2)

# ================= INVENTARIO =================

@app.route("/inventario", methods=['GET', 'POST'])
def inventario():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))

    if request.method == 'POST':
        accion = request.form.get('accion')

        if accion == 'agregar':
            resultado = agregar_herramienta(
                request.form.get('codigo'),
                request.form.get('nombre'),
                request.form.get('descripcion'),
                request.form.get('categoria'),
                int(request.form.get('cantidad_total'))
            )
            flash('Herramienta agregada correctamente' if resultado['ok'] else f'Error: {resultado["error"]}')

        elif accion == 'editar':
            resultado = editar_herramienta(
                int(request.form.get('id_herramienta')),
                request.form.get('codigo'),
                request.form.get('nombre'),
                request.form.get('descripcion'),
                request.form.get('categoria'),
                int(request.form.get('cantidad_total'))
            )
            flash('Herramienta actualizada' if resultado['ok'] else f'Error: {resultado["error"]}')

        elif accion == 'eliminar':
            resultado = eliminar_herramienta(int(request.form.get('id_herramienta')))
            flash('Herramienta eliminada' if resultado['ok'] else f'Error: {resultado["error"]}')

        return redirect(url_for('inventario'))

    herramientas = obtener_herramientas()
    return render_template("inventario.html", herramientas=herramientas)


@app.route("/devoluciones")
def devoluciones():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    devueltos = obtener_prestamos_devueltos()
    danos = obtener_todos_danos()
    return render_template("devoluciones.html",
                           devueltos=devueltos,
                           danos=danos,
                           usuario=session['nombre'])

# ================= HISTORIAL =================
@app.route("/historial")
def historial():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    
    movimientos = obtener_historial_movimientos()
    return render_template("historial.html", historial=movimientos)

# ================= MIS SOLICITUDES =================
@app.route('/mis-solicitudes')
def mis_solicitudes():
    if 'usuario' not in session or session.get('rol') != 'alumno':
        return redirect(url_for('index'))
    
    solicitudes = obtener_solicitudes_alumno(session['usuario'])
    
    return render_template('mis_solicitudes.html', solicitudes=solicitudes)


@app.route("/mapa")
def mapa():
    return render_template("mapa.html")


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    
    # Recoger datos del formulario
    matricula        = request.form.get('numero_control')
    nombre_completo  = request.form.get('nombre_completo')
    correo           = request.form.get('correo')
    carrera          = request.form.get('carrera')
    contrasena       = request.form.get('contrasena')
    confirmar        = request.form.get('confirmar_contrasena')

    # Validaciones básicas
    if contrasena != confirmar:
        return render_template('register.html', error="Las contraseñas no coinciden")
    
    if buscar_alumno_por_matricula(matricula):
        return render_template('register.html', error="Esa matrícula ya está registrada")

    resultado = registrar_alumno(matricula, nombre_completo, correo, carrera, contrasena)
    
    if resultado["ok"]:
        return redirect(url_for('index'))  # o a login
    else:
        return render_template('register.html', error=f"Error: {resultado['error']}")

@app.route("/forgot-password")
def forgot_password():
    return render_template("forgot_password.html")



# ================= TEST API PARA POSTMAN =================

@app.route("/api/test-db", methods=["GET"])
def test_db():
    return {
        "status": "success",
        "message": "API funcionando correctamente",
        "proyecto": "Sistema de Gestión de Herramientas"
    }, 200

# ================= MAIN =================

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)




#============== Videollamada ===========
@app.route("/videollamada")
def videollamada():
    # Validar sesión 
    if 'usuario' not in session:
        return redirect(url_for('index'))

# Crear sala única automática
    room_name = "UTNG-" + str(uuid.uuid4())[:8]

    return render_template(
        "videollamada.html",
        room_name=room_name,
        usuario=session.get('nombre'),
        rol=session.get('rol')
    )