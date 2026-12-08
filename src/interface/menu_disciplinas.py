"""Menu de disciplinas: só coleta entradas e mostra mensagens."""

from .menu import Menu


class MenuDisciplinas(Menu):
    titulo = "DISCIPLINAS"

    def __init__(self, servico, leitor=None):
        super().__init__(leitor)
        self._servico = servico

    def opcoes(self):
        return {
            "1": ("Adicionar", self.adicionar),
            "2": ("Listar", self.listar),
            "3": ("Atualizar", self.atualizar),
            "4": ("Remover", self.remover),
        }

    def adicionar(self):
        nome = self._leitor.ler_texto("Nome da disciplina: ")
        professor = self._leitor.ler_texto("Professor (opcional): ")

        self._servico.adicionar(nome, professor)
        self._leitor.mostrar_ok("Disciplina adicionada com sucesso.")

    def listar(self):
        disciplinas = self._servico.listar()

        if not disciplinas:
            self._leitor.mostrar_aviso("Nenhuma disciplina cadastrada.")
            return

        for disciplina in disciplinas:
            print(disciplina)

    def atualizar(self):
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")

        if disciplina_id is None:
            return

        nome = self._leitor.ler_texto("Novo nome (Enter mantém): ")

        # Enter (texto vazio) vira None, que no serviço significa "manter"
        self._servico.atualizar(disciplina_id, nome=nome or None)
        self._leitor.mostrar_ok("Disciplina atualizada com sucesso.")

    def remover(self):
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")

        if disciplina_id is None:
            return

        self._servico.remover(disciplina_id)
        self._leitor.mostrar_ok("Disciplina removida com sucesso.")
