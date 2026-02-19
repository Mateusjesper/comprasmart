from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_user, logout_user, login_required

from itsdangerous import URLSafeTimedSerializer
from flask_mail import Message

from app.auth.models import Empresa
from app.core.database import db
from app.core.mail import mail

# =========================
# Blueprint
# =========================

auth_bp = Blueprint("auth", __name__)


# =========================
# LOGIN
# =========================

import re

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        cnpj = request.form["cnpj"]
        senha = request.form["senha"]

        # remove máscara
        cnpj = re.sub(r"\D", "", cnpj)

        empresa = Empresa.query.filter_by(cnpj=cnpj).first()

        if empresa and empresa.verificar_senha(senha):

            login_user(empresa)
            return redirect(url_for("dashboard.dashboard"))

        flash("CNPJ ou senha inválidos")

    return render_template("login.html")


# =========================
# LOGOUT
# =========================

@auth_bp.route("/logout")
@login_required
def logout():

    logout_user()
    return redirect("/login")

# =========================
# RECUPERAR SENHA
# =========================

@auth_bp.route("/recuperar-senha", methods=["GET", "POST"])
def recuperar():

    if request.method == "POST":

        email = request.form["email"]

        empresa = Empresa.query.filter_by(email=email).first()

        if not empresa:
            flash("Email não encontrado")
            return redirect(url_for("auth.login"))

        serializer = URLSafeTimedSerializer(
            current_app.config["SECRET_KEY"]
        )

        token = serializer.dumps(email, salt="recuperar-senha")

        link = url_for(
            "auth.resetar",
            token=token,
            _external=True
        )

        msg = Message(
            subject="Recuperação de senha",
            sender=current_app.config["MAIL_USERNAME"],
            recipients=[email]
        )

        msg.body = f"""
Clique no link para redefinir sua senha:

{link}
"""

        mail.send(msg)

        flash("Email de recuperação enviado!")
        return redirect(url_for("auth.login"))

    return render_template("recuperar.html")


# =========================
# RESETAR SENHA
# =========================

@auth_bp.route("/resetar/<token>", methods=["GET", "POST"])
def resetar(token):

    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"]
    )

    try:
        email = serializer.loads(
            token,
            salt="recuperar-senha",
            max_age=3600  # 1 hora
        )

    except Exception:
        flash("Link inválido ou expirado")
        return redirect("/login")

    empresa = Empresa.query.filter_by(email=email).first()

    if request.method == "POST":

        nova_senha = request.form["senha"]

        empresa.definir_senha(nova_senha)

        db.session.commit()

        flash("Senha redefinida com sucesso!")
        return redirect("/login")

    return render_template("resetar.html")
