"""Regras de negócio dos conteúdos."""

from ..excecoes import ErroDeNegocio
from ..models.conteudo import Conteudo


class ServicoConteudos:
    """Orquestra Conteudo e repositórios. Recebe as dependências no __init__."""

    def __init__(self, repo_conteudos, repo_disciplinas):
        self._repo_conteudos = repo_conteudos
        self._repo_disciplinas = repo_disciplinas

    def adicionar(self, disciplina_id, titulo):
        conteudo = Conteudo(None, disciplina_id, titulo)

        if self._repo_disciplinas.buscar(disciplina_id) is None:
            raise ErroDeNegocio("Disciplina não encontrada.")

        return self._repo_conteudos.adicionar(conteudo)

    def listar(self, disciplina_id=None):
        if disciplina_id is None:
            return self._repo_conteudos.listar()

        return self._repo_conteudos.listar_por_disciplina(disciplina_id)

    def buscar(self, conteudo_id):
        conteudo = self._repo_conteudos.buscar(conteudo_id)

        if conteudo is None:
            raise ErroDeNegocio("Conteúdo não encontrado.")

        return conteudo

    def atualizar(self, conteudo_id, titulo):
        conteudo = self.buscar(conteudo_id)
        conteudo.titulo = titulo
        return self._repo_conteudos.atualizar(conteudo)

    def remover(self, conteudo_id):
        self.buscar(conteudo_id)
        self._repo_conteudos.remover(conteudo_id)

    def nome_disciplina(self, disciplina_id):
        disciplina = self._repo_disciplinas.buscar(disciplina_id)

        if disciplina is None:
            return "Disciplina desconhecida"

        return disciplina.nome
