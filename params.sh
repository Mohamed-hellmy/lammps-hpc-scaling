#!/usr/bin/env bash
# Derive your personal simulation parameters from your matriculation number.
# Usage: ./params.sh 00803685
# Writes params.env, which the sbatch templates source.
set -eu

M="${1:?usage: ./params.sh <8-digit matriculation number>}"
if ! [[ "$M" =~ ^[0-9]{8}$ ]]; then
    echo "error: expected exactly 8 digits (keep leading zeros)" >&2
    exit 1
fi

# Slice as strings and force base 10: a leading zero would otherwise be read as octal.
d1=$((10#${M:7:1}))   # last digit
d2=$((10#${M:6:1}))   # second to last digit
SEED=$((10#${M:4:4})) # last four digits
[ "$SEED" -eq 0 ] && SEED=1

NCELL=$((38 + d1 % 5))
RHO=$(printf "0.%02d" $((80 + 2 * (d2 % 5))))

cat > params.env <<EOF
MATRICULATION=$M
NCELL=$NCELL
RHO=$RHO
SEED=$SEED
EOF

echo "Matriculation number: $M"
echo "NCELL=$NCELL  RHO=$RHO  SEED=$SEED  (atoms = 4*NCELL^3 = $((4 * NCELL * NCELL * NCELL)))"
echo "Written to params.env"
