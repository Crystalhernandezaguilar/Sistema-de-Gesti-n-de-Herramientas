import urllib.parse

class WhatsAppService:
    """Servicio para generar links de WhatsApp"""
    WHATSAPP_NUMBER = "524181825500"

    @staticmethod
    def generar_link(mensaje="Hola, me comunico desde la plataforma UTNG"):
        mensaje_encoded = urllib.parse.quote(mensaje)
        return f"https://wa.me/{WhatsAppService.WHATSAPP_NUMBER}?text={mensaje_encoded}"