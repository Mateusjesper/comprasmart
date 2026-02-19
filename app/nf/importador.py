from lxml import etree
from datetime import datetime

from app.nf.models import Nota, ItemNota, HistoricoPreco
from app.fornecedores.models import Fornecedor
from app.core.database import db


# ======================================
# HELPERS
# ======================================

def safe_float(valor, default=0):

    try:
        return float(valor)
    except:
        return default


def safe_text(node, path, default=""):

    el = node.find(path)

    return el.text.strip() if el is not None and el.text else default


# ======================================
# IMPORTADOR PRINCIPAL
# ======================================

def importar_xml(caminho_xml, empresa_id):

    try:

        tree = etree.parse(caminho_xml)
        root = tree.getroot()


        # ======================================
        # DADOS DA NOTA
        # ======================================

        valor_total = safe_float(
            safe_text(root, ".//{*}vNF")
        )


        numero_nf = safe_text(
            root,
            ".//{*}nNF",
            "N/D"
        )


        data_str = safe_text(
            root,
            ".//{*}dhEmi"
        )


        try:

            data_compra = datetime.fromisoformat(
                data_str.replace("Z", "")
            ).date()

        except:

            data_compra = datetime.now().date()


        # ======================================
        # EVITAR DUPLICAÇÃO
        # ======================================

        nota_existente = Nota.query.filter_by(

            empresa_id=empresa_id,
            numero_nf=numero_nf

        ).first()


        if nota_existente:

            print("⚠ NF já importada:", numero_nf)

            return nota_existente


        # ======================================
        # FORNECEDOR
        # ======================================

        nome_forn = safe_text(
            root,
            ".//{*}emit/{*}xNome",
            "Fornecedor não identificado"
        )


        cnpj_forn = safe_text(
            root,
            ".//{*}emit/{*}CNPJ"
        )


        fornecedor = Fornecedor.query.filter_by(

            empresa_id=empresa_id,
            cnpj=cnpj_forn

        ).first()


        if not fornecedor:

            fornecedor = Fornecedor(

                empresa_id=empresa_id,
                nome=nome_forn,
                cnpj=cnpj_forn,
                total_compras=0,
                total_notas=0

            )

            db.session.add(fornecedor)
            db.session.flush()


        # ======================================
        # CRIAR NOTA
        # ======================================

        nota = Nota(

            numero_nf=numero_nf,
            empresa_id=empresa_id,
            fornecedor_id=fornecedor.id,
            valor_total=valor_total,
            status="a_caminho",
            data_compra=data_compra

        )

        db.session.add(nota)
        db.session.flush()


        economia_total_nota = 0


        # ======================================
        # IMPORTAR ITENS
        # ======================================

        itens_xml = root.findall(".//{*}det")


        for item in itens_xml:


            prod = item.find(".//{*}prod")

            if prod is None:
                continue


            codigo = safe_text(prod, ".//{*}cProd")

            descricao = safe_text(prod, ".//{*}xProd")

            quantidade = safe_float(
                safe_text(prod, ".//{*}qCom")
            )

            preco_atual = safe_float(
                safe_text(prod, ".//{*}vUnCom")
            )


            # ======================================
            # HISTÓRICO
            # ======================================

            historico = HistoricoPreco.query.filter_by(

                empresa_id=empresa_id,
                codigo=codigo

            ).order_by(

                HistoricoPreco.id.desc()

            ).first()


            variacao = "igual"
            preco_anterior = None
            variacao_valor = 0
            variacao_percentual = 0
            economia = 0


            if historico:

                preco_anterior = historico.preco

                diferenca = preco_atual - preco_anterior

                variacao_valor = diferenca


                if preco_anterior > 0:

                    variacao_percentual = (

                        diferenca / preco_anterior

                    ) * 100


                if diferenca > 0:

                    variacao = "aumento"


                elif diferenca < 0:

                    variacao = "reducao"

                    economia = (

                        preco_anterior - preco_atual

                    ) * quantidade

                    economia_total_nota += economia


            # ======================================
            # SALVAR ITEM
            # ======================================

            novo_item = ItemNota(

                nota_id=nota.id,
                codigo=codigo,
                descricao=descricao,
                quantidade=quantidade,
                valor_unitario=preco_atual,
                preco_anterior=preco_anterior,
                variacao=variacao,
                variacao_valor=variacao_valor,
                variacao_percentual=variacao_percentual,
                economia=economia

            )

            db.session.add(novo_item)


            # ======================================
            # SALVAR HISTÓRICO
            # ======================================

            novo_historico = HistoricoPreco(

                empresa_id=empresa_id,
                codigo=codigo,
                preco=preco_atual,
                data=datetime.now()

            )

            db.session.add(novo_historico)


        # ======================================
        # ATUALIZAR FORNECEDOR
        # ======================================

        fornecedor.total_compras += valor_total
        fornecedor.total_notas += 1


        # ======================================
        # FINALIZAR
        # ======================================

        db.session.commit()


        print("✅ NF IMPORTADA:", numero_nf)
        print("💰 Economia total:", economia_total_nota)


        return nota


    except Exception as e:

        db.session.rollback()

        print("❌ ERRO:", str(e))

        raise e
