from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from app.core.database import db
from .models import Empresa

auth_bp = Blueprint("auth", __name__)

# Cadastro
@auth_bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if request.method == "POST":
        cnpj = request.form["cnpj"]
        senha = request.form["senha"]

        if Empresa.query.filter_by(cnpj=cnpj).first():
            flash("Empresa já cadastrada")
            return redirect(url_for("auth.cadastro"))

        empresa = Empresa(cnpj=cnpj)
        empresa.set_senha(senha)

        db.session.add(empresa)
        db.session.commit()

        flash("Cadastro realizado")
        return redirect(url_for("auth.login"))

    return render_template("cadastro.html")


# Login
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        cnpj = request.form["cnpj"]
        senha = request.form["senha"]

        empresa = Empresa.query.filter_by(cnpj=cnpj).first()

        if empresa and empresa.verificar_senha(senha):
            login_user(empresa)
            return redirect(url_for("dashboard.dashboard"))

        flash("Credenciais inválidas")

    return render_template("login.html")


# Logout
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
