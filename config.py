class Config:

    # =========================
    # BANCO DE DADOS
    # =========================
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:@localhost/comprasmart"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # =========================
    # SEGURANÇA
    # =========================
    SECRET_KEY = "chave-super-secreta"

    # =========================
    # EMAIL (FLASK-MAIL)
    # =========================
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True

    MAIL_USERNAME = "seuemail@gmail.com"
    MAIL_PASSWORD = "senha_app"
