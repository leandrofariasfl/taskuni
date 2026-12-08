"""Disciplina (matéria) cadastrada pelo estudante."""

from ..excecoes import ErroDeNegocio
from .entidade_base import EntidadeBase
from .validacoes import texto_obrigatorio


class Disciplina(EntidadeBase):
    """Uma matéria. O nome é obrigatório; o professor é opcional."""

    def __init__(self, id, nome, professor=None):
        super().__init__(id)
        self.nome = nome
        self.professor = professor

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        self._nome = texto_obrigatorio(valor, "O nome da disciplina é obrigatório.")

    @property
    def professor(self):
        return self._professor

    @professor.setter
    def professor(self, valor):
        if valor is None:
            self._professor = None
            return

        if not isinstance(valor, str):
            raise ErroDeNegocio("O nome do professor deve ser um texto.")

        # professor em branco significa "não informado" (None)
        self._professor = valor.strip() or None

    def para_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "professor": self.professor,
        }

    def __str__(self):
        professor = self.professor or "Não informado"
        return f"[{self.id}] {self.nome} | Professor: {professor}"
