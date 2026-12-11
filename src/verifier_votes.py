import csv
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def lire_csv(dossier, nom):
    with (dossier / nom).open(encoding="utf-8", newline="") as fichier:
        yield from csv.DictReader(fichier)


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage : python3 src/verifier_votes.py DOSSIER_CSV PARQUET_GOLD")

    dossier = Path(sys.argv[1])
    parquet = str(Path(sys.argv[2]).resolve()).replace("'", "''")
    sequence_id = "prime_02_seq_02"
    sequence = next(
        ligne for ligne in lire_csv(dossier, "conducteur_primes_simule.csv")
        if ligne["sequence_id"] == sequence_id
    )
    prime = sequence["prime_id"]
    date = datetime.fromisoformat
    debut = date(sequence["debut_sequence"])
    fin = date(sequence["fin_sequence"])

    fenetres = {
        f["fenetre_id"]: (date(f["ouverture"]), date(f["fermeture"]))
        for f in lire_csv(dossier, "fenetres_vote_simulees.csv")
        if f["prime_id"] == prime
    }

    votants = []
    for vote in lire_csv(dossier, "votes_public_simules.csv"):
        if vote["prime_id"] != prime or vote["fenetre_id"] not in fenetres:
            continue
        instant = date(vote["vote_at"])
        ouverture, fermeture = fenetres[vote["fenetre_id"]]
        if debut <= instant < fin and ouverture <= instant < fermeture:
            votants.append(vote["votant_id"])

    bronze = (len(votants), len(set(votants)))
    resultat = subprocess.check_output(
        ["duckdb", "-bail", "-csv", "-noheader", "-c",
         f"SELECT votes, votants FROM read_parquet('{parquet}') "
         f"WHERE sequence_id = '{sequence_id}'"],
        text=True,
    )
    lignes = list(csv.reader(resultat.splitlines()))
    if len(lignes) != 1 or len(lignes[0]) != 2:
        sys.exit(f"Une seule ligne attendue dans Gold pour {sequence_id}.")
    gold = tuple(map(int, lignes[0]))

    print(f"Séquence   : {sequence_id}")
    print(f"CSV Bronze : {bronze[0]} votes, {bronze[1]} votants distincts")
    print(f"Parquet Gold : {gold[0]} votes, {gold[1]} votants distincts")
    if bronze != gold:
        sys.exit("ÉCART — les comptages diffèrent.")
    print("OK — comptages identiques")


if __name__ == "__main__":
    main()
