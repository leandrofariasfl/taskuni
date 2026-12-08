"""Conteúdo (assunto) pertencente a uma disciplina."""

from ..excecoes import ErroDeNegocio
from .entidade_base import EntidadeBase
from .validacoes import id_valido, texto_obrigatorio


class Conteudo(EntidadeBase):
    """Um assunto de uma disciplina. Não existe sem disciplina."""

    def __init__(self, id, disciplina_id, titulo):
        super().__init__(id)

        if not id_valido(disciplina_id):
            raise ErroDeNegocio("O conteúdo precisa de uma disciplina.")

        self._disciplina_id = disciplina_id
        self.titulo = titulo

    @property
    def disciplina_id(self):
        return self._disciplina_id

    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, valor):
        self._titulo = texto_obrigatorio(valor, "O título do conteúdo é obrigatório.")

    def para_dict(self):
        return {
            "id": self.id,
            "disciplina_id": self.disciplina_id,
            "titulo": self.titulo,
        }

    def __str__(self):
        return f"[{self.id}] {self.titulo}"
