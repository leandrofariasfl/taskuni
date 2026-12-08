"""Classe mãe de tudo que tem id e é salvo no JSON."""

from abc import ABC, abstractmethod

from ..excecoes import ErroDeNegocio
from .validacoes import id_valido


class EntidadeBase(ABC):
    """Identidade e persistência comuns a todas as entidades.

    É abstrata: não faz sentido existir uma "entidade genérica".
    Cada filha é obrigada a ensinar como vira dicionário (para gravar no JSON).
    O caminho inverso (dicionário -> entidade) é feito pelo repositório de
    cada entidade, no método _entidade_de, chamando o construtor.
    """

    def __init__(self, id):
        # None = entidade nova; o repositório define o id ao salvar
        if id is not None and not id_valido(id):
            raise ErroDeNegocio("ID inválido.")
        self._id = id

    @property
    def id(self):
        # sem setter: o id só é lido
        return self._id

    def definir_id(self, novo_id):
        """Usado pelo repositório ao salvar. Só funciona uma vez."""
        if self._id is not None:
            raise ErroDeNegocio("Esta entidade já possui ID.")

        if not id_valido(novo_id):
            raise ErroDeNegocio("ID inválido.")

        self._id = novo_id

    @abstractmethod
    def para_dict(self):
        """Devolve um dicionário pronto para gravar em JSON."""

    def __eq__(self, outro):
        if self is outro:
            return True

        # classes diferentes ou entidades novas (sem id) nunca são iguais
        if type(self) is not type(outro):
            return False

        if self._id is None or outro._id is None:
            return False

        return self._id == outro._id
