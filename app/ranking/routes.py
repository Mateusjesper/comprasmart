from flask import Blueprint, render_template
from flask_login import login_required, current_user

from app.fornecedores.models import Fornecedor

ranking_bp = Blueprint("ranking", __name__, url_prefix="/ranking")


@ranking_bp.route("/")
@login_required
def ranking():

    ranking = Fornecedor.query.filter_by(
        empresa_id=current_user.id
    ).order_by(
        Fornecedor.total_compras.desc()
    ).all()

    return render_template(
        "ranking.html",
        ranking=ranking
    )
