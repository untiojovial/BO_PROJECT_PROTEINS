# Fase 1 · Viabilidad de los datos de PRISM-FOLD

**Dictamen del 4 de diciembre de 2026. La ruta confirmatoria de dos cohortes queda en suspenso.** Metodología verificó la tabla 1S del ensayo GLA–migalastat. Auditoría contrastó las alternativas con el catálogo de ProteinGym v1.2. Hay una referencia retrospectiva identificable para la decisión del ensayo HEK. La segunda fuente con desenlace compatible, los costes observados por unidad y una medida inicial independiente de la referencia siguen pendientes. Se adelantó el inventario a petición del usuario. La revisión de prioridad de la fase 0 conserva su estado pendiente. [Acta y criterio de cierre](../COMITE_PRISM_FOLD.md)

## Evidencia por fuente

| Fuente y unidad observada | Evidencia comprobada | Uso admisible y límite |
|---|---|---|
| Benjamin et al., suplemento de 2016, tabla 1S. Una fila por forma de α-Gal A | 600 filas con dos condiciones, 600 textos proteicos distintos y 600 textos nucleotídicos distintos. El suplemento identifica el estudio y su autoría. Se verificó una copia con versión y huella fijas. | Candidata a referencia de ensayo. El cotejo con el fichero del editor y los permisos de redistribución del suplemento quedan pendientes. |
| Apéndice de fenotipos y tablas clínicas relacionadas en el material de Benjamin | El suplemento remite a un apéndice de fenotipos de la literatura. Sus tablas clínicas comparan el ensayo HEK con medidas de pacientes, entre ellas actividad en PBMC y sustratos. | Son desenlaces y unidades distintos. Contar una segunda tabla o una segunda copia del ensayo como réplica duplicaría la evidencia. Se inspeccionaron los encabezados, sin extraer registros individuales de pacientes. |
| Ensayo GLA alternativo, identificado en la propuesta como SEAP/Lukas | Queda pendiente una tabla de origen con identificadores de variantes, procedencia de las mediciones y condiciones de ensayo. Las consultas a Europe PMC, PubMed y Crossref devolvieron HTTP 403 desde este entorno. La búsqueda en GitHub localizó el suplemento HEK, sin establecer la procedencia de una tabla SEAP equivalente. | Solape y tamaño efectivo entre fuentes **desconocidos**. Dos laboratorios que midan una misma variante podrían aportar mediciones independientes a nivel de ensayo y dependientes a nivel de variante. Hace falta documentar ambos niveles. |
| TP53, Giacomelli y Kotler, entradas de ProteinGym v1.2 | Giacomelli registra tres condiciones A549 con 7.467 sustituciones simples cada una, posiciones 1–393. Kotler registra 1.048 en H1299, posiciones 102–292. El catálogo distingue tratamiento, contexto celular y lectura de crecimiento. | La unidad es variante × condición. Las tres condiciones del primer estudio comparten procedencia. El número de variantes exactas compartidas con Kotler sigue sin verificar. No se ha establecido una decisión de referencia comparable a la de GLA en estas lecturas. |
| KRAS, Weng, entradas de ProteinGym v1.2 | Dos lecturas de crecimiento en levadura para proteína humana. Abundancia incluye 26.012 variantes (3.066 simples) y unión a K55 incluye 24.873 (3.084 simples). | Sirven para identificar un cambio de sistema y desenlace. Estas mediciones no sustentan por sí solas una réplica de la decisión sobre respuesta enzimática a migalastat. |

El espejo HEK consultado carece de licencia de repositorio identificada por GitHub. Este inventario conserva estadísticas, huellas e identificadores de fila. Para ProteinGym se consultó el catálogo de ensayos de la versión etiquetada, sin descargar las puntuaciones de las variantes. [Suplemento HEK, copia fijada](https://github.com/srivarun-k/Fabry-Disease/tree/3f507e5a2a899b97073865815558642b16a2cdbc) · [Catálogo de ProteinGym v1.2, versión fijada](https://github.com/OATML-Markslab/ProteinGym/blob/7288ff0956480e84bba20d0882f46936c807e9b6/reference_files/DMS_substitutions.csv)

## Qué se puede reconstruir en HEK

**Emparejamiento.** La misma fila contiene actividad basal y tratada para una forma proteica, en nmol/mg/h y como porcentaje del tipo silvestre. El suplemento describe cinco ensayos con cuatro determinaciones por condición y presenta agregados con su error estándar. La tabla permite emparejar medias por variante. La distribución conjunta entre células individuales, los resultados de cada repetición y los efectos por lote no se pueden reconstruir desde esas medias.

**Duplicados y grupos.** Tras retirar solo el símbolo de nota φ, 562 identificadores tienen el formato de sustitución simple entre aminoácidos canónicos, repartidos en 269 posiciones. Los 38 restantes requieren revisión de alias, cambios compuestos, terminaciones u otras notaciones. Las 600 cadenas distintas acreditan ausencia de duplicados textuales en cada columna de identidad. Para comparar estudios habrá que fijar transcrito y versión, normalizar alelos, revisar cambios compuestos y calcular la intersección por variante y por posición. Para una partición por posiciones, todas las apariciones de una misma posición deben viajar juntas. Una variante compuesta solo podrá asignarse una vez resueltas todas sus posiciones. [Índice ciego de filas](indice_hek.tsv)

**Referencia de ensayo.** La nota de la tabla define una decisión publicada por variante. En el caso ordinario exige un aumento estadísticamente significativo, una razón sobre la basal de al menos 1,20 y un incremento absoluto de al menos 3,0 puntos porcentuales de actividad del tipo silvestre. Con actividad basal por debajo del límite de detección, se omite la razón y se aplica el criterio de actividad tratada de al menos 3,0 % del tipo silvestre conforme a la nota. La fuente también contempla una conclusión indeterminada por control de calidad. La decisión publicada es recuperable para una auditoría posterior. Recalcular desde cero la significación exigiría observaciones por repetición. Usar solo los dos umbrales numéricos podría dar una referencia diferente.

**Disponibilidad de mediciones.** En 299 filas la actividad basal figura como inferior al límite de detección (BLD), y en 227 ocurre lo mismo en la condición tratada. En la columna de razón sobre la basal, 297 celdas comienzan con un número, 228 figuran como no aplicables y 75 como no calculables. Estos recuentos describen formatos y disponibilidad. La selección de casos completos cambiaría la población evaluada. La regla de elegibilidad, el tratamiento de la censura y el denominador de casos indeterminados deberán fijarse antes de abrir la reserva. [Inventario agregado y huellas SHA-256](inventario.json)

## Coste, acceso inicial y reserva

| Concepto | Estado y decisión |
|---|---|
| Coste real de generar el ensayo | La fuente describe las repeticiones. Falta un registro de horas, tarifas, lotes y costes compartidos que permita calcular un coste marginal por variante. |
| Coste para una simulación | Se puede contar **una revelación por registro variante–ensayo**, entregando a todos los métodos el mismo conjunto de datos por revelación. Esa unidad mide consultas simuladas. El ahorro monetario, de horas o de ensayos físicos requeriría precios y una correspondencia documentada entre consulta y trabajo experimental. |
| Información disponible antes de la consulta | Aún falta identificar un predictor o medición inicial independiente y disponible para ambos métodos en las mismas condiciones. La actividad tratada, el incremento, la razón y las marcas de significación forman parte de la referencia. Usarlos como predictores iniciales introduciría fuga. |
| Custodia | El índice contiene fila, huellas de los dos identificadores textuales y posición cuando se puede leer de forma unívoca. La proyección publicada omite valores de actividad, decisiones y registros individuales. HEK queda apartado de desarrollo como candidato a reserva. No se ha efectuado una partición confirmatoria ni sellado un protocolo. La fuente es pública, por lo que habrá que documentar exposición previa antes de poder acreditar un análisis ciego. |

**Criterio para levantar el veto.** Hace falta una segunda tabla de ensayo con cita, origen de sus valores y claves de variante. El auditor podrá contrastar primero identificadores, unidades, fármaco, condiciones, definición de respuesta, independencia de muestras y solape. Si son compatibles, procederá reservar por grupos y estimar el número efectivo de unidades. Si no lo son, la vía de una sola aplicación sigue siendo una hipótesis de trabajo. Este dictamen no abre la fase confirmatoria.

## Reproducir el inventario

Desde la raíz del proyecto, con Python 3.12 y acceso a los dos ficheros públicos, estos comandos vuelven a generar ambas salidas en un directorio temporal. El programa comprueba las huellas SHA-256 antes de leer tablas. Para las mediciones solo calcula recuentos de formatos. Nunca selecciona los valores de la columna de decisión.

```bash
set -eu
fase1_tmp=$(mktemp -d)
curl -fsSL 'https://raw.githubusercontent.com/srivarun-k/Fabry-Disease/3f507e5a2a899b97073865815558642b16a2cdbc/%5BAMENABILITY%20DATASET%5D%20HEK_Assay_Supplement__Final.docx' -o "$fase1_tmp/hek.docx"
curl -fsSL 'https://raw.githubusercontent.com/OATML-Markslab/ProteinGym/7288ff0956480e84bba20d0882f46936c807e9b6/reference_files/DMS_substitutions.csv' -o "$fase1_tmp/catalogo.csv"
python3 fase1/inventario.py "$fase1_tmp/hek.docx" "$fase1_tmp/catalogo.csv" --index "$fase1_tmp/indice.tsv" > "$fase1_tmp/inventario.json"
cmp fase1/inventario.json "$fase1_tmp/inventario.json"
cmp fase1/indice_hek.tsv "$fase1_tmp/indice.tsv"
```
