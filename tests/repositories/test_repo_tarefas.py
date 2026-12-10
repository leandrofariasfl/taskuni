import tempfile
import unittest
from datetime import date
from pathlib import Path

from src.models.tarefa import Tarefa
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_tarefas import RepoTarefas


def nova(titulo="Estudar", tipo="academica", disciplina_id=None):
    return Tarefa(None, tipo, disciplina_id, titulo, "Capítulo 3", "2026-10-15", "media")


class TestRepoTarefas(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.arm = ArmazenamentoJSON(Path(self._tmp.name))
        self.repo = RepoTarefas(self.arm)

    def test_arquivo_se_chama_tarefas(self):
        self.repo.adicionar(nova())
        self.assertTrue((Path(self._tmp.name) / "tarefas.json").exists())

    def test_adicionar_e_buscar(self):
        self.repo.adicionar(nova("Lista 1", disciplina_id=2))
        tarefa = self.repo.buscar(1)
        self.assertIsInstance(tarefa, Tarefa)
        self.assertEqual(tarefa.titulo, "Lista 1")
        self.assertEqual(tarefa.disciplina_id, 2)
        self.assertEqual(tarefa.prazo, date(2026, 10, 15))
        self.assertEqual(tarefa.status, "pendente")

    def test_le_o_formato_do_json_antigo(self):
        self.arm.gravar(
            "tarefas",
            [
                {
                    "id": 5, "titulo": "Relatório", "descricao": "Entregar",
                    "tipo": "academica", "disciplina_id": 3,
                    "prazo": "2026-10-20", "importancia": "alta",
                    "status": "concluida",
                },
                # sem as chaves "disciplina_id" e "status"
                {
                    "id": 6, "titulo": "Academia", "descricao": "Treino",
                    "tipo": "pessoal", "prazo": "2026-10-21",
                    "importancia": "baixa",
                },
            ],
        )
        antiga = self.repo.buscar(5)
        self.assertEqual(antiga.titulo, "Relatório")
        self.assertEqual(antiga.status, "concluida")
        self.assertEqual(antiga.disciplina_id, 3)

        sem_chaves = self.repo.buscar(6)
        self.assertIsNone(sem_chaves.disciplina_id)
        self.assertEqual(sem_chaves.status, "pendente")

    def test_atualizar_persiste_o_status(self):
        self.repo.adicionar(nova())
        tarefa = self.repo.buscar(1)
        tarefa.concluir()
        self.repo.atualizar(tarefa)
        self.assertEqual(self.repo.buscar(1).status, "concluida")

    def test_remover(self):
        self.repo.adicionar(nova())
        self.repo.remover(1)
        self.assertEqual(self.repo.listar(), [])

    def test_listar_por_disciplina(self):
        self.repo.adicionar(nova("A", disciplina_id=1))
        self.repo.adicionar(nova("B", disciplina_id=2))
        self.repo.adicionar(nova("C", disciplina_id=1))
        titulos = [t.titulo for t in self.repo.listar_por_disciplina(1)]
        self.assertEqual(titulos, ["A", "C"])

    def test_desvincular_disciplina_preserva_as_tarefas(self):
        self.repo.adicionar(nova("A", disciplina_id=1))
        self.repo.adicionar(nova("B", disciplina_id=2))
        self.repo.adicionar(nova("C", tipo="pessoal"))

        self.repo.desvincular_disciplina(1)

        tarefas = {t.titulo: t for t in self.repo.listar()}
        self.assertEqual(len(tarefas), 3)
        self.assertIsNone(tarefas["A"].disciplina_id)
        self.assertEqual(tarefas["B"].disciplina_id, 2)
        self.assertIsNone(tarefas["C"].disciplina_id)

    def test_desvincular_disciplina_sem_tarefas_nao_quebra(self):
        self.repo.desvincular_disciplina(99)
        self.assertEqual(self.repo.listar(), [])


if __name__ == "__main__":
    unittest.main()
