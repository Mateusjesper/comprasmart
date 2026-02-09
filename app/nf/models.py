from app.core.database import db
from datetime import datetime

class Nota(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer)
    valor_total = db.Column(db.Float)
    status = db.Column(db.String(20), default="pendente")
    data = db.Column(db.DateTime, default=datetime.utcnow)
