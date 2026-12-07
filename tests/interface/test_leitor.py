import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.interface.leitor import Leitor


def executar(metodo, *args, entradas=()):
    """Roda o método com input() simulado e devolve (resultado, texto impresso)."""
    saida = io.StringIO()
    with patch("builtins.input", side_effect=list(entradas)), redirect_stdout(saida):
        resultado = metodo(*args)
    return resultado, saida.getvalue()


class TestLeitor(unittest.TestCase):
    def setUp(self):
        self.leitor = Leitor()

    def test_ler_texto_remove_espacos(self):
        resultado, _ = executar(self.leitor.ler_texto, "Nome: ", entradas=["  Ana "])
        self.assertEqual(resultado, "Ana")

    def test_ler_id_valido(self):
        resultado, _ = executar(self.leitor.ler_id, "ID: ", entradas=[" 7 "])
        self.assertEqual(resultado, 7)

    def test_ler_id_invalido(self):
        for entrada in ("abc", "", "0", "-3", "1.5"):
            with self.subTest(entrada=entrada):
                resultado, saida = executar(self.leitor.ler_id, "ID: ", entradas=[entrada])
                self.assertIsNone(resultado)
                self.assertIn("[ERRO] ID inválido.", saida)

    def test_ler_minutos_valido(self):
        resultado, _ = executar(self.leitor.ler_minutos, "Min: ", entradas=["90"])
        self.assertEqual(resultado, 90)

    def test_ler_minutos_invalido(self):
        for entrada in ("abc", "", "-5", "1.5"):
            with self.subTest(entrada=entrada):
                resultado, saida = executar(self.leitor.ler_minutos, "Min: ", entradas=[entrada])
                self.assertIsNone(resultado)
                self.assertIn("[ERRO]", saida)

    def test_ler_minutos_zero(self):
        resultado, saida = executar(self.leitor.ler_minutos, "Min: ", entradas=["0"])
        self.assertIsNone(resultado)
        self.assertIn("maior que zero", saida)

    def test_ler_nota_aceita_virgula(self):
        resultado, _ = executar(self.leitor.ler_nota, "Nota: ", entradas=["1,5"])
        self.assertEqual(resultado, 1.5)

    def test_ler_nota_invalida(self):
        resultado, saida = executar(self.leitor.ler_nota, "Nota: ", entradas=["x"])
        self.assertIsNone(resultado)
        self.assertIn("[ERRO] Nota inválida.", saida)

    def test_escolher_devolve_a_opcao(self):
        resultado, saida = executar(
            self.leitor.escolher, "Tipo:", ("academica", "pessoal"), entradas=["2"]
        )
        self.assertEqual(resultado, "pessoal")
        self.assertIn("1 - academica", saida)
        self.assertIn("2 - pessoal", saida)

    def test_escolher_invalida(self):
        for entrada in ("0", "3", "abc", ""):
            with self.subTest(entrada=entrada):
                resultado, saida = executar(
                    self.leitor.escolher, "Tipo:", ("a", "b"), entradas=[entrada]
                )
                self.assertIsNone(resultado)
                self.assertIn("[ERRO] Opção inválida.", saida)

    def test_escolher_vazio_permitido_nao_mostra_erro(self):
        resultado, saida = executar(
            self.leitor.escolher, "Imp:", ("a", "b"), True, entradas=[""]
        )
        self.assertIsNone(resultado)
        self.assertNotIn("[ERRO]", saida)

    def test_mensagens_padronizadas(self):
        _, saida = executar(self.leitor.mostrar_ok, "Feito.")
        self.assertEqual(saida, "[OK] Feito.\n")
        _, saida = executar(self.leitor.mostrar_aviso, "Atenção.")
        self.assertEqual(saida, "[AVISO] Atenção.\n")
        _, saida = executar(self.leitor.mostrar_erro, "Falhou.")
        self.assertEqual(saida, "[ERRO] Falhou.\n")


if __name__ == "__main__":
    unittest.main()
