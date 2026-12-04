# Qué aporta observar un desenlace compartido

**Adenda exploratoria al dictamen de fase 6 · 4 de diciembre de 2026.** La reproducción sobre el commit `b034057` confirma las cifras principales del adjunto. El soporte binario conjunto permite decidir más paneles con menos consultas. La política que prioriza la resolución inmediata ahorra un 12,26 % en CYP2C9 y un 6,96 % en PTEN frente al orden de consulta por amplitud, cuando ambos usan el mismo certificado exacto. Los dos estudios son retrospectivos y se reutilizaron para formular esta alternativa. [Diseño de desarrollo](../fase4/desarrollo_v2/DISENO.md) · [Dictamen original](DICTAMEN.md)

## Reproducción del diseño anterior

La unidad es la posición. Se recuperaron las predicciones y la llamada binaria con el ajuste original, se comprobó la huella de las cuatro fuentes y se contrastaron referencia y costes de cada panel con el CSV de fase 4. En cada posición se enumeraron los subconjuntos de consultas y se tomó el menor que permitía decidir con las etiquetas realizadas. Ese mínimo usa conocimiento retrospectivo del panel y acota el ahorro que podría alcanzar cualquier orden bajo la regla de parada original.

| Estudio | Variantes por posición | Posiciones | Guiada | Amplitud | Mínimo retrospectivo | Máximo ahorro frente a amplitud |
|---|---:|---:|---:|---:|---:|---:|
| CYP2C9 | 3 | 128 | 335 | 326 | 311 | 4,60 % |
| PTEN | 3 | 107 | 275 | 276 | 254 | 7,97 % |
| CYP2C9 | 6 | 128 | 647 | 635 | 599 | 5,67 % |
| PTEN | 6 | 107 | 554 | 554 | 491 | 11,37 % |

Estos techos corresponden a las posiciones y costes del control observados. Hay además una propiedad general de la caja original para esta pérdida y este margen. Cada fila pendiente conserva una pérdida inferior de A de 0 y una pérdida superior de B de al menos 50. Por tanto, con más de $h$ filas pendientes todavía se pueden construir $h+1$ parejas dañinas para el margen de 15. Para tres filas y $h=1$, observar una sola fila tampoco permite rechazar, pues como máximo una pérdida inferior de B puede exceder 0. Toda decisión cuesta al menos dos consultas.

Al empezar, el corte $-15$ ofrece un certificado favorable de tamaño $n-h$. La cota anterior impide encontrar uno menor. El bucle sí evalúa los cortes posteriores y conserva el primero en caso de empate. En consecuencia, escoge el índice 0. En CYP2C9 y PTEN lo hizo en las 128 y 107 posiciones respectivamente. En la segunda consulta escogió el primer índice libre en 110 y 88 posiciones. Igualó el coste del orden fijo en 115 y 96. La amplitud original, por su parte, ordena por $100+|p_A-50|+|p_B-50|$ y da prioridad a pares de predicciones alejados del 50 %. [Regla de compra](../fase2/certificado.py) · [Comparador y oráculo](../fase4/desarrollo_v2/paneles.py)

## Mismo panel, tres representaciones de las pérdidas

Para cada fila con predicciones $p_A,p_B$ en escala 0–100, observar $y$ revela las dos pérdidas. Antes de observarlo, sus únicos valores conjuntos posibles son $(p_A,p_B)$ y $(100-p_A,100-p_B)$. Para cada una de las ocho asignaciones posibles en un panel de tres se calculó la referencia original, que toma la peor permutación entre filas. El certificado conjunto decide cuando todas las asignaciones compatibles con lo ya observado dan el mismo veredicto. Conocer el vínculo dentro de una fila y permitir permutaciones entre filas son dos supuestos distintos. La interpretación biológica de esos cruces sigue dependiendo de la pregunta.

| Representación y orden de consulta | CYP2C9 | PTEN |
|---|---:|---:|
| Caja original, orden por amplitud | 326 | 276 |
| Caja con márgenes binarios ajustados, mismo orden | 223 | 147 |
| Soporte conjunto, mismo orden | 212 | 115 |
| Soporte conjunto, prioridad por resolución inmediata | 186 | 107 |

Al pasar de la primera a la segunda fila, cada pérdida pasa a estar entre $\min(p,100-p)$ y $\max(p,100-p)$. En la tercera fila se conservan ambos márgenes y se exige que las dos pérdidas procedan del mismo $y$. Con el orden de consulta fijo, este último vínculo ahorró por sí solo **11 consultas en CYP2C9 y 32 en PTEN**. Con márgenes ajustados se decidían de inicio 16 y 24 posiciones. Con soporte conjunto se decidieron **19 de 128** y **41 de 107**. Todas las decisiones finales coincidieron con el oráculo de permutaciones del panel completo.

En la última fila, para cada compra posible se ensayan los desenlaces 0 y 1 con el mismo certificado. Se prioriza la consulta que resuelve con ambos desenlaces y luego la de mayor probabilidad estimada de resolver en ese paso. Para ponderar los desenlaces se usa la media de las dos predicciones. Se replica la preferencia del adjunto por una rama resolutiva en los empates de probabilidad y luego por el primer índice libre. Esta es una regla de un paso. Su optimalidad secuencial y la calibración de esos pesos quedan abiertas.

## Qué comparación supera el umbral

Todas las filas siguientes usan el soporte conjunto en ambos métodos. El ahorro es $1-C_{guiada}/C_{control}$. Se reutilizaron las 4.000 remuestras pareadas por estudio y la semilla del análisis original. Los límites son descriptivos porque esta comprobación se diseñó después de conocer los resultados. [Análisis de fase 3](../fase3/analisis.py)

| Orden del control | Coste CYP2C9 | Ahorro | Límite inferior 95 % | Coste PTEN | Ahorro | Límite inferior 95 % |
|---|---:|---:|---:|---:|---:|---:|
| Mayor amplitud, orden original | 212 | 12,26 % | 8,17 % | 115 | 6,96 % | 0,00 % |
| Menor suma de distancias al 50 % | 230 | 19,13 % | 14,29 % | 142 | 24,65 % | 17,27 % |
| Mayor suma de entropías de Shannon de los dos pronósticos | 231 | 19,48 % | 14,60 % | 143 | 25,17 % | 18,25 % |

El adjunto denomina «entropía» a la segunda fila. La tercera calcula $H(p_A/100)+H(p_B/100)$ con la entropía binaria de Shannon. Aunque la distancia al 50 % ordena igual que la entropía para un solo pronóstico, sumar dos puntuaciones puede cambiar el orden. En CYP2C9, los tres límites quedan por debajo de un sexto. El criterio original exigía superarlo en cada estudio. [Criterio preregistrado](../fase3/PRERREGISTRO.md)

## Proposición sobre el coste de certificar con consultas conjuntas

Sea $S$ el conjunto de filas observadas y $F$ la decisión de panel completo. Una decisión robusta de pase o rechazo exige que $F$ sea constante en el conjunto de completaciones compatibles. El soporte conjunto está incluido en el producto de sus márgenes. Si $F$ es constante en el producto, también lo es en el soporte conjunto, con el mismo valor. Así, para cada realización y orden de consulta fijado, el certificado conjunto se detiene a más tardar cuando lo hace el rectangular. La afirmación admite cualquier $F$ y cualquier soporte contenido en la caja, incluidas curvas paramétricas. El algoritmo exhaustivo de esta auditoría usa desenlaces binarios y paneles pequeños.

**La diferencia puede crecer incluso con márgenes idénticos y con la tolerancia original.** Para cualquier entero $h\ge1$, tómense $n=3h$ filas y el margen estricto de 15. En $2h+1$ filas se fijan las predicciones $p_A=40$ y $p_B=39$. Las $h-1$ filas restantes tienen ambas predicciones iguales a 50. El desenlace es binario, el coste por fila es uno y el daño se maximiza sobre todas las permutaciones.

**Demostración.** En las filas activas, los dos pares físicamente posibles son $(40,39)$ y $(60,61)$. La única pareja dañina entre pérdidas es un B de 61 contra un A de 40. Las filas con pérdida 50 nunca forman parejas dañinas. Si $k$ filas activas tienen el segundo desenlace, el máximo de parejas dañinas es $\min(k,2h+1-k)\le h$. Por tanto, el soporte conjunto certifica el pase antes de consultar ninguna fila.

Considérese ahora la realización en la que todas las filas activas tienen el primer desenlace. Consérvense los márgenes exactos de cada brazo y permítase elegirlos independientemente. Si todavía hay más de $h$ filas activas sin abrir, es compatible con los márgenes asignar a cada una el par $(40,61)$. Esto permite más de $h$ parejas dañinas. También sigue siendo posible la realización verdadera, que pasa. El certificado rectangular debe abstenerse. Tras consultar $h+1$ filas activas quedan $h$ posibles pérdidas B de 61 y ya se puede certificar el pase. El mínimo de consultas en esa realización es exactamente **$h+1$ frente a cero**, incluso si se representan los márgenes como conjuntos de dos puntos. La diferencia procede de perder la dependencia dentro de la fila. La inclusión de soportes por sí sola no cuantifica la diferencia entre dos políticas que también cambian el orden de compra.

**Alcance editorial.** La fase 2 ya documentaba que una caja admitía combinaciones imposibles. La familia anterior cuantifica la diferencia respecto del certificado rectangular para la decisión de PRISM-FOLD y aporta un resultado que investigar por la vía teórica. Quedan por establecer su prioridad frente a la literatura y la utilidad fuera del desarrollo. La conclusión aplicada de fase 6 se limita a su política, su caja y su control originales. La reserva HEK sigue cerrada. [Antecedente registrado en fase 2](../fase2/DICTAMEN.md) · [Condiciones editoriales](DICTAMEN.md)

## Reproducción

Desde la raíz del proyecto, el siguiente comando reconstruye las cifras de ambas tablas a partir de las fuentes de desarrollo y compara los 470 paneles de tres y seis variantes con los costes y decisiones publicados. Los 470 paneles corresponden a 235 posiciones y dos tamaños anidados. El programa comprueba además la inclusión de decisiones para los 27 estados de observación de cada panel de tres. [Código](auditar_soporte.py)

```bash
python -B -m fase6.auditar_soporte --datos /tmp/prism-fold-dev-inputs
```
