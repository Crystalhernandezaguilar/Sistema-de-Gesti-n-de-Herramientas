# controllers/herramientas_controller.py
import os
import io
from flask import Blueprint, redirect, url_for, flash, session, send_file, request, jsonify
from werkzeug.utils import secure_filename
from models.herramienta_model import (
    HerramientaModel,
    obtener_piezas_por_herramienta,
    dar_baja_pieza               # ← función suelta, no método de clase
)
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

herramientas_bp = Blueprint("herramientas", __name__)

UPLOAD_FOLDER = os.path.join("static", "uploads_excel")
ALLOWED_EXTS  = {"xlsx", "xls"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def _extension_permitida(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTS


# ------------------------------------------------------------------
#  IMPORTAR EXCEL  (POST desde inventario.html)
# ------------------------------------------------------------------
@herramientas_bp.route("/herramientas/importar", methods=["POST"])
def importar_excel():
    if "usuario" not in session:
        return redirect(url_for("login"))

    archivo = request.files.get("archivo_excel")

    if not archivo or archivo.filename == "":
        flash("No seleccionaste ningun archivo.", "warning")
        return redirect(url_for("inventario"))

    if not _extension_permitida(archivo.filename):
        flash("Solo se permiten archivos .xlsx o .xls", "danger")
        return redirect(url_for("inventario"))

    nombre_seguro = secure_filename(archivo.filename)
    ruta_archivo  = os.path.join(UPLOAD_FOLDER, nombre_seguro)
    archivo.save(ruta_archivo)

    resultado = HerramientaModel.importar_desde_excel(ruta_archivo)
    os.remove(ruta_archivo)

    if not resultado["ok"]:
        flash(f"Error al procesar el Excel: {resultado['mensaje']}", "danger")
        return redirect(url_for("inventario"))

    flash(
        f"Importacion completada: {resultado['insertados']} herramientas guardadas, "
        f"{resultado['omitidos']} omitidas de {resultado['total_filas']} filas.",
        "success"
    )
    for err in resultado.get("errores", []):
        flash(f"Advertencia: {err}", "warning")

    return redirect(url_for("inventario"))


# ------------------------------------------------------------------
#  DESCARGAR PLANTILLA EXCEL
# ------------------------------------------------------------------
@herramientas_bp.route("/herramientas/plantilla")
def descargar_plantilla():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Herramientas"

    encabezados = ["codigo_inventario", "nombre", "cantidad_total", "descripcion", "categoria"]

    fill   = PatternFill("solid", start_color="D84315", end_color="D84315")
    fuente = Font(bold=True, color="FFFFFF", name="Segoe UI")
    centro = Alignment(horizontal="center")

    for i, col in enumerate(encabezados, 1):
        c = ws.cell(row=1, column=i, value=col)
        c.font, c.fill, c.alignment = fuente, fill, centro
        ws.column_dimensions[c.column_letter].width = 22

    ws.append(["MULT-001", "Multimetro Digital",  10, "Multimetro con pantalla LCD", "Medicion"])
    ws.append(["SOLD-001", "Soldador de Estano",   5, "Soldador 40W con punta fina", "Soldadura"])

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="plantilla_herramientas.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# ------------------------------------------------------------------
#  LISTAR PIEZAS DE UNA HERRAMIENTA  (GET → JSON para el modal)
# ------------------------------------------------------------------
@herramientas_bp.route("/herramientas/piezas/<int:id_herramienta>")
def listar_piezas(id_herramienta):
    if "usuario" not in session:
        return jsonify({"error": "No autorizado"}), 401

    piezas = obtener_piezas_por_herramienta(id_herramienta)
    return jsonify(piezas)


# ------------------------------------------------------------------
#  DAR DE BAJA UNA PIEZA  (POST desde modal)
# ------------------------------------------------------------------
@herramientas_bp.route("/herramientas/baja_pieza", methods=["POST"])
def baja_pieza():
    if "usuario" not in session:
        return redirect(url_for("login"))

    id_pieza = request.form.get("id_pieza")
    motivo   = request.form.get("motivo", "Sin motivo especificado")

    if not id_pieza:
        flash("No se recibió el ID de la pieza.", "danger")
        return redirect(url_for("inventario"))

    # ✅ Llamada a la función suelta (no HerramientaModel.dar_baja_pieza)
    resultado = dar_baja_pieza(int(id_pieza), motivo)

    if resultado["ok"]:
        flash("Pieza dada de baja correctamente.", "success")
    else:
        flash(f"Error: {resultado['error']}", "danger")

    return redirect(url_for("inventario"))