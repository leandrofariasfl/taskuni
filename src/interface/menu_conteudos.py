"""Menu de conteúdos: só coleta entradas e mostra mensagens."""

from .menu import Menu


class MenuConteudos(Menu):
    titulo = "CONTEÚDOS"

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
        disciplina_id = self._leitor.ler_id("ID da disciplina: ")

        if disciplina_id is None:
            return

        titulo = self._leitor.ler_texto("Título do conteúdo: ")

        self._servico.adicionar(disciplina_id, titulo)
        self._leitor.mostrar_ok("Conteúdo adicionado com sucesso.")

    def listar(self):
        conteudos = self._servico.listar()

        if not conteudos:
            self._leitor.mostrar_aviso("Nenhum conteúdo cadastrado.")
            return

        for conteudo in conteudos:
            nome = self._servico.nome_disciplina(conteudo.disciplina_id)
            print(f"{conteudo} | Disciplina: {nome}")

    def atualizar(self):
        conteudo_id = self._leitor.ler_id("ID do conteúdo: ")

        if conteudo_id is None:
            return

        titulo = self._leitor.ler_texto("Novo título: ")

        self._servico.atualizar(conteudo_id, titulo)
        self._leitor.mostrar_ok("Conteúdo atualizado com sucesso.")

    def remover(self):
        conteudo_id = self._leitor.ler_id("ID do conteúdo: ")

        if conteudo_id is None:
            return

        self._servico.remover(conteudo_id)
        self._leitor.mostrar_ok("Conteúdo removido com sucesso.")
