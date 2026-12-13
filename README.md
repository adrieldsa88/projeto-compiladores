# Compilador para DSL Musical (`.song`)

Compilador e interpretador desenvolvido para uma **Linguagem de Domínio Específico (DSL)** voltada à composição musical programável e síntese de áudio digital (`.wav`), utilizando **ANTLR4** e **Python 3**.

---

## 1. Arquitetura e Fases do Compilador

O projeto implementa as quatro etapas clássicas de compilação:

1. **Análise Léxica (`MusicaLexer`):** Tokeniza o código-fonte `.song`, ignora comentários (`//`) e espaços em branco, e reporta caracteres inválidos indicando linha e coluna.
2. **Análise Sintática (`MusicaParser`):** Valida a estrutura gramatical dos comandos, constrói a Árvore Sintática Abstrata (AST) e exporta sua representação hierárquica em texto (`<arquivo>_arvore.txt`).
3. **Análise Semântica (`semantico.py`):** Utiliza uma Tabela de Símbolos com pilha de escopos para validar declarações duplicadas, variáveis não declaradas, compatibilidade de tipos (`int`, `float`, `string`) e validação de notas musicais na escala cromática.
4. **Backend / Síntese de Áudio (`gerador_audio.py`):** Percorre a AST validada, executa estruturas de controle (`if`/`else` e `while`), calcula frequências em Hertz ($f = 440 \times 2^{(n - 69) / 12}$) e sintetiza ondas sonoras em formato PCM 16-bit (`.wav`) usando apenas módulos nativos do Python (`math`, `wave`, `struct`).

---

## 2. Estrutura do Projeto

```text
projeto-compiladores/
├── Musica.g4                   # Definição da gramática léxica e sintática (ANTLR4)
├── erros.py                    # Tratamento customizado de erros léxicos, sintáticos e semânticos
├── semantico.py                # Analisador semântico e Tabela de Símbolos
├── gerador_audio.py            # Interpretador da AST e sintetizador de áudio .wav
├── main.py                     # Ponto de entrada (CLI) do compilador
├── requirements.txt            # Dependências do projeto
├── .gitignore                  # Arquivos ignorados pelo Git
├── testes/
│   ├── demo_arvore.song        # Caso válido enxuto para visualização da Árvore Sintática
│   ├── tetris.song             # Caso válido: tema do Tetris (Korobeiniki) em 8-bit
│   ├── zelda.song              # Caso válido: tema principal de The Legend of Zelda
│   ├── erro_lexico.song        # Caso inválido: caractere não reconhecido pelo Lexer
│   ├── erro_sintatico.song     # Caso inválido: erro estrutural na gramática
│   └── erro_semantico.song     # Caso inválido: variável não declarada / incompatibilidade de tipo
└── README.md                   # Documentação do projeto
```

---

## 3. Pré-requisitos e Instalação

* **Python 3.10+**
* **Java (JDK/JRE 11+)** instalado no sistema (necessário para rodar a ferramenta do ANTLR4)

### Configurando o ambiente virtual (Windows / PowerShell)

```powershell
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate

# 2. Instalar as dependências do ANTLR4
pip install -r requirements.txt
```

---

## 4. Como Gerar o Lexer, Parser e Visitor

Sempre que o arquivo de gramática `Musica.g4` for alterado (ou ao clonar o repositório pela primeira vez), gere os arquivos Python do ANTLR com o comando:

```powershell
antlr4 -v 4.13.2 -Dlanguage=Python3 -visitor Musica.g4
```

*(Caso utilize o arquivo `.jar` local diretamente, execute: `java -jar antlr-4.13.2-complete.jar -Dlanguage=Python3 -visitor Musica.g4`)*

Esse comando criará automaticamente os arquivos `MusicaLexer.py`, `MusicaParser.py` e `MusicaVisitor.py`.

---

## 5. Como Compilar e Executar uma Música

Com o ambiente virtual ativado, passe o caminho de um arquivo `.song` como argumento para o `main.py`:

```powershell
python main.py testes/tetris.song
```

Para imprimir a **Árvore Sintática** diretamente no terminal durante a compilação, adicione a flag `--arvore`:

```powershell
python main.py testes/demo_arvore.song --arvore
```

Ao executar:
* O compilador exibirá o status das fases Léxica, Sintática e Semântica.
* A representação hierárquica da árvore será salva em `<nome_do_arquivo>_arvore.txt`.
* Caso haja qualquer erro, a execução será interrompida exibindo a fase do erro, a linha, a coluna e o motivo.
* Se estiver válido, será gerado um arquivo `<nome_do_arquivo>.wav` na raiz do projeto e o áudio será reproduzido automaticamente.

---

## 6. Especificação da Linguagem (DSL)

### Tipos Primitivos e Variáveis
A linguagem suporta três tipos primitivos com tipagem estática:
* `int`: números inteiros (ex: `int bpm_base = 120;`).
* `float`: números decimais (ex: `float colcheia = 0.5;`).
* `string`: cadeias de texto entre aspas duplas (ex: `string timbre = "8bit";`).

### Estruturas de Controle
* **Condicional:** `if (condicao) { ... } else { ... }` (suporta `==`, `!=`, `<`, `>`, `<=`, `>=`).
* **Repetição:** `while (condicao) { ... }`

### Comandos Nativos do Domínio Musical

| Comando | Parâmetros | Descrição |
| :--- | :--- | :--- |
| `bpm(valor);` | `int` | Define o andamento da música em batidas por minuto. |
| `instrumento(timbre);` | `string` | Altera o formato da onda sonora (`"senoidal"` ou `"8bit"`). |
| `tocar(nota, batidas);` | `string`, `int`/`float` | Sintetiza uma nota musical (ex: `"C4"`, `"F#5"`, `"Bb4"`) pela duração informada em batidas. |
| `pausa(batidas);` | `int`/`float` | Insere silêncio rítmico pela duração informada em batidas. |

### Formato das Notas Musicais
As notas devem seguir o padrão **`[Nota][Acidente opcional][Oitava]`**:
* **Notas:** `A`, `B`, `C`, `D`, `E`, `F`, `G` (maiúsculas).
* **Acidentes:** `#` (sustenido) ou `b` (bemol).
* **Oitavas:** `0` a `8` (ex: `"C4"` é o Dó central; `"A4"` corresponde a `440.0 Hz`).

---

## 7. Exemplo Completo de Código Válido (`testes/demo_arvore.song`)

```text
int andamento = 120;
string timbre = "8bit";
float tempo = 0.5;

bpm(andamento);
instrumento(timbre);

int i = 1;
while (i <= 2) {
    if (i == 1) {
        tocar("C5", tempo);
    } else {
        tocar("G5", tempo * 2);
    }
    pausa(0.25);
    i = i + 1;
}
```

---

## 8. Casos de Teste (Válidos e Inválidos)

O diretório `testes/` contém arquivos preparados para validar todas as etapas do compilador:

### Casos Válidos
* **`testes/demo_arvore.song`**: Exemplo compacto ideal para inspecionar a estrutura completa da Árvore Sintática no console (`python main.py testes/demo_arvore.song --arvore`).
* **`testes/tetris.song`**: Implementa o tema clássico *Korobeiniki* em 8-bit utilizando variáveis `int`, `float` e `string`, laço `while` e estrutura condicional `if/else` (`python main.py testes/tetris.song`).
* **`testes/zelda.song`**: Implementa a fanfarra de abertura e o tema principal de *The Legend of Zelda* com alterações bemóis (`Bb`, `Eb`, `Ab`, `Gb`, `Db`) (`python main.py testes/zelda.song`).

### Casos Inválidos (Tratamento de Erros)

1. **Erro Léxico (`testes/erro_lexico.song`)** — Testa a detecção de caracteres não pertencentes ao alfabeto da gramática:
   ```text
   int bpm_teste = 140;
   bpm(bpm_teste);
   tocar("C5", 0.5) @; // Caractere '@' inválido
   ```
   * **Execução:** `python main.py testes/erro_lexico.song`
   * **Saída esperada:** `[Erro Léxico] Linha 3, Coluna 17: token recognition error at: '@'`

2. **Erro Sintático (`testes/erro_sintatico.song`)** — Testa a validação estrutural da árvore gramatical (ausência de `;`):
   ```text
   int bpm_teste = 140
   bpm(bpm_teste); // Faltou ';' na linha anterior
   ```
   * **Execução:** `python main.py testes/erro_sintatico.song`
   * **Saída esperada:** `[Erro Sintático] Linha 2, Coluna 0: missing ';' at 'bpm'`

3. **Erro Semântico (`testes/erro_semantico.song`)** — Testa a Tabela de Símbolos (uso de variável não declarada) e a checagem de tipos:
   ```text
   int bpm_teste = 140;
   bpm(bpm_teste);
   tocar(nota_inexistente, 0.5);
   ```
   * **Execução:** `python main.py testes/erro_semantico.song`
   * **Saída esperada:** `[Erro Semântico] Linha 3: Variável 'nota_inexistente' não foi declarada.`