# Fase 2 · Desarrollo del certificado y comparación de costes

**Dictamen del 4 de diciembre de 2026.** El comité cerró la validación técnica del certificado para el escenario de emparejamiento libre. La referencia elegida en desarrollo es **consultar primero el registro con mayor incertidumbre**, definida como la suma de las amplitudes de los dos intervalos de pérdida. El piloto no aportó evidencia de ahorro con la política guiada por el certificado. La conclusión se refiere a consultas retrospectivas en paneles de seis registros, con acceso inicial a los predictores y precio unitario por consulta. [Diseño y regla de elección](DISENO.md) · [Resultados completos](resultados.json)

## Datos y tamaños efectivos

| Estudio de desarrollo | Registros emparejados | Posiciones con registros emparejados | Posiciones con ≥6 registros | Ajuste (posiciones / registros) | Selección (paneles) | Comprobación (paneles) |
|---|---:|---:|---:|---:|---:|---:|
| CYP2C9 · SIFT → actividad experimental | 6.142 | 477 | 423 | 169 / 2.418 | 126 | 128 |
| PTEN · abundancia experimental → actividad en un ensayo distinto | 4.839 | 379 | 352 | 140 / 1.861 | 105 | 107 |

Cada panel corresponde a una posición distinta. Los 235 paneles de comprobación aportan 1.410 registros. La precisión se estima por posición dentro de cada proteína. En CYP2C9, 1.949 de las 8.091 filas con identificador de sustitución simple carecían de actividad finita. En PTEN, el cruce retuvo las sustituciones presentes tanto en las 5.083 filas de abundancia como en las 7.260 de actividad. Esta selección limita las conclusiones a posiciones con suficientes mediciones y puede cambiar la distribución respecto al estudio completo. Los costes de producir SIFT, medir abundancia o generar un nuevo ensayo quedan fuera del precio por consulta. La reserva HEK permaneció fuera del ajuste, de la selección y de la comprobación. [Datos CYP2C9](https://github.com/dunhamlab/CYP2C9/tree/e727ffe1e4746311d44c09b4f6ffa35ca3acf665) · [Datos PTEN](https://github.com/lehner-lab/allostery_pathogenicity/tree/96d4973126e80c5b4b4d93c668ce4d1dba4465ba/data/vampseq/vampseq_ddg/proteinGym)

## Verificación del certificado

El programa comprobó **6.186 combinaciones de caja de intervalos y margen**, con 42.591 comprobaciones de completaciones enteras y 20.631 decisiones para distintos valores de tolerancia. Para los 4.490 casos de abstención se enumeraron subconjuntos de consultas y se verificó que el registro propuesto pertenecía a un conjunto mínimo capaz de certificar el pase si las observaciones resultaban favorables. Hubo **cero discrepancias**. El dominio exhaustivo llega a tres registros con soportes discretos pequeños. [Verificador independiente por enumeración](verificacion.py) · [Recuentos](verificacion.json)

En cada panel empírico se enumeraron sus 720 emparejamientos para obtener la referencia completa y se verificaron las decisiones posibles tras cada uno de los 64 subconjuntos de consultas. En comprobación hubo 15.040 subconjuntos verificados. El revisor independiente reconstruyó el primer panel de comprobación de cada estudio desde los CSV y recorrió los 720 órdenes de compra de cada uno. Obtuvo el mismo coste aleatorio medio exacto que el piloto, 35/6 consultas en CYP2C9 (pase) y 11/2 en PTEN (rechazo).

Las cotas son exactas para la caja matemática de intervalos. En el piloto las pérdidas local y auxiliar de una fila dependen de un mismo desenlace. La caja admite algunas combinaciones imposibles de pérdidas y puede aplazar una decisión válida. La regla de compra optimiza el tamaño de un certificado en el caso favorable. Su coste con valores aún ocultos se midió empíricamente. La propiedad comprobada es la decisión sobre dos predictores con una pérdida definida, no la predicción de respuesta de un paciente. [Certificado y política de consulta](certificado.py) · [Antecedente PRISM-BO](https://github.com/untiojovial/BO-Lifosomal-Illness/tree/c09dca94eb0fd9a608880b5205640cb9fe0617aa/prism)

## Coste y precisión en posiciones de comprobación

En selección, el coste medio hasta decisión completa, con igual peso para los dos estudios, fue 5,307 consultas por incertidumbre, 5,356 con la política local y 5,402 con orden aleatorio uniforme. El programa selecciona la referencia antes de calcular los resultados de comprobación. Todas las políticas resolvieron el 100 % de los paneles al disponer de hasta seis consultas.

| Estudio | Paneles | Guiada por certificado | Por incertidumbre | Local | Aleatoria (esperanza exacta) | Ahorro relativo de la guiada frente a incertidumbre (IC descriptivo 95 %) |
|---|---:|---:|---:|---:|---:|---:|
| CYP2C9 | 128 | 5,320 | 5,273 | 5,227 | 5,280 | −0,89 % [−3,02 %, +1,30 %] |
| PTEN | 107 | 5,533 | 5,364 | 5,570 | 5,560 | −3,14 % [−5,51 %, −0,86 %] |

La columna de ahorro usa el cociente de los costes medios emparejados. Los intervalos remuestrean posiciones 4.000 veces por estudio y condicionan al ajuste y al comparador elegidos. En CYP2C9 los resultados admiten una ventaja pequeña en cualquiera de las dos direcciones. En PTEN la política guiada consumió más consultas en todo el intervalo. La posición es la unidad de remuestreo disponible. Con un estudio por proteína, la dependencia entre posiciones y la variación entre estudios quedan fuera de estos intervalos. [Resultados por panel y política](paneles.csv)

**Decisiones y denominadores.** Con presupuesto completo, las cuatro políticas reprodujeron los 104 pases y 24 rechazos de CYP2C9 y los 65 pases y 42 rechazos de PTEN. Hubo 0 falsos pases de 104 y de 65 pases, respectivamente, y 0 falsos rechazos de 24 y de 42 rechazos. Como referencia de precisión muestral, asumir paneles independientes daría un límite unilateral del 95 % del 2,84 % y del 4,50 % para cero falsos pases. La concordancia se refiere al oráculo matemático del mismo panel.

Con **presupuesto de cuatro consultas** la tabla muestra pases, rechazos y abstenciones. Todas las decisiones emitidas coincidieron con la referencia completa. Las fracciones en la fila aleatoria representan números esperados al promediar todos los órdenes. Un denominador de cero pases deja sin definir una tasa de falsos pases para esa política.

| Política | CYP2C9 · pases / rechazos / abstenciones sobre 128 | PTEN · pases / rechazos / abstenciones sobre 107 |
|---|---:|---:|
| Guiada por certificado | 9 / 8 / 111 | 1 / 8 / 98 |
| Por incertidumbre | 12 / 7 / 109 | 4 / 11 / 92 |
| Local | 14 / 11 / 103 | 0 / 7 / 100 |
| Aleatoria | 10,73 / 7,80 / 109,47 | 1,40 / 4,87 / 100,73 |

## Cierre y reproducción

Queda designada la política de incertidumbre para la siguiente comparación. Los valores 15 puntos de margen y dos pares tolerados describen este piloto. La opción editorial 1 sigue condicionada a la segunda cohorte compatible y al resultado confirmatorio definidos en el acta. Las diferencias de coste observadas aquí desaconsejan atribuir ahorro a la política guiada o avanzar con esa afirmación a un envío. [Criterios del comité](../COMITE_PRISM_FOLD.md)

Desde la raíz del proyecto, estos comandos descargan las cuatro entradas fijadas por SHA-256, verifican el algoritmo y comparan los resultados regenerados con los publicados. Se ejecutaron con Python 3.12 y su biblioteca estándar. El directorio temporal contiene los CSV de los estudios.

```bash
set -eu
fase2_tmp=$(mktemp -d)
python3 -B fase2/verificacion.py > "$fase2_tmp/verificacion.json"
python3 -B fase2/piloto.py --datos "$fase2_tmp/datos" --salida "$fase2_tmp/salida"
cmp fase2/verificacion.json "$fase2_tmp/verificacion.json"
cmp fase2/resultados.json "$fase2_tmp/salida/resultados.json"
cmp fase2/paneles.csv "$fase2_tmp/salida/paneles.csv"
```
