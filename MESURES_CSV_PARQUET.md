# Mesures : CSV contre Parquet

## Ce qu'on a voulu savoir

Notre pipeline lit des fichiers CSV. On a voulu vérifier si lire le même fichier au format Parquet serait plus
rapide et plus léger. On a donc comparé les deux formats sur les mêmes données.

## Comment on a mesuré

On a pris `sessions_direct_simulees.csv`, le plus gros de nos sept CSV (2 600 248 octets), et on l'a converti en Parquet avec DuckDB dans un dossier temporaire. On a ensuite lancé la même requête sur les deux fichiers : compterle nombre de sessions par prime (`GROUP BY prime_id`). Les lignes et le calcul sont identiques, seul le format change. 
Pour limiter l'effet d'un éventuel cache, on a fait deux passages par format en alternant l'ordre (CSV, Parquet, Parquet, CSV). Tout s'est passé dans notre espace Onyxia (`user-p-ayrivie-ece`, service VS Code PySpark), le 5 décembre 2026, avec DuckDB. Le chronomètre ne couvre que la lecture et le calcul dans DuckDB : le téléchargement depuis S3 et la conversion en Parquet ont eu lieu avant et ne sont pas comptés. La capture `capture/08_comparaison_csv_parquet.png` montre les tailles, les temps, la date et notre identifiant Onyxia.

## Résultats

| Format  | Taille (octets) | Temps `real` passage 1 | Temps `real` passage 2 |
|---------|----------------:|-----------------------:|-----------------------:|
| CSV     | 2 600 248       | 0,137 s                | 0,138 s                |
| Parquet | 477 048         | 0,006 s                | 0,005 s                |

Les quatre requêtes donnent exactement les mêmes effectifs : 17 256 sessions pour `prime_02` et 16 957 sessions pour `prime_03`. Les deux formats contiennent donc bien les mêmes données.

## Ce qu'on en conclut

- **Taille :** le Parquet fait environ 18 % de la taille du CSV, soit 5,45 fois moins d'octets.
- **Vitesse :** la même requête est environ 23 à 28 fois plus rapide sur le Parquet (0,137 s contre 0,006 s au
  passage 1, et 0,138 s contre 0,005 s au passage 2).
- **Notre interprétation** un CSV est du texte que DuckDB doit relire et convertir ligne par ligne. Un Parquet stocke les données par colonne, déjà typées et
  compressées. Pour notre requête, DuckDB n'a besoin que de la colonne `prime_id`, donc il lit beaucoup moins de données.
Dans le cadre de notre projet, nous gardons  les CSV en Bronze reste logique, car ce sont les données sources. Le résultat final en Gold est déjà publié en Parquet.

## Limites de cette mesure

- **Un seul fichier de 2,6 Mo.** À cette taille, tout est très rapide.
- **Seulement deux passages par format.** Les temps sont de quelques millisecondes (0,005 s ou 0,006 s), donc
  les rapports « 23 fois » et « 28 fois » donnent un ordre de grandeur, pas une valeur précise.
- **Un seul pod,** sans autre charge mesurée en parallèle.
- **Une seule requête,** un simple comptage. Une requête avec des jointures pourrait donner un autre écart.
- **Le transfert depuis S3 et la conversion en Parquet ne sont pas comptés.** En vrai, convertir coûte un peu de
  temps une fois, puis chaque lecture est plus rapide.

## Montée en charge

Nous avons multiplié par 10 le nombre de sessions en direct (2 600 248 octets contre 24 633 420 octets, soit
environ 9,5 fois plus, car DuckDB réécrit les dates dans un format plus court), puis rejoué le pipeline sans
changer le SQL. Les votes et les replays ne sont pas multipliés. Le pipeline passe de 0,640 s à 2,040 s (mesure
`real`, un seul passage). Les résultats du pipeline sur ces données n'ont pas été vérifiés. Preuve :
`capture/11_mesure_echelle.png`.
