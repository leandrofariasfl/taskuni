"""Menu de terminal para registrar e consultar sessões de estudo."""

from .menu import Menu
from ..repositories.armazenamento_json import ArmazenamentoJSON
from ..repositories.repo_disciplinas import RepoDisciplinas
from ..repositories.repo_sessoes_estudo import RepoSessoesEstudo
from ..services.servico_sessoes_estudo import ServicoSessoesEstudo


class MenuSessoes(Menu):
    titulo = "SESSÕES DE ESTUDO"

    def __init__(self, servico, leitor=None):
        super().__init__(leitor)
        self._servico = servico

    def opcoes(self):
        return {
            "1": ("Registrar sessão", self.adicionar),
            "2": ("Listar sessões", self.listar),
            "3": ("Remover sessão", self.remover),
        }

    def adicionar(self):
        tipo = self._leitor.escolher("Tipo da sessão:", ("academica", "pessoal"))
        if tipo is None:
            return

        disciplina_id = None
        if tipo == "academica":
            disciplinas = self._servico.listar_disciplinas()
            if disciplinas:
                for disciplina in disciplinas:
                    print(f"  [{disciplina.id}] {disciplina.nome}")
                vincular = self._leitor.escolher(
                    "Vincular a uma disciplina?", ("sim", "nao")
                )
                if vincular is None:
                    return
                if vincular == "sim":
                    disciplina_id = self._leitor.ler_id("ID da disciplina: ")
                    if disciplina_id is None:
                        return
            else:
                self._leitor.mostrar_aviso(
                    "Nenhuma disciplina cadastrada. A sessão ficará sem disciplina."
                )

        assunto = self._leitor.ler_texto("Assunto estudado: ")
        duracao = self._leitor.ler_minutos("Duração em minutos: ")
        if duracao is None:
            return
        data = self._leitor.ler_texto("Data (AAAA-MM-DD): ")

        sessao = self._servico.adicionar(tipo, disciplina_id, assunto, duracao, data)
        self._leitor.mostrar_ok("Sessão registrada com sucesso.")
        nome = (
            self._servico.nome_disciplina(disciplina_id)
            if disciplina_id is not None else None
        )
        print(sessao.resumo(nome))

    def listar(self):
        sessoes = self._servico.listar()
        if not sessoes:
            self._leitor.mostrar_aviso("Nenhuma sessão registrada.")
            return

        for sessao in sessoes:
            nome = (
                self._servico.nome_disciplina(sessao.disciplina_id)
                if sessao.disciplina_id is not None else None
            )
            print(sessao.resumo(nome))

    def remover(self):
        sessao_id = self._leitor.ler_id("ID da sessão: ")
        if sessao_id is None:
            return
        self._servico.remover(sessao_id)
        self._leitor.mostrar_ok("Sessão removida com sucesso.")


def menu_sessoes():
    """Monta as dependências usadas pelo aplicativo de terminal."""
    armazenamento = ArmazenamentoJSON("src/dados")
    repo_sessoes = RepoSessoesEstudo(armazenamento)
    repo_disciplinas = RepoDisciplinas(armazenamento)
    servico = ServicoSessoesEstudo(repo_sessoes, repo_disciplinas)
    MenuSessoes(servico).executar()
