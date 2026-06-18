from flask import Blueprint

generator_bp = Blueprint('generator', __name__, template_folder='../templates/generator')

from app.generator import routes
