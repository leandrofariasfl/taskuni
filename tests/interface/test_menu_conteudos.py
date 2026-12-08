import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.excecoes import ErroDeNegocio
from src.interface.menu_conteudos import MenuConteudos


class ConteudoFalso:
    def __init__(self, id, disciplina_id, titulo):
        self.id, self.disciplina_id, self.titulo = id, disciplina_id, titulo

    def __str__(self):
        return f"[{self.id}] {self.titulo}"

class ServicoFalso:
    def __init__(self):
        self.chamadas = []
        self.lista = []

    def adicionar(self, disciplina_id, titulo):
        if titulo == "":
            raise ErroDeNegocio("O título do conteúdo é obrigatório.")
        self.chamadas.append(("adicionar", disciplina_id, titulo))

    def listar(self):
        return self.lista

    def nome_disciplina(self, disciplina_id):
        return "POO"

    def atualizar(self, conteudo_id, titulo):
        self.chamadas.append(("atualizar", conteudo_id, titulo))

    def remover(self, conteudo_id):
        self.chamadas.append(("remover", conteudo_id))


def rodar(menu, entradas):
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
        menu.executar()
    return saida.getvalue()


class TestMenuConteudos(unittest.TestCase):
    def setUp(self):
        self.servico = ServicoFalso()
        self.menu = MenuConteudos(self.servico)

    def test_adicionar(self):
        saida = rodar(self.menu, ["1", "1", "Herança", "0"])
        self.assertEqual(self.servico.chamadas, [("adicionar", 1, "Herança")])
        self.assertIn("[OK] Conteúdo adicionado com sucesso.", saida)

    def test_adicionar_com_id_invalido_nao_chama_o_servico(self):
        saida = rodar(self.menu, ["1", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    def test_erro_do_servico_vira_mensagem(self):
        saida = rodar(self.menu, ["1", "1", "", "0"])
        self.assertIn("[ERRO] O título do conteúdo é obrigatório.", saida)

    def test_listar_vazio(self):
        self.assertIn("[AVISO] Nenhum conteúdo cadastrado.", rodar(self.menu, ["2", "0"]))

    def test_listar_mostra_nome_da_disciplina(self):
        self.servico.lista = [ConteudoFalso(1, 1, "Herança")]
        self.assertIn("[1] Herança | Disciplina: POO", rodar(self.menu, ["2", "0"]))

    def test_atualizar_e_remover(self):
        rodar(self.menu, ["3", "1", "Novo", "4", "1", "0"])
        self.assertEqual(
            self.servico.chamadas, [("atualizar", 1, "Novo"), ("remover", 1)]
        )


if __name__ == "__main__":
    unittest.main()
