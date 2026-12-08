import tempfile
import unittest
from pathlib import Path

from src.excecoes import ErroDeNegocio
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_conteudos import RepoConteudos
from src.services.servico_conteudos import ServicoConteudos


class DisciplinaFalsa:
    def __init__(self, nome):
        self.nome = nome


class RepoDisciplinasFalso:
    """Só o que o serviço usa; evita depender da trilha da Pessoa 2."""

    def __init__(self, disciplinas):
        self._disciplinas = disciplinas

    def buscar(self, id):
        return self._disciplinas.get(id)


class TestServicoConteudos(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        repo = RepoConteudos(ArmazenamentoJSON(Path(self._tmp.name)))
        disciplinas = RepoDisciplinasFalso({1: DisciplinaFalsa("POO")})
        self.servico = ServicoConteudos(repo, disciplinas)

    def test_adicionar(self):
        conteudo = self.servico.adicionar(1, "  Herança ")
        self.assertEqual(conteudo.id, 1)
        self.assertEqual(conteudo.titulo, "Herança")

    def test_adicionar_titulo_vazio(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.adicionar(1, "  ")

    def test_adicionar_disciplina_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.adicionar(50, "Herança")

    def test_listar_todos_e_por_disciplina(self):
        self.servico.adicionar(1, "A")
        self.assertEqual(len(self.servico.listar()), 1)
        self.assertEqual(len(self.servico.listar(1)), 1)
        self.assertEqual(self.servico.listar(2), [])

    def test_buscar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.buscar(9)

    def test_atualizar(self):
        self.servico.adicionar(1, "A")
        self.servico.atualizar(1, "Novo")
        self.assertEqual(self.servico.buscar(1).titulo, "Novo")

    def test_atualizar_titulo_vazio_mantem_o_anterior(self):
        self.servico.adicionar(1, "A")
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(1, "")
        self.assertEqual(self.servico.buscar(1).titulo, "A")

    def test_atualizar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(9, "x")

    def test_remover(self):
        self.servico.adicionar(1, "A")
        self.servico.remover(1)
        self.assertEqual(self.servico.listar(), [])

    def test_remover_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.remover(9)

    def test_nome_disciplina(self):
        self.assertEqual(self.servico.nome_disciplina(1), "POO")
        self.assertEqual(self.servico.nome_disciplina(7), "Disciplina desconhecida")


if __name__ == "__main__":
    unittest.main()
