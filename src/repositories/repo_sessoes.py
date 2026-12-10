"""Repositório de sessões de estudo."""

from ..models.sessao_estudo import SessaoEstudo
from .repositorio import Repositorio


class RepoSessoes(Repositorio):
    def _nome_arquivo(self):
        return "sessoes_estudo"

    def _entidade_de(self, dados): 
        return SessaoEstudo(
            dados["id"],
            dados.get("tipo", "academica"),
            dados.get("disciplina_id"),
            dados["assunto"],
            dados["duracao_min"],
            dados["data"],
        )    
    
    def desvincular_disciplina(self, disciplina_id):
        
        sessoes = self._carregar()

        for sessao in sessoes:
            if sessao.disciplina_id == disciplina_id:
                sessao.desvincular_disciplina()

        self._gravar(sessoes)
    