import time
import os
import threading

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from app.core.database import db
from app.core.socket import socketio
from app.nf.importador import importar_xml


# =========================
# CONFIG
# =========================

PASTA_XML = "nfstock_xml"

# evita duplicação
xml_processados = set()


# =========================
# HANDLER
# =========================

class NFHandler(FileSystemEventHandler):

    def __init__(self, app):
        self.app = app

    def on_created(self, event):

        if event.is_directory:
            return

        if not event.src_path.lower().endswith(".xml"):
            return

        caminho = event.src_path

        if caminho in xml_processados:
            return

        print(f"\n📥 Nova NF detectada → {caminho}")

        # aguarda finalizar escrita
        time.sleep(1)

        with self.app.app_context():

            try:

                importar_xml(caminho, empresa_id=1)

                db.session.commit()

                xml_processados.add(caminho)

                print("✅ Nota importada com sucesso")

                # 🔔 notificação realtime
                socketio.emit(
                    "nova_nf",
                    {
                        "mensagem": "Nova nota fiscal importada!"
                    }
                )

            except Exception as e:

                print("❌ Erro ao importar XML:", e)

                db.session.rollback()


# =========================
# MONITOR THREAD
# =========================

def _monitor_loop(app):

    if not os.path.exists(PASTA_XML):

        os.makedirs(PASTA_XML)
        print(f"📁 Pasta criada → {PASTA_XML}")

    observer = Observer()

    handler = NFHandler(app)

    observer.schedule(handler, PASTA_XML, recursive=False)

    observer.start()

    print("\n🚀 Monitor NFStock ativo — aguardando XML...\n")

    try:

        while True:
            time.sleep(1)

    except KeyboardInterrupt:

        observer.stop()

    observer.join()


# =========================
# INICIADOR
# =========================

def iniciar_monitor(app):

    thread = threading.Thread(
        target=_monitor_loop,
        args=(app,),
        daemon=True
    )

    thread.start()
