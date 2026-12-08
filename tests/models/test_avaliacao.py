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

    def test_desvincular_disciplina(self):
        avaliacao = Avaliacao(1, 5, 1, 1, 1)
        avaliacao.desvincular_disciplina()
        self.assertIsNone(avaliacao.disciplina_id)

    def test_para_dict(self):
        self.assertEqual(
            Avaliacao(1, 2, 1, 1.5, 6).para_dict(),
            {"id": 1, "disciplina_id": 2, "unidade": 1, "me": 1.5, "principal": 6},
        )

    def test_avaliacao_sem_disciplina_e_aceita(self):
        # Depois de remover a disciplina, a avaliação fica órfã (None) e é
        # preservada. Que a disciplina exista ao REGISTRAR é regra do serviço.
        self.assertIsNone(Avaliacao(1, None, 1, 1, 5).disciplina_id)

    def test_disciplina_id_invalido(self):
        for valor in (0, -1, True, "1"):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Avaliacao(1, valor, 1, 1, 1)

    def test_para_dict_alimenta_o_construtor(self):
        # o repositório recria a entidade com os valores do dict (via _entidade_de)
        dados = Avaliacao(1, 2, 2, 1.5, 6).para_dict()
        self.assertEqual(Avaliacao(**dados).para_dict(), dados)

    def test_str(self):
        texto = str(Avaliacao(3, 1, 1, 1.8, 6.5))
        for trecho in ("UP1", "ME: 1.8/2", "Principal: 6.5/8", "Total: 8.3/10"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()
