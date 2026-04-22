from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from services.paypal_service import PayPalService
from models.dano_model import obtener_danos_alumno, marcar_dano_pagado

pagos_bp = Blueprint('pagos', __name__, url_prefix='/pagos')


@pagos_bp.route('/mis-danos')
def mis_danos():
    """El ALUMNO ve sus daños pendientes de pago"""
    if 'usuario' not in session or session.get('rol') != 'alumno':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('index'))

    # Obtiene daños reales de la BD para el alumno logueado
    danos = obtener_danos_alumno(session['usuario'])

    return render_template('mis_danos.html', danos=danos, usuario=session['nombre'])


@pagos_bp.route('/crear/<int:id_dano>', methods=['GET', 'POST'])
def crear_pago(id_dano):
    """El ALUMNO inicia el pago de su daño"""
    if 'usuario' not in session or session.get('rol') != 'alumno':
        flash('Acceso no autorizado', 'error')
        return redirect(url_for('index'))

    # Buscar el daño específico en la lista del alumno
    danos = obtener_danos_alumno(session['usuario'])
    dano = next((d for d in danos if d['id_dano'] == id_dano), None)

    if not dano:
        flash('Daño no encontrado', 'error')
        return redirect(url_for('pagos.mis_danos'))

    if request.method == 'POST':
        try:
            paypal_service = PayPalService()
            amount   = request.form.get('amount')
            currency = request.form.get('currency', 'MXN')
            herramienta_nombre = request.form.get('herramienta_nombre')

            description = f"Pago de daño: {herramienta_nombre} - Daño #{id_dano}"
            return_url  = url_for('pagos.ejecutar_pago',  id_dano=id_dano, _external=True)
            cancel_url  = url_for('pagos.cancelar_pago', _external=True)

            success, result = paypal_service.create_payment(
                amount=amount,
                currency=currency,
                description=description,
                return_url=return_url,
                cancel_url=cancel_url,
                solicitud_id=id_dano
            )

            if success:
                for link in result.get('links', []):
                    if link.get('rel') == 'approve':
                        return redirect(link.get('href'))
                flash('No se encontró URL de aprobación', 'error')
            else:
                flash(f'Error PayPal: {result}', 'error')

        except Exception as e:
            flash(f'Error: {str(e)}', 'error')

        return redirect(url_for('pagos.mis_danos'))

    # GET — mostrar resumen antes de pagar
    return render_template(
        'realizar_pago_herramienta.html',
        id_dano=id_dano,
        dano=dano
    )


@pagos_bp.route('/ejecutar')
def ejecutar_pago():
    """Callback de PayPal"""
    if 'usuario' not in session:
        flash('Sesión expirada', 'error')
        return redirect(url_for('index'))

    try:
        paypal_service = PayPalService()
        order_id = request.args.get('token')
        id_dano  = request.args.get('id_dano', type=int)

        if not order_id:
            flash('Orden no encontrada', 'error')
            return redirect(url_for('pagos.mis_danos'))

        success, result = paypal_service.capture_payment(order_id)

        if success:
            # Marcar el daño como pagado en la BD
            if id_dano:
                marcar_dano_pagado(id_dano)
            flash('¡Pago completado exitosamente!', 'success')
            return render_template('pago_exitoso.html', pago=result)
        else:
            flash('Error al capturar el pago', 'error')
            return redirect(url_for('pagos.mis_danos'))

    except Exception as e:
        flash(str(e), 'error')
        return redirect(url_for('pagos.mis_danos'))


@pagos_bp.route('/cancelar')
def cancelar_pago():
    flash('Pago cancelado', 'warning')
    return render_template('pago_cancelado.html')


@pagos_bp.route('/reporte-danos')
def reporte_danos():
    if 'usuario' not in session or session.get('rol') != 'laboratorista':
        return redirect(url_for('index'))
    return redirect(url_for('devoluciones'))