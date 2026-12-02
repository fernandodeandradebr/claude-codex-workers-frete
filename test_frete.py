import unittest
from regras import diferenca, pedagio, peso, situacao, tarifa


class TestFrete(unittest.TestCase):
    def test_peso(self):
        self.assertEqual(peso.calcular(8, 10), 10)
        self.assertEqual(peso.calcular(9, 4), 9)

    def test_tarifa(self):
        self.assertEqual(tarifa.calcular(10, 350), 3500)
        self.assertEqual(tarifa.calcular(0, 120), 0)

    def test_pedagio(self):
        self.assertEqual(pedagio.calcular([200, 300]), 500)
        self.assertEqual(pedagio.calcular([]), 0)

    def test_diferenca(self):
        self.assertEqual(diferenca.calcular(4200, 4000), 200)
        self.assertEqual(diferenca.calcular(3800, 4000), -200)

    def test_situacao(self):
        for delta, esperado in [(20, "ok"), (-20, "ok"), (-21, "revisar"), (21, "revisar")]:
            self.assertEqual(situacao.calcular(delta, 20), esperado)

    def test_fatura(self):
        previsto = tarifa.calcular(peso.calcular(8, 10), 350) + pedagio.calcular([500])
        self.assertEqual(previsto, 4000)
        self.assertEqual(situacao.calcular(diferenca.calcular(4200, previsto), 20), "revisar")
