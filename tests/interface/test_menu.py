import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.excecoes import ErroDeNegocio
from src.interface.menu import Menu


class MenuFalso(Menu):
    titulo = "TESTE"

    def __init__(self):
        super().__init__()
        self.chamadas = []

    def opcoes(self):
        return {
            "1": ("Fazer algo", lambda: self.chamadas.append("algo")),
            "2": ("Falhar", self._falhar),
        }

    def _falhar(self):
        raise ErroDeNegocio("Deu ruim.")


def rodar(menu, entradas):
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
        menu.executar()
    return saida.getvalue()


class TestMenu(unittest.TestCase):
    def test_classe_abstrata_nao_instancia(self):
        with self.assertRaises(TypeError):
            Menu()

    def test_zero_volta_sem_executar_nada(self):
        menu = MenuFalso()
        rodar(menu, ["0"])
        self.assertEqual(menu.chamadas, [])

    def test_mostra_titulo_e_opcoes(self):
        saida = rodar(MenuFalso(), ["0"])
        for trecho in ("TESTE", "1 - Fazer algo", "2 - Falhar", "0 - Voltar"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, saida)

    def test_executa_a_acao_escolhida(self):
        menu = MenuFalso()
        rodar(menu, ["1", "1", "0"])
        self.assertEqual(menu.chamadas, ["algo", "algo"])

    def test_opcao_invalida_mostra_erro_e_repete_o_menu(self):
        saida = rodar(MenuFalso(), ["9", "abc", "0"])
        self.assertEqual(saida.count("[ERRO] Opção inválida."), 2)
        self.assertEqual(saida.count("0 - Voltar"), 3)

    def test_erro_de_negocio_vira_mensagem_e_o_menu_continua(self):
        menu = MenuFalso()
        saida = rodar(menu, ["2", "1", "0"])
        self.assertIn("[ERRO] Deu ruim.", saida)
        self.assertEqual(menu.chamadas, ["algo"])

    def test_rotulo_de_saida_pode_ser_trocado(self):
        class Principal(MenuFalso):
            ROTULO_SAIDA = "Sair"

        self.assertIn("0 - Sair", rodar(Principal(), ["0"]))


if __name__ == "__main__":
    unittest.main()
