# Fase 5 · Auditoría de reproducibilidad y controles

**Dictamen del 4 de diciembre de 2026. Se aceptan las cifras de desarrollo. Se mantiene el veto a la evaluación confirmatoria.** Un auditor ajeno a la implementación reconstruyó las tablas de las fases 2 y 4 a partir de las cuatro fuentes de desarrollo. Los dos CSV por panel y los dos JSON agregados coincidieron byte por byte con los archivos del proyecto. Verificó las 23 entradas del sello v1, la separación por posición y los controles sintéticos. Se abrieron cero etiquetas candidatas. Los resultados confirmatorios de coste, riesgo y cobertura siguen sin estimar. [Recibo y huellas independientes](AUDITORIA_INDEPENDIENTE.md)

## Qué sostiene la comparación de coste

La unidad es una consulta simulada. Cada fila resume los mismos paneles de tres variantes para las dos políticas, hasta resolverlos todos. Se indica en cuántas posiciones la política guiada por certificado gastó menos, las mismas o más consultas que el comparador por incertidumbre.

| Estudio | Menos | Igual | Más | Consultas guiada / incertidumbre | Ahorro relativo | Límite inferior unilateral del 95 % |
|---|---:|---:|---:|---:|---:|---:|
| CYP2C9 (128 posiciones) | 5 | 109 | 14 | 335 / 326 | −2,76 % | −5,00 % |
| PTEN (107 posiciones) | 9 | 90 | 8 | 275 / 276 | +0,36 % | −2,18 % |

En PTEN, la ventaja puntual equivale a **una consulta** en las 107 posiciones. Ninguno de los límites inferiores supera el 16,67 % fijado como mejora mínima. Las comparaciones conservan el presupuesto, las reglas de parada y el comparador elegido en desarrollo. [Resultados v2 auditados](../fase4/desarrollo_v2/resultados.json)

## Qué significa un rechazo del certificado

En un control exploratorio posterior al diseño, se reconstruyeron desde las fuentes las dos predicciones binarias de desarrollo y sus pérdidas. Se enumeraron tres tipos de emparejamiento dentro de cada panel, conservando las pérdidas marginales: la correspondencia por variante, las permutaciones con hasta un intercambio y todas las permutaciones. El recálculo del extremo libre coincidió con **las 522 referencias publicadas**. Los paneles anidados de tres y seis variantes comparten posiciones. [Recuentos completos por estudio, estrato y tamaño](resultados.json)

En las posiciones de comprobación, pasar de comparar la misma variante a permitir cualquier emparejamiento cambió de pase a rechazo **2 de 128** decisiones de CYP2C9 y **7 de 107** de PTEN para paneles de tres. Para paneles de seis cambiaron **4 de 128** y **9 de 107**, respectivamente. El auditor reprodujo por separado estos recuentos. [Figura de sensibilidad al emparejamiento](rechazos_por_emparejamiento.png)

**Control del modelo contra sí mismo.** Al usar el predictor local en los dos brazos, ambas pérdidas son idénticas en cada variante. En los paneles de seis de PTEN hubo cero rechazos al respetar esa correspondencia y **cinco rechazos de 107** al permitir la permutación libre. La permutación puede enfrentar un error alto de una variante con uno bajo de otra. Un rechazo bajo esa regla identifica sensibilidad al emparejamiento. Por sí solo no demuestra que un predictor haya perjudicado a esa variante. El análisis adicional conserva el diseño sellado y sus resultados originales.

## Cierre

La v1 sigue con un techo de tres paneles HEK. El índice ciego admite hasta 81 para el diseño v2, evaluado exclusivamente en desarrollo. Quedan pendientes las predicciones iniciales para la llamada real de ensayo, una segunda cohorte compatible y la verificación de independencia y solapamientos entre ambas. El historial Git y las huellas son locales. La auditoría acredita los archivos y cálculos revisados, sin aportar un registro externo de exposición a las fuentes públicas. [Criterios previos de apertura](../fase3/PRERREGISTRO.md) · [Decisión de fase 4](../fase4/DICTAMEN.md)

## Reproducir

Desde la raíz del proyecto, con Bash, Python 3.12 y acceso a las cuatro fuentes públicas, el siguiente comando crea un directorio temporal, verifica las huellas, regenera los resultados y comprueba las tablas principales de los dos dictámenes. Para HEK utiliza solo el índice ciego.

```bash
bash fase5/reproducir.sh
```

La figura se puede regenerar con Matplotlib a partir del JSON de auditoría.

```bash
python3 -B -m fase5.figura fase5/resultados.json fase5/rechazos_por_emparejamiento.png
```
