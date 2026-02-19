from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user

from app.core.database import db
from app.nf.models import Nota, ItemNota
from app.fornecedores.models import Fornecedor

from .importador import importar_xml

from datetime import datetime, date
import os


nf_bp = Blueprint("nf", __name__, url_prefix="/notas")

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# =====================================================
# FUNÇÃO — RECALCULAR FORNECEDOR
# =====================================================

def recalcular_fornecedor(fornecedor):

    if not fornecedor:
        return

    notas = Nota.query.filter_by(
        fornecedor_id=fornecedor.id
    ).all()

    if not notas:

        db.session.delete(fornecedor)
        return

    fornecedor.total_notas = len(notas)

    fornecedor.total_compras = sum(
        n.valor_total for n in notas
    )

    fornecedor.entregas_no_prazo = 0
    fornecedor.entregas_atrasadas = 0

    for n in notas:

        if n.status == "entregue":

            if (
                n.data_prevista
                and n.data_entrega
                and n.data_entrega <= n.data_prevista
            ):
                fornecedor.entregas_no_prazo += 1
            else:
                fornecedor.entregas_atrasadas += 1

    fornecedor.atualizar_score()


# =====================================================
# LISTAR NOTAS + FILTRO + ATRASO
# =====================================================

@nf_bp.route("/")
@login_required
def listar_notas():

    mes = request.args.get("mes")

    query = Nota.query.filter_by(
        empresa_id=current_user.id
    )

    # filtro mensal

    if mes:

        ano, mes_num = mes.split("-")

        inicio = date(int(ano), int(mes_num), 1)

        if int(mes_num) == 12:
            fim = date(int(ano) + 1, 1, 1)
        else:
            fim = date(int(ano), int(mes_num) + 1, 1)

        query = query.filter(
            Nota.data_compra >= inicio,
            Nota.data_compra < fim
        )

    notas = query.order_by(Nota.id.desc()).all()

    hoje = date.today()

    # atraso

    for nota in notas:

        nota.dias_atraso = 0

        if (
            nota.status == "a_caminho"
            and nota.data_prevista
            and hoje > nota.data_prevista
        ):
            nota.dias_atraso = (
                hoje - nota.data_prevista
            ).days

    return render_template(
        "notas.html",
        notas=notas,
        mes_selecionado=mes
    )


# =====================================================
# ALTERAR STATUS / DATAS
# =====================================================

@nf_bp.route("/status/<int:id>", methods=["POST"])
@login_required
def atualizar_status(id):

    nota = Nota.query.get_or_404(id)

    if nota.empresa_id != current_user.id:
        return redirect(url_for("nf.listar_notas"))

    fornecedor = nota.fornecedor

    # status

    nota.status = request.form.get("status")

    # datas

    dp = request.form.get("data_prevista")
    de = request.form.get("data_entrega")

    nota.data_prevista = (
        datetime.strptime(dp, "%Y-%m-%d").date()
        if dp else None
    )

    nota.data_entrega = (
        datetime.strptime(de, "%Y-%m-%d").date()
        if de else None
    )

    recalcular_fornecedor(fornecedor)

    db.session.commit()

    return redirect(url_for("nf.listar_notas"))


# =====================================================
# IMPORTAR XML
# =====================================================

@nf_bp.route("/importar", methods=["GET", "POST"])
@login_required
def importar_nf():

    if request.method == "POST":

        arquivo = request.files.get("xml")

        if not arquivo or arquivo.filename == "":
            return redirect(request.url)

        caminho = os.path.join(
            UPLOAD_FOLDER,
            arquivo.filename
        )

        arquivo.save(caminho)

        nota = importar_xml(
            caminho,
            current_user.id
        )

        recalcular_fornecedor(nota.fornecedor)

        db.session.commit()

        return redirect(url_for("nf.listar_notas"))

    return render_template("importar_nf.html")


# =====================================================
# VER ITENS
# =====================================================

@nf_bp.route("/itens/<int:nota_id>")
@login_required
def ver_itens(nota_id):

    nota = Nota.query.get_or_404(nota_id)

    if nota.empresa_id != current_user.id:
        return redirect(url_for("nf.listar_notas"))

    itens = ItemNota.query.filter_by(
        nota_id=nota_id
    ).all()

    return render_template(
        "itens.html",
        nota=nota,
        itens=itens
    )


# =====================================================
# EXCLUIR NOTA
# =====================================================

@nf_bp.route("/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_nota(id):

    nota = Nota.query.get_or_404(id)

    if nota.empresa_id != current_user.id:
        return redirect(url_for("nf.listar_notas"))

    fornecedor = nota.fornecedor

    db.session.delete(nota)

    recalcular_fornecedor(fornecedor)

    db.session.commit()

    return redirect(url_for("nf.listar_notas"))
