import unittest

from src.excecoes import ErroDeNegocio
from src.models.avaliacao import Avaliacao


class TestAvaliacao(unittest.TestCase):
    def test_constantes_de_classe(self):
        self.assertEqual(Avaliacao.ME_MAX, 2)
        self.assertEqual(Avaliacao.PRINCIPAL_MAX, 8)

    def test_unidade_so_aceita_1_ou_2(self):
        for valor in (0, 3, "1", None, True):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Avaliacao(1, 1, valor, 1, 1)

    def test_unidade_e_somente_leitura(self):
        avaliacao = Avaliacao(1, 1, 1, 1, 1)
        with self.assertRaises(AttributeError):
            avaliacao.unidade = 2

    def test_limites_validos_de_me(self):
        for valor in (0, 1.5, 2):
            with self.subTest(valor=valor):
                self.assertEqual(Avaliacao(1, 1, 1, valor, 0).me, valor)

    def test_limites_invalidos_de_me(self):
        for valor in (-0.1, 2.1, 10, "1", None, True):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Avaliacao(1, 1, 1, valor, 0)

    def test_limites_validos_de_principal(self):
        for valor in (0, 6.5, 8):
            with self.subTest(valor=valor):
                self.assertEqual(Avaliacao(1, 1, 1, 0, valor).principal, valor)

    def test_limites_invalidos_de_principal(self):
        for valor in (-1, 8.1, 9, "5", None, False):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Avaliacao(1, 1, 1, 0, valor)

    def test_setters_validam(self):
        avaliacao = Avaliacao(1, 1, 1, 1, 1)
        with self.assertRaises(ErroDeNegocio):
            avaliacao.me = 5
        with self.assertRaises(ErroDeNegocio):
            avaliacao.principal = 9
        avaliacao.me = 2
        avaliacao.principal = 8
        self.assertEqual(avaliacao.nota_unidade, 10)

    def test_nota_da_unidade_e_derivada(self):
        avaliacao = Avaliacao(1, 1, 1, 1.8, 6.5)
        self.assertAlmostEqual(avaliacao.nota_unidade, 8.3)

    def test_nota_da_unidade_nao_e_salva(self):
        self.assertNotIn("nota_unidade", Avaliacao(1, 1, 1, 1, 1).para_dict())

    def test_disciplina_e_obrigatoria_na_criacao(self):
        for valor in (None, 0, True, "1"):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Avaliacao(None, valor, 1, 1, 1)

    def test_desvincular_disciplina(self):
        avaliacao = Avaliacao(1, 5, 1, 1, 1)
        avaliacao.desvincular_disciplina()
        self.assertIsNone(avaliacao.disciplina_id)

    def test_para_dict(self):
        self.assertEqual(
            Avaliacao(1, 2, 1, 1.5, 6).para_dict(),
            {"id": 1, "disciplina_id": 2, "unidade": 1, "me": 1.5, "principal": 6},
        )

    def test_ida_e_volta_do_dict(self):
        original = Avaliacao(1, 2, 2, 1.5, 6)
        copia = Avaliacao.de_dict(original.para_dict())
        self.assertEqual(original.para_dict(), copia.para_dict())

    def test_de_dict_aceita_avaliacao_sem_disciplina(self):
        # Depois de remover a disciplina, o JSON tem disciplina_id = None.
        # O construtor exige disciplina, mas de_dict precisa carregar assim mesmo.
        copia = Avaliacao.de_dict(
            {"id": 1, "disciplina_id": None, "unidade": 1, "me": 1, "principal": 5}
        )
        self.assertIsNone(copia.disciplina_id)
        self.assertEqual(copia.para_dict()["disciplina_id"], None)

    def test_de_dict_ignora_campos_desconhecidos(self):
        # Os JSONs antigos têm o campo "titulo" ("UP1").
        copia = Avaliacao.de_dict(
            {"id": 1, "disciplina_id": 2, "titulo": "UP1",
             "unidade": 1, "me": 1, "principal": 5}
        )
        self.assertEqual(copia.unidade, 1)

    def test_str(self):
        texto = str(Avaliacao(3, 1, 1, 1.8, 6.5))
        for trecho in ("UP1", "ME: 1.8/2", "Principal: 6.5/8", "Total: 8.3/10"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
