# Star Academy 2025–2026

Jeu définitif du projet Big Data, généré le 26 novembre 2026. Les sept CSV UTF-8 représentent 69 698 lignes de données et 4 889 399 octets hors compression.

Le conducteur exploite un relevé sélectif des publications de TF1+ et du programme annoncé par Stars Actu pour les 25 octobre et 1er novembre 2025. Les URL figurent sur les lignes concernées. « programme annoncé » indique les duos annoncés. Les horaires de diffusion, l'ordre, les transitions, le style analytique et la publication replay sont reconstruits pour le scénario. Les lignes couvrent une sélection de prestations. Les références restent attribuées à leurs éditeurs respectifs. Aucune vidéo ni description éditoriale n'est incluse.

Les six autres CSV sont synthétiques. Ils simulent des sessions de visionnage, des votes, des notes et des sondages. Les identifiants du public et du jury sont fictifs. Les résultats décrivent le scénario simulé. Les distributions de visionnage et de vote ne sont pas calibrées sur des audiences TF1 et ne permettent pas d'inférer les préférences réelles du public. La probabilité de complétion du replay est commune aux formats.

## Reproduction

Python 3 et bibliothèque standard. Exécuter `python3 generer_donnees.py` depuis le dossier extrait. Le script utilise une graine fixe et réécrit les sept fichiers dans `data/raw/`.

## Jointures

- Direct par `prime_id` et chevauchement des horaires. Un spectateur peut revenir. Compter les spectateurs distincts au début et parmi eux ceux présents à la fin.
- Vote par `prime_id` et `fenetre_id`. Attribuer un vote à la séquence contenant `vote_at`, avec début inclus et fin exclue. Les candidats votés ne sont pas nécessairement sur scène à cet instant.
- Replay, jury et sondages par `prestation_id`. La complétion correspond à une durée vue égale à la durée totale. Les notes et sondages ajoutent `candidat_id`. Le conducteur sépare les candidats d'une prestation par `|`.
- Les champs de prestation et de replay sont vides sur les séquences de présentation et de transition.

Contrôles effectués sur les CSV relus après génération. Identifiants de sessions, séquences, votes et lectures uniques. Sessions direct sans chevauchement pour un même spectateur dans un prime. Votes dans leur fenêtre et pendant une session active. Notes et sondages rattachés à un candidat de la prestation. Replays postérieurs à la publication, avec des durées cohérentes.
