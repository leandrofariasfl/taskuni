"""Leitura e gravação de arquivos JSON."""

import json
import os
import tempfile
from pathlib import Path


class ArmazenamentoJSON:
    """Guarda listas de dicionários em arquivos JSON dentro de uma pasta.

    A pasta é recebida no __init__, então os testes usam uma pasta temporária.
    """

    def __init__(self, pasta):
        self._pasta = Path(pasta)

    def _caminho(self, nome):
        self._pasta.mkdir(parents=True, exist_ok=True)
        return self._pasta / f"{nome}.json"

    def carregar(self, nome):
        arquivo = self._caminho(nome)

        if not arquivo.exists():
            return []

        try:
            with arquivo.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # guarda o arquivo estragado como backup e recomeça vazio
            arquivo.rename(arquivo.with_suffix(".corrompido.json"))
            return []

    def gravar(self, nome, dados):
        arquivo = self._caminho(nome)

        # grava num temporário na MESMA pasta e troca no final:
        # se der erro no meio, o arquivo anterior continua intacto
        fd, temporario = tempfile.mkstemp(dir=arquivo.parent, suffix=".tmp")

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(dados, f, indent=4, ensure_ascii=False)
            os.replace(temporario, arquivo)
        except Exception:
            os.unlink(temporario)
            raise
