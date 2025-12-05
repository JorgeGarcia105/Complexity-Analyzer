# Gramática Pascal - Sintaxis Obligatoria del Proyecto

## Convenciones del Pseudocódigo (Según Especificación del Proyecto)

Esta gramática define la sintaxis **obligatoria** del pseudocódigo según los lineamientos del curso de Análisis y Diseño de Algoritmos.

---

## 1. Estructuras Cíclicas

### 1.1 Sentencia FOR
```
for variableContadora ← valorInicial to limite do
    begin
        accion 1
        accion 2
        .....
        accion k
    end
```

**Nota:** La variable contadora retiene su valor después de salir del FOR (el valor que primero excedió el límite).

### 1.2 Sentencia WHILE
```
while (condicion) do
    begin
        accion 1
        accion 2
        .....
        accion k
    end
```

### 1.3 Sentencia REPEAT
```
repeat
    accion 1
    accion 2
    .....
    accion k
until (condicion)
```

---

## 2. Estructuras Condicionales

### 2.1 Sentencia IF-THEN-ELSE
```
if (condicion) then
    begin
        accion 1
        accion 2
        .....
        accion k
    end
else
    begin
        accion 1
        accion 2
        .....
        accion m
    end
```

---

## 3. Símbolos Especiales

| Símbolo | Significado |
|---------|-------------|
| `►` | Comentario (resto de la línea) |
| `←` | Asignación |
| `[...]` | Acceso a arreglo |
| `..` | Rango de valores (A[1..j]) |
| `.` | Acceso a campo de objeto |
| `{ }` | Definición de clase |

---

## 4. Operadores

### 4.1 Operadores Booleanos
- `and` - Y lógico (short-circuiting)
- `or` - O lógico (short-circuiting)
- `not` - Negación

### 4.2 Valores Booleanos
- `T` - True (verdadero)
- `F` - False (falso)

### 4.3 Operadores Relacionales
| Símbolo | Significado |
|---------|-------------|
| `<` | Menor que |
| `>` | Mayor que |
| `≤` | Menor o igual |
| `≥` | Mayor o igual |
| `=` | Igual |
| `≠` | Diferente |

### 4.4 Operadores Matemáticos
| Símbolo | Significado |
|---------|-------------|
| `+` | Suma |
| `-` | Resta |
| `*` | Multiplicación |
| `/` | División real |
| `mod` | Residuo (módulo) |
| `div` | División entera |
| `┌ ┐` | Techo (ceiling) |
| `└ ┘` | Piso (floor) |

---

## 5. Subrutinas

### 5.1 Definición
```
nombre_subrutina(parámetro 1, parámetro 2, ... parámetro k)
    begin
        accion 1
        accion 2
        .....
        accion k
    end
```

### 5.2 Parámetros
- **Arreglo:** `nombre_arreglo[n]..[m]` (valores en corchetes opcionales)
- **Objeto:** `Clase nombre_objeto`
- **Otros:** Solo el nombre

### 5.3 Llamada
```
CALL nombre_subrutina(param1, param2, ...)
```

---

## 6. Arreglos

### 6.1 Acceso a Elementos
```
A[i]        ► Elemento i-ésimo del arreglo A
A[1..j]     ► Subarreglo de A[1] hasta A[j]
```

### 6.2 Tamaño del Arreglo
```
length(A)   ► Número de elementos en el arreglo A
```

### 6.3 Declaración de Vectores Locales
```
► Declarar al inicio del algoritmo, después del begin
nombreVector[tamaño]
```

---

## 7. Clases y Objetos

### 7.1 Definición de Clase
```
Casa {Area color propietario}
```
**Nota:** Ningún carácter de puntuación puede formar parte de nombres.

### 7.2 Declaración de Objetos
```
► Al principio del algoritmo
Clase nombre_del_objeto
```

### 7.3 Acceso a Campos
```
objeto.campo
```

### 7.4 Punteros
- Variables de arreglos y objetos son tratadas como punteros
- Valor especial: `NULL`

---

## 8. Paso de Parámetros

Los parámetros se pasan **por valor**:
- El procedimiento recibe una copia
- Cambios en parámetros simples no son visibles al llamador
- Cambios en campos de objetos (`x.f ← 3`) SÍ son visibles

---

## 9. Ejemplos de Código Válido

### 9.1 Algoritmo CP (Contar Pares)
```
Algoritmo CP (int A[n])
begin
    contador ← 0
    for i ← 1 to n do
        begin
            if (A[i] mod 2 = 0) then
                begin
                    contador ← contador + 1
                end
        end
    print(contador)
end
```

### 9.2 Algoritmo con REPEAT
```
Algoritmo Ejemplo(n)
begin
    i ← 1
    repeat
        print(i)
        i ← i + 1
    until (i > n)
end
```

### 9.3 Algoritmo Recursivo (Divide y Conquista)
```
MergeSort(A[p..r])
begin
    if p < r then
        begin
            q ← (p + r) div 2
            CALL MergeSort(A[p..q])
            CALL MergeSort(A[q+1..r])
            CALL Merge(A, p, q, r)
        end
end
```

---

## 10. Notas de Implementación

1. **Case-insensitive:** Las palabras reservadas pueden escribirse en mayúsculas o minúsculas
2. **No asignaciones múltiples:** Solo una asignación por línea
3. **Variables locales:** Las variables son locales al procedimiento (no hay globales)
4. **Short-circuiting:** Los operadores `and` y `or` evalúan de izquierda a derecha y se detienen cuando el resultado está determinado

---

## 11. Compatibilidad

El analizador también soporta la sintaxis en español para mantener compatibilidad:

| Pascal | Español |
|--------|---------|
| `for...to...do` | `PARA...HASTA...HACER` |
| `while...do` | `MIENTRAS...HACER` |
| `repeat...until` | `REPETIR...HASTA_QUE` |
| `if...then...else` | `SI...ENTONCES...SINO` |
| `begin...end` | `INICIO...FIN` |
| `CALL` | `LLAMAR` |
