# Projet py_chat · client

import socket

HOTE = "127.0.0.1"
PORT = 6000

try:
    client = socket.create_connection((HOTE, PORT))
except ConnectionRefusedError:
    print(f"Connexion refusée : aucun serveur sur {HOTE}:{PORT}.")
    print("Lancez d'abord 'python serveur.py' dans un autre terminal.")
    raise SystemExit(1)

try:
    with client, client.makefile("r", encoding="utf-8") as lignes:
        for ligne in lignes:
            ligne = ligne.rstrip("\n")
            # une ligne qui finit par ">" est une invite : on répond
            if ligne.endswith(">"):
                reponse = input(ligne + " ")
                client.sendall((reponse + "\n").encode("utf-8"))
            else:
                print(ligne)
    print("Le serveur a fermé la connexion.")
except (EOFError, KeyboardInterrupt):
    print("\nDéconnecté.")
except ConnectionError:
    print("Le serveur a fermé la connexion.")
