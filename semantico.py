import re
from MusicaVisitor import MusicaVisitor
from MusicaParser import MusicaParser
from erros import ErroCompilacao

class AnalisadorSemantico(MusicaVisitor):
    def __init__(self):
        # Pilha de dicionários para escopo: [escopo_global, escopo_bloco, ...]
        self.escopos = [{}]
        self.regex_nota = re.compile(r"^[A-G](#|b)?[0-8]$")

    def entrar_escopo(self):
        self.escopos.append({})

    def sair_escopo(self):
        self.escopos.pop()

    def declarar_variavel(self, nome, tipo, linha):
        if nome in self.escopos[-1]:
            raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Variável '{nome}' já declarada neste escopo.")
        self.escopos[-1][nome] = tipo

    def buscar_variavel(self, nome, linha):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]
        raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Variável '{nome}' não foi declarada.")

    # --- Regras de Declaração e Atribuição ---
    def visitDeclaracao(self, ctx: MusicaParser.DeclaracaoContext):
        tipo_var = ctx.tipo().getText()
        nome_var = ctx.ID().getText()
        linha = ctx.start.line
        tipo_expr = self.visit(ctx.expressao())

        if tipo_var == "float" and tipo_expr == "int":
            pass  # Permite promoção implícita de int para float
        elif tipo_var != tipo_expr:
            raise ErroCompilacao(
                f"[Erro Semântico] Linha {linha}: Não é possível atribuir '{tipo_expr}' à variável '{nome_var}' do tipo '{tipo_var}'."
            )

        self.declarar_variavel(nome_var, tipo_var, linha)
        return None

    def visitAtribuicao(self, ctx: MusicaParser.AtribuicaoContext):
        nome_var = ctx.ID().getText()
        linha = ctx.start.line
        tipo_var = self.buscar_variavel(nome_var, linha)
        tipo_expr = self.visit(ctx.expressao())

        if tipo_var == "float" and tipo_expr == "int":
            pass
        elif tipo_var != tipo_expr:
            raise ErroCompilacao(
                f"[Erro Semântico] Linha {linha}: Tipo incompatível na atribuição de '{nome_var}' (esperado '{tipo_var}', recebido '{tipo_expr}')."
            )
        return None

    # --- Estruturas de Controle ---
    def visitBloco(self, ctx: MusicaParser.BlocoContext):
        self.entrar_escopo()
        for cmd in ctx.comando():
            self.visit(cmd)
        self.sair_escopo()
        return None

    def visitCondicao(self, ctx: MusicaParser.CondicaoContext):
        t1 = self.visit(ctx.expressao(0))
        t2 = self.visit(ctx.expressao(1))
        linha = ctx.start.line
        op = ctx.op.text

        if t1 == "string" or t2 == "string":
            if t1 != t2 or op not in ("==", "!="):
                raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Operação '{op}' inválida entre '{t1}' e '{t2}'.")
        return "bool"

    # --- Comandos do Domínio Musical ---
    def visitCmdBpm(self, ctx: MusicaParser.CmdBpmContext):
        tipo = self.visit(ctx.expressao())
        if tipo != "int":
            raise ErroCompilacao(f"[Erro Semântico] Linha {ctx.start.line}: Comando 'bpm' exige 'int', recebeu '{tipo}'.")

    def visitCmdInstrumento(self, ctx: MusicaParser.CmdInstrumentoContext):
        tipo = self.visit(ctx.expressao())
        if tipo != "string":
            raise ErroCompilacao(f"[Erro Semântico] Linha {ctx.start.line}: Comando 'instrumento' exige 'string', recebeu '{tipo}'.")

    def visitCmdTocar(self, ctx: MusicaParser.CmdTocarContext):
        linha = ctx.start.line
        tipo_nota = self.visit(ctx.expressao(0))
        tipo_duracao = self.visit(ctx.expressao(1))

        if tipo_nota != "string":
            raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Primeiro argumento de 'tocar' deve ser 'string' (nota).")
        if tipo_duracao not in ("int", "float"):
            raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Duração em 'tocar' deve ser numérica ('int' ou 'float').")

        # Se a nota for um literal string direto, valida se existe na escala musical
        texto_bruto = ctx.expressao(0).getText()
        if texto_bruto.startswith('"') and texto_bruto.endswith('"'):
            nota_limpa = texto_bruto[1:-1]
            if not self.regex_nota.match(nota_limpa):
                raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Nota musical '{nota_limpa}' inválida (use ex: 'C4', 'F#5', 'Bb3').")

    def visitCmdPausa(self, ctx: MusicaParser.CmdPausaContext):
        tipo = self.visit(ctx.expressao())
        if tipo not in ("int", "float"):
            raise ErroCompilacao(f"[Erro Semântico] Linha {ctx.start.line}: Comando 'pausa' exige duração numérica.")

    # --- Expressões (Retornam o tipo resultante) ---
    def visitExprInt(self, ctx):
        return "int"

    def visitExprFloat(self, ctx):
        return "float"

    def visitExprString(self, ctx):
        return "string"

    def visitExprId(self, ctx):
        return self.buscar_variavel(ctx.ID().getText(), ctx.start.line)

    def visitExprParen(self, ctx):
        return self.visit(ctx.expressao())

    def visitExprAddSub(self, ctx):
        t1 = self.visit(ctx.expressao(0))
        t2 = self.visit(ctx.expressao(1))
        op = ctx.op.text
        linha = ctx.start.line

        if t1 == "string" or t2 == "string":
            if op == "+" and t1 == "string" and t2 == "string":
                return "string"
            raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Não é possível operar '{t1}' {op} '{t2}'.")
        return "float" if "float" in (t1, t2) else "int"

    def visitExprMulDiv(self, ctx):
        t1 = self.visit(ctx.expressao(0))
        t2 = self.visit(ctx.expressao(1))
        linha = ctx.start.line

        if t1 == "string" or t2 == "string":
            raise ErroCompilacao(f"[Erro Semântico] Linha {linha}: Multiplicação/divisão não suportada para 'string'.")
        if ctx.op.text == "/":
            return "float"
        return "float" if "float" in (t1, t2) else "int"