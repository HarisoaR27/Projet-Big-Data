"""Génère les sept CSV définitifs à partir d'un relevé de sources publiques."""
import csv
from datetime import datetime, timedelta
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent / "data/raw"
SEED = 20251101
P2 = "https://www.tf1.fr/tf1/star-academy/videos/star-academy-2025-prime-2-partie-1-du-25-octobre-2025-04437941.html"
P2_PROG = "https://www.stars-actu.fr/2025/10/star-academy-les-duos-et-chansons-du-2eme-prime-du-25-octobre-devoiles/"
P3 = "https://www.tf1.fr/tf1/star-academy/videos/star-academy-2025-prime-3-partie-1-du-1-novembre-2025-95947030.html"
P3_V = "https://www.tf1.fr/tf1/star-academy/videos/star-academy-2025-quotidienne-12-du-31-octobre-2025-41953312.html"
P3_B = "https://www.tf1.fr/tf1/star-academy/videos/star-academy-2025-prime-3-partie-2-du-1-novembre-2025-94532412.html"

PROGRAMME = {
    "2025-10-25": [
        ("Victor", "Take Me to Church", "solo", "", "pop soul", P2, "TF1+"),
        ("Léane", "", "chante_danse", "", "", P2, "TF1+"),
        ("Jeanne", "Ton héritage", "duo", "Benjamin Biolay", "chanson française", P2_PROG, "programme annoncé"),
        ("Ambre", "Le droit à l’erreur", "duo", "Amel Bent", "pop", P2_PROG, "programme annoncé"),
        ("Mélissa", "Soleil Bleu", "duo", "Luiza", "pop", P2_PROG, "programme annoncé"),
        ("Léo", "Le Graal", "duo", "Kyo", "pop rock", P2_PROG, "programme annoncé"),
        ("Lily", "Prayer in C", "duo", "Lilly Wood & The Prick", "pop", P2_PROG, "programme annoncé"),
    ],
    "2025-11-01": [
        ("Sarah", "Stand Up", "solo", "", "soul", P3, "TF1+"),
        ("Bastiaan", "Tainted Love", "chante_danse", "", "new wave", P3, "TF1+"),
        ("Ambre|Sarah|Victor", "J’avoue", "battle", "", "pop", P3_B, "TF1+ et top 3"),
    ],
}

SCHEMAS = {
    "conducteur_primes_simule": "prime_id date_prime sequence_id ordre_sequence type_sequence prestation_id candidats titre style format invite_present invite debut_sequence fin_sequence publication_replay source_url statut_source source_complementaire",
    "sessions_direct_simulees": "session_id prime_id spectateur_id debut_session fin_session",
    "notes_jury_simulees": "jure_id prestation_id candidat_id note_sur_20",
    "sondages_public_simules": "spectateur_id prestation_id candidat_id note_sur_20",
    "fenetres_vote_simulees": "prime_id fenetre_id ouverture fermeture",
    "votes_public_simules": "vote_id prime_id fenetre_id votant_id candidat_id vote_at",
    "sessions_replay_simulees": "lecture_id spectateur_id prestation_id lecture_at duree_vue_s duree_totale_s",
}


def stamp(moment):
    return moment.isoformat(timespec="seconds")


def generate():
    rng = Random(SEED)
    tables = {name: [] for name in SCHEMAS}
    conducteur, direct, jury, sondages, fenetres, votes, replay = tables.values()
    for day, programme in PROGRAMME.items():
        prime = {"2025-10-25": "prime_02", "2025-11-01": "prime_03"}[day]
        offset = "+02:00" if day == "2025-10-25" else "+01:00"
        base = datetime.fromisoformat(f"{day}T21:10:00{offset}")
        number = 2 * len(programme) + 1
        end = base + timedelta(minutes=4 * number)
        publication = end + timedelta(hours=1)
        roster = sorted({name for row in programme for name in row[0].split("|")})
        for position in range(1, number + 1):
            begin = base + timedelta(minutes=4 * (position - 1))
            finish = begin + timedelta(minutes=4)
            sequence = f"{prime}_seq_{position:02}"
            if position % 2:
                kind = "presentation" if position == 1 else "transition"
                conducteur.append([prime, day, sequence, position, kind, "", "", "", "", "", 0, "", stamp(begin), stamp(finish), "", "", "simulation", ""])
                continue
            candidates, song, fmt, guest, style, url, source = programme[position // 2 - 1]
            performance = f"{prime}_prest_{position // 2:02}"
            conducteur.append([prime, day, sequence, position, "prestation", performance, candidates, song, style, fmt, int(bool(guest)), guest, stamp(begin), stamp(finish), stamp(publication), url, source, P3_V if fmt == "battle" else ""])
            for candidate in candidates.split("|"):
                for juror in range(1, 5):
                    jury.append([f"j{juror}", performance, candidate, rng.randint(100, 195) / 10])
                for spectator in rng.sample(range(1, 15001), 350):
                    sondages.append([f"u{spectator:05}", performance, candidate, rng.randint(60, 200) / 10])
            for spectator in rng.sample(range(1, 15001), rng.randint(2250, 2750)):
                watched = 240 if rng.random() < 0.56 else rng.randint(1, 239)
                at = publication + timedelta(seconds=rng.randint(0, 7 * 86400))
                replay.append([f"r{len(replay)+1:06}", f"u{spectator:05}", performance, stamp(at), watched, 240])

        open_at = base + timedelta(minutes=4)
        close_at = end - timedelta(minutes=2)
        window = f"{prime}_vote_01"
        fenetres.append([prime, window, stamp(open_at), stamp(close_at)])
        for spectator in range(1, 15001):
            person = f"u{spectator:05}"
            length = int((end - base).total_seconds())
            start_sec = rng.randint(-240, length - 300) if rng.random() < 0.4 else rng.randint(-240, 0)
            stop_sec = length if rng.random() < 0.45 else rng.randint(max(1, start_sec + 60), length)
            intervals = [(start_sec, stop_sec)]
            if stop_sec + 240 < length and rng.random() < 0.30:
                returned = stop_sec + rng.randint(60, 180)
                intervals.append((returned, rng.randint(returned + 30, length)))
            for start, stop in intervals:
                direct.append([f"d{len(direct)+1:06}", prime, person, stamp(base + timedelta(seconds=start)), stamp(base + timedelta(seconds=stop))])
            eligible = [(max(start, 240), min(stop, length - 120)) for start, stop in intervals if max(start, 240) < min(stop, length - 120)]
            if eligible and rng.random() < 0.22:
                first, last = rng.choice(eligible)
                at = base + timedelta(seconds=rng.randrange(first, last))
                votes.append([f"v{len(votes)+1:06}", prime, window, person, rng.choice(roster), stamp(at)])
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, columns in SCHEMAS.items():
        with (ROOT / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(columns.split())
            writer.writerows(tables[name])


if __name__ == "__main__":
    generate()
