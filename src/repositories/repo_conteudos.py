"""Repositório de conteúdos."""

from ..models.conteudo import Conteudo
from .repositorio import Repositorio


class RepoConteudos(Repositorio):
    def _nome_arquivo(self):
        return "conteudos"

    def _entidade_de(self, dados):
        return Conteudo(dados["id"], dados["disciplina_id"], dados["titulo"])

    def listar_por_disciplina(self, disciplina_id):
        return [c for c in self.listar() if c.disciplina_id == disciplina_id]

    def remover_por_disciplina(self, disciplina_id):
        restantes = [c for c in self._carregar() if c.disciplina_id != disciplina_id]
        self._gravar(restantes)
