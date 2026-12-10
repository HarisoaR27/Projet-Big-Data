#!/usr/bin/env bash
# Usage : S3="s3://<bucket>/star-academy" bash src/mesurer_echelle.sh
set -euo pipefail
: "${S3:?Définir S3}"
D=$(mktemp -d); X=$(mktemp -d)
aws s3 --profile default cp "$S3/bronze/" "$D/" --recursive --exclude "*" --include "*.csv"
cp "$D"/*.csv "$X/"
duckdb -bail -c "COPY (SELECT * EXCLUDE (k) REPLACE (CAST(spectateur_id AS VARCHAR) || '_' || k AS spectateur_id)
  FROM read_csv_auto('$D/sessions_direct_simulees.csv'), range(10) t(k))
  TO '$X/sessions_direct_simulees.csv' (HEADER, DELIMITER ',');"
wc -c "$D/sessions_direct_simulees.csv" "$X/sessions_direct_simulees.csv"
for dossier in "$D" "$X"; do
  echo "== $dossier"
  ( time { printf "SET VARIABLE dossier_donnees = '%s';\n" "$dossier"; cat src/indicateurs_sequences.sql; } | duckdb -bail >/dev/null )
done
