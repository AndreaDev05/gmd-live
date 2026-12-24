# GMD Live

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Sockets](https://img.shields.io/badge/Sockets-5B4B9A?style=flat-square) ![RSA encryption](https://img.shields.io/badge/RSA%20encryption-8A3B5E?style=flat-square) ![OpenCV](https://img.shields.io/badge/OpenCV-3E6FA8?style=flat-square&logo=opencv&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-0F6B7A?style=flat-square&logo=mysql&logoColor=white)

A video call and chat prototype written in Python, built directly on network sockets. High-school team project for the TPSIT course (IT systems and networks) at ITIS "E. Fermi", Bassano del Grappa.

## Features

- Create a room, or join one with its code
- Video grid for up to four people
- Group chat, with each message encrypted for its recipient
- Video filters: red, upside down, blur and grey scale
- Turn your video on and off

## How it works

```mermaid
flowchart LR
    A["Client A"] <-->|"video over UDP, chat over TCP"| B["Client B"]
    A -->|"join or leave"| S["Server"]
    B -->|"join or leave"| S
    S -->|"SSH tunnel"| D[("MySQL")]
```

- **Server:** keeps the list of users, rooms, addresses and public keys. It doesn't relay video or chat.
- **Between clients:** video frames and messages go directly from one client to the others.
- **Encryption:** each client creates its own 2048-bit RSA key pair. Chat messages are encrypted with the recipient's public key (OAEP padding).
- **Interface:** CustomTkinter, with OpenCV for the video.

## Current limits

This is a school prototype, not a finished product.

- The server and all clients run on the same computer.
- Video comes from a sample file, which isn't included, and not from a live webcam.
- There is no audio, and video frames aren't encrypted.
- It needs a MySQL database that was hosted on the school server, so it doesn't run as is.

## Code

| Folder | Content |
|---|---|
| `client/` | Interface, video, chat and encryption. The entry point is `session.py` |
| `server/` | Rooms, users and database connection. The entry point is `server.py` |
| `documentation/` | Database schema, procedures and notes |

## Team

[Andrea De Panni](https://github.com/ANDeLoKa), [Giovanni Antonio Gambardella](https://github.com/gag06) and [Andrea Matteazzi](https://github.com/AndreaDev05).
