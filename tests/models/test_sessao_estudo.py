import unittest
from datetime import date, timedelta

from src.excecoes import ErroDeNegocio
from src.models.atividade import Atividade
from src.models.sessao_estudo import SessaoEstudo


def criar(tipo="pessoal", disciplina_id=None, assunto="Inglês",
          duracao_min=60, data="2026-10-05"):
    return SessaoEstudo(1, tipo, disciplina_id, assunto, duracao_min, data)


class TestSessaoEstudo(unittest.TestCase):
    def test_herda_de_atividade(self):
        self.assertIsInstance(criar(), Atividade)

    def test_assunto_obrigatorio(self):
        for assunto in ("", "   ", None):
            with self.subTest(assunto=assunto):
                with self.assertRaises(ErroDeNegocio):
                    criar(assunto=assunto)

    def test_assunto_e_limpo_com_strip(self):
        self.assertEqual(criar(assunto="  Leitura ").assunto, "Leitura")

    def test_duracao_valida(self):
        self.assertEqual(criar(duracao_min=30).duracao_min, 30)

    def test_duracao_invalida(self):
        for valor in (0, -5, 1.5, "30", None, True):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    criar(duracao_min=valor)

    def test_data_e_guardada_como_date(self):
        self.assertEqual(criar(data="2026-10-05").data, date(2026, 10, 5))

    def test_data_invalida(self):
        for valor in ("2026-1-5", "05/10/2026", "abc", "", None, "2026-02-30"):
            with self.subTest(valor=valor):
                with self.assertRaises(ErroDeNegocio):
                    criar(data=valor)

    def test_data_de_hoje_e_valida(self):
        hoje = date.today()
        self.assertEqual(criar(data=hoje.isoformat()).data, hoje)

    def test_data_futura_levanta_erro(self):
        amanha = date.today() + timedelta(days=1)
        with self.assertRaises(ErroDeNegocio):
            criar(data=amanha.isoformat())

    def test_setters_validam(self):
        sessao = criar()
        with self.assertRaises(ErroDeNegocio):
            sessao.assunto = ""
        with self.assertRaises(ErroDeNegocio):
            sessao.duracao_min = 0
        with self.assertRaises(ErroDeNegocio):
            sessao.data = (date.today() + timedelta(days=1)).isoformat()

    def test_pessoal_nao_pode_ter_disciplina(self):
        with self.assertRaises(ErroDeNegocio):
            criar(tipo="pessoal", disciplina_id=3)

    def test_academica_com_e_sem_disciplina(self):
        self.assertIsNone(criar(tipo="academica").disciplina_id)
        self.assertEqual(criar(tipo="academica", disciplina_id=3).disciplina_id, 3)

    def test_desvincular_disciplina(self):
        sessao = criar(tipo="academica", disciplina_id=3)
        sessao.desvincular_disciplina()
        self.assertIsNone(sessao.disciplina_id)

    def test_para_dict_converte_data_para_texto(self):
        self.assertEqual(
            criar(tipo="academica", disciplina_id=3).para_dict(),
            {
                "id": 1, "tipo": "academica", "disciplina_id": 3,
                "assunto": "Inglês", "duracao_min": 60, "data": "2026-10-05",
            },
        )

    def test_para_dict_alimenta_o_construtor(self):
        original = criar(tipo="academica", disciplina_id=3)
        dados = original.para_dict()
        copia = SessaoEstudo(**dados)
        self.assertEqual(copia.para_dict(), dados)
        self.assertEqual(copia.data, date(2026, 10, 5))

    def test_resumo(self):
        texto = criar().resumo()
        for trecho in ("[1]", "Inglês", "Pessoal", "60 min", "2026-10-05"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_resumo_usa_nome_da_disciplina(self):
        sessao = criar(tipo="academica", disciplina_id=3)
        self.assertIn("POO", sessao.resumo(nome_disciplina="POO"))


if __name__ == "__main__":
    unittest.main()
