# Contrôles de qualité des données sources

Les 16 contrôles de `src/controles_qualite.sql` ont été exécutés le 5 décembre 2026 à 17h05 UTC dans l'espace
Onyxia `user-p-ayrivie-ece`, sur les 7 CSV du Bronze. Le script ne modifie aucune donnée. Preuve :
`capture/10_controles_qualite_etendus.png`.

| Contrôle | Anomalies |
|----------|----------:|
| 01 Conducteur : séquence qui finit avant de commencer | 0 |
| 02 Conducteur : `sequence_id` en double | 0 |
| 03 Conducteur : séquences qui se chevauchent dans un même prime | 0 |
| 04 Direct : session qui finit avant de commencer | 0 |
| 05 Direct : `session_id` en double | 0 |
| 06 Direct : `prime_id` absent du conducteur | 0 |
| 07 Votes : `vote_id` en double | 0 |
| 08 Votes : plusieurs votes du même votant dans une fenêtre | 0 |
| 09 Votes : `fenetre_id` inconnu | 0 |
| 10 Votes : horodatage hors de sa fenêtre [ouverture, fermeture) | 0 |
| 11 Replay : durée vue négative ou supérieure à la durée totale | 0 |
| 12 Replay : `prestation_id` inconnu | 0 |
| 13 Notes du jury : note hors de [0, 20] | 0 |
| 14 Notes du jury : `prestation_id` inconnu | 0 |
| 15 Sondages : note hors de [0, 20] | 0 |
| 16 Sondages : `prestation_id` inconnu | 0 |

## Lecture

Aucune anomalie n'a été détectée par ces 16 contrôles : les données sources sont cohérentes entre elles
(clés uniques, références connues, durées et notes dans les bornes, votes dans leurs fenêtres).

## Limites

Ces contrôles vérifient la cohérence interne des fichiers. Les données étant simulées, ils ne disent rien de
leur fidélité à l'audience réelle de l'émission.
