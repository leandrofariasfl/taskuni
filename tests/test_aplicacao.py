import tempfile
import unittest
from pathlib import Path

from src.aplicacao import Aplicacao


class TestAplicacao(unittest.TestCase):
    def test_monta_o_sistema_com_pasta_temporaria(self):
        with tempfile.TemporaryDirectory() as pasta:
            aplicacao = Aplicacao(Path(pasta))
            self.assertIsNotNone(aplicacao)


if __name__ == "__main__":
    unittest.main()
