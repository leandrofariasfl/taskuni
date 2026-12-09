import io
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.interface.menu_avaliacoes import MenuAvaliacoes
from src.models.disciplina import Disciplina
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_avaliacoes import RepoAvaliacoes
from src.repositories.repo_disciplinas import RepoDisciplinas
from src.services.servico_avaliacoes import ServicoAvaliacoes


class TestMenuAvaliacoes(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        arm = ArmazenamentoJSON(pasta.name)
        disciplinas = RepoDisciplinas(arm)
        disciplinas.adicionar(Disciplina(None, "POO"))
        self.servico = ServicoAvaliacoes(RepoAvaliacoes(arm), disciplinas)
        self.menu = MenuAvaliacoes(self.servico)

    def rodar(self, entradas):
        saida = io.StringIO()
        with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
            self.menu.executar()
        return saida.getvalue()

    def test_fluxo_completo(self):
        saida = self.rodar(["1", "1", "1", "1,5", "6", "1", "1", "2", "2", "8",
            "2", "5", "1", "3", "1", "2", "8", "5", "1", "4", "2", "0"])
        for trecho in ("Avaliação registrada", "Disciplina: POO", "Média geral da disciplina: 8.8",
                       "Avaliação atualizada", "Média geral da disciplina: 10.0", "Avaliação removida"):
            self.assertIn(trecho, saida)
        self.assertEqual(len(self.servico.listar()), 1)

    def test_entradas_invalidas(self):
        saida = self.rodar(["9", "1", "abc", "1", "1", "1", "abc",
                            "1", "1", "1", "3", "8", "0"])
        for trecho in ("Opção inválida", "ID inválido", "Nota inválida", "entre 0 e 2"):
            self.assertIn(trecho, saida)
        self.assertEqual(self.servico.listar(), [])

    def test_lista_e_media_sem_notas(self):
        saida = self.rodar(["2", "5", "1", "0"])
        self.assertIn("Nenhuma avaliação registrada", saida)
        self.assertIn("Ainda não há notas das duas unidades", saida)
