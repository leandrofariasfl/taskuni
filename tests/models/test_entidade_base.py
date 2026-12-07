import unittest

from src.excecoes import ErroDeNegocio
from src.models.entidade_base import EntidadeBase
from tests.ajudantes import ItemFalso


class TestEntidadeBase(unittest.TestCase):
    def test_classe_abstrata_nao_instancia(self):
        with self.assertRaises(TypeError):
            EntidadeBase(1)

    def test_filha_sem_metodos_abstratos_nao_instancia(self):
        class Incompleta(EntidadeBase):
            pass

        with self.assertRaises(TypeError):
            Incompleta(1)

    def test_id_e_somente_leitura(self):
        item = ItemFalso(1, "a")
        self.assertEqual(item.id, 1)
        with self.assertRaises(AttributeError):
            item.id = 2

    def test_id_pode_ser_none_para_entidade_nova(self):
        self.assertIsNone(ItemFalso(None, "a").id)

    def test_id_invalido_no_construtor(self):
        for valor in (0, -1, True, "1", 1.5):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    ItemFalso(valor, "a")

    def test_definir_id_em_entidade_nova(self):
        item = ItemFalso(None, "a")
        item.definir_id(7)
        self.assertEqual(item.id, 7)

    def test_definir_id_nao_sobrescreve(self):
        item = ItemFalso(1, "a")
        with self.assertRaises(ErroDeNegocio):
            item.definir_id(2)

    def test_definir_id_invalido(self):
        for valor in (0, -3, True, None):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    ItemFalso(None, "a").definir_id(valor)

    def test_igualdade_e_por_id(self):
        self.assertEqual(ItemFalso(1, "a"), ItemFalso(1, "outro nome"))
        self.assertNotEqual(ItemFalso(1, "a"), ItemFalso(2, "a"))

    def test_entidades_novas_nao_sao_iguais_entre_si(self):
        self.assertNotEqual(ItemFalso(None, "a"), ItemFalso(None, "a"))

    def test_mesma_entidade_nova_e_igual_a_si_mesma(self):
        item = ItemFalso(None, "a")
        self.assertEqual(item, item)

    def test_classes_diferentes_com_mesmo_id_nao_sao_iguais(self):
        class Outro(ItemFalso):
            pass

        self.assertNotEqual(ItemFalso(1, "a"), Outro(1, "a"))


if __name__ == "__main__":
    unittest.main()
