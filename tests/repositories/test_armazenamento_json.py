import json
import tempfile
import unittest
from pathlib import Path

from src.repositories.armazenamento_json import ArmazenamentoJSON


class TestArmazenamentoJSON(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.pasta = Path(self._tmp.name) / "dados"  # ainda não existe
        self.arm = ArmazenamentoJSON(self.pasta)

    def test_carregar_arquivo_inexistente_devolve_lista_vazia(self):
        self.assertEqual(self.arm.carregar("itens"), [])

    def test_gravar_e_carregar(self):
        dados = [{"id": 1, "nome": "POO"}]
        self.arm.gravar("itens", dados)
        self.assertEqual(self.arm.carregar("itens"), dados)

    def test_gravar_cria_a_pasta(self):
        self.arm.gravar("itens", [])
        self.assertTrue(self.pasta.is_dir())

    def test_gravar_preserva_acentos_no_arquivo(self):
        self.arm.gravar("itens", [{"nome": "Programação"}])
        texto = (self.pasta / "itens.json").read_text(encoding="utf-8")
        self.assertIn("Programação", texto)

    def test_arquivo_corrompido_vira_backup_e_devolve_lista_vazia(self):
        self.pasta.mkdir()
        (self.pasta / "itens.json").write_text("{isso nao e json", encoding="utf-8")

        self.assertEqual(self.arm.carregar("itens"), [])
        self.assertFalse((self.pasta / "itens.json").exists())
        self.assertTrue((self.pasta / "itens.corrompido.json").exists())

    def test_gravar_nao_deixa_arquivo_temporario(self):
        self.arm.gravar("itens", [{"id": 1}])
        nomes = [p.name for p in self.pasta.iterdir()]
        self.assertEqual(nomes, ["itens.json"])

    def test_falha_ao_gravar_preserva_o_arquivo_anterior(self):
        original = [{"id": 1}]
        self.arm.gravar("itens", original)

        with self.assertRaises(TypeError):
            self.arm.gravar("itens", [{"id": {1, 2}}])  # set não vira JSON

        self.assertEqual(self.arm.carregar("itens"), original)
        self.assertEqual([p.name for p in self.pasta.iterdir()], ["itens.json"])

    def test_arquivos_sao_independentes(self):
        self.arm.gravar("a", [{"id": 1}])
        self.arm.gravar("b", [{"id": 2}])
        self.assertEqual(self.arm.carregar("a"), [{"id": 1}])
        self.assertEqual(self.arm.carregar("b"), [{"id": 2}])


if __name__ == "__main__":
    unittest.main()
