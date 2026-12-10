"""Teste de ponta a ponta: models + repositórios + ServicoDisciplinas em disco.

Não usa menus nem input(): garante que as camadas funcionam juntas e que a
remoção de disciplina preserva o histórico do estudante.
"""

import tempfile
import unittest
from pathlib import Path

from src.excecoes import ErroDeNegocio
from src.models.avaliacao import Avaliacao
from src.models.conteudo import Conteudo
from src.models.disciplina import Disciplina
from src.models.sessao_estudo import SessaoEstudo
from src.models.tarefa import Tarefa
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_avaliacoes import RepoAvaliacoes
from src.repositories.repo_conteudos import RepoConteudos
from src.repositories.repo_disciplinas import RepoDisciplinas
from src.repositories.repo_sessoes import RepoSessoes
from src.repositories.repo_tarefas import RepoTarefas
from src.services.servico_disciplinas import ServicoDisciplinas


class Sistema:
    """Monta repositórios e serviço sobre uma pasta (como a Aplicacao faz)."""

    def __init__(self, pasta):
        armazenamento = ArmazenamentoJSON(pasta)
        self.disciplinas = RepoDisciplinas(armazenamento)
        self.conteudos = RepoConteudos(armazenamento)
        self.avaliacoes = RepoAvaliacoes(armazenamento)
        self.tarefas = RepoTarefas(armazenamento)
        self.sessoes = RepoSessoes(armazenamento)
        self.servico = ServicoDisciplinas(
            self.disciplinas, self.conteudos, self.avaliacoes,
            self.tarefas, self.sessoes,
        )


class TestIntegracao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.pasta = Path(self._tmp.name)
        self.sistema = Sistema(self.pasta)

    def _popular(self, disciplina_id):
        """Um registro de cada tipo ligado à disciplina."""
        s = self.sistema
        s.conteudos.adicionar(Conteudo(None, disciplina_id, "Herança"))
        s.avaliacoes.adicionar(Avaliacao(None, disciplina_id, 1, 1.8, 6.5))
        s.tarefas.adicionar(Tarefa(None, "academica", disciplina_id, "Lista",
                                   "Exercícios", "2026-10-15", "media"))
        s.sessoes.adicionar(SessaoEstudo(None, "academica", disciplina_id,
                                         "Revisão", 60, "2026-10-05"))

    def test_remover_disciplina_preserva_o_historico(self):
        s = self.sistema
        poo = s.servico.adicionar("POO")
        bd = s.servico.adicionar("BD")
        self._popular(poo.id)
        self._popular(bd.id)

        s.servico.remover(poo.id)

        # a disciplina saiu e os conteúdos dela também
        self.assertIsNone(s.disciplinas.buscar(poo.id))
        self.assertEqual(s.conteudos.listar_por_disciplina(poo.id), [])

        # avaliação, tarefa e sessão foram preservadas, sem disciplina
        for repo in (s.avaliacoes, s.tarefas, s.sessoes):
            ids = [item.disciplina_id for item in repo.listar()]
            self.assertEqual(sorted(ids, key=lambda v: (v is not None, v)),
                             [None, bd.id], msg=type(repo).__name__)

        # a outra disciplina ficou intacta
        self.assertIsNotNone(s.disciplinas.buscar(bd.id))
        self.assertEqual(len(s.conteudos.listar_por_disciplina(bd.id)), 1)

    def test_nota_orfa_continua_calculavel(self):
        s = self.sistema
        poo = s.servico.adicionar("POO")
        self._popular(poo.id)

        s.servico.remover(poo.id)

        avaliacao = s.avaliacoes.listar()[0]
        self.assertIsNone(avaliacao.disciplina_id)
        self.assertAlmostEqual(avaliacao.nota_unidade, 8.3)

    def test_dados_sobrevivem_a_reinicio(self):
        poo = self.sistema.servico.adicionar("POO", "Fernando")
        self._popular(poo.id)

        reiniciado = Sistema(self.pasta)  # objetos novos, mesmos arquivos

        self.assertEqual(reiniciado.disciplinas.buscar(poo.id).professor, "Fernando")
        self.assertEqual(len(reiniciado.conteudos.listar()), 1)
        self.assertEqual(len(reiniciado.avaliacoes.listar()), 1)
        self.assertEqual(reiniciado.tarefas.listar()[0].prazo.isoformat(), "2026-10-15")
        self.assertEqual(reiniciado.sessoes.listar()[0].duracao_min, 60)

    def test_remover_disciplina_inexistente_nao_altera_nada(self):
        poo = self.sistema.servico.adicionar("POO")
        self._popular(poo.id)

        with self.assertRaises(ErroDeNegocio):
            self.sistema.servico.remover(99)

        self.assertIsNotNone(self.sistema.disciplinas.buscar(poo.id))
        self.assertEqual(len(self.sistema.conteudos.listar()), 1)
        self.assertEqual(self.sistema.tarefas.listar()[0].disciplina_id, poo.id)

    def test_avaliacao_orfa_nao_passa_para_disciplina_nova(self):
        # O id novo é "maior id + 1": se a nota continuasse apontando para o id
        # da disciplina removida, ela passaria a pertencer à próxima disciplina.
        s = self.sistema
        s.servico.adicionar("POO")
        ultima = s.servico.adicionar("BD")
        s.avaliacoes.adicionar(Avaliacao(None, ultima.id, 1, 1, 5))

        s.servico.remover(ultima.id)
        nova = s.servico.adicionar("Redes")

        self.assertEqual(nova.id, ultima.id)  # o id foi reaproveitado
        self.assertIsNone(s.avaliacoes.listar()[0].disciplina_id)


if __name__ == "__main__":
    unittest.main()
