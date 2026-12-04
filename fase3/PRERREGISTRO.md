# PRISM-FOLD · Prerregistro local v1

**Decisión previa a la apertura, 4 de diciembre de 2026. La fase 4 queda cerrada en esta versión.** La partición ciega HEK da un máximo de tres paneles por posición. Incluso con tres pases correctos e independientes, el límite superior unilateral del 95 % para la tasa de falsos pases alcanza el 63,16 %. La segunda cohorte y las predicciones iniciales para HEK siguen sin verificarse. Este documento fija el diseño y su regla de parada. [Partición HEK](particion_hek.tsv) · [Cálculo reproducible de viabilidad](viabilidad.json)

## Pregunta y referencia

¿Permite la política guiada por certificado alcanzar una decisión sobre el rendimiento relativo de dos predictores con menos consultas que la política de mayor incertidumbre, a igual cobertura y riesgo metodológico acotado? La unidad de coste es la revelación de la decisión publicada para una variante en un ensayo retrospectivo. El criterio cuenta consultas. Estimar ahorro monetario o experimental exigiría datos de precios.

La llamada publicada por variante se codificaría como 1 (respuesta favorable del ensayo), 0 (desfavorable) o indeterminada. Se respeta la regla original de cada ensayo, incluidos la significación, la censura y los controles de calidad que definen su llamada. En HEK se utilizaría su decisión publicada. Una cifra por debajo del límite de detección no se convierte en cero. [Definición de la referencia HEK](../fase1/DICTAMEN.md)

**Correspondencia fijada para esta versión.** Antes de cualquier consulta, A (local) y B (auxiliar) tendrían que entregar, por variante, una probabilidad de esa misma llamada expresada en puntos porcentuales enteros entre 0 y 100. La conversión a enteros usa el entero más cercano, con empate al par. Deben documentarse su origen, calibración externa, cobertura, fecha y exposición a los datos. El valor observado y la significación del ensayo forman parte del desenlace. Faltan dos series de predicciones que satisfagan estas condiciones. En el piloto la variable era actividad continua transformada a percentiles. La pérdida para la llamada binaria que aquí se especifica es una decisión prospectiva para la auditoría metodológica; su aplicabilidad biológica queda pendiente.

Para un desenlace binario y una predicción p, la pérdida es |100y − p|. Antes de comprar el registro, la caja para esa pérdida es [0, max(p, 100 − p)]. La misma consulta revela las dos pérdidas. El oráculo de referencia del panel enumera sus 720 emparejamientos y cuenta el máximo número de pares cuyo exceso de pérdida B − A supera estrictamente 15 puntos. Una referencia de pase exige como máximo dos pares. Una decisión favorable del método que contradiga ese oráculo constituye un falso pase. Se evalúa una comparación de predictores sobre un ensayo. La decisión terapéutica de un paciente es otro desenlace. [Implementación del panel](panel.py) · [Certificado verificado](../fase2/certificado.py)

## Población y partición cerrada

Se conserva un panel de seis sustituciones simples por posición y ensayo. El inventario previo tiene 600 filas. Hay 18 asignadas a reserva candidata en las posiciones 1, 172 y 266, 544 en posiciones con menos de seis registros y 38 con identidad simple sin resolver. El índice contiene huellas de identificadores. Todas las filas conservan su asignación, incluidas las excluidas. HEK aporta cero filas de entrenamiento. CYP2C9 y PTEN quedan dedicadas a desarrollo. Sus particiones por posición, código, resultados y comprobación están incluidos en el sello. [Índice de origen](../fase1/indice_hek.tsv) · [Desarrollo previo conocido al sellar](../fase2/DICTAMEN.md)

Para ordenar los registros de una posición se ordena de menor a mayor el SHA-256 de la cadena UTF-8 `PRISM-FOLD-F3-v1|panel|<cohorte>|<posición>|<huella_proteica>`. Se toman los seis primeros, conservando el orden para desempates. El identificador de cohorte actual es `HEK`. La segunda cohorte carece de padrón verificable. Ninguna fila se ha asignado a ella. Una tabla adicional requeriría justificar antes de la apertura la equivalencia del desenlace, normalizar identidades y cuantificar variantes, posiciones, muestras y etiquetas reutilizadas. Dos tablas del mismo estudio no acreditan replicación independiente. [Generador de la partición](particion.py)

## Políticas, presupuesto y reglas de análisis

1. **Comparación primaria.** Se contrasta el certificado con el comparador elegido en desarrollo, mayor suma de amplitudes de los intervalos A y B. Ambas políticas reciben los mismos registros ordenados, información inicial, precio unitario, presupuesto máximo de seis y regla de parada. El certificado usa los cortes de fase 2 y su desempate determinista. Se registra también la decisión alcanzada con cuatro consultas como análisis secundario descriptivo.
2. **Datos indeterminados.** Si falta alguna predicción inicial del panel, ambas políticas se abstienen y el panel sigue en el denominador. Si la consulta devuelve una llamada indeterminada, esa política se abstiene y la consulta tiene coste uno. Un panel con alguna referencia individual indeterminada queda sin referencia completa evaluable. Se registran por separado pases, rechazos, abstenciones, pases sin referencia y ambos tipos de error observables. Se incluyen todos los costes incurridos en los paneles asignados.
3. **Criterios operativos v1.** En cada cohorte, las dos políticas deben decidir el 100 % de los paneles elegibles a presupuesto completo y todos deben tener referencia evaluable. El límite superior unilateral del 95 % de falsos pases debe ser inferior al 5 % en cada política. El límite inferior unilateral del 95 % de ahorro relativo de la guiada debe superar 1/6. Se fijó esa mejora mínima como una consulta ahorrada por cada seis compras del comparador en promedio agregado. La cobertura completa impide ganar por abstención. El riesgo del 5 % es un objetivo de precisión de investigación, elegido después del piloto y antes de abrir etiquetas candidatas. Estos márgenes carecen de validación clínica.
4. **Estimación por cohorte.** La tasa de falsos pases divide errores entre todos los pases de la política. Se usa el límite binomial exacto de Clopper–Pearson. Con cero pases, o con un pase de referencia indeterminada, el riesgo queda sin acreditar. El ahorro es 1 − suma(coste guiado)/suma(coste comparador). La incertidumbre del ahorro se estima mediante 4.000 remuestras pareadas de posiciones, del mismo tamaño que la cohorte, con reposición. Se ordenan los ID de posición como cadenas, se inicializa Python `Random` con el entero hexadecimal SHA-256 de `PRISM-FOLD-F3-v1|bootstrap|<cohorte>` y se toma el valor ordenado de rango 200 (base uno) como límite inferior. Un denominador nulo en la estimación o una remuestra impide el dictamen favorable.
5. **Decisión conjunta.** La afirmación para la ruta 1 requiere cumplir todos los criterios en ambas cohortes por separado. Se plantea como prueba de intersección-unión con componentes unilaterales al 5 % nominal. El intervalo bootstrap es aproximado y supone posiciones independientes o intercambiables dentro de cada cohorte. Los límites marginales no constituyen una banda de confianza simultánea. Si la dependencia impide defender esa unidad, el auditor mantiene el veto. Los resultados secundarios y los cambios de desenlace posteriores no rescatan la comparación primaria. [Análisis por cohorte](analisis.py)

## Resultado de viabilidad y custodia

Con cero falsos pases hacen falta **al menos 59 pases independientes por política y cohorte** para que el límite exacto sea inferior al 5 %. Es una condición necesaria en el mejor caso. HEK ofrece un techo de tres posiciones elegibles incluso antes de verificar predicciones y censura. El cálculo de viabilidad usa solo el índice ciego y permite detener el diseño sin estimar resultados de HEK. El estudio secundario pendiente no subsana la falta de precisión en la primera cohorte. [Cálculos](viabilidad.json)

La v1 queda como **prerregistro de diseño y parada por inviabilidad**. Para reabrir la ruta confirmatoria se necesitaría una versión posterior, con fuentes y padrones independientes suficientemente grandes, predictores iniciales y correspondencia validada entre sus salidas y las llamadas de ensayo. Una modificación de la unidad experimental, de la regla de panel, del umbral o de la cohorte se registrará con su justificación, se contrastará en desarrollo y recibirá un sello diferente antes de cualquier apertura. Los negativos del piloto y la parada v1 permanecen en el historial.

El manifiesto SHA-256 vincula los archivos de esta versión. La auditoría independiente recalcula su huella raíz y la de cada entrada, regenera la partición y ejecuta los controles con datos ficticios. El registro distingue el acceso limitado de fase 1, la evaluación de desarrollo de fase 2 y la inspección ciega de fase 3. La fuente HEK es pública. La evidencia de integridad local y el orden observado en esta sesión no acreditan un depósito público fechado ni el historial de exposición de terceros. [Registro previo al sello](ACCESOS.md)

## Reproducir sin consultar etiquetas

Desde la raíz del proyecto con Python 3.12 y las herramientas SHA-256 del sistema:

```bash
set -eu
sha256sum --strict -c fase3/SHA256SUMS
fase3_tmp=$(mktemp -d)
python3 -B fase3/particion.py --salida "$fase3_tmp"
cmp fase3/particion_hek.tsv "$fase3_tmp/particion_hek.tsv"
cmp fase3/viabilidad.json "$fase3_tmp/viabilidad.json"
python3 -B -m fase3.controles
```
