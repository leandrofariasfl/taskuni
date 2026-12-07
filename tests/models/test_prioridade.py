import dataclasses
import unittest

from src.models.prioridade import Prioridade


class TestPrioridade(unittest.TestCase):
    def test_e_um_dataclass(self):
        self.assertTrue(dataclasses.is_dataclass(Prioridade))

    def test_campos(self):
        nomes = [c.name for c in dataclasses.fields(Prioridade)]
        self.assertEqual(nomes, ["importancia", "urgencia", "pontuacao", "faixa"])

    def test_e_imutavel(self):
        prioridade = Prioridade(3, 5, 8, "alta")
        with self.assertRaises(dataclasses.FrozenInstanceError):
            prioridade.pontuacao = 1

    def test_igualdade_por_valor(self):
        self.assertEqual(Prioridade(3, 5, 8, "alta"), Prioridade(3, 5, 8, "alta"))


if __name__ == "__main__":
    unittest.main()
