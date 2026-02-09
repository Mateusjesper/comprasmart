from app.core.database import db

class Economia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer)
    valor = db.Column(db.Float)
