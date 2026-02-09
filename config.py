class Config:
    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:@localhost/comprasmart"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = "chave-super-secreta"
