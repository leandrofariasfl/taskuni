import unittest

from src.excecoes import ErroDeNegocio


class TestErroDeNegocio(unittest.TestCase):
    def test_e_uma_excecao(self):
        self.assertTrue(issubclass(ErroDeNegocio, Exception))

    def test_guarda_a_mensagem(self):
        with self.assertRaises(ErroDeNegocio) as ctx:
            raise ErroDeNegocio("Algo deu errado.")
        self.assertEqual(str(ctx.exception), "Algo deu errado.")


if __name__ == "__main__":
    unittest.main()
