import os
import tempfile
import unittest
from analitzador import AnalitzadorQualitat
from fitxers import ErrorValidacio, llegir_fitxer
from models import Enllac, MostraXarxa


class TestAnalitzadorQualitat(unittest.TestCase):
    def test_optim_sense_perdua(self):
        e = Enllac("A")
        for seq, rtt in [(1, 20), (2, 30), (3, 40)]:
            e.afegir_mostra(MostraXarxa("A", seq, 1, rtt))
        res = AnalitzadorQualitat(e).analitzar()
        self.assertEqual(res["metriques"]["rtt_mitja_ms"], 30.0)
        self.assertEqual(res["metriques"]["jitter_ms"], 10.0)
        self.assertEqual(res["qualitat"], "Òptim")

    def test_tres_perdues_cap_resposta(self):
        e = Enllac("B")
        for seq in [1, 2, 3]:
            e.afegir_mostra(MostraXarxa("B", seq, 0, None))
        res = AnalitzadorQualitat(e).analitzar()
        self.assertEqual(res["qualitat"], "Crític")
        self.assertEqual(len(res["incidencies"]["rafegues"]), 1)
        self.assertIsNone(res["metriques"]["rtt_mitja_ms"])
        self.assertIsNone(res["metriques"]["jitter_ms"])

    def test_una_unica_resposta(self):
        e = Enllac("C")
        e.afegir_mostra(MostraXarxa("C", 1, 1, 20.0))
        res = AnalitzadorQualitat(e).analitzar()
        self.assertIsNone(res["metriques"]["jitter_ms"])
        self.assertIn("provisional", res["recomanacio"])

    def test_rtt_negatiu_error(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("enllac,sequencia,rebut,rtt_ms\nA,1,1,-5\n")
            ruta = f.name
        try:
            with self.assertRaises(ErrorValidacio):
                llegir_fitxer(ruta)
        finally:
            os.remove(ruta)

    def test_fitxer_inexistent_error(self):
        with self.assertRaises(ErrorValidacio):
            llegir_fitxer("fitxer_que_no_existeix.csv")


if __name__ == "__main__":
    unittest.main()