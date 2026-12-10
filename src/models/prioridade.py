"""Prioridade de uma tarefa: valor calculado, nunca salvo."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Prioridade:

    importancia: int
    urgencia: int
    pontuacao: int
    faixa: str
