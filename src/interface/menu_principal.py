"""Menu principal do TASKUNI."""

from .menu import Menu


class MenuPrincipal(Menu):
    """Só liga o menu principal aos submenus, que já chegam montados."""

    titulo = "TASKUNI"
    SEPARADOR = "="
    ROTULO_SAIDA = "Sair"

    def __init__(
        self,
        menu_disciplinas,
        menu_conteudos,
        menu_tarefas,
        menu_avaliacoes,
        menu_sessoes,
        leitor=None,
    ):
        super().__init__(leitor)
        self._menu_disciplinas = menu_disciplinas
        self._menu_conteudos = menu_conteudos
        self._menu_tarefas = menu_tarefas
        self._menu_avaliacoes = menu_avaliacoes
        self._menu_sessoes = menu_sessoes

    def opcoes(self):
        return {
            "1": ("Disciplinas", self._menu_disciplinas.executar),
            "2": ("Conteúdos", self._menu_conteudos.executar),
            "3": ("Tarefas", self._menu_tarefas.executar),
            "4": ("Avaliações", self._menu_avaliacoes.executar),
            "5": ("Sessões de estudo", self._menu_sessoes.executar),
        }

    def executar(self):
        super().executar()
        print("\nAté logo!")
