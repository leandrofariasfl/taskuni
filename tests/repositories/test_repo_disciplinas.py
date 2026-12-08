import tempfile
import unittest
from pathlib import Path

from src.models.disciplina import Disciplina
from src.repositories.armazenamento_json import ArmazenamentoJSON
from src.repositories.repo_disciplinas import RepoDisciplinas


class TestRepoDisciplinas(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.arm = ArmazenamentoJSON(Path(self._tmp.name))
        self.repo = RepoDisciplinas(self.arm)

    def test_arquivo_se_chama_disciplinas(self):
        self.repo.adicionar(Disciplina(None, "POO"))
        self.assertTrue((Path(self._tmp.name) / "disciplinas.json").exists())

    def test_adicionar_gera_id_e_buscar(self):
        self.repo.adicionar(Disciplina(None, "POO", "Fernando"))
        disciplina = self.repo.buscar(1)
        self.assertIsInstance(disciplina, Disciplina)
        self.assertEqual(disciplina.nome, "POO")
        self.assertEqual(disciplina.professor, "Fernando")

    def test_le_o_formato_do_json_antigo(self):
        self.arm.gravar(
            "disciplinas",
            [
                {"id": 3, "nome": "BD", "professor": None},
                {"id": 4, "nome": "Redes"},  # sem a chave "professor"
            ],
        )
        self.assertEqual(self.repo.buscar(3).nome, "BD")
        self.assertIsNone(self.repo.buscar(4).professor)

    def test_atualizar(self):
        self.repo.adicionar(Disciplina(None, "POO"))
        disciplina = self.repo.buscar(1)
        disciplina.nome = "POO 2"
        self.repo.atualizar(disciplina)
        self.assertEqual(self.repo.buscar(1).nome, "POO 2")

    def test_remover(self):
        self.repo.adicionar(Disciplina(None, "POO"))
        self.repo.remover(1)
        self.assertEqual(self.repo.listar(), [])

    def test_buscar_por_nome_ignora_maiusculas(self):
        self.repo.adicionar(Disciplina(None, "POO"))
        self.assertEqual(self.repo.buscar_por_nome("poo").id, 1)

    def test_buscar_por_nome_inexistente(self):
        self.assertIsNone(self.repo.buscar_por_nome("POO"))


if __name__ == "__main__":
    unittest.main()
