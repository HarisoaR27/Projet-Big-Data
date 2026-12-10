## Parcours des données
Les sept CSV bruts (4 889 399 octets) sont déposés sur S3 (`bronze/`). L'AWS CLI les copie dans la session
Onyxia (VS Code PySpark). DuckDB calcule les indicateurs avec `src/indicateurs_sequences.sql`. Le Parquet, avec
une ligne par séquence (22 lignes), est publié sur S3 (`gold/`), puis relu pour vérification : 22 séquences,
et 333 votes pour 333 votants sur `prime_02_seq_02`.

## Alternative mesurée : CSV ou Parquet
Nous avons compté les sessions par prime sur `sessions_direct_simulees.csv` et sur son équivalent Parquet, dans
la même session DuckDB. Les deux formats donnent les mêmes effectifs (détail dans `MESURES_CSV_PARQUET.md`).
Le Parquet occupe 477 048 octets contre 2 600 248 pour le CSV. Le temps médian sur 5 passages est de 0,014 s
contre 0,133 s. Sur ce fichier, le Parquet est donc environ 5,5 fois plus petit et 9,5 fois plus rapide à lire,
sur des temps de l'ordre de la dizaine de millisecondes. Limites : un fichier de 2,6 Mo, un seul pod, aucun
transfert S3 dans la mesure.

## Avec 100 fois plus de données (~490 Mo)
Avec les sessions en direct multipliées par 10 (2 600 248 puis 24 633 420 octets), le pipeline passe de 0,640 s
à 2,040 s (temps real, un seul passage, `src/mesurer_echelle.sh`). Limites : seules les sessions sont
multipliées, pas les votes ni les replays, et nous n'avons pas vérifié les résultats du pipeline sur ces données.
L'extrapolation à ×100 est une estimation, non mesurée. Le jeu tiendrait encore dans la mémoire d'un pod, donc
DuckDB resterait utilisable. La jointure par intervalle de temps entre séquences et sessions et l'écart
CSV/Parquet seraient à re-mesurer. Spark ne deviendrait pertinent qu'au-delà de la mémoire d'un nœud.