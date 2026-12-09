"""Repositório de sessões de estudo."""

from ..models.sessao_estudo import SessaoEstudo
from .repositorio import Repositorio


class RepoSessoesEstudo(Repositorio):
    def _nome_arquivo(self):
        return "sessoes_estudo"

    def _entidade_de(self, dados):
        return SessaoEstudo.de_dict(dados)
