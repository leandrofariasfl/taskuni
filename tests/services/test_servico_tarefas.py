import tempfile
import unittest
from datetime import date
from pathlib import Path

from src.excecoes import ErroDeNegocio
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_tarefas import RepoTarefas
from src.services.servico_tarefas import ServicoTarefas

HOJE = date(2026, 10, 10)


def prazo_em(dias):
    """Texto AAAA-MM-DD de HOJE + dias."""
    return date.fromordinal(HOJE.toordinal() + dias).isoformat()


class DisciplinaFalsa:
    def __init__(self, id, nome):
        self.id, self.nome = id, nome


class RepoDisciplinasFalso:
    """Só o que o serviço usa; evita depender da trilha da Pessoa 2."""

    def __init__(self, disciplinas):
        self._disciplinas = disciplinas

    def buscar(self, id):
        return self._disciplinas.get(id)

    def listar(self):
        return list(self._disciplinas.values())


class TestServicoTarefas(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = RepoTarefas(ArmazenamentoJSON(Path(self._tmp.name)))
        disciplinas = RepoDisciplinasFalso({
            1: DisciplinaFalsa(1, "POO"),
            2: DisciplinaFalsa(2, "Banco de Dados"),
        })
        self.servico = ServicoTarefas(self.repo, disciplinas)

    def criar(self, dias=5, importancia="media", tipo="pessoal",
              disciplina_id=None, titulo="Estudar"):
        return self.servico.adicionar(
            titulo, "Descrição", tipo, disciplina_id, prazo_em(dias), importancia,
        )

    # --- adicionar ---

    def test_adicionar(self):
        tarefa = self.servico.adicionar(
            "  Estudar ", " Capítulo 3 ", "academica", 1, "2026-10-15", " ALTA ",
        )
        self.assertEqual(tarefa.id, 1)
        self.assertEqual(tarefa.titulo, "Estudar")
        self.assertEqual(tarefa.descricao, "Capítulo 3")
        self.assertEqual(tarefa.importancia, "alta")
        self.assertEqual(tarefa.status, "pendente")

    def test_adicionar_academica_sem_disciplina(self):
        self.assertIsNone(self.criar(tipo="academica").disciplina_id)

    def test_adicionar_pessoal_com_disciplina_e_erro(self):
        with self.assertRaises(ErroDeNegocio):
            self.criar(tipo="pessoal", disciplina_id=1)
        self.assertEqual(self.servico.listar(), [])

    def test_adicionar_disciplina_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.criar(tipo="academica", disciplina_id=50)
        self.assertEqual(self.servico.listar(), [])

    def test_adicionar_dados_invalidos_nao_salva(self):
        casos = (
            ("", "d", "pessoal", None, "2026-10-15", "media"),
            ("t", "", "pessoal", None, "2026-10-15", "media"),
            ("t", "d", "outro", None, "2026-10-15", "media"),
            ("t", "d", "pessoal", None, "15/10/2026", "media"),
            ("t", "d", "pessoal", None, "2026-10-15", "urgente"),
        )
        for caso in casos:
            with self.subTest(caso=caso):
                with self.assertRaises(ErroDeNegocio):
                    self.servico.adicionar(*caso)
        self.assertEqual(self.servico.listar(), [])

    # --- listar e buscar ---

    def test_listar_ordena_por_prazo(self):
        self.criar(dias=9, titulo="C")
        self.criar(dias=1, titulo="A")
        self.criar(dias=4, titulo="B")
        titulos = [t.titulo for t in self.servico.listar()]
        self.assertEqual(titulos, ["A", "B", "C"])

    def test_listar_com_filtros(self):
        self.criar(titulo="A", tipo="academica", disciplina_id=1)
        self.criar(titulo="B", tipo="academica", disciplina_id=2)
        self.criar(titulo="C", tipo="pessoal")
        self.servico.concluir(3)

        def titulos(**filtros):
            return [t.titulo for t in self.servico.listar(**filtros)]

        self.assertEqual(titulos(status="concluida"), ["C"])
        self.assertEqual(titulos(status="pendente"), ["A", "B"])
        self.assertEqual(titulos(tipo="pessoal"), ["C"])
        self.assertEqual(titulos(disciplina_id=2), ["B"])
        self.assertEqual(titulos(tipo="academica", status="pendente"), ["A", "B"])

    def test_buscar(self):
        self.criar(titulo="A")
        self.assertEqual(self.servico.buscar(1).titulo, "A")

    def test_buscar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.buscar(9)

    # --- atualizar ---

    def test_atualizar_so_o_que_foi_informado(self):
        self.criar(titulo="A", importancia="baixa")
        self.servico.atualizar(1, titulo="Novo", importancia="alta")
        tarefa = self.servico.buscar(1)
        self.assertEqual(tarefa.titulo, "Novo")
        self.assertEqual(tarefa.importancia, "alta")
        self.assertEqual(tarefa.descricao, "Descrição")

    def test_atualizar_prazo(self):
        self.criar()
        self.servico.atualizar(1, prazo="2026-12-01")
        self.assertEqual(self.servico.buscar(1).prazo, date(2026, 12, 1))

    def test_atualizar_vincula_e_remove_a_disciplina(self):
        self.criar(tipo="academica")
        self.servico.atualizar(1, disciplina_id=2)
        self.assertEqual(self.servico.buscar(1).disciplina_id, 2)
        self.servico.atualizar(1, disciplina_id=None)
        self.assertIsNone(self.servico.buscar(1).disciplina_id)

    def test_atualizar_disciplina_inexistente(self):
        self.criar(tipo="academica")
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(1, disciplina_id=50)
        self.assertIsNone(self.servico.buscar(1).disciplina_id)

    def test_atualizar_pessoal_nao_aceita_disciplina(self):
        self.criar(tipo="pessoal")
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(1, disciplina_id=1)
        self.assertIsNone(self.servico.buscar(1).disciplina_id)

    def test_atualizar_invalido_preserva_a_tarefa(self):
        self.criar(titulo="A", importancia="baixa")
        with self.assertRaises(ErroDeNegocio):
            # titulo é válido, prazo não: nada pode ser gravado
            self.servico.atualizar(1, titulo="Novo", prazo="amanhã")
        tarefa = self.servico.buscar(1)
        self.assertEqual(tarefa.titulo, "A")
        self.assertEqual(tarefa.prazo, date.fromisoformat(prazo_em(5)))

    def test_atualizar_campo_que_nao_pode_ser_editado(self):
        self.criar()
        for campo in ("status", "tipo", "id", "inexistente"):
            with self.subTest(campo=campo):
                with self.assertRaises(ErroDeNegocio):
                    self.servico.atualizar(1, **{campo: "x"})

    def test_atualizar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(9, titulo="x")

    # --- concluir, reabrir e remover ---

    def test_concluir_e_reabrir(self):
        self.criar()
        self.assertEqual(self.servico.concluir(1).status, "concluida")
        self.assertEqual(self.servico.buscar(1).status, "concluida")
        self.assertEqual(self.servico.reabrir(1).status, "pendente")
        self.assertEqual(self.servico.buscar(1).status, "pendente")

    def test_concluir_duas_vezes_e_erro(self):
        self.criar()
        self.servico.concluir(1)
        with self.assertRaises(ErroDeNegocio):
            self.servico.concluir(1)

    def test_reabrir_pendente_e_erro(self):
        self.criar()
        with self.assertRaises(ErroDeNegocio):
            self.servico.reabrir(1)

    def test_concluir_e_reabrir_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.concluir(9)
        with self.assertRaises(ErroDeNegocio):
            self.servico.reabrir(9)

    def test_remover(self):
        self.criar()
        self.servico.remover(1)
        self.assertEqual(self.servico.listar(), [])

    def test_remover_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.remover(9)

    # --- prioridades e alertas ---

    def test_prioridades_ordena_por_pontuacao_e_depois_por_prazo(self):
        self.criar(dias=30, importancia="alta", titulo="A")   # 3 + 1 = 4
        self.criar(dias=-1, importancia="baixa", titulo="B")  # 1 + 5 = 6
        self.criar(dias=30, importancia="baixa", titulo="C")  # 1 + 1 = 2
        self.criar(dias=5, importancia="media", titulo="D")   # 2 + 2 = 4

        itens = self.servico.prioridades(HOJE)

        self.assertEqual([t.titulo for t, _ in itens], ["B", "D", "A", "C"])
        self.assertEqual([p.pontuacao for _, p in itens], [6, 4, 4, 2])

    def test_prioridades_ignora_concluidas(self):
        self.criar(titulo="A")
        self.criar(titulo="B")
        self.servico.concluir(2)
        self.assertEqual([t.titulo for t, _ in self.servico.prioridades(HOJE)], ["A"])

    def test_prioridades_sem_tarefas(self):
        self.assertEqual(self.servico.prioridades(HOJE), [])

    def test_atrasadas(self):
        self.criar(dias=-1, titulo="B")
        self.criar(dias=-3, titulo="A")
        self.criar(dias=2, titulo="C")
        self.criar(dias=-5, titulo="D")
        self.servico.concluir(4)  # concluída nunca está atrasada

        titulos = [t.titulo for t in self.servico.atrasadas(HOJE)]
        self.assertEqual(titulos, ["A", "B"])

    def test_proximas_vao_de_hoje_ate_7_dias(self):
        self.criar(dias=-1, titulo="ontem")
        self.criar(dias=0, titulo="hoje")
        self.criar(dias=7, titulo="sete")
        self.criar(dias=8, titulo="oito")
        self.criar(dias=2, titulo="concluida")
        self.servico.concluir(5)

        titulos = [t.titulo for t in self.servico.proximas(HOJE)]
        self.assertEqual(titulos, ["hoje", "sete"])

    # --- disciplinas ---

    def test_listar_disciplinas(self):
        self.assertEqual([d.nome for d in self.servico.listar_disciplinas()],
                         ["POO", "Banco de Dados"])

    def test_nome_disciplina(self):
        self.assertEqual(self.servico.nome_disciplina(1), "POO")
        self.assertEqual(self.servico.nome_disciplina(7), "Disciplina desconhecida")
        self.assertIsNone(self.servico.nome_disciplina(None))


if __name__ == "__main__":
    unittest.main()
