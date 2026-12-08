import unittest
from datetime import date

from src.excecoes import ErroDeNegocio
from src.models.prioridade import Prioridade
from src.models.tarefa import Tarefa

HOJE = date(2026, 10, 10)


def criar(prazo="2026-10-15", importancia="media", status="pendente",
          tipo="pessoal", disciplina_id=None):
    return Tarefa(1, tipo, disciplina_id, "Estudar", "Capítulo 3",
                  prazo, importancia, status)


def tarefa_em(dias, importancia="media", status="pendente"):
    """Tarefa cujo prazo é HOJE + dias."""
    prazo = date.fromordinal(HOJE.toordinal() + dias).isoformat()
    return criar(prazo=prazo, importancia=importancia, status=status)


class TestTarefaValidacao(unittest.TestCase):
    def test_herda_de_atividade(self):
        from src.models.atividade import Atividade
        self.assertIsInstance(criar(), Atividade)

    def test_titulo_e_descricao_obrigatorios(self):
        for titulo, descricao in (("", "x"), ("x", ""), ("  ", "x"), (None, "x")):
            with self.subTest(titulo=titulo, descricao=descricao):
                with self.assertRaises(ErroDeNegocio):
                    Tarefa(1, "pessoal", None, titulo, descricao,
                           "2026-10-15", "media")

    def test_prazo_e_guardado_como_date(self):
        self.assertEqual(criar("2026-10-15").prazo, date(2026, 10, 15))

    def test_prazo_aceita_objeto_date(self):
        self.assertEqual(criar(date(2026, 10, 15)).prazo, date(2026, 10, 15))

    def test_prazo_invalido(self):
        for prazo in ("2026-1-5", "15/10/2026", "abc", "", None, "2026-02-30"):
            with self.subTest(prazo=prazo):
                with self.assertRaises(ErroDeNegocio):
                    criar(prazo)

    def test_importancia_valida_e_normalizada(self):
        self.assertEqual(criar(importancia=" ALTA ").importancia, "alta")

    def test_importancia_invalida(self):
        with self.assertRaises(ErroDeNegocio):
            criar(importancia="urgente")

    def test_status_padrao_e_pendente(self):
        self.assertEqual(
            Tarefa(1, "pessoal", None, "a", "b", "2026-10-15", "baixa").status,
            "pendente",
        )

    def test_status_invalido(self):
        with self.assertRaises(ErroDeNegocio):
            criar(status="feito")

    def test_regra_do_tipo_vem_da_atividade(self):
        with self.assertRaises(ErroDeNegocio):
            criar(tipo="pessoal", disciplina_id=3)
        self.assertEqual(criar(tipo="academica", disciplina_id=3).disciplina_id, 3)

    def test_setters_validam(self):
        tarefa = criar()
        with self.assertRaises(ErroDeNegocio):
            tarefa.titulo = ""
        with self.assertRaises(ErroDeNegocio):
            tarefa.prazo = "amanhã"
        with self.assertRaises(ErroDeNegocio):
            tarefa.importancia = "x"
        tarefa.titulo = "Novo"
        tarefa.prazo = "2026-12-01"
        self.assertEqual(tarefa.titulo, "Novo")
        self.assertEqual(tarefa.prazo, date(2026, 12, 1))


class TestTarefaStatus(unittest.TestCase):
    def test_concluir(self):
        tarefa = criar()
        tarefa.concluir()
        self.assertEqual(tarefa.status, "concluida")

    def test_concluir_duas_vezes_erro(self):
        tarefa = criar(status="concluida")
        with self.assertRaises(ErroDeNegocio):
            tarefa.concluir()

    def test_reabrir(self):
        tarefa = criar(status="concluida")
        tarefa.reabrir()
        self.assertEqual(tarefa.status, "pendente")

    def test_reabrir_pendente_erro(self):
        with self.assertRaises(ErroDeNegocio):
            criar().reabrir()


class TestTarefaAtraso(unittest.TestCase):
    def test_dias_ate_prazo(self):
        self.assertEqual(tarefa_em(5).dias_ate_prazo(HOJE), 5)
        self.assertEqual(tarefa_em(0).dias_ate_prazo(HOJE), 0)
        self.assertEqual(tarefa_em(-2).dias_ate_prazo(HOJE), -2)

    def test_pendente_com_prazo_vencido_esta_atrasada(self):
        self.assertTrue(tarefa_em(-1).esta_atrasada(HOJE))

    def test_prazo_hoje_nao_esta_atrasada(self):
        self.assertFalse(tarefa_em(0).esta_atrasada(HOJE))

    def test_concluida_nunca_esta_atrasada(self):
        self.assertFalse(tarefa_em(-10, status="concluida").esta_atrasada(HOJE))

    def test_sem_hoje_usa_a_data_do_computador(self):
        self.assertTrue(criar(prazo="2000-01-01").esta_atrasada())


class TestTarefaPrioridade(unittest.TestCase):
    def test_urgencia_por_faixa_de_dias(self):
        esperado = {-1: 5, 0: 4, 1: 4, 2: 3, 3: 3, 4: 2, 7: 2, 8: 1, 30: 1}
        for dias, urgencia in esperado.items():
            with self.subTest(dias=dias):
                prioridade = tarefa_em(dias).prioridade(HOJE)
                self.assertEqual(prioridade.urgencia, urgencia)

    def test_pontos_de_importancia(self):
        esperado = {"baixa": 1, "media": 2, "alta": 3}
        for importancia, pontos in esperado.items():
            with self.subTest(importancia=importancia):
                prioridade = tarefa_em(30, importancia).prioridade(HOJE)
                self.assertEqual(prioridade.importancia, pontos)

    def test_pontuacao_e_soma(self):
        prioridade = tarefa_em(-1, "alta").prioridade(HOJE)
        self.assertEqual(prioridade, Prioridade(3, 5, 8, "alta"))

    def test_faixas(self):
        # (dias, importancia, pontuacao, faixa)
        casos = [
            (30, "baixa", 2, "baixa"),
            (30, "media", 3, "baixa"),
            (30, "alta", 4, "media"),   # limite: 4 já é média
            (5, "media", 4, "media"),
            (3, "media", 5, "media"),
            (-1, "baixa", 6, "alta"),   # limite: 6 já é alta
            (0, "alta", 7, "alta"),
        ]
        for dias, importancia, pontos, faixa in casos:
            with self.subTest(dias=dias, importancia=importancia):
                prioridade = tarefa_em(dias, importancia).prioridade(HOJE)
                self.assertEqual(prioridade.pontuacao, pontos)
                self.assertEqual(prioridade.faixa, faixa)

    def test_concluida_nao_tem_prioridade(self):
        self.assertIsNone(tarefa_em(1, status="concluida").prioridade(HOJE))

    def test_devolve_objeto_prioridade(self):
        self.assertIsInstance(tarefa_em(1).prioridade(HOJE), Prioridade)


class TestTarefaPersistenciaEExibicao(unittest.TestCase):
    def test_para_dict_converte_prazo_para_texto(self):
        self.assertEqual(
            criar(tipo="academica", disciplina_id=2).para_dict(),
            {
                "id": 1, "tipo": "academica", "disciplina_id": 2,
                "titulo": "Estudar", "descricao": "Capítulo 3",
                "prazo": "2026-10-15", "importancia": "media",
                "status": "pendente",
            },
        )

    def test_para_dict_alimenta_o_construtor(self):
        original = criar(tipo="academica", disciplina_id=2, status="concluida")
        dados = original.para_dict()
        copia = Tarefa(**dados)
        self.assertEqual(copia.para_dict(), dados)
        self.assertEqual(copia.prazo, date(2026, 10, 15))

    def test_desvincular_disciplina(self):
        tarefa = criar(tipo="academica", disciplina_id=2)
        tarefa.desvincular_disciplina()
        self.assertIsNone(tarefa.disciplina_id)

    def test_resumo_basico(self):
        texto = criar().resumo(hoje=HOJE)
        for trecho in ("[1]", "Estudar", "2026-10-15", "media", "pendente", "Pessoal"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)

    def test_resumo_usa_nome_da_disciplina(self):
        tarefa = criar(tipo="academica", disciplina_id=2)
        self.assertIn("POO", tarefa.resumo(nome_disciplina="POO", hoje=HOJE))

    def test_resumo_marca_atrasada(self):
        self.assertIn("ATRASADA", tarefa_em(-1).resumo(hoje=HOJE))
        self.assertNotIn("ATRASADA", tarefa_em(1).resumo(hoje=HOJE))
        self.assertNotIn("ATRASADA", tarefa_em(-1, status="concluida").resumo(hoje=HOJE))


if __name__ == "__main__":
    unittest.main()
