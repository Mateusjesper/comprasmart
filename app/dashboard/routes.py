from flask import Blueprint, render_template, request
from flask_login import login_required, current_user

from app.core.database import db
from app.nf.models import Nota, ItemNota
from app.fornecedores.models import Fornecedor

from sqlalchemy import func
from datetime import datetime, date


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def dashboard():

    empresa_id = current_user.id


    # ============================================
    # FILTRO MENSAL
    # ============================================

    mes = request.args.get("mes")

    query_notas = Nota.query.filter(
        Nota.empresa_id == empresa_id
    )

    query_itens = ItemNota.query.join(Nota).filter(
        Nota.empresa_id == empresa_id
    )


    if mes:

        ano, mes_num = mes.split("-")

        inicio = date(int(ano), int(mes_num), 1)

        if int(mes_num) == 12:
            fim = date(int(ano)+1, 1, 1)
        else:
            fim = date(int(ano), int(mes_num)+1, 1)


        query_notas = query_notas.filter(

            Nota.data_compra >= inicio,
            Nota.data_compra < fim

        )


        query_itens = query_itens.filter(

            Nota.data_compra >= inicio,
            Nota.data_compra < fim

        )


    # ============================================
    # CARDS SUPERIORES
    # ============================================


    total_notas = query_notas.count()


    valor_total = db.session.query(

        func.sum(Nota.valor_total)

    ).filter(

        Nota.empresa_id == empresa_id,

        Nota.id.in_([n.id for n in query_notas])

    ).scalar() or 0



    economia_total = db.session.query(

        func.sum(ItemNota.economia)

    ).filter(

        ItemNota.nota_id.in_([n.id for n in query_notas])

    ).scalar() or 0



    total_fornecedores = db.session.query(

        func.count(func.distinct(Nota.fornecedor_id))

    ).filter(

        Nota.empresa_id == empresa_id,

        Nota.id.in_([n.id for n in query_notas])

    ).scalar() or 0



    dados = {

        "notas": total_notas,

        "valor": round(valor_total, 2),

        "economia": round(economia_total, 2),

        "fornecedores": total_fornecedores

    }



    # ============================================
    # GRÁFICO ANUAL REAL
    # ============================================


    meses = []
    compras = []
    economia_mes = []

    ano_atual = datetime.now().year


    for m in range(1, 13):


        ini = date(ano_atual, m, 1)


        if m == 12:
            fi = date(ano_atual+1, 1, 1)
        else:
            fi = date(ano_atual, m+1, 1)



        total_mes = db.session.query(

            func.sum(Nota.valor_total)

        ).filter(

            Nota.empresa_id == empresa_id,

            Nota.data_compra >= ini,
            Nota.data_compra < fi

        ).scalar() or 0



        economia_real = db.session.query(

            func.sum(ItemNota.economia)

        ).join(Nota).filter(

            Nota.empresa_id == empresa_id,

            Nota.data_compra >= ini,
            Nota.data_compra < fi

        ).scalar() or 0



        meses.append(ini.strftime("%b"))

        compras.append(round(total_mes, 2))

        economia_mes.append(round(economia_real, 2))



    grafico = {

        "meses": meses,

        "compras": compras,

        "economia": economia_mes

    }



    return render_template(

        "dashboard.html",

        dados=dados,

        grafico=grafico,

        mes_selecionado=mes

    )
