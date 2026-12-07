"""Classes falsas usadas só nos testes (não fazem parte do projeto)."""

from src.models.entidade_base import EntidadeBase
from src.models.atividade import Atividade
from src.repositories.repositorio import Repositorio


class ItemFalso(EntidadeBase):
    def __init__(self, id, nome):
        super().__init__(id)
        self.nome = nome

    def para_dict(self):
        return {"id": self.id, "nome": self.nome}

    @classmethod
    def de_dict(cls, dados):
        return cls(dados["id"], dados["nome"])


class AtividadeFalsa(Atividade):
    def resumo(self, nome_disciplina=None):
        return f"atividade {self.id}"

    def para_dict(self):
        return {"id": self.id, "tipo": self.tipo, "disciplina_id": self.disciplina_id}

    @classmethod
    def de_dict(cls, dados):
        return cls(dados["id"], dados["tipo"], dados["disciplina_id"])


class RepoFalso(Repositorio):
    def _nome_arquivo(self):
        return "itens"

    def _entidade_de(self, dados):
        return ItemFalso.de_dict(dados)
