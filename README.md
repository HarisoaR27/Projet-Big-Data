# Star Academy — Comment programmer un prime qui retient le public ?

## Auteurs

- AYRIVIE Pia
- RANDRIANASOLO Harisoa

## Prérequis

Bash sur Onyxia, AWS CLI avec le profil S3 `default`, DuckDB, Python 3 et un bucket accessible en lecture et en écriture.

## Jeu de données

**Star Academy 2025–2026 — audience simulée**, généré le **26/11/2026**. Les sept CSV contiennent **69 698 lignes de données** et totalisent **4 889 399 octets** hors compression. **Licence des données générées** — [licence convenue].

Un relevé ciblé de sources publiques assisté par IA a fourni une sélection de prestations des primes des 25 octobre et 1er novembre 2025. Les horaires ont été reconstruits et un générateur Python à graine fixe a simulé les comportements du public. Les résultats décrivent ce scénario. [Sources et provenance](PROVENANCE.md) · [Générateur](src/generer_donnees.py)

## Problématique

Quels formats et moments du prime sont associés à la meilleure rétention en direct, au plus grand nombre de votants et à la meilleure complétion en replay ?

## Chemins S3

- **Bronze** — `s3://user-h-randrianasolo-ece/star-academy/bronze/`
- **Gold** — `s3://user-h-randrianasolo-ece/star-academy/gold/indicateurs_sequences.parquet`

## Reproduction

Depuis la racine du dépôt, adapter `S3` au bucket utilisé. Si les entrées sont absentes de Bronze, exécuter `python3 src/generer_donnees.py`, puis téléverser les sept CSV de `src/data/raw/` dans `bronze/`.

```bash
(
  set -euo pipefail
  S3="s3://user-h-randrianasolo-ece/star-academy"
  D=$(mktemp -d)
  aws s3 --profile default cp "$S3/bronze/" "$D/" --recursive --exclude "*" --include "*.csv"
  { printf "SET VARIABLE dossier_donnees = '%s';\n" "$D"; cat src/indicateurs_sequences.sql; } | duckdb -bail
  aws s3 --profile default cp "$D/indicateurs_sequences.parquet" "$S3/gold/indicateurs_sequences.parquet"
  aws s3 --profile default cp "$S3/gold/indicateurs_sequences.parquet" "$D/resultat_s3.parquet"
  python3 src/verifier_votes.py "$D" "$D/resultat_s3.parquet"
  { printf "SET VARIABLE resultat_parquet = '%s';\n" "$D/resultat_s3.parquet"; cat src/comparer_indicateurs.sql; } | duckdb -bail
)
```

Pour relancer, rejouer le bloc complet. Il crée un nouveau dossier temporaire et republie le résultat au même chemin. La sortie contient **22 séquences**. La vérification attend **333 votes et 333 votants distincts** pour `prime_02_seq_02`.