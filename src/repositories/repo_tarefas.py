"""Repositório de tarefas."""

from ..models.tarefa import Tarefa
from .repositorio import Repositorio


class RepoTarefas(Repositorio):
    def _nome_arquivo(self):
        return "tarefas"

    def _entidade_de(self, dados):
        return Tarefa(
            dados["id"],
            dados["tipo"],
            dados.get("disciplina_id"),
            dados["titulo"],
            dados["descricao"],
            dados["prazo"],
            dados["importancia"],
            dados.get("status", "pendente"),
        )

    def listar_por_disciplina(self, disciplina_id):
        return [t for t in self.listar() if t.disciplina_id == disciplina_id]

    def desvincular_disciplina(self, disciplina_id):
        tarefas = self._carregar()

        for tarefa in tarefas:
            if tarefa.disciplina_id == disciplina_id:
                tarefa.desvincular_disciplina()

        self._gravar(tarefas)
