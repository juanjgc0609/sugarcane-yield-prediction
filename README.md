# Predicción de rendimiento y calidad de caña de azúcar: Ingenio Providencia

Modelos de aprendizaje automático que anticipan, antes de la cosecha, las toneladas de caña por hectárea (TCH) y el porcentaje de sacarosa (%Sac.Caña) de las suertes del Ingenio Providencia (Valle del Cauca, Colombia), y que clasifican los lotes de la variedad CC01-1940 en desempeño bajo, medio o alto.

Laboratorio 1 de Algoritmos y Programación III, Universidad Icesi. Autor: Juan José Gordillo Córdoba.

| Entregable | Descripción |
|---|---|
| [Informe (PDF)](informe/Informe_Laboratorio1_Ingenio_Providencia.pdf) | Informe en formato de artículo de dos columnas: datos, metodología, resultados, discusión y conclusiones |
| [Notebook](Laboratorio1_Ingenio_Providencia.ipynb) | Análisis completo, ejecutado y con sus salidas |

## Resultados principales

Las métricas de prueba se calculan sobre un 20 % de las cosechas apartado antes de modelar. La validación es la media de una validación cruzada de cinco pliegues sobre el 80 % restante.

| Tarea | Métrica | Entrenamiento | Validación | Prueba | Referencia en prueba |
|---|---|---|---|---|---|
| Regresión de TCH | R² | 0,675 | 0,574 | **0,594** | 0,306 (regresión lineal) |
| Regresión de %Sac.Caña | R² | 0,662 | 0,552 | **0,579** | 0,313 (regresión lineal) |
| Clasificación de TCH | F1 macro | 0,714 | 0,633 | **0,633** | 0,469 (Random Forest) |
| Clasificación de %Sac.Caña | F1 macro | 0,672 | 0,600 | **0,591** | 0,566 (XGBoost) |

- La regresión final es una mezcla con pesos iguales de XGBoost, LightGBM y CatBoost. Explica casi el doble de varianza que la regresión lineal y reduce el error absoluto medio de TCH de 21,0 a 15,3 t/ha.
- La clasificación final es un modelo integrado que suma las cosechas de la base histórica, predice el valor continuo y luego asigna la clase. La mejora es significativa en TCH (prueba de McNemar, p = 7,3 x 10^-8), pero no en sacarosa (p = 0,80).
- Los intervalos de predicción conforme del 90 % cubren el 90,8 % de los lotes de prueba en TCH y el 90,5 % en sacarosa.
- Las toneladas mensuales se predicen con un error absoluto porcentual medio de 2,5 %.

## Datos

Los datos pertenecen al ingenio y **no se incluyen en este repositorio**. El notebook usa dos archivos de Excel:

| Archivo | Hoja | Contenido |
|---|---|---|
| `HISTORICO_SUERTES.xlsx` | `Hoja1` | 21.027 cosechas de 5.799 suertes, de enero de 2017 a julio de 2024, con 85 columnas de manejo, clima, suelo y resultados |
| `BD_IPSA_1940.xlsx` | `BD_IPSA` | 2.187 cosechas de 1.115 lotes de la variedad CC01-1940, de julio de 2014 a enero de 2021 |

Las salidas del notebook y del informe muestran solo métricas, tablas agregadas y figuras, nunca filas de los datos.

## Metodología

1. **Calidad de datos.** La lluvia registrada en cero en todo el ciclo (36,8 % de las cosechas) se trata como dato faltante y se imputa por zona y mes, con un indicador. Los nulos del madurante significan que no se aplicó.
2. **Fuga de información.** Se excluyen todas las variables que se miden después del corte, en el transporte o en la fábrica (`Rdto`, `TAH`, `TCHM`, `Vejez`, materia extraña, entre otras).
3. **Variables.** 50 predictores previos al corte y 26 de historial del lote, la hacienda, la variedad y la zona, que solo usan cosechas cortadas al menos 30 días antes y que pertenecen al entrenamiento.
4. **Validación.** Prueba apartada desde el inicio y validación cruzada de cinco pliegues, con el historial reconstruido en cada pliegue.
5. **Modelos.** Regresión lineal con errores robustos HC3 como referencia; Random Forest, XGBoost, LightGBM y CatBoost; en clasificación, además, logística L1, KNN y SVM.
6. **Análisis complementarios.** Importancia por familias de variables, dependencia parcial, curvas de aprendizaje, validación con suertes nunca vistas, intervalos conformes y validación temporal.

## Alcance y limitaciones

- **Predicción de cosechas futuras.** Entrenando con el 80 % más antiguo y prediciendo el 20 % más reciente, el R² es 0,547 en TCH (con reentrenamiento trimestral) y 0,467 en sacarosa. Es la estimación más realista para uso operativo.
- **Clasificación de sacarosa.** La ventaja del modelo integrado sobre XGBoost entrenado solo con BD_IPSA_1940 no es estadísticamente significativa.
- **Lotes pequeños.** En lotes de menos de 1 ha el intervalo del 90 % de TCH es de 55 t/ha hacia cada lado, por lo que el modelo es más útil para lotes grandes y para totales.
- La clasificación solo vale para CC01-1940, la lluvia de más de un tercio de los lotes es imputada y los datos son observacionales.

## Nota sobre la selección de complejidad

Para controlar el sobreajuste solo se admitieron configuraciones con una brecha de hasta 0,15 entre entrenamiento y validación. Ese tope fue un criterio fijo, no derivado de los datos, y tuvo un costo: en validación cruzada, las configuraciones complejas superaban a las elegidas entre 0,016 y 0,021 de R² en TCH para los tres modelos de boosting, y entre 0,005 y 0,019 en sacarosa.

La brecha es un diagnóstico, no el objetivo: lo que estima el desempeño con datos nuevos es la validación. Con una desviación entre pliegues cercana a 0,012, el error estándar de la media de cinco pliegues ronda 0,005, así que una ventaja de 0,02 supera tres errores estándar. La regla de un error estándar habría elegido las configuraciones complejas en casi todos los casos. Antes de adoptarlas conviene confirmar su ventaja en la validación temporal, porque la partición aleatoria puede premiar a un modelo que memoriza la identidad del lote. La sección V-A del informe desarrolla este punto.

## Reproducción

Requiere Python 3.11 o superior (se ejecutó con Python 3.13).

```bash
pip install -r requirements.txt
```

Copia `HISTORICO_SUERTES.xlsx` y `BD_IPSA_1940.xlsx` en la misma carpeta del notebook y ejecuta todas las celdas en orden. La variable `DATOS` de la celda de preparación del entorno apunta a esa carpeta (`Path('.')`); cámbiala solo si guardas los archivos en otra. Todas las particiones y modelos usan la semilla 42.

El informe se regenera con:

```bash
pip install reportlab pillow
python informe/generar_informe.py
```

El script usa las fuentes Liberation Sans y las figuras de `informe/figuras/`, tomadas de las salidas del notebook.

## Estructura

```
Laboratorio1_Ingenio_Providencia.ipynb       notebook ejecutado con sus salidas
informe/
  Informe_Laboratorio1_Ingenio_Providencia.pdf
  generar_informe.py                          genera el PDF del informe
  figuras/                                    figuras del informe
requirements.txt                              librerías que usa el notebook
.gitignore                                    excluye los datos (.xlsx, .xls, .csv)
```
