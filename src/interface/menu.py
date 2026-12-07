"""Menu base: o laço de repetição é escrito uma vez só (template method)."""

from abc import ABC, abstractmethod

from ..excecoes import ErroDeNegocio
from .leitor import Leitor


class Menu(ABC):
    """Esqueleto de todos os menus.

    A filha só define o título e as opções. O laço, a opção 0, a opção
    inválida e o tratamento de ErroDeNegocio ficam aqui.
    """

    SEPARADOR = "-"
    ROTULO_SAIDA = "Voltar"

    def __init__(self, leitor=None):
        self._leitor = leitor or Leitor()

    @property
    @abstractmethod
    def titulo(self):
        """Título mostrado no cabeçalho."""

    @abstractmethod
    def opcoes(self):
        """Devolve {"1": ("Texto da opção", metodo_que_executa), ...}."""

    def _mostrar(self, opcoes):
        linha = self.SEPARADOR * 24
        print(f"\n{linha}")
        print(self.titulo.center(24).rstrip())
        print(f"{linha}\n")

        for chave, (texto, _acao) in opcoes.items():
            print(f"{chave} - {texto}")

        print(f"0 - {self.ROTULO_SAIDA}")

    def executar(self):
        opcoes = self.opcoes()

        while True:
            self._mostrar(opcoes)
            escolha = input("\nEscolha uma opção: ").strip()

            if escolha == "0":
                return

            if escolha not in opcoes:
                print()
                self._leitor.mostrar_erro("Opção inválida.")
                continue

            _texto, acao = opcoes[escolha]

            try:
                acao()
            except ErroDeNegocio as erro:
                # as ações só dão raise; o menu mostra a mensagem
                self._leitor.mostrar_erro(str(erro))
