import unittest

from src.excecoes import ErroDeNegocio
from src.models.conteudo import Conteudo


class TestConteudo(unittest.TestCase):
    def test_titulo_vazio_levanta_erro(self):
        for titulo in ("", "  ", None):
            with self.subTest(titulo=titulo):
                with self.assertRaises(ErroDeNegocio):
                    Conteudo(1, 1, titulo)

    def test_titulo_e_limpo_com_strip(self):
        self.assertEqual(Conteudo(1, 1, " Herança ").titulo, "Herança")

    def test_setter_valida_titulo(self):
        conteudo = Conteudo(1, 1, "Herança")
        with self.assertRaises(ErroDeNegocio):
            conteudo.titulo = ""
        self.assertEqual(conteudo.titulo, "Herança")

    def test_disciplina_e_obrigatoria_e_valida(self):
        for valor in (None, 0, -1, True, "1"):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    Conteudo(1, valor, "Herança")

    def test_para_dict(self):
        self.assertEqual(
            Conteudo(1, 2, "Herança").para_dict(),
            {"id": 1, "disciplina_id": 2, "titulo": "Herança"},
        )

    def test_para_dict_alimenta_o_construtor(self):
        # o repositório recria a entidade com os valores do dict (via _entidade_de)
        dados = Conteudo(1, 2, "Herança").para_dict()
        self.assertEqual(Conteudo(**dados).para_dict(), dados)

    def test_str_contem_o_titulo(self):
        self.assertIn("Herança", str(Conteudo(1, 2, "Herança")))


if __name__ == "__main__":
    unittest.main()
