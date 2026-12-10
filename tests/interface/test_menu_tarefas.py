import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.excecoes import ErroDeNegocio
from src.interface.menu_tarefas import MenuTarefas
from src.models.prioridade import Prioridade


class DisciplinaFalsa:
    def __init__(self, id, nome):
        self.id, self.nome = id, nome


class TarefaFalsa:
    def __init__(self, id=1, titulo="Estudar", tipo="pessoal", disciplina_id=None):
        self.id, self.titulo, self.tipo = id, titulo, tipo
        self.disciplina_id = disciplina_id
        self.descricao = "Capítulo 3"
        self.prazo = "2026-10-15"
        self.importancia = "media"

    def resumo(self, nome_disciplina=None, hoje=None):
        return f"[{self.id}] {self.titulo} | origem={nome_disciplina}"


class ServicoFalso:
    TIPOS = ("academica", "pessoal")
    IMPORTANCIAS = ("baixa", "media", "alta")

    def __init__(self):
        self.chamadas = []
        self.filtros = []
        self.lista = []
        self.disciplinas = []
        self.pares = []
        self.atrasadas_lista = []
        self.proximas_lista = []
        self.tarefa = TarefaFalsa()

    def adicionar(self, titulo, descricao, tipo, disciplina_id, prazo, importancia):
        if titulo == "":
            raise ErroDeNegocio("O título da tarefa é obrigatório.")
        self.chamadas.append(
            ("adicionar", titulo, descricao, tipo, disciplina_id, prazo, importancia)
        )
        return self.tarefa

    def listar(self, status=None):
        self.filtros.append(status)
        return self.lista

    def buscar(self, tarefa_id):
        return self.tarefa

    def atualizar(self, tarefa_id, **alteracoes):
        self.chamadas.append(("atualizar", tarefa_id, alteracoes))
        return self.tarefa

    def concluir(self, tarefa_id):
        self.chamadas.append(("concluir", tarefa_id))
        return self.tarefa

    def reabrir(self, tarefa_id):
        self.chamadas.append(("reabrir", tarefa_id))
        return self.tarefa

    def prioridades(self):
        return self.pares

    def atrasadas(self):
        return self.atrasadas_lista

    def proximas(self):
        return self.proximas_lista

    def listar_disciplinas(self):
        return self.disciplinas

    def nome_disciplina(self, disciplina_id):
        return None if disciplina_id is None else "POO"


def rodar(menu, entradas):
    saida = io.StringIO()
    with patch("builtins.input", side_effect=entradas), redirect_stdout(saida):
        menu.executar()
    return saida.getvalue()


class TestMenuTarefas(unittest.TestCase):
    def setUp(self):
        self.servico = ServicoFalso()
        self.menu = MenuTarefas(self.servico)

    def test_titulo(self):
        self.assertIn("TAREFAS", rodar(self.menu, ["0"]))

    def test_opcao_invalida(self):
        self.assertIn("[ERRO] Opção inválida.", rodar(self.menu, ["9", "0"]))

    # --- adicionar ---

    def test_adicionar_pessoal(self):
        saida = rodar(self.menu, ["1", "Estudar", "Cap 3", "2", "2026-10-15", "2", "0"])
        self.assertEqual(
            self.servico.chamadas,
            [("adicionar", "Estudar", "Cap 3", "pessoal", None, "2026-10-15", "media")],
        )
        self.assertIn("[OK] Tarefa adicionada com sucesso.", saida)
        self.assertIn("[1] Estudar", saida)

    def test_adicionar_academica_vinculada_a_disciplina(self):
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        saida = rodar(
            self.menu,
            ["1", "Lista", "Exercícios", "1", "1", "2", "2026-10-15", "3", "0"],
        )
        self.assertEqual(
            self.servico.chamadas,
            [("adicionar", "Lista", "Exercícios", "academica", 2, "2026-10-15", "alta")],
        )
        self.assertIn("[2] POO", saida)

    def test_adicionar_academica_sem_vincular(self):
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        rodar(self.menu, ["1", "Lista", "Exercícios", "1", "2", "2026-10-15", "1", "0"])
        self.assertEqual(self.servico.chamadas[0][4], None)

    def test_adicionar_academica_sem_nenhuma_disciplina_cadastrada(self):
        saida = rodar(self.menu, ["1", "Lista", "Exercícios", "1", "2026-10-15", "1", "0"])
        self.assertIn("[AVISO] Nenhuma disciplina cadastrada.", saida)
        self.assertEqual(self.servico.chamadas[0][3:5], ("academica", None))

    def test_adicionar_com_id_de_disciplina_invalido_nao_chama_o_servico(self):
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        saida = rodar(self.menu, ["1", "Lista", "Exercícios", "1", "1", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    def test_adicionar_sem_escolher_o_tipo_cancela(self):
        saida = rodar(self.menu, ["1", "Estudar", "Cap 3", "", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[AVISO] Cadastro cancelado.", saida)

    def test_adicionar_sem_escolher_a_importancia_cancela(self):
        saida = rodar(self.menu, ["1", "Estudar", "Cap 3", "2", "2026-10-15", "", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[AVISO] Cadastro cancelado.", saida)

    def test_erro_do_servico_vira_mensagem(self):
        saida = rodar(self.menu, ["1", "", "Cap 3", "2", "2026-10-15", "2", "0"])
        self.assertIn("[ERRO] O título da tarefa é obrigatório.", saida)

    # --- listar ---

    def test_listar_vazio(self):
        self.assertIn("[AVISO] Nenhuma tarefa cadastrada.", rodar(self.menu, ["2", "0"]))

    def test_listar_todas_mostra_o_nome_da_disciplina(self):
        self.servico.lista = [TarefaFalsa(1, "Lista", "academica", 2)]
        saida = rodar(self.menu, ["2", "1", "0"])
        self.assertIn("[1] Lista | origem=POO", saida)
        self.assertEqual(self.servico.filtros[-1], None)

    def test_listar_filtrando_por_status(self):
        self.servico.lista = [TarefaFalsa()]
        rodar(self.menu, ["2", "3", "0"])
        self.assertEqual(self.servico.filtros[-1], "concluida")

    def test_listar_sem_escolher_filtro_nao_mostra_nada(self):
        self.servico.lista = [TarefaFalsa()]
        saida = rodar(self.menu, ["2", "", "0"])
        self.assertNotIn("[1] Estudar", saida)

    # --- prioridades e alertas ---

    def test_prioridades_vazio(self):
        self.assertIn("[AVISO] Nenhuma tarefa pendente.", rodar(self.menu, ["3", "0"]))

    def test_prioridades_mostra_faixa_e_pontos(self):
        self.servico.pares = [(TarefaFalsa(), Prioridade(3, 5, 8, "alta"))]
        saida = rodar(self.menu, ["3", "0"])
        self.assertIn("[ALTA atenção | 8 pts] [1] Estudar", saida)

    def test_alertas_vazios(self):
        saida = rodar(self.menu, ["4", "0"])
        self.assertIn("Tarefas atrasadas:", saida)
        self.assertIn("Tarefas próximas (hoje até 7 dias):", saida)
        self.assertEqual(saida.count("[AVISO] Nenhuma."), 2)

    def test_alertas_mostram_as_tarefas(self):
        self.servico.atrasadas_lista = [TarefaFalsa(1, "Velha")]
        self.servico.proximas_lista = [TarefaFalsa(2, "Nova")]
        saida = rodar(self.menu, ["4", "0"])
        self.assertIn("[1] Velha", saida)
        self.assertIn("[2] Nova", saida)
        self.assertNotIn("[AVISO] Nenhuma.", saida)

    # --- editar ---

    def test_editar_so_envia_o_que_foi_preenchido(self):
        # pessoal: título, descrição, prazo, importância (Enter mantém)
        rodar(self.menu, ["5", "1", "Novo", "", "2026-12-01", "3", "0"])
        self.assertEqual(
            self.servico.chamadas,
            [("atualizar", 1, {
                "titulo": "Novo", "prazo": "2026-12-01", "importancia": "alta",
            })],
        )

    def test_editar_sem_alterar_nada(self):
        saida = rodar(self.menu, ["5", "1", "", "", "", "", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[AVISO] Nada foi alterado.", saida)

    def test_editar_remove_o_vinculo_com_a_disciplina(self):
        self.servico.tarefa = TarefaFalsa(1, "Lista", "academica", 2)
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        rodar(self.menu, ["5", "1", "", "", "", "", "0", "0"])
        self.assertEqual(self.servico.chamadas, [("atualizar", 1, {"disciplina_id": None})])

    def test_editar_troca_a_disciplina(self):
        self.servico.tarefa = TarefaFalsa(1, "Lista", "academica", 2)
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO"), DisciplinaFalsa(3, "BD")]
        rodar(self.menu, ["5", "1", "", "", "", "", "3", "0"])
        self.assertEqual(self.servico.chamadas, [("atualizar", 1, {"disciplina_id": 3})])

    def test_editar_manter_a_disciplina_com_enter(self):
        self.servico.tarefa = TarefaFalsa(1, "Lista", "academica", 2)
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        saida = rodar(self.menu, ["5", "1", "", "", "", "", "", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[AVISO] Nada foi alterado.", saida)

    def test_editar_com_id_de_disciplina_invalido(self):
        self.servico.tarefa = TarefaFalsa(1, "Lista", "academica", 2)
        self.servico.disciplinas = [DisciplinaFalsa(2, "POO")]
        saida = rodar(self.menu, ["5", "1", "Novo", "", "", "", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    def test_editar_com_id_de_tarefa_invalido(self):
        saida = rodar(self.menu, ["5", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertIn("[ERRO] ID inválido.", saida)

    # --- concluir e reabrir ---

    def test_concluir(self):
        saida = rodar(self.menu, ["6", "1", "0"])
        self.assertEqual(self.servico.chamadas, [("concluir", 1)])
        self.assertIn("[OK] Tarefa concluída com sucesso.", saida)

    def test_reabrir(self):
        saida = rodar(self.menu, ["7", "1", "0"])
        self.assertEqual(self.servico.chamadas, [("reabrir", 1)])
        self.assertIn("[OK] Tarefa reaberta com sucesso.", saida)

    def test_concluir_e_reabrir_com_id_invalido_nao_chamam_o_servico(self):
        saida = rodar(self.menu, ["6", "0", "7", "abc", "0"])
        self.assertEqual(self.servico.chamadas, [])
        self.assertEqual(saida.count("[ERRO] ID inválido."), 2)


if __name__ == "__main__":
    unittest.main()
