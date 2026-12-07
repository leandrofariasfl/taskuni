"""Entrada e saída de terminal reutilizadas por todos os menus."""


class Leitor:
    """Lê e valida entradas simples e mostra mensagens padronizadas.

    Só trata o formato da entrada ("abc" não é número). Regras de negócio
    (ex.: "a disciplina 50 existe?") ficam nos serviços.
    Os métodos ler_* devolvem None quando a entrada é inválida.
    """

    def ler_texto(self, pergunta):
        return input(pergunta).strip()

    def ler_id(self, pergunta):
        texto = input(pergunta).strip()

        try:
            numero = int(texto)
        except ValueError:
            numero = 0

        if numero <= 0:
            self.mostrar_erro("ID inválido.")
            return None

        return numero

    def ler_minutos(self, pergunta):
        texto = input(pergunta).strip()

        if not texto.isdigit():
            self.mostrar_erro("Duração inválida.")
            return None

        minutos = int(texto)

        if minutos <= 0:
            self.mostrar_erro("A duração deve ser maior que zero.")
            return None

        return minutos

    def ler_nota(self, pergunta):
        texto = input(pergunta).strip().replace(",", ".")

        try:
            return float(texto)
        except ValueError:
            self.mostrar_erro("Nota inválida.")
            return None

    def escolher(self, pergunta, opcoes, permitir_vazio=False):
        """Mostra opções numeradas e devolve a escolhida (ou None).

        Com permitir_vazio=True, apertar Enter devolve None sem mensagem
        de erro (usado em "Enter mantém o valor atual").
        """
        print(pergunta)

        for numero, opcao in enumerate(opcoes, start=1):
            print(f"  {numero} - {opcao}")

        texto = input("Opção: ").strip()

        if texto == "" and permitir_vazio:
            return None

        if texto.isdigit() and 1 <= int(texto) <= len(opcoes):
            return opcoes[int(texto) - 1]

        self.mostrar_erro("Opção inválida.")
        return None

    def mostrar_ok(self, mensagem):
        print(f"[OK] {mensagem}")

    def mostrar_aviso(self, mensagem):
        print(f"[AVISO] {mensagem}")

    def mostrar_erro(self, mensagem):
        print(f"[ERRO] {mensagem}")
