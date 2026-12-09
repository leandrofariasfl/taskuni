"""Menu de terminal de avaliações."""

from pathlib import Path

from .menu import Menu
from ..repositories.armazenamento_json import ArmazenamentoJSON
from ..repositories.repo_avaliacoes import RepoAvaliacoes
from ..repositories.repo_disciplinas import RepoDisciplinas
from ..services.servico_avaliacoes import ServicoAvaliacoes


class MenuAvaliacoes(Menu):
    titulo = "AVALIAÇÕES"

    def __init__(self, servico, leitor=None):
        super().__init__(leitor)
        self._servico = servico

    def opcoes(self):
        return {
            "1": ("Registrar notas", self.adicionar),
            "2": ("Listar notas", self.listar),
            "3": ("Atualizar notas", self.atualizar),
            "4": ("Remover registro", self.remover),
            "5": ("Ver média da disciplina", self.mostrar_media),
        }

    def _mostrar_disciplinas(self):
        disciplinas = self._servico.listar_disciplinas()
        if not disciplinas:
            self._leitor.mostrar_aviso("Nenhuma disciplina cadastrada.")
            return False
        print("Disciplinas cadastradas:")
        for disciplina in disciplinas:
            print(f"  [{disciplina.id}] {disciplina.nome}")
        return True

    def _mostrar_avaliacao(self, avaliacao):
        nome = self._servico.nome_disciplina(avaliacao.disciplina_id)
        print(f"{avaliacao} | Disciplina: {nome}")

    def adicionar(self):
        if not self._mostrar_disciplinas():
            return
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")
        if disciplina_id is None:
            return
        unidade = self._leitor.ler_id("Unidade (1 ou 2): ")
        if unidade is None:
            return
        me = self._leitor.ler_nota("Nota da ME (0 a 2): ")
        if me is None:
            return
        principal = self._leitor.ler_nota("Nota principal (0 a 8): ")
        if principal is None:
            return
        avaliacao = self._servico.adicionar(disciplina_id, unidade, me, principal)
        self._leitor.mostrar_ok("Avaliação registrada com sucesso.")
        self._mostrar_avaliacao(avaliacao)

    def listar(self):
        avaliacoes = self._servico.listar()
        if not avaliacoes:
            self._leitor.mostrar_aviso("Nenhuma avaliação registrada.")
            return
        for avaliacao in avaliacoes:
            self._mostrar_avaliacao(avaliacao)

    def atualizar(self):
        avaliacao_id = self._leitor.ler_id("ID da avaliação: ")
        if avaliacao_id is None:
            return
        self._mostrar_avaliacao(self._servico.buscar(avaliacao_id))
        me = self._leitor.ler_nota("Nova nota da ME (0 a 2): ")
        if me is None:
            return
        principal = self._leitor.ler_nota("Nova nota principal (0 a 8): ")
        if principal is None:
            return
        atualizada = self._servico.atualizar(avaliacao_id, me, principal)
        self._leitor.mostrar_ok("Avaliação atualizada com sucesso.")
        self._mostrar_avaliacao(atualizada)

    def remover(self):
        avaliacao_id = self._leitor.ler_id("ID da avaliação: ")
        if avaliacao_id is None:
            return
        self._servico.remover(avaliacao_id)
        self._leitor.mostrar_ok("Avaliação removida com sucesso.")

    def mostrar_media(self):
        if not self._mostrar_disciplinas():
            return
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")
        if disciplina_id is None:
            return
        media = self._servico.media_geral(disciplina_id)
        if media is None:
            self._leitor.mostrar_aviso(
                "Ainda não há notas das duas unidades para calcular a média geral."
            )
            return
        self._leitor.mostrar_ok(f"Média geral da disciplina: {media:.1f}")


def menu_avaliacoes():
    """Ponto de entrada compatível com o menu principal atual."""
    armazenamento = ArmazenamentoJSON(Path(__file__).resolve().parents[1] / "dados")
    servico = ServicoAvaliacoes(
        RepoAvaliacoes(armazenamento), RepoDisciplinas(armazenamento),
    )
    MenuAvaliacoes(servico).executar()
