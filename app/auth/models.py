from werkzeug.security import generate_password_hash, check_password_hash
from app.core.database import db
from flask_login import UserMixin


class Empresa(db.Model, UserMixin):

    id = db.Column(db.Integer, primary_key=True)
    cnpj = db.Column(db.String(20), unique=True)
    email = db.Column(db.String(120), unique=True)
    senha = db.Column(db.String(255))

    def definir_senha(self, senha):
        self.senha = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha, senha)
