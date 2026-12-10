"""Regras de negócio das tarefas."""

from ..excecoes import ErroDeNegocio
from ..models.atividade import TIPOS
from ..models.tarefa import IMPORTANCIAS, STATUS, Tarefa

CAMPOS_EDITAVEIS = ("titulo", "descricao", "prazo", "importancia", "disciplina_id")

DIAS_PROXIMAS = 7


def _chave_prazo(tarefa):
    return (tarefa.prazo, tarefa.id)


class ServicoTarefas:
    """Orquestra Tarefa e repositórios. Recebe as dependências no __init__."""

    TIPOS = TIPOS
    IMPORTANCIAS = IMPORTANCIAS
    STATUS = STATUS

    def __init__(self, repo_tarefas, repo_disciplinas):
        self._repo_tarefas = repo_tarefas
        self._repo_disciplinas = repo_disciplinas

    def _garantir_disciplina(self, disciplina_id):
        if disciplina_id is None:
            return

        if self._repo_disciplinas.buscar(disciplina_id) is None:
            raise ErroDeNegocio("Disciplina não encontrada.")

    def adicionar(self, titulo, descricao, tipo, disciplina_id, prazo, importancia):
        tarefa = Tarefa(None, tipo, disciplina_id, titulo, descricao, prazo, importancia)
        self._garantir_disciplina(tarefa.disciplina_id)

        return self._repo_tarefas.adicionar(tarefa)

    def listar(self, status=None, tipo=None, disciplina_id=None):
        """Tarefas do prazo mais próximo para o mais distante. None ignora o filtro."""
        tarefas = self._repo_tarefas.listar()

        if status is not None:
            tarefas = [t for t in tarefas if t.status == status]

        if tipo is not None:
            tarefas = [t for t in tarefas if t.tipo == tipo]

        if disciplina_id is not None:
            tarefas = [t for t in tarefas if t.disciplina_id == disciplina_id]

        return sorted(tarefas, key=_chave_prazo)

    def buscar(self, tarefa_id):
        tarefa = self._repo_tarefas.buscar(tarefa_id)

        if tarefa is None:
            raise ErroDeNegocio("Tarefa não encontrada.")

        return tarefa

    def atualizar(self, tarefa_id, **alteracoes):
        """Só altera os campos informados. disciplina_id=None remove o vínculo."""
        tarefa = self.buscar(tarefa_id)

        for campo in alteracoes:
            if campo not in CAMPOS_EDITAVEIS:
                raise ErroDeNegocio(f"O campo '{campo}' não pode ser editado.")

        if "disciplina_id" in alteracoes:
            self._garantir_disciplina(alteracoes["disciplina_id"])

        # Os setters validam. Se algum falhar, nada foi gravado ainda: a tarefa
        # alterada só existe na memória e o arquivo continua como estava.
        for campo, valor in alteracoes.items():
            setattr(tarefa, campo, valor)

        return self._repo_tarefas.atualizar(tarefa)

    def concluir(self, tarefa_id):
        tarefa = self.buscar(tarefa_id)
        tarefa.concluir()

        return self._repo_tarefas.atualizar(tarefa)

    def reabrir(self, tarefa_id):
        tarefa = self.buscar(tarefa_id)
        tarefa.reabrir()

        return self._repo_tarefas.atualizar(tarefa)

    def remover(self, tarefa_id):
        self.buscar(tarefa_id)
        self._repo_tarefas.remover(tarefa_id)

    def prioridades(self, hoje=None):
        """Pares (tarefa, prioridade) das pendentes, da maior pontuação para a menor.

        Empate: prazo mais próximo primeiro.
        """
        itens = []

        for tarefa in self._repo_tarefas.listar():
            prioridade = tarefa.prioridade(hoje)

            if prioridade is not None:
                itens.append((tarefa, prioridade))

        return sorted(
            itens,
            key=lambda item: (-item[1].pontuacao, item[0].prazo, item[0].id),
        )

    def atrasadas(self, hoje=None):
        tarefas = [t for t in self._repo_tarefas.listar() if t.esta_atrasada(hoje)]

        return sorted(tarefas, key=_chave_prazo)

    def proximas(self, hoje=None):
        """Pendentes com prazo de hoje até 7 dias."""
        tarefas = [
            t for t in self._repo_tarefas.listar()
            if t.status == "pendente" and 0 <= t.dias_ate_prazo(hoje) <= DIAS_PROXIMAS
        ]

        return sorted(tarefas, key=_chave_prazo)

    def listar_disciplinas(self):
        return self._repo_disciplinas.listar()

    def nome_disciplina(self, disciplina_id):
        """Nome da disciplina, ou None se a tarefa não tem disciplina."""
        if disciplina_id is None:
            return None

        disciplina = self._repo_disciplinas.buscar(disciplina_id)

        if disciplina is None:
            return "Disciplina desconhecida"

        return disciplina.nome
