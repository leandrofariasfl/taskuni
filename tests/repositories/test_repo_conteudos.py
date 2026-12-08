import tempfile
import unittest
from pathlib import Path

from src.models.conteudo import Conteudo
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_conteudos import RepoConteudos


class TestRepoConteudos(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.arm = ArmazenamentoJSON(Path(self._tmp.name))
        self.repo = RepoConteudos(self.arm)

    def test_arquivo_se_chama_conteudos(self):
        self.repo.adicionar(Conteudo(None, 1, "Herança"))
        self.assertTrue((Path(self._tmp.name) / "conteudos.json").exists())

    def test_adicionar_e_buscar(self):
        self.repo.adicionar(Conteudo(None, 1, "Herança"))
        conteudo = self.repo.buscar(1)
        self.assertIsInstance(conteudo, Conteudo)
        self.assertEqual(conteudo.titulo, "Herança")
        self.assertEqual(conteudo.disciplina_id, 1)

    def test_le_o_formato_do_json_antigo(self):
        self.arm.gravar("conteudos", [{"id": 4, "disciplina_id": 2, "titulo": "Listas"}])
        self.assertEqual(self.repo.buscar(4).titulo, "Listas")

    def test_listar_por_disciplina(self):
        self.repo.adicionar(Conteudo(None, 1, "A"))
        self.repo.adicionar(Conteudo(None, 2, "B"))
        self.repo.adicionar(Conteudo(None, 1, "C"))
        titulos = [c.titulo for c in self.repo.listar_por_disciplina(1)]
        self.assertEqual(titulos, ["A", "C"])

    def test_remover_por_disciplina(self):
        self.repo.adicionar(Conteudo(None, 1, "A"))
        self.repo.adicionar(Conteudo(None, 2, "B"))
        self.repo.adicionar(Conteudo(None, 1, "C"))
        self.repo.remover_por_disciplina(1)
        self.assertEqual([c.titulo for c in self.repo.listar()], ["B"])

    def test_remover_por_disciplina_sem_conteudos_nao_quebra(self):
        self.repo.remover_por_disciplina(99)
        self.assertEqual(self.repo.listar(), [])


if __name__ == "__main__":
    unittest.main()
