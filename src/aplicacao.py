"""Monta o sistema: é o único lugar que cria repositórios, serviços e menus."""

from pathlib import Path

from .interface.menu_avaliacoes import MenuAvaliacoes
from .interface.menu_conteudos import MenuConteudos
from .interface.menu_disciplinas import MenuDisciplinas
from .interface.menu_principal import MenuPrincipal
from .interface.menu_sessoes import MenuSessoes
from .interface.menu_tarefas import MenuTarefas
from .repositories.armazenamento_json import ArmazenamentoJSON
from .repositories.repo_avaliacoes import RepoAvaliacoes
from .repositories.repo_conteudos import RepoConteudos
from .repositories.repo_disciplinas import RepoDisciplinas
from .repositories.repo_sessoes import RepoSessoes
from .repositories.repo_tarefas import RepoTarefas
from .services.servico_avaliacoes import ServicoAvaliacoes
from .services.servico_conteudos import ServicoConteudos
from .services.servico_disciplinas import ServicoDisciplinas
from .services.servico_sessoes import ServicoSessoes
from .services.servico_tarefas import ServicoTarefas

PASTA_DADOS_PADRAO = Path(__file__).resolve().parent / "dados"


class Aplicacao:

    def __init__(self, pasta_dados=None):
        armazenamento = ArmazenamentoJSON(pasta_dados or PASTA_DADOS_PADRAO)

        repo_disciplinas = RepoDisciplinas(armazenamento)
        repo_conteudos = RepoConteudos(armazenamento)
        repo_avaliacoes = RepoAvaliacoes(armazenamento)
        repo_tarefas = RepoTarefas(armazenamento)
        repo_sessoes = RepoSessoes(armazenamento)

        servico_disciplinas = ServicoDisciplinas(
            repo_disciplinas,
            repo_conteudos,
            repo_avaliacoes,
            repo_tarefas,
            repo_sessoes,
        )
        servico_conteudos = ServicoConteudos(repo_conteudos, repo_disciplinas)
        servico_avaliacoes = ServicoAvaliacoes(repo_avaliacoes, repo_disciplinas)
        servico_tarefas = ServicoTarefas(repo_tarefas, repo_disciplinas)
        servico_sessoes = ServicoSessoes(repo_sessoes, repo_disciplinas)

        self._menu_principal = MenuPrincipal(
            MenuDisciplinas(servico_disciplinas),
            MenuConteudos(servico_conteudos),
            MenuTarefas(servico_tarefas),
            MenuAvaliacoes(servico_avaliacoes),
            MenuSessoes(servico_sessoes),
        )

    def executar(self):
        self._menu_principal.executar()
