# GMD_Live

Applicazione di **videochiamata in tempo reale con chat testuale**, scritta in Python.
Progetto di TPSIT incentrato su socket di rete, comunicazione peer-to-peer e crittografia.

## Funzionalità

- Accesso con nickname
- Creazione di una stanza e possibilità di unirsi a una stanza esistente
- Videochiamata di gruppo (fino a 4 utenti)
- Filtri webcam in tempo reale: rosso, capovolto, sfocatura, scala di grigi
- Blocco della fotocamera
- Logout

## Architettura

- **Server (Python):** gestisce utenti e stanze, memorizza le chiavi pubbliche per la
  cifratura, i codici stanza, i nickname e gli indirizzi IP. È raggiungibile tramite un
  **tunnel SSH con port forwarding**, che consente di collegarsi a un server altrimenti non
  raggiungibile e di rendere sicura la connessione.
- **Peer-to-peer tra client:** immagini e messaggi vengono scambiati direttamente tra i
  client via socket UDP (modulo `comBetClient`).
- **Crittografia:** sistema a chiave asimmetrica (RSA con padding OAEP) per garantire
  riservatezza dei messaggi; porta di ascolto dedicata `19132`.
- **GUI:** realizzata in Python con **Tkinter** e **CustomTkinter**.

## Schema dati (server)

```
User    (_IDUser_ : int, Nickname : tinytext)
Session (_IDUser_*, IDRoom*, IPAddress : tinytext, PublicKey : tinytext)
Room    (_IDRoom_ : int, Codice : tinytext)
```

## Requisiti

- Python 3
- `customtkinter`, `Pillow (PIL)`

```bash
pip install customtkinter pillow
python client/client.py
```

## Crediti

Progetto di gruppo (TPSIT): [Andrea De Panni](https://github.com/ANDeLoKa),
[Giovanni Antonio Gambardella](https://github.com/gag06),
[Andrea Matteazzi](https://github.com/AndreaDev05).
