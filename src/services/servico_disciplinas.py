"""Regras de negócio das disciplinas, incluindo a remoção em cascata."""

from ..excecoes import ErroDeNegocio
from ..models.disciplina import Disciplina


class ServicoDisciplinas:
    """Orquestra Disciplina e repositórios. Recebe as dependências no __init__.

    É o único serviço que conhece todos os repositórios, porque a cascata
    (o que acontece com os registros ligados a uma disciplina removida)
    é responsabilidade dele.
    """

    def __init__(
        self,
        repo_disciplinas,
        repo_conteudos,
        repo_avaliacoes,
        repo_tarefas,
        repo_sessoes,
    ):
        self._repo_disciplinas = repo_disciplinas
        self._repo_conteudos = repo_conteudos
        self._repo_avaliacoes = repo_avaliacoes
        self._repo_tarefas = repo_tarefas
        self._repo_sessoes = repo_sessoes

    def adicionar(self, nome, professor=None):
        disciplina = Disciplina(None, nome, professor)  # valida o formato
        self._garantir_nome_livre(disciplina.nome)

        return self._repo_disciplinas.adicionar(disciplina)

    def listar(self):
        return self._repo_disciplinas.listar()

    def buscar(self, disciplina_id):
        disciplina = self._repo_disciplinas.buscar(disciplina_id)

        if disciplina is None:
            raise ErroDeNegocio("Disciplina não encontrada.")

        return disciplina

    def atualizar(self, disciplina_id, nome=None, professor=None):
        """Só altera o que for informado (None mantém o valor atual)."""
        disciplina = self.buscar(disciplina_id)

        if nome is not None:
            disciplina.nome = nome
            self._garantir_nome_livre(disciplina.nome, ignorar_id=disciplina.id)

        if professor is not None:
            disciplina.professor = professor

        return self._repo_disciplinas.atualizar(disciplina)

    def remover(self, disciplina_id):
        self.buscar(disciplina_id)  # erro se não existir
        self._aplicar_cascata(disciplina_id)
        self._repo_disciplinas.remover(disciplina_id)

    def _aplicar_cascata(self, disciplina_id):
        # conteúdos pertencem à disciplina: são apagados
        self._repo_conteudos.remover_por_disciplina(disciplina_id)

        # o resto é histórico do estudante: fica, mas sem disciplina
        self._repo_avaliacoes.desvincular_disciplina(disciplina_id)
        self._repo_tarefas.desvincular_disciplina(disciplina_id)
        self._repo_sessoes.desvincular_disciplina(disciplina_id)

    def _garantir_nome_livre(self, nome, ignorar_id=None):
        existente = self._repo_disciplinas.buscar_por_nome(nome)

        if existente is not None and existente.id != ignorar_id:
            raise ErroDeNegocio("Já existe uma disciplina com esse nome.")
