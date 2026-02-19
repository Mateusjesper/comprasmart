from flask import Flask
from config import Config

# =========================
# EXTENSÕES
# =========================

from app.core.database import db
from app.core.login_manager import login_manager
from app.core.mail import mail
from app.core.socket import socketio

# =========================
# MODELS (necessário para db.create_all)
# =========================

from app.auth.models import Empresa
from app.fornecedores.models import Fornecedor
from app.nf.models import Nota

# =========================
# BLUEPRINTS
# =========================

from app.auth.routes import auth_bp
from app.dashboard.routes import dashboard_bp
from app.nf.routes import nf_bp
from app.fornecedores.routes import forn_bp
from app.ranking.routes import ranking_bp

# =========================
# INTEGRAÇÃO NFSTOCK
# =========================

from app.integracao.nfstock_sync import iniciar_monitor

# =========================
# CRIAR APP
# =========================

app = Flask(__name__)
app.config.from_object(Config)

# =========================
# INICIALIZAR EXTENSÕES
# =========================

db.init_app(app)
login_manager.init_app(app)
mail.init_app(app)
socketio.init_app(app)

login_manager.login_view = "auth.login"

# =========================
# BLUEPRINTS
# =========================

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(nf_bp)
app.register_blueprint(forn_bp)
app.register_blueprint(ranking_bp)

# =========================
# INICIAR SISTEMA
# =========================

if __name__ == "__main__":

    with app.app_context():

        # criar tabelas
        db.create_all()

        # empresa padrão
        empresa = Empresa.query.filter_by(
            cnpj="15126451003243"
        ).first()

        if not empresa:

            empresa = Empresa(
                cnpj="15126451003243",
                email="loja@perbras.com.br"
            )

            empresa.definir_senha("Josevisco370")

            db.session.add(empresa)
            db.session.commit()

            print("✅ Empresa padrão criada!")

    # =========================
    # INICIAR MONITOR NFSTOCK
    # =========================

    iniciar_monitor(app)

    print("🚀 Integração NFStock ativa")

    # =========================
    # RODAR SERVIDOR
    # =========================

    socketio.run(
        app,
        debug=True,
        host="127.0.0.1",
        port=5000
    )
