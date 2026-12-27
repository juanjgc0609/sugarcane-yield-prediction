# Predicción de rendimiento de caña de azúcar: Ingenio Providencia

Laboratorio 1 de Algoritmos y Programación III, Universidad Icesi. Autor: Juan José Gordillo Córdoba.

El notebook [`Laboratorio1_Ingenio_Providencia.ipynb`](Laboratorio1_Ingenio_Providencia.ipynb) contiene el análisis completo, ejecutado y con sus salidas.

## Problema

Anticipar, antes del corte, dos resultados de cada suerte (lote) del Ingenio Providencia, en el valle del Cauca:

- **Regresión:** toneladas de caña por hectárea (TCH) y porcentaje de sacarosa (%Sac.Caña).
- **Clasificación:** desempeño Bajo, Medio o Alto en TCH y en sacarosa para los lotes de la variedad CC01-1940, con las clases definidas por terciles del conjunto de entrenamiento.

Solo se usan variables disponibles antes de cosechar. Las que se miden en el corte, el transporte o el laboratorio (`Rdto`, `TAH`, `TCHM`, `Vejez`, `%ME`, `Brix`, entre otras) se excluyen para evitar fuga de información.

## Datos

Los datos pertenecen al ingenio y **no se incluyen en este repositorio**. El notebook usa dos archivos de Excel:

| Archivo | Hoja | Contenido |
|---|---|---|
| `HISTORICO_SUERTES.xlsx` | `Hoja1` | 21.027 cosechas de 5.799 suertes, de enero de 2017 a julio de 2024, con 85 columnas de manejo, clima, suelo y resultados |
| `BD_IPSA_1940.xlsx` | `BD_IPSA` | 2.187 cosechas de 1.115 lotes de la variedad CC01-1940, de julio de 2014 a enero de 2021 |

Las salidas del notebook muestran solo métricas, tablas agregadas y figuras, nunca filas de los datos.

## Método

- **Calidad de datos.** La lluvia registrada en 0 en todo el ciclo (36,8 % de las cosechas) se trata como dato faltante y se imputa por zona y mes, con un indicador. Los nulos del madurante significan que no se aplicó y se imputan en 0.
- **Variables.** Además de las variables previas al corte, se construyen derivadas (fecha y mes cíclico, edad de la cepa, lluvia mensual, riego por hectárea) y un historial del lote, la hacienda, la variedad dentro de la hacienda y la zona, que solo usa cosechas cortadas al menos 30 días antes.
- **Validación.** Se aparta un 20 % de prueba antes de modelar. Todo lo demás se elige con validación cruzada de 5 pliegues sobre el 80 % restante, y en cada pliegue el historial se reconstruye sin las filas de validación.
- **Regresión.** Referencia lineal con errores robustos HC3 y diagnóstico de influencia (distancia de Cook). El modelo final promedia XGBoost, LightGBM y CatBoost con pesos iguales.
- **Clasificación.** Logística L1, KNN, SVM RBF, Random Forest y XGBoost entrenados solo con BD_IPSA_1940, frente a un modelo integrado que suma las cosechas de HISTORICO_SUERTES, predice el valor continuo y luego asigna la clase.
- **Análisis adicional.** Importancia por permutación de familias de variables, dependencia parcial, curvas de aprendizaje, validación con lotes y haciendas nunca vistos, intervalos de predicción conforme del 90 % y validación temporal.

## Resultados

Regresión en R² y clasificación en F1 macro. La validación es la media de la validación cruzada de 5 pliegues; la prueba es el 20 % apartado al inicio.

| Tarea | Entrenamiento | Validación | Prueba | Brecha (entren. menos valid.) |
|---|---|---|---|---|
| Regresión TCH | 0,675 | 0,574 | **0,594** | 0,10 |
| Regresión %Sac.Caña | 0,662 | 0,552 | **0,579** | 0,11 |
| Clasificación TCH | 0,714 | 0,633 | **0,633** | 0,08 |
| Clasificación %Sac.Caña | 0,672 | 0,600 | **0,591** | 0,07 |

Referencias en prueba: la media da R² = 0 y la regresión lineal 0,306 en TCH y 0,313 en sacarosa. En clasificación, la clase mayoritaria da F1 de 0,17 y el mejor modelo entrenado solo con BD_IPSA_1940 da 0,469 en TCH (Random Forest) y 0,566 en sacarosa (XGBoost).

Otros resultados:

- Los intervalos conformes del 90 % cubren el 90,8 % de los lotes de prueba en TCH y el 90,5 % en sacarosa.
- Las toneladas por mes se predicen con un error absoluto porcentual medio de 2,5 %.
- Las curvas de aprendizaje indican que más cosechas todavía mejorarían el modelo.

## Límites

- **Haciendas sin historial.** Con validación por haciendas nunca vistas, el R² de TCH cae a 0,34 (0,46 en sacarosa).
- **Predicción de cosechas futuras.** Entrenando con el 80 % más antiguo y prediciendo el 20 % más reciente, el R² es 0,55 en TCH (con reentrenamiento trimestral) y 0,47 en sacarosa. Es la estimación más realista para uso operativo.
- **Clasificación de sacarosa.** La ventaja del modelo integrado (0,591) sobre XGBoost entrenado solo con BD_IPSA_1940 (0,566) no es estadísticamente significativa: el intervalo de la diferencia va de −0,02 a 0,08 y McNemar da p = 0,80. En TCH la mejora sí es clara (p ≈ 7 × 10⁻⁸).
- **Lotes pequeños.** En lotes de menos de 1 ha el intervalo del 90 % es de ± 55 t/ha; el modelo es más útil para lotes grandes y para totales.
- La clasificación solo vale para CC01-1940, la lluvia de más de un tercio de los lotes es imputada y los datos son observacionales.

## Nota sobre el tope de brecha de 0,15

Para controlar el sobreajuste, solo se admitieron configuraciones con una brecha de hasta 0,15 entre entrenamiento y validación, y entre ellas se eligió la de mejor validación. Ese tope fue un criterio fijo, no derivado de los datos, y tuvo un costo: las configuraciones más complejas daban mejor validación (por ejemplo, LightGBM 0,588 frente a 0,568 en TCH y 0,565 frente a 0,547 en sacarosa) y, sin el tope, el R² de prueba en TCH era 0,629 en lugar de 0,594. En total el tope costó entre 0,02 y 0,04 de R² en prueba.

La brecha es un diagnóstico, no el objetivo. Lo que estima el desempeño con datos nuevos es la validación, así que un modelo con brecha grande pero mejor validación generaliza mejor, aunque memorice más. La brecha merece pesar en la decisión cuando:

1. **La ganancia en validación está dentro del ruido.** Aquí la desviación entre pliegues es cercana a 0,012, así que 0,02 son menos de dos desviaciones. Una regla menos arbitraria que un tope fijo es la de un error estándar: elegir el modelo más simple cuya validación esté a menos de un error estándar de la mejor.
2. **La validación puede ser optimista.** La partición aleatoria mezcla épocas y lotes, y un modelo que memoriza puede aprovechar la identidad del lote. Antes de preferir el modelo complejo conviene confirmar que su ventaja se mantiene con lotes y haciendas nunca vistos y en la validación temporal.
3. **Importan otras cosas además del promedio**, como la estabilidad entre reentrenamientos o la calibración de los intervalos.

## Cómo ejecutarlo

Requiere Python 3.11 o superior (se ejecutó con Python 3.13).

```bash
pip install -r requirements.txt
```

Copia `HISTORICO_SUERTES.xlsx` y `BD_IPSA_1940.xlsx` en la misma carpeta del notebook. La variable `DATOS` de la celda de preparación del entorno apunta a esa carpeta (`Path('.')`); cámbiala solo si guardas los archivos en otra. Luego ejecuta todas las celdas en orden. Todas las particiones y modelos usan la semilla 42.

## Estructura

```
Laboratorio1_Ingenio_Providencia.ipynb   notebook ejecutado con sus salidas
requirements.txt                         librerías que usa el notebook
.gitignore                               excluye los datos (.xlsx, .xls, .csv)
```
