"""Servidor local do ARA 587 — só 127.0.0.1:5870, só stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 5870


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara587",
                                     "porta": PORTA})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                elif self.path == "/api/modalidades":
                    self._json(200, {
                        chave: {"nome": m["nome"],
                                "itens": [{"id": i, "rotulo": r}
                                          for i, r in m["itens"]]}
                        for chave, m in sorted(core.MODALIDADES.items())})
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroRadicais as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 1_000_000:
                    raise core.ErroRadicais("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if self.path == "/api/analisar":
                    dados = corpo.get("dados") or corpo
                    hoje = corpo.get("hoje") or core.HOJE_DEMO.isoformat()
                    if not dados.get("aventuras") and not dados.get("equipamentos"):
                        dados = core.dados_demo()
                    self._json(200, core.analisar(dados, hoje))
                elif self.path == "/api/checklist":
                    self._json(200, core.avaliar_checklist(
                        corpo["modalidade"], corpo.get("marcados") or []))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (core.ErroRadicais, KeyError, TypeError, ValueError) as e:
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 587 Esportes Radicais em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
