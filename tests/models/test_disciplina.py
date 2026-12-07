import unittest

from src.excecoes import ErroDeNegocio
from src.models.disciplina import Disciplina


class TestDisciplina(unittest.TestCase):
    def test_nome_vazio_levanta_erro(self):
        for nome in ("", "   ", None):
            with self.subTest(nome=nome):
                with self.assertRaises(ErroDeNegocio):
                    Disciplina(1, nome)

    def test_nome_e_limpo_com_strip(self):
        self.assertEqual(Disciplina(1, "  POO ").nome, "POO")

    def test_setter_valida_nome(self):
        disciplina = Disciplina(1, "POO")
        with self.assertRaises(ErroDeNegocio):
            disciplina.nome = "  "
        self.assertEqual(disciplina.nome, "POO")

    def test_professor_e_opcional(self):
        self.assertIsNone(Disciplina(1, "POO").professor)

    def test_professor_vazio_vira_none(self):
        self.assertIsNone(Disciplina(1, "POO", "   ").professor)

    def test_professor_e_limpo_com_strip(self):
        self.assertEqual(Disciplina(1, "POO", " Fernando ").professor, "Fernando")

    def test_para_dict(self):
        self.assertEqual(
            Disciplina(1, "POO", "Fernando").para_dict(),
            {"id": 1, "nome": "POO", "professor": "Fernando"},
        )

    def test_ida_e_volta_do_dict(self):
        original = Disciplina(1, "POO", "Fernando")
        copia = Disciplina.de_dict(original.para_dict())
        self.assertEqual(original.para_dict(), copia.para_dict())

    def test_de_dict_sem_professor(self):
        copia = Disciplina.de_dict({"id": 2, "nome": "BD"})
        self.assertIsNone(copia.professor)

    def test_str_com_e_sem_professor(self):
        self.assertIn("Fernando", str(Disciplina(1, "POO", "Fernando")))
        self.assertIn("Não informado", str(Disciplina(1, "POO")))
        self.assertIn("POO", str(Disciplina(1, "POO")))


if __name__ == "__main__":
    unittest.main()
