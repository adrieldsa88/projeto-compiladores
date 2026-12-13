import math
import wave
import struct
import re
from MusicaVisitor import MusicaVisitor
from MusicaParser import MusicaParser
from erros import ErroCompilacao

class InterpretadorMusical(MusicaVisitor):
    def __init__(self):
        # Pilha de escopos em tempo de execução para armazenar os valores das variáveis
        self.escopos = [{}]
        self.bpm = 120
        self.timbre = "senoidal"  # Opções: "senoidal" (suave) ou "8bit" (onda quadrada)
        self.taxa_amostragem = 44100
        self.amostras_audio = []

        self.mapa_notas = {
            "C": 0, "C#": 1, "Db": 1,
            "D": 2, "D#": 3, "Eb": 3,
            "E": 4,
            "F": 5, "F#": 6, "Gb": 6,
            "G": 7, "G#": 8, "Ab": 8,
            "A": 9, "A#": 10, "Bb": 10,
            "B": 11
        }
        self.regex_nota = re.compile(r"^([A-G](?:#|b)?)([0-8])$")

    # --- Gerenciamento de Memória e Escopo ---
    def entrar_escopo(self):
        self.escopos.append({})

    def sair_escopo(self):
        self.escopos.pop()

    def definir_variavel(self, nome, valor):
        self.escopos[-1][nome] = valor

    def atualizar_variavel(self, nome, valor):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                escopo[nome] = valor
                return
        raise ErroCompilacao(f"[Erro de Execução] Variável '{nome}' não encontrada.")

    def obter_variavel(self, nome):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]
        raise ErroCompilacao(f"[Erro de Execução] Variável '{nome}' não encontrada.")

    # --- Síntese Sonora ---
    def nota_para_frequencia(self, nota_str, linha):
        match = self.regex_nota.match(nota_str)
        if not match:
            raise ErroCompilacao(f"[Erro de Execução] Linha {linha}: Nota musical inválida '{nota_str}'.")
        nome_nota, oitava = match.group(1), int(match.group(2))
        midi = (oitava + 1) * 12 + self.mapa_notas[nome_nota]
        return 440.0 * (2.0 ** ((midi - 69) / 12.0))

    def sintetizar_som(self, frequencia, batidas):
        duracao_seg = batidas * (60.0 / self.bpm)
        total_amostras = int(self.taxa_amostragem * duracao_seg)
        amplitude = 16000
        ataque = min(int(self.taxa_amostragem * 0.015), total_amostras // 4)

        for i in range(total_amostras):
            if frequencia == 0.0:
                valor = 0
            else:
                t = i / self.taxa_amostragem
                # Mistura fundamental + harmônico suave para dar corpo ao som
                onda = (
                    0.75 * math.sin(2.0 * math.pi * frequencia * t)
                    + 0.25 * math.sin(2.0 * math.pi * (frequencia * 2) * t)
                )
                if self.timbre == "8bit":
                    onda = 1.0 if math.sin(2.0 * math.pi * frequencia * t) >= 0 else -1.0

                # Envelope estilo corda/teclado: ataque rápido e queda natural
                if i < ataque:
                    env = i / ataque
                else:
                    env = math.exp(-3.5 * ((i - ataque) / self.taxa_amostragem))

                valor = int(amplitude * onda * env)

            self.amostras_audio.append(valor)

    def salvar_wav(self, caminho_saida="saida.wav"):
        with wave.open(caminho_saida, "w") as arquivo_wav:
            arquivo_wav.setnchannels(1)       # Mono
            arquivo_wav.setsampwidth(2)       # 16 bits (2 bytes)
            arquivo_wav.setframerate(self.taxa_amostragem)
            dados_binarios = struct.pack(f"<{len(self.amostras_audio)}h", *self.amostras_audio)
            arquivo_wav.writeframes(dados_binarios)

    # --- Visita dos Comandos ---
    def visitDeclaracao(self, ctx: MusicaParser.DeclaracaoContext):
        nome = ctx.ID().getText()
        valor = self.visit(ctx.expressao())
        if ctx.tipo().getText() == "float":
            valor = float(valor)
        self.definir_variavel(nome, valor)

    def visitAtribuicao(self, ctx: MusicaParser.AtribuicaoContext):
        nome = ctx.ID().getText()
        valor = self.visit(ctx.expressao())
        self.atualizar_variavel(nome, valor)

    def visitBloco(self, ctx: MusicaParser.BlocoContext):
        self.entrar_escopo()
        for cmd in ctx.comando():
            self.visit(cmd)
        self.sair_escopo()

    def visitCondicional(self, ctx: MusicaParser.CondicionalContext):
        if self.visit(ctx.condicao()):
            self.visit(ctx.bloco(0))
        elif ctx.bloco(1) is not None:
            self.visit(ctx.bloco(1))

    def visitLoopWhile(self, ctx: MusicaParser.LoopWhileContext):
        iteracoes = 0
        while self.visit(ctx.condicao()):
            self.visit(ctx.bloco())
            iteracoes += 1
            if iteracoes > 10000:
                raise ErroCompilacao(f"[Erro de Execução] Linha {ctx.start.line}: Loop infinito detectado.")

    def visitCmdBpm(self, ctx: MusicaParser.CmdBpmContext):
        valor = self.visit(ctx.expressao())
        if valor <= 0:
            raise ErroCompilacao(f"[Erro de Execução] Linha {ctx.start.line}: BPM deve ser maior que zero.")
        self.bpm = valor

    def visitCmdInstrumento(self, ctx: MusicaParser.CmdInstrumentoContext):
        self.timbre = self.visit(ctx.expressao()).lower()

    def visitCmdTocar(self, ctx: MusicaParser.CmdTocarContext):
        nota = self.visit(ctx.expressao(0))
        batidas = float(self.visit(ctx.expressao(1)))
        freq = self.nota_para_frequencia(nota, ctx.start.line)
        self.sintetizar_som(freq, batidas)

    def visitCmdPausa(self, ctx: MusicaParser.CmdPausaContext):
        batidas = float(self.visit(ctx.expressao()))
        self.sintetizar_som(0.0, batidas)

    # --- Avaliação de Condições e Expressões ---
    def visitCondicao(self, ctx: MusicaParser.CondicaoContext):
        esq = self.visit(ctx.expressao(0))
        dir_val = self.visit(ctx.expressao(1))
        op = ctx.op.text

        if op == "==": return esq == dir_val
        if op == "!=": return esq != dir_val
        if op == "<":  return esq < dir_val
        if op == ">":  return esq > dir_val
        if op == "<=": return esq <= dir_val
        if op == ">=": return esq >= dir_val

    def visitExprInt(self, ctx):
        return int(ctx.INT().getText())

    def visitExprFloat(self, ctx):
        return float(ctx.FLOAT().getText())

    def visitExprString(self, ctx):
        texto = ctx.STRING().getText()
        return texto[1:-1]  # Remove as aspas

    def visitExprId(self, ctx):
        return self.obter_variavel(ctx.ID().getText())

    def visitExprParen(self, ctx):
        return self.visit(ctx.expressao())

    def visitExprAddSub(self, ctx):
        esq = self.visit(ctx.expressao(0))
        dir_val = self.visit(ctx.expressao(1))
        return (esq + dir_val) if ctx.op.text == "+" else (esq - dir_val)

    def visitExprMulDiv(self, ctx):
        esq = self.visit(ctx.expressao(0))
        dir_val = self.visit(ctx.expressao(1))
        if ctx.op.text == "*":
            return esq * dir_val
        if dir_val == 0:
            raise ErroCompilacao(f"[Erro de Execução] Linha {ctx.start.line}: Divisão por zero.")
        return esq / dir_val