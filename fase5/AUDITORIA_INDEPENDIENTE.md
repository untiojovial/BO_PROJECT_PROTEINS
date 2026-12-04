# Fase 5 · Recibo de auditoría independiente

**Dictamen del 4 de diciembre de 2026. Se reproducen las cifras de desarrollo. Se mantiene el veto a la evaluación confirmatoria y al envío basado en dos cohortes.** La revisión terminó a las 15:59:30 UTC, según el reloj de sesión. El auditor no participó en la implementación evaluada. En esta revisión abrió cero etiquetas candidatas. Para HEK utilizó el índice ciego y las salidas de viabilidad. El original y los documentos de ensayos candidatos quedaron fuera del acceso.

## Procedencia, integridad y alcance

El historial local coloca primero el sello v1 (`a059417`, 15:51:10 UTC), después el diseño de desarrollo v2 (`368e7c2`, 15:54:28 UTC) y finalmente su implementación, resultados y dictamen (`21182fa950de833498784449b663687dfd85b12e`, 15:57:01 UTC). El commit intermedio añadió únicamente el diseño. Los tres commits carecen de firma y el primer commit ya incluye los resultados de fase 2. La secuencia Git documenta el orden local registrado. La fecha externa de los análisis y la exposición previa de terceros quedan sin acreditar. [Custodia documentada](../fase3/ACCESOS.md)

Recalculé la raíz `97436cd500f5802d74850c236f5bda71f3d8bbc745a6111047000a94d62036f4` y las 23 entradas del manifiesto. Regeneré la partición HEK y la viabilidad desde el índice. Ambas salidas coincidieron byte por byte. Una descarga limpia de los cuatro CSV de desarrollo pasó sus verificaciones SHA-256. Con Python 3.12.14 reproduje el verificador de fase 2, el piloto y la comparación v2 en un directorio temporal. La comparación binaria de ambos CSV por panel y de ambos JSON agregados dio coincidencia exacta. La fase 2 contiene 1.864 filas de política y panel. El desarrollo v2 contiene 522 combinaciones de posición y tamaño. [Fuentes y huellas de entrada](../fase2/datos.py) · [Manifiesto v1](../fase3/SHA256SUMS)

| Archivo regenerado | SHA-256 |
|---|---|
| Fase 2 · paneles.csv | `3ef1ea81c59868f499fbb005b951d893f531467a59908c818dbe01fe50f6741e` |
| Fase 2 · resultados.json | `3140ab398b59ba5acf9de19e139b552de8ec5f0c95118cb6351c9823ceffcf9e` |
| Desarrollo v2 · paneles.csv | `05b3d5f6399985208bfbac40041532319d9537e57efc90f139cfab39c67785be` |
| Desarrollo v2 · resultados.json | `17d7690e1b56d91f61f4337168c6af29ae5fad1421ddec2300b109c7f53bc2b0` |

## Contraste de los dictámenes

En fase 2, la agregación independiente de los costes de selección por estudio dio 5,307 consultas por incertidumbre, 5,356 con la política local y 5,402 con la aleatoria. La selección usó únicamente las posiciones designadas. Recalculé desde los registros por panel los costes, los pases y rechazos a cuatro consultas y ambos intervalos de ahorro, con 4.000 remuestras pareadas por estudio. En comprobación hubo 104 pases de 128 posiciones en CYP2C9 y 65 de 107 en PTEN. Los ahorros fueron −0,89 % (IC descriptivo del 95 % de −3,02 % a +1,30 %) y −3,14 % (de −5,51 % a −0,86 %). Se reprodujeron las fracciones esperadas de la política aleatoria del cuadro a cuatro consultas. [Dictamen de fase 2](../fase2/DICTAMEN.md)

En v2 reconstruí por separado desde las fuentes los grupos de ajuste, los identificadores de comprobación y los estratos adicionales. Los grupos internos son disjuntos por posición. Los paneles de tres y seis de comprobación están anidados y las mismas posiciones ya se habían usado en el desarrollo anterior. La etiqueta binaria usa la mediana de ajuste por estudio. La comparación de ambos tamaños en v2 utiliza la misma llamada binaria. En el primer panel de comprobación de cada estudio, la enumeración independiente reprodujo la referencia y el coste por incertidumbre en ambos tamaños. Recalculé los costes, las coberturas, el ahorro y su límite unilateral por remuestreo para los seis grupos publicados. [Diseño de v2](../fase4/desarrollo_v2/DISENO.md) · [Dictamen de fase 4](../fase4/DICTAMEN.md)

| Estudio · tres variantes | Pases por posición | Consultas medias guiada / incertidumbre | Paneles resueltos a dos consultas | Ahorro guiado | Límite inferior unilateral del 95 % |
|---|---:|---:|---:|---:|---:|
| CYP2C9 | 114/128 | 2,617 / 2,547 | 49 / 58 de 128 | −2,76 % | −5,00 % |
| PTEN | 98/107 | 2,570 / 2,579 | 46 / 45 de 107 | +0,36 % | −2,18 % |

Las dos políticas decidieron todos los paneles con tres consultas disponibles. Hubo cero falsos pases frente al oráculo, con límites superiores binomiales condicionales de 2,59 % y 3,01 %. Los límites inferiores de ahorro quedaron por debajo del objetivo del 16,67 %. Reducir el tamaño cambió la decisión en 10 de 128 posiciones de CYP2C9 y en 9 de 107 de PTEN. El ahorro guiado con seis variantes fue −1,89 % y 0,00 %. En los estratos adicionales de 37 y 15 posiciones, el ahorro fue −5,32 % y +2,50 %, con límites inferiores de −9,57 % y 0,00 %. Las coincidencias numéricas se refieren a consultas unitarias simuladas y al oráculo matemático.

## Controles, anomalía interpretativa y veto

El verificador reprodujo 6.186 cajas y márgenes, 42.591 comprobaciones de completaciones, 20.631 decisiones y 4.490 consultas verificadas. Los controles v1 pasaron para los 192 paneles sintéticos. Se verificaron también predicciones y llamadas ausentes, el límite de tres pases y la transición entre 58 y 59 pases independientes sin error. [Controles congelados](../fase3/controles.py)

Como prueba adversaria adicional, dos predictores idénticos con valores `[0, 0, 0, 100, 100, 100]` y seis llamadas cero dan un rechazo. El emparejamiento libre cruza tres pérdidas altas con tres bajas, aunque en cada variante la diferencia real entre los dos errores es cero. Con tres predicciones idénticas entre brazos `[0, 50, 100]` también hay rechazo por dos pares cruzados. Esto concuerda con el criterio registrado. El placebo registrado con predicciones constantes a 50 solo comprueba ese caso particular. Presentar un rechazo como evidencia de daño en la misma variante introduciría una interpretación errónea. La caja que permite variar las pérdidas de los dos brazos por separado también puede exigir compras adicionales respecto de la restricción física de un desenlace compartido.

La partición v1 aporta tres paneles HEK y un límite ideal del 63,16 %. El ejercicio v2 de metadatos aporta un techo de 81 posiciones (243 registros). El límite ideal del 3,63 % exige 81 pases correctos e independientes. Para quedar por debajo del 5 % hacen falta al menos 59 pases sin error, equivalentes al 72,84 % de esas posiciones. Ni un solo falso pase con 81 pases permitiría superar la puerta. La independencia entre posiciones de un único ensayo sigue sin validar. Faltan una segunda cohorte compatible y las predicciones previas válidas para las llamadas de ensayo. No se pudo comprobar el solapamiento entre dos cohortes confirmatorias porque falta el segundo padrón. El ahorro, la cobertura y los errores confirmatorios siguen sin estimar. Una eventual apertura requeriría las condiciones y el nuevo sello previstos en el prerregistro. [Reglas de apertura](../fase3/PRERREGISTRO.md)

## Adenda · Sensibilidad al emparejamiento observada en desarrollo

Después de conocer los resultados principales, reconstruí las predicciones y las pérdidas desde los cuatro CSV de desarrollo, volví a formar cada posición de comprobación y enumeré los emparejamientos sin usar el programa de fase 5. Comparé los pares originales, el peor caso al permitir como máximo un intercambio y el peor caso entre todas las permutaciones. Los recuentos coincidieron con el análisis exploratorio. [Resultados contrastados](resultados.json)

| Grupo de comprobación | Posiciones | Pases con pares originales / un intercambio / emparejamiento libre | Cambios de pase a rechazo entre original y libre | Rechazos con A frente a A, original / libre |
|---|---:|---:|---:|---:|
| CYP2C9 · 3 variantes | 128 | 116 / 114 / 114 | 2 | 0 / 0 |
| CYP2C9 · 6 variantes | 128 | 122 / 119 / 118 | 4 | 0 / 0 |
| PTEN · 3 variantes | 107 | 105 / 98 / 98 | 7 | 0 / 0 |
| PTEN · 6 variantes | 107 | 106 / 100 / 97 | 9 | 0 / 5 |

Los cinco rechazos en PTEN con seis variantes se reprodujeron usando la misma predicción local real en ambos brazos. Cada posición tenía diferencias de pérdida iguales a cero en los pares observados. El rechazo surgió al cruzar variantes con pérdidas distintas. Las posiciones se repiten entre tamaños de panel y este contraste se definió *post hoc*. El hallazgo aclara el alcance del oráculo. Se mantiene el veto confirmatorio.
