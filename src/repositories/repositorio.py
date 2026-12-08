"""Repositório genérico: o CRUD é escrito uma vez só."""

from abc import ABC, abstractmethod

from ..excecoes import ErroDeNegocio


class Repositorio(ABC):
    """Salva e recupera entidades. Não conhece regras de negócio.

    Cada filha só diz qual é o arquivo e como transformar um dicionário
    em entidade. Todo o resto é herdado.
    """

    def __init__(self, armazenamento):
        self._armazenamento = armazenamento

    @abstractmethod
    def _nome_arquivo(self):
        """Nome do arquivo JSON, sem a extensão."""

    @abstractmethod
    def _entidade_de(self, dados):
        """Cria a entidade a partir de um dicionário."""

    def _carregar(self):
        dados = self._armazenamento.carregar(self._nome_arquivo())
        return [self._entidade_de(item) for item in dados]

    def _gravar(self, entidades):
        self._armazenamento.gravar(
            self._nome_arquivo(),
            [entidade.para_dict() for entidade in entidades],
        )

    def listar(self):
        return self._carregar()

    def buscar(self, id):
        for entidade in self._carregar():
            if entidade.id == id:
                return entidade

        return None

    def adicionar(self, entidade):
        if entidade.id is not None:
            raise ErroDeNegocio("Esta entidade já possui ID.")

        entidades = self._carregar()
        maior = max((e.id for e in entidades), default=0)

        entidade.definir_id(maior + 1)
        entidades.append(entidade)
        self._gravar(entidades)

        return entidade

    def atualizar(self, entidade):
        entidades = self._carregar()

        for posicao, existente in enumerate(entidades):
            if entidade.id is not None and existente.id == entidade.id:
                entidades[posicao] = entidade
                self._gravar(entidades)
                return entidade

        raise ErroDeNegocio("Registro não encontrado.")

    def remover(self, id):
        entidades = self._carregar()
        restantes = [e for e in entidades if e.id != id]

        if len(restantes) == len(entidades):
            raise ErroDeNegocio("Registro não encontrado.")

        self._gravar(restantes)
