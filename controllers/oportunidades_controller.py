from flask import Blueprint, render_template

oportunidades_controller = Blueprint('oportunidades', __name__)

@oportunidades_controller.route('/estadias-empleos')
def linkedin():
    """Vista de estadías y empleos en LinkedIn"""
    return render_template('linkedin.html')

@oportunidades_controller.route('/cursos-khan')
def cursos():
    """Vista de cursos Khan Academy"""
    return render_template('cursos_khan.html')