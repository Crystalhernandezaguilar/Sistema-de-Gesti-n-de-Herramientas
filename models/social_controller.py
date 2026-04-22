from flask import Blueprint, render_template, jsonify, request
from services.social_service import WhatsAppService

social_controller = Blueprint('social', __name__)
@social_controller.route('/redes-sociales')
def redes_sociales():
    """Vista principal de redes sociales - usa Facebook Page Plugin (sin token)"""
    whatsapp_link = WhatsAppService.generar_link(
        "Hola, me comunico desde la plataforma UTNG. ¿Me pueden ayudar?"
    )
    return render_template('redes_sociales.html', whatsapp_link=whatsapp_link)


@social_controller.route('/api/whatsapp-link')
def api_whatsapp_link():
    mensaje = request.args.get('mensaje', 'Hola, me comunico desde la plataforma UTNG')
    link = WhatsAppService.generar_link(mensaje)
    return jsonify({"link": link, "numero": "418 182 5500"})