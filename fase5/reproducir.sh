#!/usr/bin/env bash
# Reproduce the development audit from the repository root.
set -euo pipefail
cd "$(dirname "$0")/.."
audit_dir=$(mktemp -d)
trap 'rm -rf -- "$audit_dir"' EXIT

printf '%s  %s\n' 97436cd500f5802d74850c236f5bda71f3d8bbc745a6111047000a94d62036f4 fase3/SHA256SUMS |
    sha256sum --strict -c -
sha256sum --strict -c fase3/SHA256SUMS
python3 -B fase2/verificacion.py > "$audit_dir/verificacion.json"
cmp fase2/verificacion.json "$audit_dir/verificacion.json"
python3 -B -m fase3.controles
python3 -B fase3/particion.py --salida "$audit_dir/particion"
for name in viabilidad.json particion_hek.tsv; do
    cmp "fase3/$name" "$audit_dir/particion/$name"
done

python3 -B fase2/piloto.py --datos "$audit_dir/inputs" --salida "$audit_dir/f2"
python3 -B -m fase4.desarrollo_v2.evaluar --datos "$audit_dir/inputs" --salida "$audit_dir/v2"
for name in resultados.json paneles.csv; do
    cmp "fase2/$name" "$audit_dir/f2/$name"
    cmp "fase4/desarrollo_v2/$name" "$audit_dir/v2/$name"
done
python3 -B -m fase5.check_numbers --datos "$audit_dir/inputs" > "$audit_dir/f5.json"
cmp fase5/resultados.json "$audit_dir/f5.json"
printf 'Resultados de desarrollo y auditoría reproducidos.\n'
