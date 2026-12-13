grammar Musica;

programa: comando+ EOF ;

comando
    : declaracao
    | atribuicao
    | condicional
    | loopWhile
    | cmdBpm
    | cmdInstrumento
    | cmdTocar
    | cmdPausa
    ;

declaracao : tipo ID '=' expressao ';' ;
atribuicao : ID '=' expressao ';' ;

condicional : 'if' '(' condicao ')' bloco ('else' bloco)? ;
loopWhile   : 'while' '(' condicao ')' bloco ;
bloco       : '{' comando* '}' ;

cmdBpm         : 'bpm' '(' expressao ')' ';' ;
cmdInstrumento : 'instrumento' '(' expressao ')' ';' ;
cmdTocar       : 'tocar' '(' expressao ',' expressao ')' ';' ;
cmdPausa       : 'pausa' '(' expressao ')' ';' ;

condicao : expressao op=('==' | '!=' | '<' | '>' | '<=' | '>=') expressao ;

expressao
    : expressao op=('*' | '/') expressao   # ExprMulDiv
    | expressao op=('+' | '-') expressao   # ExprAddSub
    | '(' expressao ')'                    # ExprParen
    | INT                                  # ExprInt
    | FLOAT                                # ExprFloat
    | STRING                               # ExprString
    | ID                                   # ExprId
    ;

tipo : 'int' | 'float' | 'string' ;

INT    : [0-9]+ ;
FLOAT  : [0-9]+ '.' [0-9]+ ;
STRING : '"' (~["\r\n])* '"' ;
ID     : [a-zA-Z_][a-zA-Z0-9_]* ;

COMENTARIO : '//' ~[\r\n]* -> skip ;
ESPACO     : [ \t\r\n]+ -> skip ;