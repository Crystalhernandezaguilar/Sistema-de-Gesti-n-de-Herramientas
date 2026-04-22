from flask import Blueprint, render_template

videollamada_bp = Blueprint('videollamada', __name__)

@videollamada_bp.route('/videollamada')
def videollamada():
    
    room_name = "Sala_Laboratorio_UTNG"
    
    return render_template(
        "videollamada.html",
        room_name=room_name
    )