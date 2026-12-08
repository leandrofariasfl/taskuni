"""Funções de validação compartilhadas pelas entidades.

Ficam num só lugar para as 5 entidades não copiarem o mesmo código.
Todas lançam ErroDeNegocio quando o valor é inválido.
"""

from datetime import date, datetime

from ..excecoes import ErroDeNegocio


def id_valido(valor):
    """True se for um inteiro positivo (bool não vale, pois é subtipo de int)."""
    return isinstance(valor, int) and not isinstance(valor, bool) and valor > 0


def texto_obrigatorio(valor, mensagem):
    """Devolve o texto sem espaços nas pontas; erro se for vazio ou não for texto."""
    if not isinstance(valor, str) or not valor.strip():
        raise ErroDeNegocio(mensagem)
    return valor.strip()


def converter_data(valor):
    """Aceita um date ou o texto 'AAAA-MM-DD' e devolve um date."""
    if isinstance(valor, date):
        return valor

    if isinstance(valor, str):
        try:
            convertida = datetime.strptime(valor, "%Y-%m-%d").date()
        except ValueError:
            convertida = None

        # strptime aceita "2026-1-5"; o formato exigido tem zeros à esquerda
        if convertida is not None and convertida.strftime("%Y-%m-%d") == valor:
            return convertida

    raise ErroDeNegocio("Data inválida. Use o formato AAAA-MM-DD.")
