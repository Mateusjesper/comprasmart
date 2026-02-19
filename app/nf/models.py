from app.core.database import db
from datetime import datetime, date


# ======================================
# NOTA FISCAL
# ======================================

class Nota(db.Model):

    __tablename__ = "nota"

    id = db.Column(db.Integer, primary_key=True)

    # =========================
    # IDENTIFICAÇÃO
    # =========================

    numero_nf = db.Column(
        db.String(50),
        index=True
    )

    empresa_id = db.Column(
        db.Integer,
        index=True
    )

    fornecedor_id = db.Column(
        db.Integer,
        db.ForeignKey("fornecedor.id"),
        index=True
    )

    # =========================
    # VALORES
    # =========================

    valor_total = db.Column(
        db.Float,
        default=0
    )

    # =========================
    # STATUS LOGÍSTICO
    # PADRÃO SISTEMA
    # =========================

    status = db.Column(
        db.String(20),
        default="a_caminho"
    )
    # a_caminho | entregue


    # =========================
    # DATAS
    # =========================

    data_compra = db.Column(
        db.Date,
        default=date.today,
        index=True
    )

    data_prevista = db.Column(
        db.Date
    )

    data_entrega = db.Column(
        db.Date
    )


    # =========================
    # RELACIONAMENTO
    # =========================

    itens = db.relationship(
        "ItemNota",
        backref="nota",
        lazy=True,
        cascade="all, delete-orphan"
    )


    # ======================================
    # PROPRIEDADES
    # ======================================

    @property
    def atrasada(self):

        if self.status == "entregue":
            return False

        if not self.data_prevista:
            return False

        return date.today() > self.data_prevista


    @property
    def atraso_dias(self):

        if self.atrasada:

            return (
                date.today()
                - self.data_prevista
            ).days

        return 0



# ======================================
# ITEM DA NOTA
# ======================================

class ItemNota(db.Model):

    __tablename__ = "item_nota"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nota_id = db.Column(
        db.Integer,
        db.ForeignKey("nota.id"),
        nullable=False,
        index=True
    )


    # =========================
    # PRODUTO
    # =========================

    codigo = db.Column(
        db.String(50),
        index=True
    )

    descricao = db.Column(
        db.String(255)
    )


    # =========================
    # VALORES
    # =========================

    quantidade = db.Column(
        db.Float,
        default=0
    )

    valor_unitario = db.Column(
        db.Float,
        default=0
    )

    preco_anterior = db.Column(
        db.Float
    )


    # =========================
    # VARIAÇÃO
    # =========================

    variacao = db.Column(
        db.String(20)
    )
    # aumento | reducao | igual


    variacao_valor = db.Column(
        db.Float,
        default=0
    )


    variacao_percentual = db.Column(
        db.Float,
        default=0
    )


    # =========================
    # ECONOMIA
    # =========================

    economia = db.Column(
        db.Float,
        default=0
    )


    # ======================================
    # PROPRIEDADES CALCULADAS
    # ======================================

    @property
    def economia_total(self):

        if self.variacao == "reducao":

            return abs(
                self.variacao_valor
            ) * self.quantidade

        return 0


    @property
    def aumento_total(self):

        if self.variacao == "aumento":

            return abs(
                self.variacao_valor
            ) * self.quantidade

        return 0



# ======================================
# HISTÓRICO PREÇO
# ======================================

class HistoricoPreco(db.Model):

    __tablename__ = "historico_preco"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    codigo = db.Column(
        db.String(50),
        index=True
    )

    preco = db.Column(
        db.Float
    )

    data = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        index=True
    )
