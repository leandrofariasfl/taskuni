import unittest

from src.excecoes import ErroDeNegocio
from src.models.atividade import Atividade
from tests.ajudantes import AtividadeFalsa


class TestAtividade(unittest.TestCase):
    def test_classe_abstrata_nao_instancia(self):
        with self.assertRaises(TypeError):
            Atividade(1, "pessoal", None)

    def test_tipo_invalido(self):
        with self.assertRaises(ErroDeNegocio):
            AtividadeFalsa(1, "outro", None)

    def test_tipo_e_normalizado(self):
        self.assertEqual(AtividadeFalsa(1, "  PESSOAL ", None).tipo, "pessoal")

    def test_pessoal_sem_disciplina_ok(self):
        self.assertIsNone(AtividadeFalsa(1, "pessoal", None).disciplina_id)

    def test_pessoal_com_disciplina_erro(self):
        with self.assertRaises(ErroDeNegocio):
            AtividadeFalsa(1, "pessoal", 3)

    def test_academica_sem_disciplina_ok(self):
        self.assertIsNone(AtividadeFalsa(1, "academica", None).disciplina_id)

    def test_academica_com_disciplina_ok(self):
        self.assertEqual(AtividadeFalsa(1, "academica", 3).disciplina_id, 3)

    def test_disciplina_id_invalido(self):
        for valor in (0, -1, True, "1", 1.5):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    AtividadeFalsa(1, "academica", valor)

    def test_setter_disciplina_em_pessoal_erro(self):
        atividade = AtividadeFalsa(1, "pessoal", None)
        with self.assertRaises(ErroDeNegocio):
            atividade.disciplina_id = 3

    def test_setter_disciplina_em_academica(self):
        atividade = AtividadeFalsa(1, "academica", None)
        atividade.disciplina_id = 3
        self.assertEqual(atividade.disciplina_id, 3)
        atividade.disciplina_id = None
        self.assertIsNone(atividade.disciplina_id)

    def test_mudar_para_pessoal_com_disciplina_erro(self):
        atividade = AtividadeFalsa(1, "academica", 3)
        with self.assertRaises(ErroDeNegocio):
            atividade.tipo = "pessoal"
        self.assertEqual(atividade.tipo, "academica")

    def test_mudar_para_pessoal_depois_de_desvincular(self):
        atividade = AtividadeFalsa(1, "academica", 3)
        atividade.desvincular_disciplina()
        atividade.tipo = "pessoal"
        self.assertEqual(atividade.tipo, "pessoal")

    def test_desvincular_disciplina(self):
        atividade = AtividadeFalsa(1, "academica", 3)
        atividade.desvincular_disciplina()
        self.assertIsNone(atividade.disciplina_id)

    def test_origem(self):
        self.assertEqual(AtividadeFalsa(1, "pessoal", None).origem(), "Pessoal")
        self.assertEqual(AtividadeFalsa(1, "academica", None).origem(), "Acadêmica")
        self.assertEqual(AtividadeFalsa(1, "academica", 3).origem("POO"), "POO")
        # tem disciplina_id mas o nome não foi informado
        self.assertIn("3", AtividadeFalsa(1, "academica", 3).origem())


if __name__ == "__main__":
    unittest.main()
