# Analizador de Complejidades

Analizador de complejidades algorítmicas a partir de descripciones en lenguaje natural y pseudocódigo.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate  # En Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Uso rápido

```bash
python -m src.main "Describe aquí el algoritmo"
```

## Interfaz gráfica

Para usar la GUI:

```bash
python -m src.gui
```

Permite analizar algoritmos desde una ventana interactiva, cargar archivos y ver resultados de complejidad y patrones detectados.

## Estructura

- `src/`: Código fuente del analizador.
- `docs/`: Documentación técnica, gramática y diagramas.
- `tests/`: Pruebas unitarias y ejemplos de pseudocódigo.
- `build/`: Artefactos empaquetados listos para distribución.

## Roadmap

1. Implementar conversión de lenguaje natural a pseudocódigo.
2. Añadir análisis de complejidad para estructuras iterativas y recursivas.
3. Validar contra plantillas algorítmicas conocidas.
4. Empaquetar entregable ejecutable.
