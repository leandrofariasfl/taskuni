import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.interface.menu_principal import MenuPrincipal


class SubmenuFalso:
    def __init__(self, nome):
        self.nome = nome
        self.abriu = 0

    def executar(self):
        self.abriu += 1


def rodar(menu, entradas):
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
        menu.executar()
    return saida.getvalue()


class TestMenuPrincipal(unittest.TestCase):
    def setUp(self):
        nomes = ("disciplinas", "conteudos", "tarefas", "avaliacoes", "sessoes")
        self.submenus = [SubmenuFalso(n) for n in nomes]
        self.menu = MenuPrincipal(*self.submenus)

    def test_mostra_as_cinco_opcoes_e_sair(self):
        saida = rodar(self.menu, ["0"])
        for trecho in ("TASKUNI", "1 - Disciplinas", "2 - Conteúdos", "3 - Tarefas",
                       "4 - Avaliações", "5 - Sessões de estudo", "0 - Sair"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, saida)

    def test_cada_opcao_abre_o_submenu_certo(self):
        rodar(self.menu, ["1", "2", "3", "4", "5", "0"])
        self.assertEqual([s.abriu for s in self.submenus], [1, 1, 1, 1, 1])

    def test_despedida(self):
        self.assertIn("Até logo!", rodar(self.menu, ["0"]))

    def test_opcao_invalida(self):
        saida = rodar(self.menu, ["9", "0"])
        self.assertIn("[ERRO] Opção inválida.", saida)


if __name__ == "__main__":
    unittest.main()
