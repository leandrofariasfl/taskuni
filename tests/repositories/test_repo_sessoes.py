import tempfile
import unittest
from pathlib import Path

from src.models.sessao_estudo import SessaoEstudo
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_sessoes import RepoSessoes


class TestRepoSessoes(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = RepoSessoes(ArmazenamentoJSON(Path(self._tmp.name)))

    def _sessao(self, disciplina_id):
        return SessaoEstudo(None, "academica", disciplina_id, "POO", 60, "2026-10-05")

    def test_adicionar_e_listar_recria_a_entidade(self):
        self.repo.adicionar(self._sessao(1))
        self.repo.adicionar(self._sessao(1))  # a 2ª leitura passa por _entidade_de
        self.assertEqual(len(self.repo.listar()), 2)

    def test_desvincular_disciplina(self):
        self.repo.adicionar(self._sessao(1))
        self.repo.adicionar(self._sessao(1))
        self.repo.adicionar(self._sessao(2))

        self.repo.desvincular_disciplina(1)

        ids = [s.disciplina_id for s in self.repo.listar()]
        self.assertEqual(ids, [None, None, 2])

    def test_desvincular_disciplina_sem_sessoes_nao_quebra(self):
        self.repo.desvincular_disciplina(99)
        self.assertEqual(self.repo.listar(), [])