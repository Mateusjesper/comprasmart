from flask import Flask
from config import Config
from app.core.database import db
from app.core.login_manager import login_manager
from app.auth.routes import auth_bp
from app.dashboard.routes import dashboard_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager.init_app(app)

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
