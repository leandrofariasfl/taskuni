import tempfile
import unittest
from pathlib import Path

from src.excecoes import ErroDeNegocio
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repositorio import Repositorio
from tests.ajudantes import ItemFalso, RepoFalso


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.arm = ArmazenamentoJSON(Path(self._tmp.name))
        self.repo = RepoFalso(self.arm)

    def test_classe_abstrata_nao_instancia(self):
        with self.assertRaises(TypeError):
            Repositorio(self.arm)

    def test_listar_vazio(self):
        self.assertEqual(self.repo.listar(), [])

    def test_adicionar_define_id_1_e_devolve_a_entidade(self):
        item = ItemFalso(None, "a")
        devolvido = self.repo.adicionar(item)
        self.assertIs(devolvido, item)
        self.assertEqual(item.id, 1)

    def test_ids_sao_sequenciais(self):
        ids = [self.repo.adicionar(ItemFalso(None, n)).id for n in "abc"]
        self.assertEqual(ids, [1, 2, 3])

    def test_proximo_id_e_maior_id_mais_um_mesmo_com_buracos(self):
        for nome in "abc":
            self.repo.adicionar(ItemFalso(None, nome))
        self.repo.remover(1)
        self.assertEqual(self.repo.adicionar(ItemFalso(None, "d")).id, 4)

    def test_nao_adiciona_entidade_que_ja_tem_id(self):
        with self.assertRaises(ErroDeNegocio):
            self.repo.adicionar(ItemFalso(5, "a"))

    def test_dados_ficam_gravados_no_json(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        self.assertEqual(self.arm.carregar("itens"), [{"id": 1, "nome": "a"}])

    def test_outro_repositorio_enxerga_os_dados(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        outro = RepoFalso(ArmazenamentoJSON(Path(self._tmp.name)))
        self.assertEqual([i.nome for i in outro.listar()], ["a"])

    def test_listar_devolve_entidades(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        self.assertIsInstance(self.repo.listar()[0], ItemFalso)

    def test_alterar_a_lista_devolvida_nao_altera_o_repositorio(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        self.repo.listar().clear()
        self.assertEqual(len(self.repo.listar()), 1)

    def test_buscar(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        self.assertEqual(self.repo.buscar(1).nome, "a")
        self.assertIsNone(self.repo.buscar(99))

    def test_atualizar(self):
        item = self.repo.adicionar(ItemFalso(None, "a"))
        item.nome = "novo"
        self.repo.atualizar(item)
        self.assertEqual(self.repo.buscar(1).nome, "novo")
        self.assertEqual(len(self.repo.listar()), 1)

    def test_atualizar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.repo.atualizar(ItemFalso(99, "x"))

    def test_atualizar_entidade_sem_id(self):
        with self.assertRaises(ErroDeNegocio):
            self.repo.atualizar(ItemFalso(None, "x"))

    def test_remover(self):
        self.repo.adicionar(ItemFalso(None, "a"))
        self.repo.remover(1)
        self.assertEqual(self.repo.listar(), [])

    def test_remover_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.repo.remover(99)


if __name__ == "__main__":
    unittest.main()
