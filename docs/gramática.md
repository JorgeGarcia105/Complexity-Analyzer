# Gramática Formal del Pseudocódigo

## Especificación EBNF Completa

Esta gramática define la sintaxis del pseudocódigo aceptado por el Analizador de Complejidades Algorítmicas.

---

## 1. Estructura General del Algoritmo

```ebnf
<programa>        ::= <algoritmo>+
<algoritmo>       ::= "ALGORITMO" <identificador> "(" <parametros>? ")" <bloque> "FIN"
                    | "ALGORITMO" <identificador> <bloque> "FIN"
<bloque>          ::= "INICIO" <sentencia>* 
<sentencia>       ::= <declaracion> | <asignacion> | <condicional> | <ciclo> 
                    | <llamada> | <retorno> | <entrada_salida> | <comentario>
```

---

## 2. Palabras Reservadas

### 2.1 Estructuras de Control
- `ALGORITMO`, `INICIO`, `FIN`
- `SI`, `ENTONCES`, `SINO`, `FIN_SI`
- `MIENTRAS`, `HACER`, `FIN_MIENTRAS`
- `PARA`, `DESDE`, `HASTA`, `FIN_PARA`
- `REPETIR`, `HASTA_QUE`

### 2.2 Funciones y Procedimientos
- `FUNCION`, `PROCEDIMIENTO`, `RETORNAR`
- `LLAMAR`

### 2.3 Tipos de Datos
- `ENTERO`, `REAL`, `CADENA`, `BOOLEANO`, `CARACTER`
- `ARREGLO`, `MATRIZ`, `LISTA`, `COLA`, `PILA`

### 2.4 Operadores Lógicos
- `Y`, `O`, `NO`, `AND`, `OR`, `NOT`
- `VERDADERO`, `FALSO`

### 2.5 Entrada/Salida
- `LEER`, `ESCRIBIR`, `IMPRIMIR`

---

## 3. Declaraciones y Asignaciones

```ebnf
<declaracion>     ::= <tipo> <identificador> ("," <identificador>)*
                    | <tipo> <identificador> "<-" <expresion>
                    
<tipo>            ::= "ENTERO" | "REAL" | "CADENA" | "BOOLEANO" | "CARACTER"
                    | <tipo_estructurado>
                    
<tipo_estructurado> ::= "ARREGLO" "[" <expresion> "]" ("DE" <tipo>)?
                      | "MATRIZ" "[" <expresion> "]" "[" <expresion> "]" ("DE" <tipo>)?
                      | "LISTA" ("DE" <tipo>)?
                      | "COLA" ("DE" <tipo>)?
                      | "PILA" ("DE" <tipo>)?

<asignacion>      ::= <identificador> "<-" <expresion>
                    | <acceso_arreglo> "<-" <expresion>
                    | <acceso_matriz> "<-" <expresion>

<acceso_arreglo>  ::= <identificador> "[" <expresion> "]"
<acceso_matriz>   ::= <identificador> "[" <expresion> "]" "[" <expresion> "]"
```

---

## 4. Expresiones Aritméticas y Lógicas

```ebnf
<expresion>       ::= <expresion_logica>

<expresion_logica> ::= <expresion_relacional> (("Y" | "O" | "AND" | "OR") <expresion_relacional>)*

<expresion_relacional> ::= <expresion_aritmetica> (("<" | ">" | "<=" | ">=" | "=" | "<>" | "!=") <expresion_aritmetica>)?

<expresion_aritmetica> ::= <termino> (("+" | "-") <termino>)*

<termino>         ::= <factor> (("*" | "/" | "MOD" | "DIV") <factor>)*

<factor>          ::= <identificador>
                    | <numero>
                    | <cadena_literal>
                    | <booleano>
                    | "(" <expresion> ")"
                    | <llamada_funcion>
                    | <acceso_arreglo>
                    | <acceso_matriz>
                    | ("NO" | "NOT" | "-") <factor>

<numero>          ::= <entero> | <real>
<entero>          ::= [0-9]+
<real>            ::= [0-9]+ "." [0-9]+
<cadena_literal>  ::= '"' [^"]* '"'
<booleano>        ::= "VERDADERO" | "FALSO" | "TRUE" | "FALSE"
```

---

## 5. Estructuras de Control

### 5.1 Condicional SI-ENTONCES-SINO

```ebnf
<condicional>     ::= "SI" <condicion> "ENTONCES" <bloque_sentencias> 
                      ("SINO" <bloque_sentencias>)? 
                      "FIN_SI"
                    | "SI" <condicion> "ENTONCES" <sentencia_simple>

<bloque_sentencias> ::= <sentencia>+

<condicion>       ::= <expresion_logica>
```

### 5.2 Ciclo PARA (FOR)

```ebnf
<ciclo_para>      ::= "PARA" <identificador> "<-" <expresion> "HASTA" <expresion> 
                      ("PASO" <expresion>)? "HACER" <bloque_sentencias> "FIN_PARA"
                    | "PARA" <identificador> "DESDE" <expresion> "HASTA" <expresion>
                      ("PASO" <expresion>)? "HACER" <bloque_sentencias> "FIN_PARA"
                    | "PARA" "CADA" <identificador> "EN" <expresion> "HACER"
                      <bloque_sentencias> "FIN_PARA"
```

### 5.3 Ciclo MIENTRAS (WHILE)

```ebnf
<ciclo_mientras>  ::= "MIENTRAS" <condicion> "HACER" <bloque_sentencias> "FIN_MIENTRAS"
                    | "MIENTRAS" <condicion> "HACER" <bloque_sentencias> "FIN"
```

### 5.4 Ciclo REPETIR-HASTA (DO-WHILE)

```ebnf
<ciclo_repetir>   ::= "REPETIR" <bloque_sentencias> "HASTA_QUE" <condicion>
```

---

## 6. Funciones y Procedimientos

### 6.1 Definición de Funciones

```ebnf
<funcion>         ::= "FUNCION" <identificador> "(" <parametros>? ")" (":" <tipo>)?
                      <bloque> "FIN" ("FUNCION")?
                    | "PROCEDIMIENTO" <identificador> "(" <parametros>? ")"
                      <bloque> "FIN" ("PROCEDIMIENTO")?

<parametros>      ::= <parametro> ("," <parametro>)*
<parametro>       ::= <identificador> (":" <tipo>)?
                    | <tipo> <identificador>
```

### 6.2 Llamadas a Funciones y Procedimientos

```ebnf
<llamada>         ::= "LLAMAR" <identificador> "(" <argumentos>? ")"
                    | <identificador> "(" <argumentos>? ")"

<llamada_funcion> ::= <identificador> "(" <argumentos>? ")"

<argumentos>      ::= <expresion> ("," <expresion>)*

<retorno>         ::= "RETORNAR" <expresion>?
```

---

## 7. Entrada y Salida

```ebnf
<entrada_salida>  ::= "LEER" <identificador> ("," <identificador>)*
                    | "ESCRIBIR" <expresion> ("," <expresion>)*
                    | "IMPRIMIR" <expresion> ("," <expresion>)*
```

---

## 8. Comentarios

```ebnf
<comentario>      ::= "//" [^\n]*
                    | "/*" .* "*/"
```

---

## 9. Identificadores

```ebnf
<identificador>   ::= <letra> (<letra> | <digito> | "_")*
<letra>           ::= [a-zA-ZáéíóúñÁÉÍÓÚÑ]
<digito>          ::= [0-9]
```

---

## 10. Operaciones sobre Estructuras de Datos

### 10.1 Operaciones con Arreglos y Matrices

```ebnf
<operacion_arreglo> ::= <acceso_arreglo>
                      | "LONGITUD" "(" <identificador> ")"
                      | "ORDENAR" "(" <identificador> ")"

<operacion_matriz>  ::= <acceso_matriz>
                      | "FILAS" "(" <identificador> ")"
                      | "COLUMNAS" "(" <identificador> ")"
```

### 10.2 Operaciones con Colas y Pilas

```ebnf
<operacion_cola>  ::= "ENCOLAR" "(" <identificador> "," <expresion> ")"
                    | "DESENCOLAR" "(" <identificador> ")"
                    | "FRENTE" "(" <identificador> ")"
                    | "ESTA_VACIA" "(" <identificador> ")"
                    | "COLA_VACIA"

<operacion_pila>  ::= "APILAR" "(" <identificador> "," <expresion> ")"
                    | "DESAPILAR" "(" <identificador> ")"
                    | "CIMA" "(" <identificador> ")"
                    | "PILA_VACIA"
```

### 10.3 Operaciones con Grafos

```ebnf
<operacion_grafo> ::= "ADYACENTES" "(" <identificador> "," <expresion> ")"
                    | "VECINOS" "(" <identificador> "," <expresion> ")"
                    | "AGREGAR_ARISTA" "(" <identificador> "," <expresion> "," <expresion> ")"
                    | "AGREGAR_VERTICE" "(" <identificador> "," <expresion> ")"
```

---

## 11. Funciones Matemáticas y Especiales

```ebnf
<funcion_matematica> ::= "MAX" "(" <expresion> "," <expresion> ")"
                       | "MIN" "(" <expresion> "," <expresion> ")"
                       | "ABS" "(" <expresion> ")"
                       | "POTENCIA" "(" <expresion> "," <expresion> ")"
                       | "RAIZ" "(" <expresion> ")"
                       | "LOG" "(" <expresion> ")"
                       | "PISO" "(" <expresion> ")"
                       | "TECHO" "(" <expresion> ")"
```

---

## 12. Patrones Algorítmicos Reconocidos

### 12.1 Divide y Conquista
```
ALGORITMO nombre(parametros)
INICIO
    SI caso_base ENTONCES
        RETORNAR valor_base
    FIN_SI
    DIVIDIR problema en subproblemas
    LLAMAR recursivamente para cada subproblema
    COMBINAR resultados
    RETORNAR resultado
FIN
```

### 12.2 Programación Dinámica
```
ALGORITMO nombre(parametros)
INICIO
    tabla <- MATRIZ[n][m]
    // Inicialización de casos base
    PARA cada subproblema HACER
        tabla[i][j] <- MAX/MIN de opciones
    FIN_PARA
    RETORNAR tabla[n][m]
FIN
```

### 12.3 Algoritmos de Grafos (BFS/DFS)
```
ALGORITMO BFS/DFS(grafo, inicio)
INICIO
    visitado <- ARREGLO
    cola/pila <- estructura
    MIENTRAS NO ESTA_VACIA(estructura) HACER
        nodo <- extraer de estructura
        PARA CADA vecino EN adyacentes(nodo) HACER
            SI NO visitado[vecino] ENTONCES
                agregar a estructura
            FIN_SI
        FIN_PARA
    FIN_MIENTRAS
FIN
```

### 12.4 Backtracking
```
ALGORITMO backtrack(estado, solucion)
INICIO
    SI es_solucion(estado) ENTONCES
        guardar solucion
        RETORNAR
    FIN_SI
    PARA CADA candidato EN candidatos_validos(estado) HACER
        aplicar(candidato)
        LLAMAR backtrack(nuevo_estado, solucion)
        deshacer(candidato)
    FIN_PARA
FIN
```

---

## 13. Ejemplos de Código Válido

### 13.1 Búsqueda Binaria
```
ALGORITMO busqueda_binaria(arreglo, objetivo, inicio, fin)
INICIO
    SI inicio > fin ENTONCES
        RETORNAR -1
    FIN_SI
    medio <- (inicio + fin) / 2
    SI arreglo[medio] = objetivo ENTONCES
        RETORNAR medio
    SINO SI arreglo[medio] > objetivo ENTONCES
        RETORNAR LLAMAR busqueda_binaria(arreglo, objetivo, inicio, medio - 1)
    SINO
        RETORNAR LLAMAR busqueda_binaria(arreglo, objetivo, medio + 1, fin)
    FIN_SI
FIN
```

### 13.2 Merge Sort
```
ALGORITMO merge_sort(arreglo, inicio, fin)
INICIO
    SI inicio < fin ENTONCES
        medio <- (inicio + fin) / 2
        LLAMAR merge_sort(arreglo, inicio, medio)
        LLAMAR merge_sort(arreglo, medio + 1, fin)
        LLAMAR combinar(arreglo, inicio, medio, fin)
    FIN_SI
FIN
```

### 13.3 Fibonacci con Programación Dinámica
```
ALGORITMO fibonacci_dp(n)
INICIO
    dp <- ARREGLO[n + 1]
    dp[0] <- 0
    dp[1] <- 1
    PARA i <- 2 HASTA n HACER
        dp[i] <- dp[i-1] + dp[i-2]
    FIN_PARA
    RETORNAR dp[n]
FIN
```

---

## Notas de Implementación

1. **Case-insensitive**: Las palabras reservadas pueden escribirse en mayúsculas o minúsculas.
2. **Espacios opcionales**: Los espacios alrededor de operadores son opcionales.
3. **Indentación**: La indentación es opcional pero recomendada para legibilidad.
4. **Comentarios**: Se ignoran en el análisis de complejidad.
5. **Extensibilidad**: La gramática puede extenderse según las necesidades del proyecto.
