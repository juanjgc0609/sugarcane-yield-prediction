"""Genera el informe del Laboratorio 1 (Ingenio Providencia) en PDF con formato de dos columnas tipo IEEE.

Uso: python generar_informe.py
Requiere reportlab y las fuentes Liberation Sans (paquete fonts-liberation en Linux).
"""
from pathlib import Path

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, Image, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

AQUI = Path(__file__).resolve().parent
FIGURAS = AQUI / 'figuras'
SALIDA = AQUI / 'Informe_Laboratorio1_Ingenio_Providencia.pdf'

DIRECTORIOS_FUENTES = [Path('/usr/share/fonts/truetype/liberation'), Path('/usr/share/fonts/liberation'),
                       Path('C:/Windows/Fonts'), Path.home() / 'Library/Fonts', AQUI / 'fuentes']


def registrar_fuentes():
    archivos = {'LS': 'LiberationSans-Regular.ttf', 'LS-B': 'LiberationSans-Bold.ttf',
                'LS-I': 'LiberationSans-Italic.ttf', 'LS-BI': 'LiberationSans-BoldItalic.ttf'}
    for nombre, archivo in archivos.items():
        ruta = next((d / archivo for d in DIRECTORIOS_FUENTES if (d / archivo).exists()), None)
        if ruta is None:
            raise FileNotFoundError(f'No se encontró {archivo}; instale Liberation Sans o cópiela en {AQUI / "fuentes"}')
        pdfmetrics.registerFont(TTFont(nombre, str(ruta)))
    pdfmetrics.registerFontFamily('LS', normal='LS', bold='LS-B', italic='LS-I', boldItalic='LS-BI')


registrar_fuentes()

ANCHO_PAG, ALTO_PAG = A4
MARGEN_X, MARGEN_SUP, MARGEN_INF = 1.7 * cm, 1.9 * cm, 2.0 * cm
SEPARACION = 0.6 * cm
ANCHO_TOTAL = ANCHO_PAG - 2 * MARGEN_X
ANCHO_COL = (ANCHO_TOTAL - SEPARACION) / 2
ALTO_CUERPO = ALTO_PAG - MARGEN_SUP - MARGEN_INF

cuerpo = ParagraphStyle('cuerpo', fontName='LS', fontSize=9.5, leading=11.6, alignment=TA_JUSTIFY,
                        firstLineIndent=10, spaceAfter=2)
sin_sangria = ParagraphStyle('sin_sangria', parent=cuerpo, firstLineIndent=0)
resumen = ParagraphStyle('resumen', parent=cuerpo, fontName='LS-B', fontSize=8.8, leading=10.6, firstLineIndent=0, spaceAfter=4)
seccion = ParagraphStyle('seccion', fontName='LS', fontSize=9.5, leading=12, alignment=TA_CENTER, spaceBefore=8, spaceAfter=4)
subseccion = ParagraphStyle('subseccion', fontName='LS-I', fontSize=9.5, leading=12, alignment=TA_LEFT, spaceBefore=5, spaceAfter=2)
titulo = ParagraphStyle('titulo', fontName='LS', fontSize=20, leading=24, alignment=TA_CENTER)
autor = ParagraphStyle('autor', fontName='LS', fontSize=11, leading=14, alignment=TA_CENTER)
afiliacion = ParagraphStyle('afiliacion', fontName='LS-I', fontSize=9, leading=11, alignment=TA_CENTER)
leyenda = ParagraphStyle('leyenda', fontName='LS', fontSize=8, leading=9.6, alignment=TA_JUSTIFY)
leyenda_tabla = ParagraphStyle('leyenda_tabla', fontName='LS', fontSize=8, leading=9.6, alignment=TA_CENTER)
celda = ParagraphStyle('celda', fontName='LS', fontSize=7.6, leading=8.8, alignment=TA_LEFT)
celda_centro = ParagraphStyle('celda_centro', parent=celda, alignment=TA_CENTER)
referencia = ParagraphStyle('referencia', fontName='LS', fontSize=7.8, leading=9.2, alignment=TA_LEFT,
                            leftIndent=16, firstLineIndent=-16, spaceAfter=2)

R2 = 'R<super>2</super>'


def P(texto, estilo=cuerpo):
    return Paragraph(texto, estilo)


def S(texto):
    return P(texto, seccion)


def SS(texto):
    return P(texto, subseccion)


def figura(archivo, ancho, numero, texto):
    ruta = FIGURAS / archivo
    from PIL import Image as PILImage
    with PILImage.open(ruta) as im:
        alto = ancho * im.height / im.width
    return [Image(str(ruta), width=ancho, height=alto), Spacer(1, 3),
            P(f'Fig. {numero}. {texto}', leyenda), Spacer(1, 6)]


def tabla(numero, titulo_tabla, filas, anchos, alinear_desde=1, lineas_grupo=()):
    datos = []
    for i, fila in enumerate(filas):
        datos.append([Paragraph(f'<b>{c}</b>' if i == 0 else str(c), celda if j < alinear_desde else celda_centro)
                      for j, c in enumerate(fila)])
    t = Table(datos, colWidths=anchos, repeatRows=1)
    estilo = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
              ('LINEABOVE', (0, 0), (-1, 0), 0.8, 'black'), ('LINEBELOW', (0, 0), (-1, 0), 0.5, 'black'),
              ('LINEBELOW', (0, -1), (-1, -1), 0.8, 'black'), ('TOPPADDING', (0, 0), (-1, -1), 1.4),
              ('BOTTOMPADDING', (0, 0), (-1, -1), 1.4), ('LEFTPADDING', (0, 0), (-1, -1), 2.5),
              ('RIGHTPADDING', (0, 0), (-1, -1), 2.5)]
    for fila in lineas_grupo:
        estilo.append(('LINEABOVE', (0, fila), (-1, fila), 0.4, 'black'))
    t.setStyle(TableStyle(estilo))
    return [P(f'TABLA {numero}', leyenda_tabla), P(titulo_tabla.upper(), leyenda_tabla), Spacer(1, 3), t, Spacer(1, 8)]


def pie_pagina(canvas, doc):
    canvas.setFont('LS', 8)
    canvas.drawCentredString(ANCHO_PAG / 2, MARGEN_INF - 0.9 * cm, str(doc.page))


def plantilla(nombre, flotantes=(), siguiente='columnas'):
    """Página de dos columnas con contenido de ancho completo dibujado arriba (título, figuras o tablas)."""
    alto_flot = 0
    medidas = []
    for f in flotantes:
        _, h = f.wrap(ANCHO_TOTAL, ALTO_CUERPO)
        medidas.append(h)
        alto_flot += h
    if flotantes:
        alto_flot += 0.35 * cm
    alto_col = ALTO_CUERPO - alto_flot

    def dibujar(canvas, doc):
        y = ALTO_PAG - MARGEN_SUP
        for f, h in zip(flotantes, medidas):
            w, _ = f.wrapOn(canvas, ANCHO_TOTAL, ALTO_CUERPO)
            f.drawOn(canvas, MARGEN_X + (ANCHO_TOTAL - w) / 2, y - h)
            y -= h
        pie_pagina(canvas, doc)

    marcos = [Frame(MARGEN_X, MARGEN_INF, ANCHO_COL, alto_col, id=f'{nombre}_izq', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
              Frame(MARGEN_X + ANCHO_COL + SEPARACION, MARGEN_INF, ANCHO_COL, alto_col, id=f'{nombre}_der', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)]
    return PageTemplate(id=nombre, frames=marcos, onPage=dibujar, autoNextPageTemplate=siguiente)


def bloque_flotante(elementos):
    """Agrupa varios flowables de ancho completo en una tabla de una columna para dibujarlos juntos."""
    t = Table([[e] for e in elementos], colWidths=[ANCHO_TOTAL])
    t.setStyle(TableStyle([('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                           ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
                           ('ALIGN', (0, 0), (-1, -1), 'CENTER')]))
    return t


class Flotante(Flowable):
    """Marca invisible: pide que una de las próximas páginas lleve arriba el contenido de la plantilla indicada."""

    def __init__(self, plantilla_flotante):
        super().__init__()
        self.plantilla_flotante = plantilla_flotante

    def wrap(self, ancho, alto):
        return 0, 0

    def draw(self):
        self.canv._doctemplate.pendientes.append(self.plantilla_flotante)


class Documento(BaseDocTemplate):
    """Coloca cada contenido flotante en la página siguiente libre, uno por página, en el orden en que se citan."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pendientes = []

    def afterPage(self):
        if self.pendientes:
            self.handle_nextPageTemplate(self.pendientes.pop(0))


# ---------------------------------------------------------------- contenido de ancho completo

encabezado = bloque_flotante([
    P('Predicción del rendimiento y la calidad de la caña de azúcar en el Ingenio Providencia '
      'con información previa al corte', titulo),
    Spacer(1, 10), P('Juan José Gordillo Córdoba', autor),
    P('Algoritmos y Programación III, Universidad Icesi, Cali, Colombia', afiliacion), Spacer(1, 6)])

fig_complejidad = bloque_flotante(figura('fig1_complejidad.png', 15.5 * cm, 1,
    f'{R2} de entrenamiento (punteado) y de validación cruzada (continuo) de cada familia de ensambles en tres niveles de '
    'complejidad. Se eligió el nivel intermedio por el tope de brecha de 0,15.'))

tabla_regresion = bloque_flotante(tabla('II', 'Desempeño en regresión', [
    ['Objetivo', 'Modelo', f'{R2} entren.', f'{R2} CV', 'Desv. CV', 'Brecha', f'{R2} prueba', 'RMSE', 'MAE'],
    ['TCH', 'Media (línea base)', '0,000', '0,000', '-', '0,000', '0,000', '32,77', '25,68'],
    ['', 'Regresión lineal', '0,306', '0,302', '0,014', '0,004', '0,306', '27,30', '20,96'],
    ['', 'Random Forest', '0,596', '0,484', '0,011', '0,113', '0,508', '22,99', '17,09'],
    ['', 'XGBoost', '0,666', '0,561', '0,012', '0,105', '0,582', '21,18', '15,54'],
    ['', 'LightGBM', '0,676', '0,568', '0,012', '0,108', '0,588', '21,03', '15,28'],
    ['', 'CatBoost', '0,657', '0,559', '0,015', '0,098', '0,581', '21,22', '15,65'],
    ['', '<b>Mezcla final</b>', '0,675', '0,574', '0,013', '0,102', '<b>0,594</b>', '20,89', '15,29'],
    ['%Sac.Caña', 'Media (línea base)', '0,000', '0,000', '-', '0,000', '0,000', '1,153', '0,902'],
    ['', 'Regresión lineal', '0,312', '0,307', '0,019', '0,005', '0,313', '0,956', '0,739'],
    ['', 'Random Forest', '0,582', '0,468', '0,009', '0,114', '0,494', '0,820', '0,624'],
    ['', 'XGBoost', '0,650', '0,530', '0,010', '0,121', '0,559', '0,765', '0,584'],
    ['', 'LightGBM', '0,658', '0,547', '0,013', '0,111', '0,577', '0,750', '0,567'],
    ['', 'CatBoost', '0,648', '0,544', '0,011', '0,104', '0,570', '0,756', '0,575'],
    ['', '<b>Mezcla final</b>', '0,662', '0,552', '0,011', '0,110', '<b>0,579</b>', '0,748', '0,568'],
], [1.6 * cm, 3.0 * cm] + [1.55 * cm] * 7, alinear_desde=2, lineas_grupo=(8,)))

fig_prediccion = bloque_flotante(figura('fig2_prediccion_vs_real.png', 14.0 * cm, 2,
    'Valores reales frente a predichos por la mezcla final en las 4.116 cosechas de prueba. La línea punteada es la identidad. '
    'Los extremos se predicen hacia la media.'))

fig_importancia = bloque_flotante(figura('fig3_importancia.png', 15.5 * cm, 3,
    f'Caída del {R2} de la mezcla en prueba al permutar cada familia completa de variables.'))

fig_dependencia = bloque_flotante(figura('fig4_dependencia_parcial.png', 15.5 * cm, 4,
    'Dependencia parcial de la mezcla final, calculada sobre 1.500 cosechas de entrenamiento. Fila superior: TCH; '
    'fila inferior: %Sac.Caña.'))

fig_aprendizaje = bloque_flotante(figura('fig5_curva_aprendizaje.png', 15.5 * cm, 5,
    f'Curvas de aprendizaje de LightGBM: {R2} de entrenamiento y de validación cruzada según el número de cosechas usadas '
    'para entrenar.'))

tabla_clasificacion = bloque_flotante(tabla('V', 'Desempeño en clasificación sobre la prueba de BD_IPSA_1940 (438 lotes)', [
    ['Objetivo', 'Modelo', 'Accuracy', 'F1 macro', 'Kappa', 'Kappa cuadr.', 'F1 entren.', 'F1 CV', 'Brecha'],
    ['TCH', 'Clase mayoritaria', '0,345', '0,171', '0,000', '0,000', '-', '-', '-'],
    ['', 'Logística L1', '0,429', '0,413', '0,140', '0,194', '0,460', '0,438', '0,022'],
    ['', 'KNN (k = 11)', '0,443', '0,441', '0,163', '0,238', '0,569', '0,469', '0,100'],
    ['', 'SVM RBF', '0,454', '0,449', '0,180', '0,268', '0,604', '0,485', '0,119'],
    ['', 'Random Forest', '0,473', '0,469', '0,207', '0,307', '0,663', '0,518', '0,144'],
    ['', 'XGBoost', '0,457', '0,453', '0,183', '0,284', '0,645', '0,503', '0,142'],
    ['', '<b>Integrado</b>', '0,626', '<b>0,633</b>', '0,441', '0,624', '0,714', '0,633', '0,081'],
    ['%Sac.Caña', 'Clase mayoritaria', '0,331', '0,166', '0,000', '0,000', '-', '-', '-'],
    ['', 'Logística L1', '0,454', '0,415', '0,195', '0,339', '0,436', '0,429', '0,007'],
    ['', 'KNN (k = 31)', '0,525', '0,512', '0,294', '0,476', '0,530', '0,487', '0,043'],
    ['', 'SVM RBF', '0,546', '0,542', '0,322', '0,484', '0,614', '0,513', '0,101'],
    ['', 'Random Forest', '0,580', '0,568', '0,375', '0,525', '0,649', '0,525', '0,124'],
    ['', 'XGBoost', '0,578', '0,566', '0,371', '0,563', '0,698', '0,551', '0,147'],
    ['', '<b>Integrado</b>', '0,587', '<b>0,591</b>', '0,376', '0,552', '0,672', '0,600', '0,072'],
], [1.6 * cm, 3.0 * cm] + [1.55 * cm] * 7, alinear_desde=2, lineas_grupo=(8,)))

# ---------------------------------------------------------------- tablas y figuras de una columna

tabla_decisiones = tabla('I', f'{R2} de validación cruzada de LightGBM según la información disponible', [
    ['Información', 'TCH', '%Sac.Caña'],
    ['Variables originales', '0,483', '0,459'],
    ['+ derivadas, clima y hacienda', '0,540', '0,542'],
    ['+ historial', '0,569', '0,548'],
    ['+ peso por área', '0,568', '0,547'],
], [4.7 * cm, 1.8 * cm, 1.9 * cm])

tabla_intervalos = tabla('III', 'Intervalos conformes del 90 % por tamaño de lote', [
    ['Área neta', 'Radio TCH (t/ha)', 'Cobert. TCH', 'Radio %Sac.', 'Cobert. %Sac.'],
    ['Hasta 1 ha', '55,1', '0,929', '2,0', '0,903'],
    ['1 a 3 ha', '42,5', '0,897', '1,5', '0,915'],
    ['3 a 7 ha', '33,8', '0,912', '1,2', '0,905'],
    ['7 a 15 ha', '27,5', '0,907', '1,0', '0,901'],
    ['Más de 15 ha', '24,1', '0,906', '0,9', '0,905'],
    ['Global', '', '0,908', '', '0,905'],
], [1.9 * cm, 1.75 * cm, 1.55 * cm, 1.6 * cm, 1.6 * cm])

tabla_temporal = tabla('IV', 'Validación temporal de la regresión (20 % más reciente, 4.116 cosechas)', [
    ['Objetivo', 'Información', 'Modelo', R2, 'MAE'],
    ['TCH', 'Originales', 'Fijo', '0,302', '20,42'],
    ['', 'Originales', 'Trimestral', '0,364', '19,51'],
    ['', 'Derivadas e historial', 'Fijo', '0,521', '16,77'],
    ['', 'Derivadas e historial', 'Trimestral', '<b>0,547</b>', '16,29'],
    ['%Sac.Caña', 'Originales', 'Fijo', '0,429', '0,730'],
    ['', 'Originales', 'Trimestral', '0,467', '0,702'],
    ['', 'Derivadas e historial', 'Fijo', '<b>0,467</b>', '0,700'],
    ['', 'Derivadas e historial', 'Trimestral', '0,436', '0,729'],
], [1.65 * cm, 2.75 * cm, 1.55 * cm, 1.2 * cm, 1.25 * cm], alinear_desde=3, lineas_grupo=(5,))

tabla_clas_temporal = tabla('VI', 'Clasificación de las cosechas más recientes de BD_IPSA_1940 (518 registros)', [
    ['Objetivo', 'Modelo', 'F1 macro', 'Kappa', 'Kappa cuadr.'],
    ['TCH', 'Random Forest (solo IPSA)', '0,335', '0,029', '0,032'],
    ['', 'Integrado', '<b>0,533</b>', '0,322', '0,500'],
    ['%Sac.Caña', 'XGBoost (solo IPSA)', '0,417', '0,120', '0,300'],
    ['', 'Integrado', '<b>0,485</b>', '0,213', '0,404'],
], [1.65 * cm, 3.25 * cm, 1.2 * cm, 1.1 * cm, 1.2 * cm], alinear_desde=2, lineas_grupo=(3,))

fig_confusion = figura('fig6_matrices_confusion.png', ANCHO_COL, 6,
    'Matrices de confusión en la prueba: mejor modelo entrenado solo con BD_IPSA_1940 (izquierda) y modelo integrado '
    '(derecha).')

# ---------------------------------------------------------------- texto

historia = [
    P('<i>Resumen</i>. Este trabajo desarrolla modelos para anticipar, antes de la cosecha, las toneladas de caña por '
      'hectárea (TCH) y el porcentaje de sacarosa (%Sac.Caña) de las suertes del Ingenio Providencia, y para clasificar los '
      'lotes de la variedad CC01-1940 en desempeño bajo, medio o alto. Se usaron dos bases del ingenio, con 21.027 y 2.187 '
      'cosechas, y solo variables disponibles antes del corte. El preprocesamiento '
      'trató la lluvia registrada en cero como dato faltante, excluyó las variables que se miden después del corte y '
      'construyó un historial de cada lote sin fuga de información. Con validación cruzada de cinco pliegues y un 20 % de '
      f'prueba apartado desde el inicio, una mezcla de XGBoost, LightGBM y CatBoost alcanzó {R2} de 0,594 en TCH y 0,579 '
      'en sacarosa, frente a 0,306 y 0,313 de la regresión lineal. En clasificación, un modelo integrado que predice el '
      'valor continuo y luego asigna la clase obtuvo F1 macro de 0,633 en TCH y 0,591 en sacarosa; la mejora sobre los '
      'clasificadores convencionales es significativa en TCH, pero no en sacarosa. Los intervalos de predicción conforme '
      f'del 90 % cubrieron el 90,8 % y el 90,5 % de los lotes de prueba, y al predecir cosechas futuras el {R2} fue de '
      '0,55 en TCH y 0,47 en sacarosa.', resumen),
    P('<i>Palabras clave</i>. Caña de azúcar, aprendizaje automático, gradient boosting, fuga de información, '
      'predicción conforme, validación temporal.', resumen),

    S('I. INTRODUCCIÓN'),
    P('La agroindustria de la caña es uno de los sectores productivos más importantes del suroccidente colombiano. Según '
      'cifras de Asocaña de noviembre de 2026, hay cerca de 235.000 hectáreas sembradas en el valle geográfico del río '
      'Cauca, unos 286.000 empleos directos e indirectos y un aporte del 0,5 % al PIB nacional [1]; el gremio reúne 12 '
      'ingenios [2]. El Ingenio Providencia, ubicado en El Cerrito, cultiva más de 30.000 hectáreas y fue pionero en la '
      'producción de azúcar orgánica en Colombia [3].'),
    P('Programar el corte, el transporte y la molienda exige saber con anticipación cuánta caña producirá cada suerte y '
      'qué tan rica en sacarosa llegará a la fábrica. La primera magnitud se mide con las toneladas de caña por hectárea '
      '(TCH) y la segunda con el porcentaje de sacarosa en caña (%Sac.Caña). Ambas dependen de la edad al corte, del '
      'número de cortes de la cepa, de la variedad, del suelo, del agua recibida y de la aplicación de madurante, con '
      'relaciones no lineales e interacciones entre esos factores. Una dificultad adicional es que buena parte de las '
      'columnas de las bases del ingenio se registran después del corte, en el transporte o en el laboratorio de fábrica; '
      'usarlas como predictores produce modelos que parecen excelentes pero que no sirven para decidir antes de cosechar.'),
    P('En la literatura, Everingham et al. [4] usaron Random Forest con clima observado, índices climáticos y biomasa '
      'simulada para predecir el rendimiento regional de caña en Tully, Australia. Este trabajo se ubica en una escala '
      'distinta: la predicción se hace por lote, donde la variación local de suelo, manejo e historia productiva pesa '
      'más que el clima regional.'),
    P('El objetivo fue construir modelos de regresión para TCH y %Sac.Caña, y de clasificación en tres niveles para la '
      'variedad CC01-1940, usando solo información disponible antes del corte y con una evaluación que refleje su uso '
      'real. La sección II describe los datos y su calidad, la III la metodología, la IV los resultados, la V la '
      'discusión y las secciones VI y VII las conclusiones y el trabajo futuro.'),

    S('II. DATOS'),
    SS('A. Fuentes'),
    P('HISTORICO_SUERTES contiene 21.027 cosechas de 5.799 suertes, cortadas entre enero de 2017 y julio de 2024, con 85 '
      'columnas de manejo, clima de estación, suelo, variedad y resultados de campo y de fábrica. BD_IPSA_1940 contiene '
      '2.187 cosechas de 1.115 lotes de la variedad CC01-1940, entre julio de 2014 y enero de 2021, con 21 columnas. '
      'El 93 % de los registros de BD_IPSA_1940 (2.040) también aparece en HISTORICO_SUERTES, y en el 99,9 % de ellos el '
      'TCH coincide. Esa superposición permite enriquecer la clasificación con la base histórica, pero obliga a excluir '
      'del entrenamiento cualquier cosecha que esté en la prueba. Los datos pertenecen al ingenio y no se publican.'),
    SS('B. Calidad de los datos'),
    P('BD_IPSA_1940 no tiene nulos ni duplicados, pero cuatro de sus columnas son constantes (tipo de corte, variedad, '
      'madurada y producto) y se descartan. En HISTORICO_SUERTES los faltantes son de tres tipos. Los del madurante '
      '(46 % de los registros) indican que no se aplicó, por lo que la dosis y las semanas se imputan en cero. El clima de '
      'estación falta en el 78 % por cobertura y se deja como nulo, que los modelos de boosting tratan como información '
      'propia. Los fertilizantes faltan en más del 80 % y solo se conservan los dos más completos, vinaza y NITO_XTEND, '
      'expresados por hectárea.'),
    P('El hallazgo de calidad más importante es la lluvia. En 7.739 cosechas (36,8 %) la lluvia de todo el ciclo es '
      'cero, algo imposible en el valle del Cauca, y las estaciones cercanas midieron en promedio 1.170 mm en esos '
      'mismos lotes, frente a 1.232 mm en los demás. Por eso el cero se trata como ausencia de medición: se imputa con '
      'la mediana de los lotes medidos de la misma zona y mes, lo que afecta al 37,3 % de las cosechas finales, y se '
      'añade un indicador de lluvia medida. Además, las semanas de maduración negativas (13 casos) se llevan a cero, los '
      'TCH extremos se conservan por ser pocos y plausibles, y se eliminan 449 filas sin alguno de los dos objetivos, con '
      'lo que quedan 20.578 cosechas. Los lotes de menos de 1 ha son más ruidosos (desviación de TCH de 39,8 t/ha frente '
      'a 32,3 en el resto), así que cada cosecha se pondera por la raíz de su área.'),
    SS('C. Variables posteriores al corte'),
    P(f'Varias columnas son transformaciones del resultado: Rdto tiene r = 0,97 con la sacarosa, y TAH y TCHM tienen '
      'r = 0,87 y 0,83 con el TCH. Otras se miden en el transporte o en la fábrica, como la vejez (tiempo entre corte y '
      'molienda), la materia extraña, el brix, la pureza, la fibra y el fosfato del jugo. Aunque algunas tengan '
      'correlación baja, ninguna existe al momento de predecir y todas se excluyen, junto con la sacarosa de precosecha, '
      'que es una medición directa del objetivo. Como prueba de sensibilidad, añadir vejez, fosfato y materia extraña '
      f'subiría el {R2} de validación solo 0,005 en TCH y 0,015 en sacarosa, de modo que excluirlas cuesta poco.'),
    Flotante('regresion'),
    SS('D. Objetivos y relaciones exploratorias'),
    P('En HISTORICO_SUERTES el TCH medio es 130,0 t/ha (desviación 32,5) y la sacarosa media 12,32 % (desviación 1,15). '
      'En CC01-1940 el TCH es mayor y menos disperso (142,4 y 25,8 t/ha). Las cuatro distribuciones son casi simétricas '
      '(asimetría entre -0,26 y 0,13) y los atípicos por rango intercuartílico son menos del 2 %, por lo que no se '
      'transformaron.'),
    P('El TCH crece de unas 106 a 150 t/ha entre los 10 y los 18 meses de edad, y cae de 146 t/ha en los primeros '
      'cortes a cerca de 117 después del noveno (r = -0,24 con el número de corte). La lluvia total del ciclo no se '
      'relaciona con el TCH (r = 0,01), pero la de los primeros tres meses sí, de forma negativa (r = -0,14). La sacarosa '
      'sube con la maduración hasta unas 11 semanas, cae cuando la lluvia de los dos meses previos supera unos 50 mm y '
      'tiene una estacionalidad marcada. El pasado del lote es muy informativo: la cosecha anterior tiene r = 0,43 con '
      'el TCH siguiente y la media previa de la hacienda llega a 0,48, más que la edad (0,28). Finalmente, la lluvia del '
      'ciclo es la suma de sus cuatro tramos y tiene un factor de inflación de varianza cercano a 354.000; al retirarla, '
      'todos los predictores del modelo lineal quedan por debajo de 5.'),

    S('III. METODOLOGÍA'),
    SS('A. Construcción de variables'),
    P('Se usaron 50 predictores previos al corte (manejo, clima, suelo, variedad y ubicación, más derivadas como la '
      'fecha continua, el mes en forma cíclica, la edad de la cepa, la lluvia mensual y el riego por hectárea) y 26 '
      'variables de historial: medias y conteos de resultados pasados del lote, de la hacienda, de la variedad dentro de '
      'la hacienda y de la zona. El historial solo usa cosechas cortadas al menos 30 días antes y que pertenecen al '
      'conjunto de entrenamiento, de modo que ninguna fila ve su propio resultado ni el de la prueba.'),
    SS('B. Esquema de validación'),
    P('Antes de modelar se apartó un 20 % de prueba (4.116 cosechas) y se dejó el 80 % restante (16.462) para '
      'entrenamiento. Hiperparámetros, variables y reglas de decisión se eligieron con validación cruzada de cinco '
      'pliegues sobre el entrenamiento, y en cada pliegue el historial se reconstruyó solo con las filas de ajuste. La '
      'prueba se usó una sola vez, al final.'),
    P('Para controlar el sobreajuste, cada familia de modelos se probó en tres niveles de complejidad y solo se '
      'admitieron las configuraciones con una brecha de hasta 0,15 entre el desempeño de entrenamiento y el de '
      'validación; entre ellas se eligió la de mejor validación. La sección V-A discute el efecto de ese criterio.'),
    Flotante('prediccion'),
    SS('C. Modelos de regresión'),
    P('Como referencia se ajustó una regresión lineal por mínimos cuadrados con errores estándar robustos HC3 [5], con '
      'predictores acotados a los percentiles 0,5 y 99,5 del entrenamiento y un término cuadrático de la edad centrado '
      'en 12,6 meses. La influencia se revisó con la distancia de Cook [6], reajustando el modelo sin el 1 % de cosechas '
      'más influyentes. Los modelos no lineales fueron Random Forest [7], XGBoost [8], LightGBM [9] y CatBoost [10]. El '
      'modelo final promedia XGBoost, LightGBM y CatBoost con pesos iguales fijados de antemano; Random Forest quedó '
      'fuera por su menor validación.'),
    SS('D. Clasificación'),
    P('Las clases se definieron con los terciles del entrenamiento de BD_IPSA_1940 (partición 80/20 estratificada): '
      'para TCH, Bajo hasta 133 t/ha, Medio hasta 153 y Alto por encima; para sacarosa, cortes en 12,4 % y 13,1 %. Los '
      'terciles dan clases balanceadas; con umbrales fijos de 100 y 130 t/ha el 70 % de los lotes quedaría en Alto, y con '
      '11,5 % y 13,5 % el 76 % quedaría en sacarosa Media. El tercil Medio es angosto (20 t/ha y 0,7 puntos), menos que '
      'la desviación estándar de cada objetivo, así que muchos errores entre clases vecinas son inevitables.'),
    P('Se compararon dos enfoques. El primero entrena regresión logística con regularización L1, KNN y SVM con kernel '
      'RBF (con variables estandarizadas dentro de cada pliegue), Random Forest y XGBoost solo con BD_IPSA_1940 y 11 '
      'predictores previos al corte. El segundo, llamado modelo integrado, suma las 18.538 cosechas de HISTORICO_SUERTES '
      'que no están en BD_IPSA_1940 (6.989 de la misma variedad), con pesos de 3 para los registros de IPSA y de 1,5 para '
      'los de la misma variedad elegidos por validación cruzada; agrega suelo, zona, riego, tramos de lluvia e historial; '
      'y predice el valor continuo para luego asignar la clase con los cortes de los terciles. Esta regla aprovecha el '
      'orden Bajo, Medio, Alto que un clasificador multiclase ignora, y en validación superó a una regla basada en '
      'probabilidades ordinales (F1 de 0,633 frente a 0,604 en TCH). Las cosechas de prueba se excluyeron del '
      'entrenamiento por su clave de hacienda, suerte y período.'),
    SS('E. Métricas y análisis complementarios'),
    P(f'En regresión se reportan {R2}, RMSE y MAE; en clasificación, accuracy, F1 macro, kappa de Cohen y kappa con '
      'pesos cuadráticos, que penaliza más confundir Bajo con Alto. Los intervalos de confianza del 95 % se obtuvieron por '
      'bootstrap y los clasificadores se compararon con la prueba de McNemar [11]. Se construyeron intervalos de '
      'predicción del 90 % por predicción conforme [12], usando como radio el cuantil 90 de los errores absolutos fuera '
      'de pliegue, calculado por tramo de área. La importancia se midió permutando familias completas de variables, y '
      'la forma de los efectos con dependencia parcial [13]. Por último, una validación temporal entrenó con el 80 % más '
      'antiguo de las cosechas y predijo el 20 % más reciente (del 30 de enero de 2023 al 30 de junio de 2024), '
      'comparando un modelo fijo con uno reentrenado cada trimestre.'),

    S('IV. RESULTADOS'),
    SS('A. Aporte de cada decisión'),
    P(f'La Tabla I mide el {R2} de validación del mismo LightGBM al cambiar solo la información que recibe. Las variables '
      'derivadas, el clima y la hacienda aportan la mayor ganancia (+0,06 en TCH y +0,08 en sacarosa). El historial añade '
      '0,03 en TCH y menos de 0,01 en sacarosa, que depende más del momento del corte que del lote. El peso por área no '
      'cambia el promedio de validación; se conserva porque da más importancia a los lotes que aportan más caña.'),
    KeepTogether(tabla_decisiones),
    Flotante('efectos'),
    SS('B. Regresión'),
    P(f'La Tabla II resume los modelos. La regresión lineal explica cerca del 31 % de la varianza. Sus residuos son '
      'heterocedásticos (prueba de Breusch-Pagan con p menor que 10<super>-120</super>), lo que justifica los errores HC3, '
      'y retirar las cosechas más influyentes no cambia el signo de ningún coeficiente significativo ni el '
      f'{R2} de prueba. Con las demás variables constantes, cada mes adicional de edad aporta 6,7 t/ha cerca de los 12,6 '
      'meses, con rendimientos decrecientes; la variedad CC05-430 rinde 15,8 t/ha más que CC01-1940 y la CC85-92 19,5 '
      'menos; y cada semana de maduración resta 1,0 t/ha. En sacarosa, cada unidad de dosis de madurante suma 0,46 '
      'puntos, el corte manual 0,44 y cada 100 mm de lluvia en los dos meses previos restan cerca de 0,2.'),
    P(f'Los ensambles casi duplican la varianza explicada. La mezcla final obtiene el mejor {R2} en validación y en '
      'prueba para ambos objetivos: 0,594 en TCH (intervalo del 95 % de 0,568 a 0,618) y 0,579 en sacarosa (de 0,559 a '
      '0,599), y reduce el MAE de TCH de 21,0 a 15,3 t/ha. La prueba queda algo por encima de la validación cruzada, lo '
      'esperable porque el modelo final entrena con un 25 % más de datos. La brecha entre entrenamiento y validación es '
      'de 0,10 a 0,11. La Fig. 1 muestra cómo cambia con la complejidad, y la Fig. 2 compara valores reales y predichos.'),
    P(f'El desempeño depende del lote. Ponderado por área, el {R2} sube a 0,672 en TCH y 0,658 en sacarosa. En lotes de '
      'menos de 1 ha el R<super>2</super> de TCH es 0,372 y por encima de 7 ha ronda 0,69. Sin historial propio el '
      f'{R2} de TCH es 0,530, y con cuatro o más cosechas previas llega a 0,678. Al sumar por mes, los errores de los '
      'lotes se compensan: las toneladas mensuales se predicen con un error absoluto porcentual medio de 2,5 % y el '
      'total de la prueba con un error de +0,4 %.'),
    SS('C. Importancia y forma de los efectos'),
    P(f'La Fig. 3 muestra que el TCH depende sobre todo del historial (caída de 0,28 en el {R2} al permutarlo) y del '
      'suelo, la ubicación y el área (0,15), seguidos por la edad, el número de corte y la variedad. La sacarosa depende '
      'de la fecha de corte (0,17) y del madurante (0,16), en línea con la fisiología del cultivo: la concentración se '
      'define en la maduración. El TCH viene en buena parte dado por el lote, mientras que en la sacarosa pesan '
      'decisiones de las últimas semanas. La importancia mide cuánto usa el modelo cada familia, no su efecto causal.'),
    P('La dependencia parcial (Fig. 4) muestra que el TCH predicho sube de 117 a 145 t/ha entre los 10 y los 18 meses, '
      'mientras que la sacarosa sube hasta unos 12,5 meses, se estabiliza y baja al final: esperar más da toneladas, '
      'pero no azúcar. Casi toda la pérdida por número de corte ocurre en los primeros cuatro cortes (de 136 a 129 '
      't/ha). La sacarosa aumenta con la maduración hasta unas 11 semanas, se mantiene hasta 16 y cae después, y pasar '
      'de 50 a 200 mm de lluvia en los dos meses previos cuesta cerca de 0,3 puntos. Estas curvas suponen que las demás '
      'variables no cambian, así que son orientativas.'),
    Flotante('clasificacion'),
    SS('D. Curvas de aprendizaje y lotes nuevos'),
    P(f'En la Fig. 5, al aumentar los datos el {R2} de entrenamiento de TCH baja de 0,79 a 0,68 y el de validación sube '
      'sin pausa de 0,45 a 0,57. Las curvas convergen, no hay subajuste y más cosechas todavía mejorarían el modelo. '
      f'Cuando la validación se hace con suertes que el modelo nunca vio, el {R2} baja poco: de 0,568 a 0,524 en TCH y de '
      '0,547 a 0,537 en sacarosa, de modo que el modelo también sirve para lotes renovados o sin registros previos '
      'propios.'),
    SS('E. Intervalos de predicción'),
    P('Los intervalos conformes del 90 % cubren el 90,8 % de los lotes de prueba en TCH y el 90,5 % en sacarosa, muy '
      'cerca del valor buscado y de forma pareja en todos los tramos de área (Tabla III). En lotes de más de 15 ha el '
      'margen de TCH es de 24 t/ha hacia cada lado; en los de menos de 1 ha es de 55 t/ha, demasiado amplio para decidir '
      'sobre un lote individual.'),
    KeepTogether(tabla_intervalos),
    SS('F. Validación temporal'),
    P(f'La Tabla IV es la estimación más realista para uso operativo. En TCH, con las variables originales y un modelo '
      f'fijo, el {R2} es 0,302; con variables derivadas e historial sube a 0,521, y a 0,547 si se reentrena cada '
      'trimestre, muy cerca del 0,568 de la validación cruzada. En sacarosa el mejor valor es 0,467, por debajo del 0,547 '
      'de la validación cruzada: el nivel de sacarosa cambia de un año a otro y no se anticipa solo con estas variables, '
      'y el reentrenamiento no ayudó al modelo con historial.'),
    KeepTogether(tabla_temporal),
    SS('G. Clasificación'),
    P('Con solo BD_IPSA_1940 ningún clasificador llega a 0,56 de F1 macro en validación (Tabla V). Random Forest es el mejor en '
      'TCH y XGBoost en sacarosa, y la logística, casi sin brecha, queda subajustada porque las fronteras no son '
      'lineales. KNN eligió k = 11 para TCH y k = 31 para sacarosa, y la logística C = 10; con C menor que 0,03 el modelo '
      'elimina señal útil. Sus coeficientes coinciden con la regresión: un TCH Alto se asocia con mayor edad y menos '
      'cortes, y una sacarosa Alta con más semanas de maduración y menos lluvia.'),
    P('El modelo integrado mejora en ambos objetivos y tiene la menor brecha (0,081 y 0,072). En TCH el F1 macro pasa '
      'de 0,469 a 0,633 y el kappa de 0,21 a 0,44; la diferencia es clara, con intervalo de 0,11 a 0,22 y prueba de '
      'McNemar con p = 7,3 x 10<super>-8</super>. En sacarosa pasa de 0,566 a 0,591, pero la diferencia no es '
      'estadísticamente significativa (intervalo de -0,02 a 0,08 y p = 0,80). La Fig. 6 muestra que las confusiones '
      'entre Bajo y Alto bajan de 14,6 % a 2,3 % en TCH y de 6,6 % a 3,9 % en sacarosa; casi todos los errores restantes '
      'son entre clases vecinas. El modelo tiende a predecir Medio cuando duda, por lo que su recall de sacarosa Baja es '
      'de 0,50. La confianza del modelo es útil: en la mitad de los lotes con mayor confianza la accuracy es 0,78 en TCH '
      'y 0,69 en sacarosa, frente a 0,50 y 0,54 en la otra mitad.'),
    KeepTogether(fig_confusion),
    SS('H. Clasificación de cosechas futuras'),
    P('Al entrenar solo con cosechas anteriores y clasificar el 20 % más reciente de BD_IPSA_1940 (Tabla VI), Random '
      'Forest con solo IPSA queda cerca del azar en TCH (kappa de 0,03), mientras que el modelo integrado mantiene un F1 '
      'de 0,533 y un kappa cuadrático de 0,50. En sacarosa el integrado también supera al de solo IPSA (0,485 frente a '
      '0,417), aunque el nivel es modesto. La mezcla de clases cambió en el período reciente: solo el 20 % de los lotes '
      'supera el umbral de TCH Alto, de modo que los terciles deben actualizarse periódicamente.'),
    KeepTogether(tabla_clas_temporal),

    S('V. DISCUSIÓN'),
    SS('A. Complejidad, brecha y desempeño'),
    P('El tope de brecha de 0,15 fue un criterio fijado de antemano, no derivado de los datos, y la Fig. 1 muestra su '
      'costo. Las configuraciones complejas memorizan más (XGBoost llega a 0,987 en entrenamiento), pero también '
      'obtienen mejor validación que las intermedias elegidas: entre 0,016 y 0,021 más en TCH para los tres modelos de '
      'boosting, 0,018 y 0,019 más en sacarosa para LightGBM y CatBoost, y 0,005 más para XGBoost en sacarosa.'),
    P('La brecha es un diagnóstico, no el objetivo. Lo que estima el desempeño con datos nuevos es la validación, así '
      'que un modelo con mayor brecha y mejor validación generaliza mejor aunque memorice más. La desviación entre '
      'pliegues es cercana a 0,012, de modo que el error estándar de la media de cinco pliegues es de unos 0,005 y una '
      'ventaja de 0,02 supera tres errores estándar. Con la regla de un error estándar [14], que elige el modelo más '
      'simple cuya validación queda a menos de un error estándar de la mejor, se habrían escogido las configuraciones '
      'complejas en casi todos los casos. El tope fue, por tanto, conservador y probablemente costó algo de desempeño.'),
    P('La brecha sí debe pesar cuando la validación puede ser optimista. La partición aleatoria mezcla épocas, y un '
      'modelo que memoriza puede aprovechar la identidad del lote. Antes de adoptar las configuraciones complejas '
      'conviene confirmar que su ventaja se mantiene en la validación temporal, que en este trabajo solo se corrió con '
      'las configuraciones intermedias.'),
    SS('B. Uso en el ingenio'),
    P('Los resultados sugieren cosechar entre 10 y 16 semanas después del madurante y, cuando se pueda elegir, tras '
      'periodos poco lluviosos. La predicción de TCH sirve para programar corte, transporte y molienda, con '
      'reentrenamiento trimestral; es más confiable en conjunto que lote a lote, como muestran el error mensual de 2,5 % '
      'y los intervalos amplios de los lotes pequeños. En sacarosa, el modelo ayuda a ordenar lotes por prioridad, y los '
      'casos de baja confianza deben revisarse en campo.'),
    SS('C. Limitaciones y consideraciones éticas'),
    P('La clasificación solo es válida para CC01-1940, mecanizada en verde y con madurante. La fecha de corte y las '
      'semanas de maduración se conocen al programar la cosecha, así que si el corte se mueve hay que recalcular. La '
      'lluvia de más de un tercio de los lotes es imputada, y los datos son observacionales: los modelos no dicen qué '
      'pasaría al cambiar una práctica. El error es mayor en los lotes pequeños, que podrían quedar mal valorados si la '
      'predicción se usara para fijar pagos o prioridades; por eso el modelo debe apoyar la decisión y no reemplazarla.'),

    S('VI. CONCLUSIONES'),
    P(f'Con información disponible antes del corte, una mezcla de XGBoost, LightGBM y CatBoost explica cerca del 59 % de '
      'la variación del TCH y el 58 % de la de sacarosa en las cosechas de prueba del Ingenio Providencia, casi el doble '
      'que la regresión lineal. La mayor ganancia vino de los datos y no del algoritmo: reconocer la lluvia en cero como '
      'faltante, usar el número de corte, construir el historial sin fuga de información y unir las dos bases.'),
    P('En clasificación, predecir el valor continuo y asignar la clase después mejora con claridad la de TCH (F1 de '
      '0,633) y reduce los errores graves entre Bajo y Alto; en sacarosa la mejora no es concluyente. Al predecir '
      f'cosechas futuras se debe esperar menos, con {R2} cercano a 0,55 en TCH y 0,47 en sacarosa. Por último, el tope de '
      'brecha usado para elegir la complejidad resultó conservador: la validación favorecía modelos algo más complejos.'),

    S('VII. TRABAJO FUTURO'),
    P('Las líneas más prometedoras son incorporar índices de vegetación satelitales como el NDVI durante el ciclo, '
      'contar con pluviómetros o lluvia satelital en los lotes sin medición, completar el registro de fertilización y '
      'elegir la complejidad con la regla de un error estándar, verificada en la validación temporal. Para la operación, '
      'un tablero que registre cada cosecha, compare el error mensual y la cobertura de los intervalos con lo esperado y '
      'avise cuándo reentrenar convertiría este análisis en una herramienta de uso continuo.'),

    S('REFERENCIAS'),
] + [P(r, referencia) for r in [
    '[1] La República, "La agroindustria de la caña de azúcar pesa 1,9 % en el PIB del agro del país," 4 nov. 2026. '
    '[En línea]. Disponible: https://www.larepublica.co/economia/la-agroindustria-de-la-cana-de-azucar-pesa-1-9-en-el-pib-del-agro-del-pais-4517042',
    '[2] Agronegocios, "El sector de la caña genera 286.000 empleos entre directos e indirectos en Colombia." [En línea]. '
    'Disponible: https://www.agronegocios.co/agricultura/el-sector-de-la-cana-genera-286-000-empleos-entre-directos-e-indirectos-en-colombia-4068870',
    '[3] El Tiempo, "Ingenio Providencia, empresa del sector azucarero en Valle del Cauca, expone su modelo agroindustrial '
    'sostenible y educativo." [En línea]. Disponible: https://www.eltiempo.com/economia/sectores/ingenio-providencia-empresa-del-sector-azucarero-en-valle-del-cauca-expone-su-modelo-agroindustrial-sostenible-y-educativo-3472694',
    '[4] Y. Everingham, J. Sexton, D. Skocaj y G. Inman-Bamber, "Accurate prediction of sugarcane yield using a random '
    'forest algorithm," <i>Agron. Sustain. Dev.</i>, vol. 36, art. 27, 2016, doi: 10.1007/s13593-016-0364-z.',
    '[5] J. G. MacKinnon y H. White, "Some heteroskedasticity-consistent covariance matrix estimators with improved '
    'finite sample properties," <i>J. Econometrics</i>, vol. 29, no. 3, pp. 305-325, 1985.',
    '[6] R. D. Cook, "Detection of influential observation in linear regression," <i>Technometrics</i>, vol. 19, no. 1, '
    'pp. 15-18, 1977.',
    '[7] L. Breiman, "Random forests," <i>Mach. Learn.</i>, vol. 45, no. 1, pp. 5-32, 2001.',
    '[8] T. Chen y C. Guestrin, "XGBoost: A scalable tree boosting system," en <i>Proc. 22nd ACM SIGKDD Int. Conf. '
    'Knowl. Discov. Data Min.</i>, 2016, pp. 785-794.',
    '[9] G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," en <i>Adv. Neural Inf. Process. '
    'Syst.</i>, vol. 30, 2017, pp. 3146-3154.',
    '[10] L. Prokhorenkova, G. Gusev, A. Vorobev, A. V. Dorogush y A. Gulin, "CatBoost: Unbiased boosting with '
    'categorical features," en <i>Adv. Neural Inf. Process. Syst.</i>, vol. 31, 2018.',
    '[11] Q. McNemar, "Note on the sampling error of the difference between correlated proportions or percentages," '
    '<i>Psychometrika</i>, vol. 12, no. 2, pp. 153-157, 1947.',
    '[12] J. Lei, M. G\'Sell, A. Rinaldo, R. J. Tibshirani y L. Wasserman, "Distribution-free predictive inference for '
    'regression," <i>J. Amer. Statist. Assoc.</i>, vol. 113, no. 523, pp. 1094-1111, 2018.',
    '[13] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," <i>Ann. Statist.</i>, vol. 29, '
    'no. 5, pp. 1189-1232, 2001.',
    '[14] T. Hastie, R. Tibshirani y J. Friedman, <i>The Elements of Statistical Learning</i>, 2.a ed. Nueva York, NY, '
    'EE. UU.: Springer, 2009.',
]]

plantillas = [
    plantilla('portada', [encabezado]),
    plantilla('columnas'),
    plantilla('regresion', [tabla_regresion, Spacer(1, 4), fig_complejidad]),
    plantilla('prediccion', [fig_prediccion, fig_importancia]),
    plantilla('efectos', [fig_dependencia, Spacer(1, 2), fig_aprendizaje]),
    plantilla('clasificacion', [tabla_clasificacion]),
]

doc = Documento(str(SALIDA), pagesize=A4, pageTemplates=plantillas,
                      title='Predicción del rendimiento y la calidad de la caña de azúcar en el Ingenio Providencia',
                      author='Juan José Gordillo Córdoba', subject='Laboratorio 1, Algoritmos y Programación III, Universidad Icesi')
doc.build(historia)
print(f'Informe generado: {SALIDA}')
