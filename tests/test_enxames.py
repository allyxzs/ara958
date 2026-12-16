import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from enxames.core import grafico_svg, simular, validar
from enxames.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_valores_fixos(self):
        r = simular()
        self.assertTrue(r["simulacao"])
        self.assertIn("SIMULAÇÃO", r["aviso"])
        self.assertEqual(r["data_referencia"], "2026-12-16")
        self.assertEqual(r["resumo"]["entregas"], 96)
        self.assertEqual(r["resumo"]["cobertura_pct"], 31.4)
        self.assertEqual(r["resumo"]["robos_ativos"], 31)
        self.assertEqual(r["resumo"]["robos_falhos"], 5)

    def test_deterministico_mesma_seed(self):
        a, b = simular(), simular()
        self.assertEqual(a["resumo"], b["resumo"])
        self.assertEqual(a["serie"], b["serie"])
        self.assertEqual(a["quadros"], b["quadros"])

    def test_seed_diferente_muda_o_enxame(self):
        self.assertNotEqual(
            simular({"seed": 1})["quadros"][-1],
            simular({"seed": 2})["quadros"][-1],
        )

    def test_falhas_param_unidades_e_enxame_segue(self):
        sem_falha = simular({"falhas": 0})
        com_falha = simular({"falhas": 20})
        self.assertEqual(sem_falha["resumo"]["robos_falhos"], 0)
        self.assertEqual(com_falha["resumo"]["robos_falhos"], 20)
        self.assertGreater(com_falha["resumo"]["entregas"], 0)
        self.assertLess(
            com_falha["resumo"]["entregas"], sem_falha["resumo"]["entregas"])

    def test_feromonio_e_cobertura_emergem(self):
        r = simular()
        self.assertGreater(r["resumo"]["feromonio_max"], 0)
        self.assertGreater(r["resumo"]["celulas_com_feromonio"], 0)
        coberturas = [s["cobertura_pct"] for s in r["serie"]]
        self.assertEqual(coberturas, sorted(coberturas))  # nunca diminui
        entregas = [s["entregas"] for s in r["serie"]]
        self.assertEqual(entregas, sorted(entregas))

    def test_quadros_para_animacao(self):
        r = simular()
        self.assertEqual(r["quadros"][0]["passo"], 0)
        self.assertEqual(r["quadros"][-1]["passo"], 400)
        self.assertEqual(len(r["quadros"][0]["robos"]), 36)
        for x, y, carregando, ativo in r["quadros"][-1]["robos"]:
            self.assertTrue(0 <= x <= 100 and 0 <= y <= 70)
            self.assertIn(carregando, (0, 1))
            self.assertIn(ativo, (0, 1))

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            validar({"n_robos": 0})
        with self.assertRaises(ValueError):
            validar({"n_robos": 10, "falhas": 10})
        with self.assertRaises(ValueError):
            validar({"passos": 99999})
        with self.assertRaises(ValueError):
            validar({"desconhecido": 1})

    def test_grafico_deterministico(self):
        svg = grafico_svg()
        self.assertEqual(svg, grafico_svg())
        self.assertIn("<svg", svg)
        self.assertIn("96 entregas", svg)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["agente"], "ara958")
        self.assertEqual(dados["porta"], 9580)
        self.assertTrue(dados["simulacao"])

    def test_demo(self):
        _, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(dados["resumo"]["entregas"], 96)
        self.assertTrue(dados["quadros"])

    def test_post_simular(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps({"n_robos": 12, "falhas": 2, "passos": 200}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido) as r:
            dados = json.loads(r.read().decode("utf-8"))
        self.assertEqual(dados["resumo"]["robos_falhos"], 2)
        self.assertEqual(dados["parametros"]["n_robos"], 12)

    def test_post_invalido_e_rota_desconhecida(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps({"n_robos": 0}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)

    def test_pagina_formigueiro(self):
        _, html = self._get("/")
        self.assertIn("Formigueiro", html)
        self.assertIn("formigas-robô", html)
        self.assertIn("SIMULAÇÃO", html)
        self.assertIn("127.0.0.1:9580", html)


if __name__ == "__main__":
    unittest.main()
