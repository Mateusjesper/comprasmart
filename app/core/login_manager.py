from flask_login import LoginManager
from app.auth.models import Empresa

login_manager = LoginManager()
login_manager.login_view = "auth.login"

@login_manager.user_loader
def load_user(user_id):
    return Empresa.query.get(int(user_id))
