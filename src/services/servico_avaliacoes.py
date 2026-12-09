"""Regras de negócio das avaliações."""

from ..excecoes import ErroDeNegocio
from ..models.avaliacao import Avaliacao
from ..models.validacoes import id_valido


class ServicoAvaliacoes:
    def __init__(self, repo_avaliacoes, repo_disciplinas):
        self._repo_avaliacoes = repo_avaliacoes
        self._repo_disciplinas = repo_disciplinas

    def _garantir_disciplina(self, disciplina_id):
        if not id_valido(disciplina_id) or self._repo_disciplinas.buscar(disciplina_id) is None:
            raise ErroDeNegocio("Disciplina não encontrada.")

    def adicionar(self, disciplina_id, unidade, me, principal):
        self._garantir_disciplina(disciplina_id)
        avaliacao = Avaliacao(None, disciplina_id, unidade, me, principal)
        for existente in self._repo_avaliacoes.listar_por_disciplina(disciplina_id):
            if existente.unidade == unidade:
                raise ErroDeNegocio(f"Já existe um registro da UP{unidade} para essa disciplina.")
        return self._repo_avaliacoes.adicionar(avaliacao)

    def listar(self, disciplina_id=None):
        if disciplina_id is None:
            return self._repo_avaliacoes.listar()
        if not id_valido(disciplina_id):
            raise ErroDeNegocio("ID de disciplina inválido.")
        return self._repo_avaliacoes.listar_por_disciplina(disciplina_id)

    def buscar(self, avaliacao_id):
        if not id_valido(avaliacao_id):
            raise ErroDeNegocio("ID de avaliação inválido.")
        avaliacao = self._repo_avaliacoes.buscar(avaliacao_id)
        if avaliacao is None:
            raise ErroDeNegocio("Avaliação não encontrada.")
        return avaliacao

    def atualizar(self, avaliacao_id, me, principal):
        avaliacao = self.buscar(avaliacao_id)
        self._garantir_disciplina(avaliacao.disciplina_id)
        # Cria o objeto validado antes de gravar, sem alterar o registro anterior.
        atualizada = Avaliacao(
            avaliacao.id, avaliacao.disciplina_id, avaliacao.unidade, me, principal,
        )
        return self._repo_avaliacoes.atualizar(atualizada)

    def remover(self, avaliacao_id):
        self.buscar(avaliacao_id)
        self._repo_avaliacoes.remover(avaliacao_id)

    def listar_disciplinas(self):
        return self._repo_disciplinas.listar()

    def nome_disciplina(self, disciplina_id):
        if disciplina_id is None:
            return "Disciplina removida"
        if not id_valido(disciplina_id):
            return "Disciplina desconhecida"
        disciplina = self._repo_disciplinas.buscar(disciplina_id)
        return disciplina.nome if disciplina else "Disciplina desconhecida"

    def media_geral(self, disciplina_id):
        if not id_valido(disciplina_id):
            return None
        up1 = None
        up2 = None
        for avaliacao in self._repo_avaliacoes.listar_por_disciplina(disciplina_id):
            if avaliacao.unidade == 1:
                up1 = avaliacao.nota_unidade
            elif avaliacao.unidade == 2:
                up2 = avaliacao.nota_unidade
        if up1 is None or up2 is None:
            return None
        return (up1 + up2) / 2
