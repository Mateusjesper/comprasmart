from app.core.database import db
from datetime import datetime


class Fornecedor(db.Model):

    __tablename__ = "fornecedor"

    id = db.Column(db.Integer, primary_key=True)

    # ====================================
    # IDENTIFICAÇÃO
    # ====================================

    empresa_id = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    nome = db.Column(
        db.String(150),
        nullable=False
    )

    cnpj = db.Column(
        db.String(20),
        index=True
    )

    criado_em = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # ====================================
    # MÉTRICAS COMERCIAIS
    # ====================================

    total_compras = db.Column(
        db.Float,
        default=0
    )

    total_notas = db.Column(
        db.Integer,
        default=0
    )

    # ====================================
    # LOGÍSTICA
    # ====================================

    entregas_no_prazo = db.Column(
        db.Integer,
        default=0
    )

    entregas_atrasadas = db.Column(
        db.Integer,
        default=0
    )

    # ====================================
    # SCORE (ranking automático)
    # ====================================

    score = db.Column(
        db.Float,
        default=0
    )

    # ====================================
    # RELACIONAMENTO COM NOTAS
    # ====================================

    notas = db.relationship(
        "Nota",
        backref="fornecedor",
        lazy=True
    )

    # ====================================
    # ATUALIZA MÉTRICAS COMERCIAIS
    # ====================================

    def registrar_compra(self, valor):

        self.total_compras += valor
        self.total_notas += 1

        self.atualizar_score()

    # ====================================
    # REGISTRAR ENTREGA
    # ====================================

    def registrar_entrega(self, atrasada=False):

        if atrasada:
            self.entregas_atrasadas += 1
        else:
            self.entregas_no_prazo += 1

        self.atualizar_score()

    # ====================================
    # SCORE AUTOMÁTICO INTELIGENTE
    # ====================================

    def atualizar_score(self):

        """
        Fórmula de ranking:

        ✔ volume de compras
        ✔ eficiência logística
        ✔ penalização por atraso
        """

        base = self.total_compras / 1000

        bonus = self.entregas_no_prazo * 2

        penalidade = self.entregas_atrasadas * 3

        score_final = base + bonus - penalidade

        self.score = max(score_final, 0)

    # ====================================
    # TAXA DE ENTREGA
    # ====================================

    @property
    def taxa_entrega(self):

        total = self.entregas_no_prazo + self.entregas_atrasadas

        if total == 0:
            return 100

        return round((self.entregas_no_prazo / total) * 100, 1)

    # ====================================
    # STATUS DO FORNECEDOR
    # ====================================

    @property
    def nivel(self):

        """
        Classificação visual para ranking
        """

        if self.score >= 100:
            return "excelente"

        if self.score >= 50:
            return "bom"

        if self.score >= 20:
            return "regular"

        return "risco"

    # ====================================
    # DEBUG / LOG
    # ====================================

    def __repr__(self):

        return f"<Fornecedor {self.nome} — Score {self.score}>"
