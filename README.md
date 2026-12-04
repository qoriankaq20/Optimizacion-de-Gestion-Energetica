# Optimización de gestión energética en microredes inteligentes mediante Programación Dinámica y Algoritmo Voraz

Caso de estudio que compara la **Programación Dinámica** y el **Algoritmo Voraz** al resolver el Problema de la Mochila 0/1, aplicado al almacenamiento de energía de una microred inteligente con una capacidad de 140 kWh.

**Curso:** Análisis, Algoritmos y Estrategias de Programación
**Universidad:** Universidad Privada del Norte (UPN)
**Evaluación:** Examen Final - Grupo N° 07

## Descripción

El sistema recibe las solicitudes de energía de siete sectores y decide cuáles atender para maximizar el ahorro económico sin superar la capacidad de la batería. Compara ambas técnicas en ahorro obtenido, tiempo de ejecución (ms), memoria pico (KB) y porcentaje de optimalidad.

## Funciones del sistema

- **Ver paso a paso:** muestra la tabla de la Programación Dinámica y las decisiones del Algoritmo Voraz.
- **Ejecutar comparativa:** compara el ahorro, el tiempo, la memoria y la optimalidad de ambas técnicas.
- **Prueba de escalabilidad:** mide el crecimiento del tiempo con 10 a 1000 bloques generados al azar.

## Resultados del caso de estudio

| | Programación Dinámica | Algoritmo Voraz |
|---|---|---|
| Ahorro | $610 | $500 |
| Optimalidad | 100 % | 82,0 % |
| Complejidad en tiempo | O(n·W) | O(n log n) |
| Complejidad en memoria | O(n·W) | O(n) |

## Capturas de ejecución

**Pantalla principal del sistema**

**Programación Dinámica paso a paso**

**Algoritmo Voraz paso a paso**

**Comparación de resultados**

**Prueba de escalabilidad**


## Requisitos

- Python 3.10 o superior (Tkinter viene incluido)
- Matplotlib

```
python -m pip install matplotlib
```

## Ejecución

```
python prog_dinamica_y_voraz.py
```

## Contenido

- `prog_dinamica_y_voraz.py`: código fuente completo (algoritmos, medición e interfaz gráfica).
