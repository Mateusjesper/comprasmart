from sqlalchemy import func
from app.nf.models import Nota
from app.economia.models import Economia
from app.fornecedores.models import Fornecedor

def gerar_indicadores(empresa_id):

    notas_aprovadas = Nota.query.filter_by(
        empresa_id=empresa_id,
        status="aprovada"
    ).count()

    valor_total = (
        Nota.query.with_entities(func.sum(Nota.valor_total))
        .filter_by(empresa_id=empresa_id, status="aprovada")
        .scalar() or 0
    )

    economia_total = (
        Economia.query.with_entities(func.sum(Economia.valor))
        .filter_by(empresa_id=empresa_id)
        .scalar() or 0
    )

    fornecedores = Fornecedor.query.filter_by(
        empresa_id=empresa_id
    ).count()

    return {
        "notas": notas_aprovadas,
        "valor": round(valor_total, 2),
        "economia": round(economia_total, 2),
        "fornecedores": fornecedores
    }
