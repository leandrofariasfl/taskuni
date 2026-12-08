import tempfile
import unittest
from pathlib import Path

from src.excecoes import ErroDeNegocio
from src.models.conteudo import Conteudo
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_conteudos import RepoConteudos
from src.repositories.repo_disciplinas import RepoDisciplinas
from src.services.servico_disciplinas import ServicoDisciplinas


class RepoDesvinculavelFalso:
    """Faz o papel de RepoAvaliacoes/RepoTarefas/RepoSessoes (outras trilhas).

    Só guarda os ids recebidos em desvincular_disciplina.
    """

    def __init__(self):
        self.desvinculados = []

    def desvincular_disciplina(self, disciplina_id):
        self.desvinculados.append(disciplina_id)


class TestServicoDisciplinas(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        arm = ArmazenamentoJSON(Path(self._tmp.name))

        self.repo_disciplinas = RepoDisciplinas(arm)
        self.repo_conteudos = RepoConteudos(arm)
        self.repo_avaliacoes = RepoDesvinculavelFalso()
        self.repo_tarefas = RepoDesvinculavelFalso()
        self.repo_sessoes = RepoDesvinculavelFalso()

        self.servico = ServicoDisciplinas(
            self.repo_disciplinas,
            self.repo_conteudos,
            self.repo_avaliacoes,
            self.repo_tarefas,
            self.repo_sessoes,
        )

    # --- adicionar ---

    def test_adicionar(self):
        disciplina = self.servico.adicionar("  POO ", " Fernando ")
        self.assertEqual(disciplina.id, 1)
        self.assertEqual(disciplina.nome, "POO")
        self.assertEqual(disciplina.professor, "Fernando")

    def test_adicionar_sem_professor(self):
        self.assertIsNone(self.servico.adicionar("POO").professor)
        self.assertIsNone(self.servico.adicionar("BD", "").professor)

    def test_adicionar_nome_vazio(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.adicionar("   ")

    def test_adicionar_nome_duplicado_ignora_maiusculas(self):
        self.servico.adicionar("POO")
        with self.assertRaises(ErroDeNegocio):
            self.servico.adicionar("poo")
        self.assertEqual(len(self.servico.listar()), 1)

    # --- listar e buscar ---

    def test_listar(self):
        self.assertEqual(self.servico.listar(), [])
        self.servico.adicionar("POO")
        self.assertEqual(len(self.servico.listar()), 1)

    def test_buscar(self):
        self.servico.adicionar("POO")
        self.assertEqual(self.servico.buscar(1).nome, "POO")

    def test_buscar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.buscar(9)

    # --- atualizar ---

    def test_atualizar_nome(self):
        self.servico.adicionar("POO", "Fernando")
        self.servico.atualizar(1, nome="POO 2")
        disciplina = self.servico.buscar(1)
        self.assertEqual(disciplina.nome, "POO 2")
        self.assertEqual(disciplina.professor, "Fernando")

    def test_atualizar_professor(self):
        self.servico.adicionar("POO", "Fernando")
        self.servico.atualizar(1, professor="Maria")
        self.assertEqual(self.servico.buscar(1).professor, "Maria")

    def test_atualizar_professor_vazio_limpa(self):
        self.servico.adicionar("POO", "Fernando")
        self.servico.atualizar(1, professor="")
        self.assertIsNone(self.servico.buscar(1).professor)

    def test_atualizar_sem_campos_mantem_tudo(self):
        self.servico.adicionar("POO", "Fernando")
        self.servico.atualizar(1)
        self.assertEqual(self.servico.buscar(1).nome, "POO")
        self.assertEqual(self.servico.buscar(1).professor, "Fernando")

    def test_atualizar_nome_vazio_mantem_o_anterior(self):
        self.servico.adicionar("POO")
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(1, nome="  ")
        self.assertEqual(self.servico.buscar(1).nome, "POO")

    def test_atualizar_para_nome_de_outra_disciplina(self):
        self.servico.adicionar("POO")
        self.servico.adicionar("BD")
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(2, nome="poo")
        self.assertEqual(self.servico.buscar(2).nome, "BD")

    def test_atualizar_mantendo_o_proprio_nome_e_permitido(self):
        self.servico.adicionar("POO")
        self.servico.atualizar(1, nome="poo")  # só muda a caixa
        self.assertEqual(self.servico.buscar(1).nome, "poo")

    def test_atualizar_inexistente(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.atualizar(9, nome="x")

    # --- remover e cascata ---

    def test_remover(self):
        self.servico.adicionar("POO")
        self.servico.remover(1)
        self.assertEqual(self.servico.listar(), [])

    def test_remover_inexistente_nao_aciona_a_cascata(self):
        with self.assertRaises(ErroDeNegocio):
            self.servico.remover(9)
        self.assertEqual(self.repo_avaliacoes.desvinculados, [])
        self.assertEqual(self.repo_tarefas.desvinculados, [])
        self.assertEqual(self.repo_sessoes.desvinculados, [])

    def test_cascata_apaga_so_os_conteudos_da_disciplina_removida(self):
        self.servico.adicionar("POO")
        self.servico.adicionar("BD")
        self.repo_conteudos.adicionar(Conteudo(None, 1, "Herança"))
        self.repo_conteudos.adicionar(Conteudo(None, 2, "SQL"))

        self.servico.remover(1)

        titulos = [c.titulo for c in self.repo_conteudos.listar()]
        self.assertEqual(titulos, ["SQL"])

    def test_cascata_desvincula_avaliacoes_tarefas_e_sessoes(self):
        self.servico.adicionar("POO")

        self.servico.remover(1)

        self.assertEqual(self.repo_avaliacoes.desvinculados, [1])
        self.assertEqual(self.repo_tarefas.desvinculados, [1])
        self.assertEqual(self.repo_sessoes.desvinculados, [1])

    def test_id_removido_nao_e_reaproveitado_por_engano_pelo_servico(self):
        # o repositório usa "maior id + 1"; a cascata existe justamente para
        # que registros antigos não passem a pertencer a uma disciplina nova
        self.servico.adicionar("POO")
        self.servico.remover(1)
        nova = self.servico.adicionar("BD")
        self.assertEqual(nova.id, 1)
        self.assertEqual(self.repo_avaliacoes.desvinculados, [1])


if __name__ == "__main__":
    unittest.main()
