"""Tarefa: obrigação acadêmica ou pessoal com prazo."""

from datetime import date

from ..excecoes import ErroDeNegocio
from .atividade import Atividade
from .prioridade import Prioridade
from .validacoes import converter_data, texto_obrigatorio

IMPORTANCIAS = ("baixa", "media", "alta")
STATUS = ("pendente", "concluida")

PONTOS_IMPORTANCIA = {"baixa": 1, "media": 2, "alta": 3}


def _normalizar_opcao(valor, opcoes, mensagem):
    """Tira espaços, põe em minúsculas e confere se está entre as opções."""
    if isinstance(valor, str):
        valor = valor.strip().lower()

    if valor not in opcoes:
        raise ErroDeNegocio(mensagem)

    return valor


def _urgencia_por_dias(dias):
    if dias < 0:
        return 5

    if dias <= 1:
        return 4

    if dias <= 3:
        return 3

    if dias <= 7:
        return 2

    return 1


def _faixa_por_pontuacao(pontuacao):
    if pontuacao <= 3:
        return "baixa"

    if pontuacao <= 5:
        return "media"

    return "alta"


class Tarefa(Atividade):

    def __init__(
        self, id, tipo, disciplina_id, titulo, descricao, prazo, importancia,
        status="pendente",
    ):
        super().__init__(id, tipo, disciplina_id)
        self.titulo = titulo
        self.descricao = descricao
        self.prazo = prazo
        self.importancia = importancia
        self._status = _normalizar_opcao(
            status, STATUS, "Status inválido. Use pendente ou concluida.",
        )

    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, valor):
        self._titulo = texto_obrigatorio(valor, "O título da tarefa é obrigatório.")

    @property
    def descricao(self):
        return self._descricao

    @descricao.setter
    def descricao(self, valor):
        self._descricao = texto_obrigatorio(
            valor, "A descrição da tarefa é obrigatória.",
        )

    @property
    def prazo(self):
        return self._prazo

    @prazo.setter
    def prazo(self, valor):
        self._prazo = converter_data(valor)

    @property
    def importancia(self):
        return self._importancia

    @importancia.setter
    def importancia(self, valor):
        self._importancia = _normalizar_opcao(
            valor, IMPORTANCIAS, "Importância inválida. Use baixa, media ou alta.",
        )

    @property
    def status(self):
        return self._status

    def concluir(self):
        if self._status == "concluida":
            raise ErroDeNegocio("A tarefa já está concluída.")

        self._status = "concluida"

    def reabrir(self):
        if self._status == "pendente":
            raise ErroDeNegocio("A tarefa já está pendente.")

        self._status = "pendente"

    def dias_ate_prazo(self, hoje=None):
        hoje = hoje or date.today()
        return (self._prazo - hoje).days

    def esta_atrasada(self, hoje=None):
        return self._status == "pendente" and self.dias_ate_prazo(hoje) < 0

    def prioridade(self, hoje=None):
        if self._status == "concluida":
            return None

        importancia = PONTOS_IMPORTANCIA[self._importancia]
        urgencia = _urgencia_por_dias(self.dias_ate_prazo(hoje))
        pontuacao = importancia + urgencia

        return Prioridade(
            importancia, urgencia, pontuacao, _faixa_por_pontuacao(pontuacao),
        )

    def para_dict(self):
        return {
            "id": self.id,
            "tipo": self.tipo,
            "disciplina_id": self.disciplina_id,
            "titulo": self.titulo,
            "descricao": self.descricao,
            "prazo": self.prazo.isoformat(),
            "importancia": self.importancia,
            "status": self.status,
        }

    def resumo(self, nome_disciplina=None, hoje=None):
        texto = (
            f"[{self.id}] {self.titulo} | {self.origem(nome_disciplina)} | "
            f"Prazo: {self.prazo.isoformat()} | Importância: {self.importancia} | "
            f"Status: {self.status}"
        )

        if self.esta_atrasada(hoje):
            texto += " | ATRASADA"

        return texto
