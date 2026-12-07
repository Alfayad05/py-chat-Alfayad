# Projet py_chat · serveur (avec les bonus)

import socket
import sqlite3
import threading
import time

HOTE = "127.0.0.1"
PORT = 6000
BASE = "chat.db"
MENU = "1 : écrire un message   2 : voir la conversation   3 : qui est là >"

conversation = []
connectes = []


def charger_conversation():
    base = sqlite3.connect(BASE)
    base.execute("""CREATE TABLE IF NOT EXISTS conversation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ligne TEXT NOT NULL)""")
    base.commit()
    for rangee in base.execute("SELECT ligne FROM conversation ORDER BY id").fetchall():
        conversation.append(rangee[0])
    base.close()


def ajouter(ligne):
    conversation.append(ligne)
    print(ligne)
    # une connexion par appel : ajouter() est appelée depuis plusieurs threads
    base = sqlite3.connect(BASE)
    base.execute("INSERT INTO conversation (ligne) VALUES (?)", (ligne,))
    base.commit()
    base.close()


def envoyer(conn, texte):
    conn.sendall((texte + "\n").encode("utf-8"))


def gerer_client(conn):
    pseudo = ""
    # ce que le serveur attend du client : "pseudo", "choix" ou "message"
    attente = "pseudo"

    try:
        with conn, conn.makefile("r", encoding="utf-8") as lignes:
            envoyer(conn, "Choisissez un pseudo >")

            for ligne in lignes:
                texte = ligne.strip()

                if attente == "pseudo":
                    if texte == "":
                        envoyer(conn, "Pseudo invalide.")
                        envoyer(conn, "Choisissez un pseudo >")
                    elif texte in connectes:
                        envoyer(conn, "Ce pseudo est déjà connecté.")
                        envoyer(conn, "Choisissez un pseudo >")
                    else:
                        pseudo = texte
                        connectes.append(pseudo)
                        ajouter(f"*** {pseudo} s'est connecté(e)")
                        envoyer(conn, f"Bienvenue {pseudo} !")
                        envoyer(conn, MENU)
                        attente = "choix"

                elif attente == "choix":
                    if texte == "1":
                        envoyer(conn, "Votre message >")
                        attente = "message"
                    elif texte == "2":
                        envoyer(conn, "--- conversation ---")
                        if len(conversation) == 0:
                            envoyer(conn, "(vide)")
                        for element in conversation:
                            envoyer(conn, element)
                        envoyer(conn, "--- fin ---")
                        envoyer(conn, MENU)
                    elif texte == "3":
                        envoyer(conn, "Connectés : " + ", ".join(connectes))
                        envoyer(conn, MENU)
                    else:
                        envoyer(conn, "Choix invalide.")
                        envoyer(conn, MENU)

                else:
                    # retire les ">" et les espaces de fin
                    message = texte.rstrip("> ")
                    if message == "":
                        envoyer(conn, "Message vide.")
                    else:
                        heure = time.strftime("%H:%M")
                        ajouter(f"[{heure}] {pseudo} : {message}")
                        envoyer(conn, "Message envoyé.")
                    envoyer(conn, MENU)
                    attente = "choix"
    except ConnectionError:
        pass

    if pseudo != "":
        connectes.remove(pseudo)
        ajouter(f"*** {pseudo} s'est déconnecté(e)")


charger_conversation()

serveur = socket.create_server((HOTE, PORT))
# permet d'arrêter le serveur avec Ctrl+C, même sous Windows
serveur.settimeout(1)
print(f"Serveur en écoute sur {HOTE}:{PORT}")

while True:
    try:
        conn, adresse = serveur.accept()
    except TimeoutError:
        continue
    except KeyboardInterrupt:
        print("Serveur arrêté.")
        break

    fil = threading.Thread(target=gerer_client, args=(conn,))
    fil.daemon = True
    fil.start()

serveur.close()
