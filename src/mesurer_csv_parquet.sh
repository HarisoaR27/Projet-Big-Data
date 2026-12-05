#!/usr/bin/env bash
# Usage : S3="s3://<bucket>/star-academy" bash src/mesurer_csv_parquet.sh
set -euo pipefail
: "${S3:?Définir S3}"
M=$(mktemp -d)
aws s3 --profile default cp "$S3/bronze/sessions_direct_simulees.csv" "$M/direct.csv"
duckdb -bail -c "COPY (SELECT * FROM read_csv_auto('$M/direct.csv')) TO '$M/direct.parquet' (FORMAT PARQUET);"
date '+%Y-%m-%d %H:%M:%S %Z'; printf 'Onyxia : %s\n' "${KUBERNETES_NAMESPACE:-$(hostname)}"
wc -c "$M/direct.csv" "$M/direct.parquet"
Q="SELECT prime_id, count(*) AS sessions FROM %s GROUP BY prime_id ORDER BY prime_id"
CSV="read_csv_auto('$M/direct.csv')"; PQ="read_parquet('$M/direct.parquet')"
a=$(duckdb -csv -c "$(printf "$Q" "$CSV")" | md5sum); b=$(duckdb -csv -c "$(printf "$Q" "$PQ")" | md5sum)
[ "$a" = "$b" ] && echo "Effectifs identiques CSV/Parquet" || { echo "ECART"; exit 1; }
for i in 1 2 3 4 5; do
  for f in CSV PQ; do
    src=${!f}
    t=$(printf '.timer on\n%s;\n' "$(printf "$Q" "$src")" | duckdb -bail 2>&1 | grep -o 'real [0-9.]*')
    echo "$f passage $i : $t"
  done
done
