import tempfile
import unittest

from src.excecoes import ErroDeNegocio
from src.models.disciplina import Disciplina
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_avaliacoes import RepoAvaliacoes
from src.repositories.repo_conteudos import RepoConteudos
from src.repositories.repo_disciplinas import RepoDisciplinas
from src.services.servico_avaliacoes import ServicoAvaliacoes
from src.services.servico_disciplinas import ServicoDisciplinas
from tests.services.test_servico_disciplinas import RepoDesvinculavelFalso


class TestServicoAvaliacoes(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arm = ArmazenamentoJSON(pasta.name)
        self.repo = RepoAvaliacoes(self.arm)
        self.disciplinas = RepoDisciplinas(self.arm)
        self.disciplinas.adicionar(Disciplina(None, "POO"))
        self.disciplinas.adicionar(Disciplina(None, "Banco de Dados"))
        self.servico = ServicoAvaliacoes(self.repo, self.disciplinas)

    def test_crud_e_filtro(self):
        a = self.servico.adicionar(1, 1, 1, 6)
        self.servico.adicionar(2, 1, 2, 8)
        self.assertEqual(len(self.servico.listar()), 2)
        self.assertEqual(len(self.servico.listar(1)), 1)
        self.assertEqual(self.servico.buscar(a.id).nota_unidade, 7)
        self.assertEqual(self.servico.atualizar(a.id, 2, 8).nota_unidade, 10)
        self.servico.remover(a.id)
        self.assertEqual(self.servico.listar(1), [])

    def test_media_exige_duas_unidades(self):
        self.assertIsNone(self.servico.media_geral(1))
        self.servico.adicionar(1, 1, 2, 8)
        self.assertIsNone(self.servico.media_geral(1))
        self.servico.adicionar(1, 2, 1, 5)
        self.assertEqual(self.servico.media_geral(1), 8)

    def test_duplicidade(self):
        self.servico.adicionar(1, 1, 1, 1)
        with self.assertRaisesRegex(ErroDeNegocio, "Já existe"):
            self.servico.adicionar(1, 1, 2, 2)
        self.assertEqual(len(self.servico.listar(1)), 1)

    def test_disciplina_obrigatoria(self):
        for id in (None, 0, True, 999):
            with self.subTest(id=id), self.assertRaises(ErroDeNegocio):
                self.servico.adicionar(id, 1, 1, 1)

    def test_atualizacao_invalida_preserva_notas(self):
        a = self.servico.adicionar(1, 1, 1, 6)
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(a.id, 2, 9)
        self.assertEqual(self.servico.buscar(a.id).para_dict(), a.para_dict())

    def test_registros_inexistentes(self):
        for operacao in (lambda: self.servico.buscar(99),
                         lambda: self.servico.atualizar(99, 1, 1),
                         lambda: self.servico.remover(99)):
            with self.assertRaises(ErroDeNegocio):
                operacao()

    def test_cascata_do_servico_disciplinas(self):
        a = self.servico.adicionar(1, 1, 1, 6)
        servico_disc = ServicoDisciplinas(
            self.disciplinas, RepoConteudos(self.arm), self.repo,
            RepoDesvinculavelFalso(), RepoDesvinculavelFalso(),
        )
        servico_disc.remover(1)
        self.assertIsNone(self.servico.buscar(a.id).disciplina_id)
        self.assertEqual(self.servico.nome_disciplina(None), "Disciplina removida")
        self.assertIsNone(self.servico.media_geral(None))
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(a.id, 2, 8)
        self.servico.remover(a.id)

    def test_ids_invalidos_nao_alteram_registro(self):
        a = self.servico.adicionar(1, 1, 1, 6)
        for id_invalido in (True, False, 1.0, "1", None, 0, -1):
            with self.subTest(id=id_invalido):
                with self.assertRaises(ErroDeNegocio):
                    self.servico.buscar(id_invalido)
                with self.assertRaises(ErroDeNegocio):
                    self.servico.atualizar(id_invalido, 2, 8)
                with self.assertRaises(ErroDeNegocio):
                    self.servico.remover(id_invalido)
        self.assertEqual(self.servico.buscar(a.id).para_dict(), a.para_dict())

    def test_filtro_e_nome_com_id_invalido(self):
        self.servico.adicionar(1, 1, 1, 6)
        for id_invalido in (True, 1.0, "1", 0, -1):
            with self.subTest(id=id_invalido):
                with self.assertRaises(ErroDeNegocio):
                    self.servico.listar(id_invalido)
                self.assertEqual(self.servico.nome_disciplina(id_invalido),
                                 "Disciplina desconhecida")
        self.assertEqual(len(self.servico.listar(None)), 1)

    def test_media_zero_e_unidades_em_ordem_inversa(self):
        self.servico.adicionar(1, 2, 0, 0)
        self.assertIsNone(self.servico.media_geral(1))
        self.servico.adicionar(1, 1, 0, 0)
        self.assertEqual(self.servico.media_geral(1), 0)

    def test_notas_nao_finitas_nao_sao_salvas(self):
        a = self.servico.adicionar(1, 1, 1, 6)
        for valor in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    self.servico.adicionar(1, 2, valor, 6)
                with self.assertRaises(ErroDeNegocio):
                    self.servico.atualizar(a.id, 2, valor)
        self.assertEqual(len(self.servico.listar()), 1)
        self.assertEqual(self.servico.buscar(a.id).para_dict(), a.para_dict())
