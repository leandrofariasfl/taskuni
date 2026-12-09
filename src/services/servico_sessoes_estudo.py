"""Regras de negócio e operações de sessões de estudo."""

from ..excecoes import ErroDeNegocio
from ..models.sessao_estudo import SessaoEstudo


class ServicoSessoesEstudo:
    def __init__(self, repo_sessoes, repo_disciplinas):
        self._repo_sessoes = repo_sessoes
        self._repo_disciplinas = repo_disciplinas

    def adicionar(self, tipo, disciplina_id, assunto, duracao_min, data):
        sessao = SessaoEstudo(None, tipo, disciplina_id, assunto, duracao_min, data)

        if disciplina_id is not None and self._repo_disciplinas.buscar(disciplina_id) is None:
            raise ErroDeNegocio("Disciplina não encontrada.")

        return self._repo_sessoes.adicionar(sessao)

    def listar(self):
        return self._repo_sessoes.listar()

    def listar_disciplinas(self):
        return self._repo_disciplinas.listar()

    def remover(self, sessao_id):
        if self._repo_sessoes.buscar(sessao_id) is None:
            raise ErroDeNegocio("Sessão não encontrada.")
        self._repo_sessoes.remover(sessao_id)

    def nome_disciplina(self, disciplina_id):
        disciplina = self._repo_disciplinas.buscar(disciplina_id)
        return disciplina.nome if disciplina else "Disciplina desconhecida"
