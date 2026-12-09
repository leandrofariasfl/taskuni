"""Notas de uma unidade de uma disciplina."""

from ..excecoes import ErroDeNegocio
from .entidade_base import EntidadeBase
from .validacoes import id_valido


class Avaliacao(EntidadeBase):
    ME_MAX = 2
    PRINCIPAL_MAX = 8

    def __init__(self, id, disciplina_id, unidade, me, principal):
        super().__init__(id)
        if disciplina_id is not None and not id_valido(disciplina_id):
            raise ErroDeNegocio("ID de disciplina inválido.")
        if not id_valido(unidade) or unidade not in (1, 2):
            raise ErroDeNegocio("Unidade inválida. Use 1 ou 2.")
        self._disciplina_id = disciplina_id
        self._unidade = unidade
        self.me = me
        self.principal = principal

    @property
    def disciplina_id(self):
        return self._disciplina_id

    @property
    def unidade(self):
        return self._unidade

    @property
    def me(self):
        return self._me

    @me.setter
    def me(self, valor):
        self._me = self._validar_nota(valor, self.ME_MAX, "da ME")

    @property
    def principal(self):
        return self._principal

    @principal.setter
    def principal(self, valor):
        self._principal = self._validar_nota(valor, self.PRINCIPAL_MAX, "principal")

    def _validar_nota(self, valor, limite, nome):
        if not isinstance(valor, (int, float)) or isinstance(valor, bool):
            raise ErroDeNegocio(f"A nota {nome} deve ser numérica.")
        if not 0 <= valor <= limite:
            raise ErroDeNegocio(f"A nota {nome} deve estar entre 0 e {limite}.")
        return valor

    @property
    def nota_unidade(self):
        return self.me + self.principal

    def desvincular_disciplina(self):
        self._disciplina_id = None

    def para_dict(self):
        return {
            "id": self.id,
            "disciplina_id": self.disciplina_id,
            "unidade": self.unidade,
            "me": self.me,
            "principal": self.principal,
        }

    def __str__(self):
        return (
            f"[{self.id}] UP{self.unidade} | ME: {self.me:.1f}/2 | "
            f"Principal: {self.principal:.1f}/8 | Total: {self.nota_unidade:.1f}/10"
        )
