from flask import Blueprint, render_template
from flask_login import login_required, current_user
from .services import gerar_indicadores

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def dashboard():

    dados = gerar_indicadores(current_user.id)

    return render_template(
        "dashboard.html",
        dados=dados,
        empresa=current_user.cnpj
    )
