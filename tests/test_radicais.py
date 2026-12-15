import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from radicais import core, server  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
HOJE = date(2026, 12, 15)


class TestChecklist(unittest.TestCase):
    def test_pct_e_bloqueios_trilha(self):
        c = core.avaliar_checklist(
            "trilha", ["agua", "comida", "primeiros_socorros",
                       "mapa_offline", "roupa_chuva", "calcado"])
        self.assertEqual((c["concluidos"], c["total_itens"]), (6, 8))
        self.assertEqual(c["pct"], 75.0)
        self.assertEqual(c["bloqueios"],
                         ["Lanterna", "Avisar um contato do roteiro"])
        self.assertFalse(c["checklist_completo"])

    def test_completo_nao_e_garantia(self):
        todos = [i for i, _ in core.MODALIDADES["escalada"]["itens"]]
        c = core.avaliar_checklist("escalada", todos)
        self.assertEqual(c["pct"], 100.0)
        self.assertTrue(c["checklist_completo"])
        self.assertIn("não avalia risco real", c["ressalva"])

    def test_vazio_zero_pct(self):
        c = core.avaliar_checklist("rafting", [])
        self.assertEqual(c["pct"], 0.0)
        self.assertEqual(len(c["bloqueios"]), 7)

    def test_duplicados_contam_uma_vez(self):
        c = core.avaliar_checklist("rapel", ["capacete", "capacete", "luvas"])
        self.assertEqual(c["concluidos"], 2)

    def test_item_desconhecido_erro(self):
        with self.assertRaises(core.ErroRadicais):
            core.avaliar_checklist("trilha", ["paraquedas"])

    def test_modalidade_desconhecida_e_aliases(self):
        with self.assertRaises(core.ErroRadicais):
            core.avaliar_checklist("surf", [])
        self.assertEqual(core.normalizar_modalidade("MTB"), "mountain_bike")
        self.assertEqual(core.normalizar_modalidade("mountain-bike"),
                         "mountain_bike")
        self.assertEqual(core.normalizar_modalidade(" Trekking "), "trilha")

    def test_todas_modalidades_tem_itens(self):
        self.assertEqual(sorted(core.MODALIDADES),
                         ["escalada", "mountain_bike", "rafting", "rapel",
                          "trilha"])
        for m in core.MODALIDADES.values():
            self.assertGreaterEqual(len(m["itens"]), 7)


class TestEquipamentos(unittest.TestCase):
    def test_vencida_pela_data_informada(self):
        e = core.avaliar_equipamento(
            {"nome": "Corda", "ultima_revisao": "2026-06-15",
             "intervalo_revisao_dias": 180}, HOJE)
        self.assertEqual(e["proxima_revisao_calculada"], "2026-12-12")
        self.assertEqual(e["dias_ate_revisao"], -3)
        self.assertEqual(e["status_revisao_informada"], "vencida")

    def test_fronteiras_0_30_31(self):
        base = {"nome": "X", "ultima_revisao": "2026-12-15"}
        for intervalo, esperado in ((30, "vence_em_ate_30_dias"),
                                    (31, "em_dia")):
            e = core.avaliar_equipamento(
                dict(base, intervalo_revisao_dias=intervalo), HOJE)
            self.assertEqual(e["status_revisao_informada"], esperado)
        e = core.avaliar_equipamento(
            {"nome": "X", "ultima_revisao": "2026-11-15",
             "intervalo_revisao_dias": 30}, HOJE)
        self.assertEqual(e["dias_ate_revisao"], 0)
        self.assertEqual(e["status_revisao_informada"], "vence_em_ate_30_dias")

    def test_intervalo_invalido(self):
        for intervalo in (0, -5, "90", True, None):
            with self.assertRaises(core.ErroRadicais):
                core.avaliar_equipamento(
                    {"nome": "X", "ultima_revisao": "2026-12-01",
                     "intervalo_revisao_dias": intervalo}, HOJE)

    def test_data_invalida_e_sem_nome(self):
        with self.assertRaises(core.ErroRadicais):
            core.avaliar_equipamento(
                {"nome": "X", "ultima_revisao": "15/12/2026",
                 "intervalo_revisao_dias": 90}, HOJE)
        with self.assertRaises(core.ErroRadicais):
            core.avaliar_equipamento(
                {"nome": " ", "ultima_revisao": "2026-12-01",
                 "intervalo_revisao_dias": 90}, HOJE)


class TestAventurasEAnalise(unittest.TestCase):
    def test_status_por_distancia(self):
        casos = [("2026-12-14", "passada"), ("2026-12-15", "hoje"),
                 ("2027-01-14", "proxima_30_dias"), ("2027-01-15", "futura")]
        for data, esperado in casos:
            a = core.avaliar_aventura(
                {"nome": "A", "modalidade": "trilha", "data": data}, HOJE)
            self.assertEqual(a["status"], esperado, data)

    def test_participantes_invalido(self):
        with self.assertRaises(core.ErroRadicais):
            core.avaliar_aventura(
                {"nome": "A", "modalidade": "trilha", "data": "2026-12-20",
                 "participantes": 0}, HOJE)

    def test_demo_numeros_exatos(self):
        d = core.demo()
        self.assertEqual(d["hoje"], "2026-12-15")
        self.assertEqual(d["aventuras"]["total"], 4)
        self.assertEqual(d["aventuras"]["proximas_30_dias"], 3)
        self.assertEqual(d["aventuras"]["checklists_completos"], 1)
        self.assertEqual(d["equipamentos"]["revisoes_vencidas"], 2)
        self.assertEqual(d["equipamentos"]["revisoes_vencendo_30_dias"], 2)
        self.assertEqual(d["equipamentos"]["em_dia"], 2)
        self.assertEqual(len(d["bloqueios"]), 2)
        self.assertEqual(d["bloqueios"][0]["aventura"],
                         "Trilha do Pico Fictício")
        self.assertEqual(len(d["alertas_organizacionais"]), 6)
        self.assertIn("não substitui instrução profissional", d["ressalva"])

    def test_ordenacao_aventuras_e_equipamentos(self):
        d = core.demo()
        datas = [a["data"] for a in d["aventuras"]["lista"]]
        self.assertEqual(datas, sorted(datas))
        revisoes = [e["proxima_revisao_calculada"]
                    for e in d["equipamentos"]["lista"]]
        self.assertEqual(revisoes, sorted(revisoes))
        self.assertEqual(d["equipamentos"]["lista"][0]["nome"],
                         "Lanterna de trilha (exemplo)")

    def test_passada_nao_gera_bloqueio(self):
        d = core.analisar({"aventuras": [
            {"nome": "Antiga", "modalidade": "trilha", "data": "2026-12-01",
             "checklist_marcados": []}], "equipamentos": []}, HOJE)
        self.assertEqual(d["bloqueios"], [])
        self.assertEqual(d["alertas_organizacionais"], [])

    def test_analisar_vazio_erro(self):
        with self.assertRaises(core.ErroRadicais):
            core.analisar({"aventuras": [], "equipamentos": []}, HOJE)
        with self.assertRaises(core.ErroRadicais):
            core.analisar([], HOJE)

    def test_demo_deterministica_e_exemplo_espelha(self):
        self.assertEqual(core.demo(), core.demo())
        with open(os.path.join(RAIZ, "exemplo", "aventura.json"),
                  encoding="utf-8") as f:
            exemplo = json.load(f)
        self.assertEqual(exemplo, core.dados_demo())
        self.assertEqual(core.analisar(exemplo, HOJE)["bloqueios"],
                         core.demo()["bloqueios"])

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertIn("75,0%", svg)
        self.assertIn("57,1%", svg)
        self.assertIn("não avalia risco real", svg)
        with open(os.path.join(RAIZ, "assets", "grafico.svg"),
                  encoding="utf-8") as f:
            self.assertEqual(f.read(), svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0),
                                           server.fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, caminho, corpo):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}{caminho}",
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_health_exato(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara587", "porta": 5870})
        self.assertEqual(server.PORTA, 5870)

    def test_pagina_mochila(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("mochila", corpo)
        self.assertIn("plastificado", corpo)
        self.assertIn("não avalia risco real", corpo)

    def test_demo_api(self):
        status, corpo = self._get("/api/demo")
        d = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(d["aventuras"]["total"], 4)
        self.assertEqual(len(d["modalidades_disponiveis"]), 5)

    def test_post_analisar(self):
        status, d = self._post("/api/analisar",
                               {"dados": core.dados_demo(),
                                "hoje": "2026-12-15"})
        self.assertEqual(status, 200)
        self.assertEqual(d["equipamentos"]["revisoes_vencidas"], 2)

    def test_post_checklist(self):
        status, c = self._post("/api/checklist",
                               {"modalidade": "trilha",
                                "marcados": ["agua", "comida"]})
        self.assertEqual(status, 200)
        self.assertEqual(c["pct"], 25.0)
        self.assertIn("Lanterna", c["bloqueios"])

    def test_post_invalido_400_e_rota_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/checklist",
                       {"modalidade": "surf", "marcados": []})
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/inexistente")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
