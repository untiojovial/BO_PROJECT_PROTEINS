# Fase 4 · Decisión de apertura y evaluación de desarrollo v2

**Dictamen del 4 de diciembre de 2026. La evaluación confirmatoria continúa cerrada.** Se verificaron las 23 entradas del sello v1 y se regeneró su partición ciega. El custodio comprobó que la v1 solo permite tres paneles HEK, sin segunda cohorte ni predicciones iniciales verificadas. Se abrieron cero etiquetas candidatas y se ejecutaron cero paneles confirmatorios. El ahorro, la cobertura, las abstenciones y los errores confirmatorios quedan sin estimar. [Prerregistro v1](../fase3/PRERREGISTRO.md) · [Auditoría del sello](../fase3/AUDITORIA.md)

El usuario eligió evaluar **tres variantes por posición en desarrollo**. El diseño se fijó en el commit local `368e7c2` antes de calcular sus resultados. Se compararon, dentro de CYP2C9 y PTEN, la política guiada por certificado y la política que consulta primero el registro con mayor incertidumbre. La llamada binaria indica actividad igual o superior a la mediana de ajuste de cada estudio. Las predicciones se estimaron exclusivamente con las posiciones originales de ajuste. La concordancia con el oráculo evalúa la corrección del certificado para esa llamada de desarrollo. [Diseño de la comparación](desarrollo_v2/DISENO.md)

## Qué cambia en el índice ciego de HEK

| Propiedad | Seis variantes (v1) | Tres variantes (v2 en desarrollo) |
|---|---:|---:|
| Posiciones con suficientes registros | 3 | 81 |
| Registros que caben en esos paneles | 18 | 243 |
| Límite superior unilateral del 95 % si **todos** fueran pases independientes y correctos | 63,16 % | 3,63 % |

Para acreditar un riesgo inferior al 5 % en el mejor caso seguirían haciendo falta **59 pases independientes sin error por política y cohorte**. Esto equivale como mínimo a 59 de las 81 posiciones potenciales de HEK (72,84 %), con referencias evaluables. Con un falso pase, incluso 81 pases serían insuficientes para ese objetivo. La cifra de 81 es un techo calculado antes de disponer de predictores y referencias evaluables. La independencia entre posiciones de una misma proteína requiere justificación. La v2 también deja 43 registros por encima del cupo, 276 en posiciones con menos de tres variantes y 38 sin posición simple resuelta. [Cálculo ciego y resultados de desarrollo](desarrollo_v2/resultados.json)

## Comparación principal en desarrollo

Una consulta revela el desenlace de una variante y permite actualizar ambas pérdidas. Se mantuvo una tolerancia de un par con exceso de pérdida en paneles de tres, equivalente a la misma fracción tolerada en v1. El coste se compara a decisión completa sobre las mismas posiciones. La columna de ahorro es 1 menos el cociente entre las consultas totales de las dos políticas.

| Estudio · tres variantes | Posiciones | Pases del oráculo | Consultas medias guiada / incertidumbre | Ahorro relativo | Límite inferior unilateral del 95 % del ahorro |
|---|---:|---:|---:|---:|---:|
| CYP2C9 | 128 | 114 | 2,617 / 2,547 | −2,76 % | −5,00 % |
| PTEN | 107 | 98 | 2,570 / 2,579 | +0,36 % | −2,18 % |

Ambas políticas resolvieron todos los paneles al disponer de hasta tres consultas. Hubo 0 falsos pases de 114 en CYP2C9 y 0 de 98 en PTEN frente al oráculo por permutación. Los límites superiores binomiales del 95 % fueron 2,59 % y 3,01 %, respectivamente, bajo el supuesto de posiciones independientes. El límite inferior del ahorro quedó por debajo del objetivo de 1/6 (16,67 %) en ambos estudios. El resultado respalda conservar el comparador por incertidumbre para cualquier evaluación posterior. [Resultados por panel](desarrollo_v2/paneles.csv)

**Con solo dos consultas**, la guiada resolvió 49/128 paneles de CYP2C9 y la de incertidumbre, 58/128. En PTEN resolvieron 46/107 y 45/107. El archivo agregado conserva las abstenciones y los denominadores en cada presupuesto.

**Comparación con seis variantes.** Se repitió el cálculo binario en paneles anidados de seis y tres registros. Al pasar de seis a tres, en CYP2C9 siete pases cambiaron a rechazo y tres rechazos a pase. En PTEN hubo cuatro y cinco cambios, respectivamente. Cambió por tanto la decisión en **19 de 235 posiciones (8,09 %)**. La reducción del tamaño modifica qué se certifica. En esos mismos paneles de seis, el ahorro guiado fue −1,89 % para CYP2C9 y 0,00 % para PTEN.

**Posiciones adicionales.** En el estrato con tres a cinco variantes emparejadas, que había quedado fuera del piloto anterior, hubo 37 posiciones de CYP2C9 (30 pases) y 15 de PTEN (15 pases). El ahorro estimado fue −5,32 % y +2,50 %, con límites inferiores de −9,57 % y 0,00 %. Es un análisis de sensibilidad por densidad de mediciones. Ni los dos tamaños de una misma posición ni los estudios de desarrollo cuentan como réplicas confirmatorias.

## Reproducibilidad y alcance

Los cuatro CSV de desarrollo se verificaron por SHA-256. Una descarga limpia reprodujo el JSON agregado y el CSV por panel byte por byte. Se contrastaron los subconjuntos de observaciones contra el oráculo de permutación, la separación entre ajuste y evaluación, las decisiones a presupuesto reducido y las 522 combinaciones de posición y tamaño registradas. El ahorro usa consultas unitarias simuladas. El estudio carece de precios experimentales y de una validación de la correspondencia entre actividad relativa y respuesta a migalastat.

El auditor independiente reconstruyó las particiones desde los cuatro CSV de origen. En el primer panel de comprobación de cada estudio verificó por enumeración la referencia y el coste por incertidumbre para los dos tamaños. Recalculó también los costes, coberturas y límites de ahorro de los seis grupos a partir de las salidas por panel. Los resultados coincidieron.

Desde la raíz del proyecto con Python 3.12 y acceso a las fuentes públicas:

```bash
set -eu
fase4_tmp=$(mktemp -d)
sha256sum --strict -c fase3/SHA256SUMS
python3 -B -m fase4.desarrollo_v2.evaluar --datos "$fase4_tmp/datos" --salida "$fase4_tmp/salida"
cmp fase4/desarrollo_v2/resultados.json "$fase4_tmp/salida/resultados.json"
cmp fase4/desarrollo_v2/paneles.csv "$fase4_tmp/salida/paneles.csv"
```

**Decisión del comité.** El panel de tres aumenta el número potencial de posiciones HEK, pero los resultados de desarrollo no alcanzan el criterio de ahorro. La reserva se mantiene cerrada. Siguen pendientes una segunda cohorte compatible y predicciones previas válidas para las llamadas de ensayo en ambas cohortes. Estos datos de desarrollo quedan disponibles para la auditoría posterior.
