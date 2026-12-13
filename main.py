import sys
import os
import winsound
from antlr4 import FileStream, CommonTokenStream
from antlr4.tree.Tree import TerminalNodeImpl
from MusicaLexer import MusicaLexer
from MusicaParser import MusicaParser
from erros import ListenerErrosCustomizado, ErroCompilacao
from semantico import AnalisadorSemantico
from gerador_audio import InterpretadorMusical


def formatar_arvore_ascii(no, parser, prefixo="", eh_ultimo=True):
    conector = "└── " if eh_ultimo else "├── "
    if isinstance(no, TerminalNodeImpl):
        texto = f"TOKEN: {no.getText()}"
    else:
        nome_regra = parser.ruleNames[no.getRuleIndex()]
        texto = f"<{nome_regra}>"

    linhas = [prefixo + conector + texto]
    filhos = list(no.getChildren()) if not isinstance(no, TerminalNodeImpl) else []

    for i, filho in enumerate(filhos):
        ultimo_filho = (i == len(filhos) - 1)
        novo_prefixo = prefixo + ("    " if eh_ultimo else "│   ")
        linhas.append(formatar_arvore_ascii(filho, parser, novo_prefixo, ultimo_filho))

    return "\n".join(linhas)


def compilar(arquivo):
    try:
        entrada = FileStream(arquivo, encoding="utf-8")
        listener = ListenerErrosCustomizado()

        # 1. Análise Léxica
        lexer = MusicaLexer(entrada)
        lexer.removeErrorListeners()
        lexer.addErrorListener(listener)
        tokens = CommonTokenStream(lexer)

        # 2. Análise Sintática e Geração da Árvore
        parser = MusicaParser(tokens)
        parser.removeErrorListeners()
        parser.addErrorListener(listener)
        arvore = parser.programa()
        print("[OK] Análise Léxica e Sintática concluídas.")

        nome_base = os.path.splitext(os.path.basename(arquivo))[0]

        # Salva representação textual da Árvore Sintática
        arquivo_arvore = f"{nome_base}_arvore.txt"
        arvore_texto = formatar_arvore_ascii(arvore, parser)
        with open(arquivo_arvore, "w", encoding="utf-8") as f:
            f.write(arvore_texto)
        print(f"[OK] Árvore Sintática salva em '{arquivo_arvore}'.")

        if "--arvore" in sys.argv:
            print("\n--- ÁRVORE SINTÁTICA ---")
            print(arvore_texto)
            print("------------------------\n")

        # 3. Análise Semântica
        semantico = AnalisadorSemantico()
        semantico.visit(arvore)
        print("[OK] Análise Semântica concluída com sucesso!")

        # 4. Backend (Interpretação e Geração de Áudio WAV)
        interpretador = InterpretadorMusical()
        interpretador.visit(arvore)

        nome_saida = f"{nome_base}.wav"
        interpretador.salvar_wav(nome_saida)
        print(f"[OK] Áudio gerado com sucesso: '{nome_saida}'. Tocando...")

        winsound.PlaySound(nome_saida, winsound.SND_FILENAME)

    except ErroCompilacao as e:
        print(f"\nFalha na compilação:\n{e}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python main.py <arquivo.song> [--arvore]")
    else:
        compilar(sys.argv[1])