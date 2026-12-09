"""Repositório de avaliações."""

from ..models.avaliacao import Avaliacao
from .repositorio import Repositorio


class RepoAvaliacoes(Repositorio):
    def _nome_arquivo(self):
        return "avaliacoes"

    def _entidade_de(self, dados):
        # O JSON procedural também tinha "titulo" (UP1/UP2), derivado da unidade.
        return Avaliacao(
            dados["id"], dados["disciplina_id"], dados["unidade"],
            dados["me"], dados["principal"],
        )

    def listar_por_disciplina(self, disciplina_id):
        return [a for a in self.listar() if a.disciplina_id == disciplina_id]

    def desvincular_disciplina(self, disciplina_id):
        avaliacoes = self._carregar()
        for avaliacao in avaliacoes:
            if avaliacao.disciplina_id == disciplina_id:
                avaliacao.desvincular_disciplina()
        self._gravar(avaliacoes)
