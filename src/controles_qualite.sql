-- Contrôles qualité sur les 7 CSV du Bronze (aucune donnée n'est modifiée).
-- Usage : duckdb -c "SET VARIABLE dossier_donnees='/chemin/vers/csv'" -c ".read src/controles_qualite.sql"
-- Chaque ligne du résultat est un contrôle ; nb_anomalies = 0 signifie "rien à signaler".

CREATE OR REPLACE TEMP VIEW conducteur AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/conducteur_primes_simule.csv');
CREATE OR REPLACE TEMP VIEW fenetres   AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/fenetres_vote_simulees.csv');
CREATE OR REPLACE TEMP VIEW notes      AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/notes_jury_simulees.csv');
CREATE OR REPLACE TEMP VIEW direct     AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/sessions_direct_simulees.csv');
CREATE OR REPLACE TEMP VIEW replay     AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/sessions_replay_simulees.csv');
CREATE OR REPLACE TEMP VIEW sondages   AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/sondages_public_simules.csv');
CREATE OR REPLACE TEMP VIEW votes      AS SELECT * FROM read_csv_auto(getvariable('dossier_donnees') || '/votes_public_simules.csv');

CREATE OR REPLACE TEMP VIEW prestations AS
SELECT DISTINCT prestation_id FROM conducteur WHERE prestation_id IS NOT NULL;

SELECT * FROM (
  SELECT '01 conducteur : séquence qui finit avant de commencer' AS controle, count(*) AS nb_anomalies
  FROM conducteur WHERE fin_sequence <= debut_sequence
  UNION ALL
  SELECT '02 conducteur : sequence_id en double', count(*) - count(DISTINCT sequence_id) FROM conducteur
  UNION ALL
  SELECT '03 conducteur : séquences qui se chevauchent dans un même prime', count(*) FROM (
    SELECT debut_sequence, lag(fin_sequence) OVER (PARTITION BY prime_id ORDER BY debut_sequence) AS fin_precedente
    FROM conducteur) WHERE debut_sequence < fin_precedente
  UNION ALL
  SELECT '04 direct : session qui finit avant de commencer', count(*) FROM direct WHERE fin_session <= debut_session
  UNION ALL
  SELECT '05 direct : session_id en double', count(*) - count(DISTINCT session_id) FROM direct
  UNION ALL
  SELECT '06 direct : prime_id absent du conducteur', count(*) FROM direct
  WHERE prime_id NOT IN (SELECT prime_id FROM conducteur)
  UNION ALL
  SELECT '07 votes : vote_id en double', count(*) - count(DISTINCT vote_id) FROM votes
  UNION ALL
  SELECT '08 votes : plusieurs votes du même votant dans une fenêtre', count(*) FROM (
    SELECT votant_id, fenetre_id FROM votes GROUP BY 1, 2 HAVING count(*) > 1)
  UNION ALL
  SELECT '09 votes : fenetre_id inconnu', count(*) FROM votes
  WHERE fenetre_id NOT IN (SELECT fenetre_id FROM fenetres)
  UNION ALL
  SELECT '10 votes : horodatage hors de sa fenêtre [ouverture, fermeture)', count(*)
  FROM votes v JOIN fenetres f USING (fenetre_id)
  WHERE v.vote_at < f.ouverture OR v.vote_at >= f.fermeture
  UNION ALL
  SELECT '11 replay : durée vue négative ou supérieure à la durée totale', count(*) FROM replay
  WHERE duree_vue_s < 0 OR duree_vue_s > duree_totale_s
  UNION ALL
  SELECT '12 replay : prestation_id inconnu', count(*) FROM replay
  WHERE prestation_id NOT IN (SELECT prestation_id FROM prestations)
  UNION ALL
  SELECT '13 notes jury : note hors de [0, 20]', count(*) FROM notes
  WHERE note_sur_20 < 0 OR note_sur_20 > 20
  UNION ALL
  SELECT '14 notes jury : prestation_id inconnu', count(*) FROM notes
  WHERE prestation_id NOT IN (SELECT prestation_id FROM prestations)
  UNION ALL
  SELECT '15 sondages : note hors de [0, 20]', count(*) FROM sondages
  WHERE note_sur_20 < 0 OR note_sur_20 > 20
  UNION ALL
  SELECT '16 sondages : prestation_id inconnu', count(*) FROM sondages
  WHERE prestation_id NOT IN (SELECT prestation_id FROM prestations)
) ORDER BY controle;
