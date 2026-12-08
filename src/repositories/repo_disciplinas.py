"""Repositório de disciplinas."""

from ..models.disciplina import Disciplina
from .repositorio import Repositorio


class RepoDisciplinas(Repositorio):
    def _nome_arquivo(self):
        return "disciplinas"

    def _entidade_de(self, dados):
        # .get: um JSON antigo pode não ter a chave "professor"
        return Disciplina(dados["id"], dados["nome"], dados.get("professor"))

    def buscar_por_nome(self, nome):
        """Devolve a disciplina com esse nome (sem diferenciar maiúsculas) ou None."""
        for disciplina in self.listar():
            if disciplina.nome.lower() == nome.lower():
                return disciplina

        return None
