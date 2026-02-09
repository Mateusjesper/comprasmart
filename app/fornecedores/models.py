from app.core.database import db

class Fornecedor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer)
    nome = db.Column(db.String(255))
