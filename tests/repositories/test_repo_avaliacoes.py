import tempfile
import unittest

from src.models.avaliacao import Avaliacao
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_avaliacoes import RepoAvaliacoes


class TestRepoAvaliacoes(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arm = ArmazenamentoJSON(pasta.name)
        self.repo = RepoAvaliacoes(self.arm)

    def test_crud_e_recuperacao(self):
        a = self.repo.adicionar(Avaliacao(None, 1, 1, 1.5, 6))
        self.assertEqual(a.id, 1)
        novo_repo = RepoAvaliacoes(self.arm)
        self.assertEqual(novo_repo.buscar(a.id).para_dict(), a.para_dict())
        a.me = 2
        novo_repo.atualizar(a)
        self.assertEqual(self.repo.listar()[0].me, 2)
        novo_repo.remover(a.id)
        self.assertIsNone(self.repo.buscar(a.id))

    def test_json_antigo(self):
        self.arm.gravar("avaliacoes", [{"id": 4, "disciplina_id": 1,
            "titulo": "UP2", "unidade": 2, "me": 1.5, "principal": 6}])
        a = self.repo.buscar(4)
        self.assertEqual(a.nota_unidade, 7.5)
        self.repo.atualizar(a)
        self.assertEqual(self.arm.carregar("avaliacoes"), [a.para_dict()])

    def test_desvincular_preserva_historico(self):
        a = self.repo.adicionar(Avaliacao(None, 1, 1, 2, 8))
        b = self.repo.adicionar(Avaliacao(None, 2, 1, 1, 7))
        self.repo.desvincular_disciplina(1)
        self.assertIsNone(self.repo.buscar(a.id).disciplina_id)
        self.assertEqual(self.repo.buscar(a.id).nota_unidade, 10)
        self.assertEqual(self.repo.listar_por_disciplina(2)[0].id, b.id)
        self.assertEqual(self.repo.listar_por_disciplina(1), [])
