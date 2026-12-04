# Recibo independiente del sello de fase 3 · v1

**Verificación terminada el 4 de diciembre de 2026 a las 15:50:37 UTC, según el reloj de la sesión.** El revisor de auditoría acepta el sello local del diseño y su parada por inviabilidad. Mantiene el veto a la apertura de etiquetas y a la ejecución confirmatoria de fase 4.

La raíz comunicada al auditor antes de esta verificación coincide con el SHA-256 recalculado sobre los bytes de `fase3/SHA256SUMS`.

```
97436cd500f5802d74850c236f5bda71f3d8bbc745a6111047000a94d62036f4
```

Desde la raíz del proyecto, `sha256sum --strict -c fase3/SHA256SUMS` validó las 23 entradas. El auditor ejecutó `python3 -B fase3/particion.py` con salida temporal. La partición y el fichero de viabilidad regenerados desde el índice ciego coincidieron byte por byte con los archivos sellados. De 600 filas, 18 forman tres paneles candidatos de seis, 544 pertenecen a posiciones con menos de seis registros y 38 tienen identidad sin resolver. El padrón de la segunda cohorte sigue ausente. El auditor ejecutó `python3 -B -m fase3.controles` y se verificaron 192 paneles ficticios, además de los controles de fronteras, datos ausentes y precisión.

El código conserva el comparador elegido en desarrollo, el coste unitario por consulta y los presupuestos de cuatro y seis. El criterio primario exige cobertura completa, referencias evaluables, límite superior unilateral del riesgo de falso pase inferior al 5 % en ambas políticas y límite inferior unilateral del ahorro superior a 1/6 por cohorte. En el mejor caso de la reserva HEK, tres pases independientes sin errores dan un límite superior del 63,16 %. Se requieren al menos 59 pases independientes sin errores para franquear el umbral. También faltan las predicciones iniciales verificadas. La decisión de parada concuerda con las reglas congeladas.

El orden observado fue recepción de la huella, recálculo independiente y emisión de este recibo. El acceso limitado al suplemento público en fase 1 y el conocimiento de los resultados de desarrollo en fase 2 constan en el registro previo. En esta verificación se usaron archivos del proyecto, el índice ciego y casos ficticios. El revisor no consultó las etiquetas candidatas. El sello acredita integridad local respecto de la huella comunicada. La fecha corresponde al registro de sesión, sin certificación externa de tiempo ni garantía sobre exposiciones históricas de terceros. Este recibo se emite después del manifiesto y queda fuera de las 23 entradas.
