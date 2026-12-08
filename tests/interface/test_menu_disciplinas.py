import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.excecoes import ErroDeNegocio
from src.interface.menu_disciplinas import MenuDisciplinas


class DisciplinaFalsa:
    def __init__(self, id, nome, professor):
        self.id, self.nome, self.professor = id, nome, professor

    def __str__(self):
        return f"[{self.id}] {self.nome} | Professor: {self.professor}"


class ServicoFalso:
    def __init__(self):
        self.chamadas = []
        self.lista = []

    def adicionar(self, nome, professor):
        if nome == "":
            raise ErroDeNegocio("O nome da disciplina é obrigatório.")
        self.chamadas.append(("adicionar", nome, professor))

    def listar(self):
        return self.lista

    def atualizar(self, disciplina_id, nome=None, professor=None):
        self.chamadas.append(("atualizar", disciplina_id, nome))

    def remover(self, disciplina_id):
        self.chamadas.append(("remover", disciplina_id))


def rodar(menu, entradas):
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
        menu.executar()
    return saida.getvalue()


class TestMenuDisciplinas(unittest.TestCase):
    def setUp(self):
        self.servico = ServicoFalso()
        self.menu = MenuDisciplinas(self.servico)

    def test_titulo(self):
        self.assertIn("DISCIPLINAS", rodar(self.menu, ["0"]))

    def test_adicionar(self):
        saida = rodar(self.menu, ["1", "POO", "Fernando", "0"])
        self.assertEqual(self.servico.chamadas, [("adicionar", "POO", "Fernando")])
        self.assertIn("[OK] Disciplina adicionada com sucesso.", saida)

    def test_adicionar_sem_professor(self):
        rodar(self.menu, ["1", "POO", "", "0"])
        self.assertEqual(self.servico.chamadas, [("adicionar", "POO", "")])

    def test_erro_do_servico_vira_mensagem(self):
        saida = rodar(self.menu, ["1", "", "", "0"])
        self.assertIn("[ERRO] O nome da disciplina é obrigatório.", saida)

    def test_listar_vazio(self):
        saida = rodar(self.menu, ["2", "0"])
        self.assertIn("[AVISO] Nenhuma disciplina cadastrada.", saida)

    def test_listar_mostra_as_disciplinas(self):
        self.servico.lista = [DisciplinaFalsa(1, "POO", "Fernando")]
        saida = rodar(self.menu, ["2", "0"])
        self.assertIn("[1] POO | Professor: Fernando", saida)

    def test_atualizar(self):
        saida = rodar(self.menu, ["3", "1", "POO 2", "0"])
        self.assertEqual(self.servico.chamadas, [("atualizar", 1, "POO 2")])
        self.assertIn("[OK] Disciplina atualizada com sucesso.", saida)

    def test_atualizar_enter_mantem_o_nome(self):
        rodar(self.menu, ["3", "1", "", "0"])
        self.assertEqual(self.servico.chamadas, [("atualizar", 1, None)])

    def test_atualizar_com_id_invalido_nao_chama_o_servico(self):
        saida = rodar(self.menu, ["3", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    def test_remover(self):
        saida = rodar(self.menu, ["4", "1", "0"])
        self.assertEqual(self.servico.chamadas, [("remover", 1)])
        self.assertIn("[OK] Disciplina removida com sucesso.", saida)

    def test_remover_com_id_invalido_nao_chama_o_servico(self):
        saida = rodar(self.menu, ["4", "0", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    def test_opcao_invalida(self):
        self.assertIn("[ERRO] Opção inválida.", rodar(self.menu, ["9", "0"]))


if __name__ == "__main__":
    unittest.main()
