"""Classe mãe de Tarefa e SessaoEstudo (tipo + disciplina opcional)."""

from abc import abstractmethod

from ..excecoes import ErroDeNegocio
from .entidade_base import EntidadeBase
from .validacoes import id_valido

TIPOS = ("academica", "pessoal")


def _normalizar_tipo(tipo):
    if isinstance(tipo, str):
        tipo = tipo.strip().lower()

    if tipo not in TIPOS:
        raise ErroDeNegocio("Tipo inválido. Use academica ou pessoal.")

    return tipo


class Atividade(EntidadeBase):
    """Algo que o estudante faz: acadêmico (com ou sem disciplina) ou pessoal.

    Regra: atividade pessoal nunca tem disciplina.
    """

    def __init__(self, id, tipo, disciplina_id):
        super().__init__(id)
        self._tipo = _normalizar_tipo(tipo)
        self._disciplina_id = None
        # passa pelo setter, que confere a regra usando o tipo já definido
        self.disciplina_id = disciplina_id

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, valor):
        valor = _normalizar_tipo(valor)

        if valor == "pessoal" and self._disciplina_id is not None:
            raise ErroDeNegocio("Atividade pessoal não pode ter disciplina.")

        self._tipo = valor

    @property
    def disciplina_id(self):
        return self._disciplina_id

    @disciplina_id.setter
    def disciplina_id(self, valor):
        if valor is not None:
            if self._tipo == "pessoal":
                raise ErroDeNegocio("Atividade pessoal não pode ter disciplina.")

            if not id_valido(valor):
                raise ErroDeNegocio("ID de disciplina inválido.")

        self._disciplina_id = valor

    def desvincular_disciplina(self):
        """Usado quando a disciplina é removida: a atividade é preservada."""
        self._disciplina_id = None

    def origem(self, nome_disciplina=None):
        """Texto de origem para exibição: Pessoal, Acadêmica ou o nome da disciplina."""
        if self._tipo == "pessoal":
            return "Pessoal"

        if self._disciplina_id is None:
            return "Acadêmica"

        return nome_disciplina or f"Disciplina {self._disciplina_id}"

    @abstractmethod
    def resumo(self, nome_disciplina=None):
        """Texto de uma linha para listagens. Cada filha monta o seu."""
