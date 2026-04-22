from flask import Blueprint, render_template, request, jsonify, send_file
from datetime import datetime
import io

ventas_controller = Blueprint('ventas', __name__)

# ── Datos simulados con fechas de marzo 2026 ──────────────────────────────────
import random
random.seed(42)
_ventas_data = [
    {"id": i, "fecha": f"2026-03-{str(i).zfill(2)}", "total": random.randint(1000, 5000)}
    for i in range(1, 21)  # del 01 al 20 de marzo
]

# ── Vista principal ───────────────────────────────────────────────────────────
@ventas_controller.route('/grafica-ventas')
def grafica_ventas():
    return render_template('grafica_ventas.html')

# ── API: obtener ventas filtradas por fechas ──────────────────────────────────
@ventas_controller.route('/api/ventas')
def api_ventas():
    fecha_inicio = request.args.get('inicio')
    fecha_fin    = request.args.get('fin')

    ventas = _ventas_data

    if fecha_inicio and fecha_fin:
        try:
            ini = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            fin = datetime.strptime(fecha_fin,    "%Y-%m-%d").date()
            ventas = [
                v for v in ventas
                if ini <= datetime.strptime(v['fecha'], "%Y-%m-%d").date() <= fin
            ]
        except ValueError:
            return jsonify({"error": "Formato de fecha incorrecto. Use YYYY-MM-DD"}), 400

    return jsonify({
        "fechas":  [v['fecha'] for v in ventas],
        "totales": [v['total'] for v in ventas]
    })

# ── Exportar  ──────────────────────────────────────────────────────────────
@ventas_controller.route('/exportar_pdf')
def exportar_pdf():
    fecha_inicio = request.args.get('inicio')
    fecha_fin    = request.args.get('fin')

    ventas = _ventas_data

    if fecha_inicio and fecha_fin:
        try:
            ini = datetime.strptime(fecha_inicio, "%Y-%m-%d").date()
            fin = datetime.strptime(fecha_fin,    "%Y-%m-%d").date()
            ventas = [
                v for v in ventas
                if ini <= datetime.strptime(v['fecha'], "%Y-%m-%d").date() <= fin
            ]
        except ValueError:
            return "Formato de fecha incorrecto", 400

    try:
        from reportlab.pdfgen import canvas as rl_canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors

        buffer = io.BytesIO()
        pdf = rl_canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # ── Encabezado ──
        pdf.setFillColor(colors.HexColor('#1565c0'))
        pdf.rect(0, height-70, width, 70, fill=True, stroke=False)
        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawString(40, height-40, "Reporte de Ventas - UTNG")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(40, height-58, f"Período: {fecha_inicio or 'todos'} al {fecha_fin or 'todos'}")

        # ── Fecha de generación ──
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(40, height-85, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")

        # ── Encabezados tabla ──
        y = height - 115
        pdf.setFillColor(colors.HexColor('#e3f2fd'))
        pdf.rect(35, y-5, width-70, 20, fill=True, stroke=False)
        pdf.setFillColor(colors.HexColor('#1565c0'))
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(40,  y, "#")
        pdf.drawString(80,  y, "Fecha")
        pdf.drawString(280, y, "Total")

        # ── Filas ──
        y -= 25
        total_general = 0
        pdf.setFont("Helvetica", 10)

        for idx, v in enumerate(ventas, 1):
            if y < 60:
                pdf.showPage()
                y = height - 60
                pdf.setFont("Helvetica", 10)

            pdf.setFillColor(colors.HexColor('#f9f9f9') if idx % 2 == 0 else colors.white)
            pdf.rect(35, y-5, width-70, 18, fill=True, stroke=False)
            pdf.setFillColor(colors.black)
            pdf.drawString(40,  y, str(idx))
            pdf.drawString(80,  y, v['fecha'])
            pdf.drawString(280, y, f"${v['total']:,.2f}")
            total_general += v['total']
            y -= 20

        # ── Total ──
        y -= 5
        pdf.setFillColor(colors.HexColor('#1565c0'))
        pdf.rect(35, y-5, width-70, 22, fill=True, stroke=False)
        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(80,  y+3, "TOTAL DEL PERÍODO")
        pdf.drawString(280, y+3, f"${total_general:,.2f}")

        pdf.save()
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"reporte_ventas_{fecha_inicio}_{fecha_fin}.pdf",
            mimetype="application/pdf"
        )

    except ImportError:
        return "Instala reportlab: pip install reportlab", 500