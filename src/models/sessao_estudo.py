"""Sessão de estudo realizada pelo estudante."""

from datetime import date

from ..excecoes import ErroDeNegocio
from .atividade import Atividade
from .validacoes import converter_data, texto_obrigatorio


class SessaoEstudo(Atividade):
    """Registra assunto, duração e data de um período de estudo."""

    def __init__(self, id, tipo, disciplina_id, assunto, duracao_min, data):
        super().__init__(id, tipo, disciplina_id)
        self.assunto = assunto
        self.duracao_min = duracao_min
        self.data = data

    @property
    def assunto(self):
        return self._assunto

    @assunto.setter
    def assunto(self, valor):
        self._assunto = texto_obrigatorio(valor, "O assunto é obrigatório.")

    @property
    def duracao_min(self):
        return self._duracao_min

    @duracao_min.setter
    def duracao_min(self, valor):
        if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
            raise ErroDeNegocio("A duração deve ser um inteiro maior que zero.")
        self._duracao_min = valor

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, valor):
        convertida = converter_data(valor)
        if convertida > date.today():
            raise ErroDeNegocio("A data da sessão não pode ser futura.")
        self._data = convertida

    def para_dict(self):
        return {
            "id": self.id,
            "tipo": self.tipo,
            "disciplina_id": self.disciplina_id,
            "assunto": self.assunto,
            "duracao_min": self.duracao_min,
            "data": self.data.isoformat(),
        }

    @classmethod
    def de_dict(cls, dados):
        return cls(**dados)

    def resumo(self, nome_disciplina=None):
        return (
            f"[{self.id}] {self.assunto} | {self.origem(nome_disciplina)} | "
            f"{self.duracao_min} min | {self.data.isoformat()}"
        )
