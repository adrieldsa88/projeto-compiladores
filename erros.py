from antlr4.error.ErrorListener import ErrorListener

class ErroCompilacao(Exception):
    pass

class ListenerErrosCustomizado(ErrorListener):
    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        # Se offendingSymbol for None, o erro ocorreu no Lexer (caractere inválido)
        if offendingSymbol is None:
            raise ErroCompilacao(f"[Erro Léxico] Linha {line}, Coluna {column}: {msg}")
        else:
            raise ErroCompilacao(f"[Erro Sintático] Linha {line}, Coluna {column}: {msg}")