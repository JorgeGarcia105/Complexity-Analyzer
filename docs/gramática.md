# Gramática de Pseudocódigo

## Palabras reservadas

- `ALGORITMO`, `INICIO`, `FIN`
- `SI`, `ENTONCES`, `SINO`
- `MIENTRAS`, `PARA`, `HACER`
- `FUNCION`, `RETORNAR`

## Reglas generales

1. Identificadores con letras, números y guión bajo.
2. Bloques delimitados por `INICIO` y `FIN`.
3. Comentarios iniciados con `//`.

## Expresiones

```ebnf
<expresion> ::= <termino> (("+" | "-") <termino>)*
<termino>   ::= <factor> (("*" | "/") <factor>)*
<factor>    ::= <identificador> | <numero> | "(" <expresion> ")"
```

## Control de flujo

```ebnf
<si> ::= "SI" <condicion> "ENTONCES" <bloque> ("SINO" <bloque>)?
<para> ::= "PARA" <identificador> "DESDE" <expresion> "HASTA" <expresion> "HACER" <bloque>
<mientras> ::= "MIENTRAS" <condicion> "HACER" <bloque>
```

## Recursión

```ebnf
<funcion> ::= "FUNCION" <identificador> "(" <parametros>? ")" <bloque> "FIN"
```

Ajustar estas reglas según evolucione el proyecto y conforme se incorporen nuevas estructuras.
