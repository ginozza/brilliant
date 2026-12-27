# Memoria

```sh
brilliant memory add "Usar unidades SI" --scope project:taller --source "Acuerdo del equipo"
brilliant memory search unidades --scope project:taller
brilliant memory edit ID "Usar unidades SI en tablas" --version 1 --source "Revisión" --scope project:taller
brilliant --approve memory delete ID --scope project:taller
```

Sustituye ID y versión con los campos de la consulta. Se rechazan versiones obsoletas. El ámbito predeterminado es global. También existen professional, external, profile:ID y project:ID. Solo las cinco notas del proyecto con mayor coincidencia léxica entran automáticamente al flujo, hasta 600 caracteres por texto. Los demás ámbitos se consultan expresamente. Las notas no se deducen de conversaciones. Las copias e informes anteriores pueden conservar texto ya eliminado. La detección de secretos es heurística. Nunca introduzcas claves, números de cuenta, tarjetas ni movimientos privados.
