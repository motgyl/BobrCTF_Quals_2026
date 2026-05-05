#!/usr/bin/env python3
import base64
import logging
import os
import random
import socketserver
from pathlib import Path


HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "1337"))
ROUNDS = int(os.getenv("ROUNDS", "1000"))
TIMEOUT = float(os.getenv("TIMEOUT", "120"))
MIN_WINRATE = float(os.getenv("MIN_WINRATE", "0.95"))
WORDLIST_PATH = Path(os.getenv("WORDLIST_PATH", "words.txt"))
FLAG_PATH = Path(os.getenv("FLAG_PATH", "flag.txt"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


MORSE_MAP = {
    "a": ".-",
    "b": "-...",
    "c": "-.-.",
    "d": "-..",
    "e": ".",
    "f": "..-.",
    "g": "--.",
    "h": "....",
    "i": "..",
    "j": ".---",
    "k": "-.-",
    "l": ".-..",
    "m": "--",
    "n": "-.",
    "o": "---",
    "p": ".--.",
    "q": "--.-",
    "r": ".-.",
    "s": "...",
    "t": "-",
    "u": "..-",
    "v": "...-",
    "w": ".--",
    "x": "-..-",
    "y": "-.--",
    "z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
    "{": "-.--.",
    "}": "-.--.-",
}


def rot_char(char: str, shift: int) -> str:
    if "a" <= char <= "z":
        return chr((ord(char) - ord("a") + shift) % 26 + ord("a"))
    if "A" <= char <= "Z":
        return chr((ord(char) - ord("A") + shift) % 26 + ord("A"))
    return char


def encode_rot(data: bytes, rng: random.Random) -> tuple[str, str]:
    shift = rng.randint(1, 25)
    plaintext = data.decode("utf-8")
    ciphertext = "".join(rot_char(char, shift) for char in plaintext)
    return f"rot shift={shift}", ciphertext


def encode_xor(data: bytes, rng: random.Random) -> tuple[str, str]:
    key = rng.randint(1, 255)
    xored = bytes(byte ^ key for byte in data)
    return f"xor key=0x{key:02x}", xored.hex()


def encode_morse(data: bytes, _: random.Random) -> tuple[str, str]:
    plaintext = data.decode("utf-8").lower()
    ciphertext = " ".join(MORSE_MAP[char] for char in plaintext)
    return "morse", ciphertext


def encode_unicode(data: bytes, _: random.Random) -> tuple[str, str]:
    plaintext = data.decode("utf-8")
    ciphertext = " ".join(f"U+{ord(char):04X}" for char in plaintext)
    return "unicode", ciphertext


BASE_ENCODERS = [
    lambda data, _: ("base32", base64.b32encode(data).decode()),
    lambda data, _: ("base64", base64.b64encode(data).decode()),
]


WORDS = [
    word.strip()
    for word in WORDLIST_PATH.read_text(encoding="utf-8").splitlines()
    if word.strip()
]
FLAG = FLAG_PATH.read_text(encoding="utf-8").strip()


logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("so_much_cry")


def build_plaintext(rng: random.Random) -> str:
    word = rng.choice(WORDS)
    number = rng.randint(0, 9999)
    return "bobrctf{" + f"{word}{number}" + "}"


def get_available_encoders(round_id: int):
    encoders = list(BASE_ENCODERS)
    if round_id >= 200:
        encoders.append(encode_unicode)
    if round_id >= 300:
        encoders.append(encode_rot)
    if round_id >= 400:
        encoders.append(encode_xor)
    if round_id >= 700:
        encoders.append(encode_morse)
    return encoders


class ChallengeHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        rng = random.SystemRandom()
        self.connection.settimeout(TIMEOUT)
        solved = 0
        client_host, client_port = self.client_address

        logger.info("client connected ip=%s port=%s", client_host, client_port)

        self.wfile.write(b"so_much_cry ppc\n")
        self.wfile.write(
            (
                f"Decode {ROUNDS} payloads and send back the original word+number.\n"
                f"Need winrate above {MIN_WINRATE * 100:.0f}% to get the flag.\n"
                "Answer one plaintext per line.\n\n"
            ).encode()
        )
        self.wfile.flush()

        for round_id in range(1, ROUNDS + 1):
            plaintext = build_plaintext(rng)
            encoder = rng.choice(get_available_encoders(round_id))
            codec_name, ciphertext = encoder(plaintext.encode("utf-8"), rng)
            logger.debug(
                "round prepared ip=%s port=%s round=%s encoding=%s plaintext=%s ciphertext_len=%s",
                client_host,
                client_port,
                round_id,
                codec_name,
                plaintext,
                len(ciphertext),
            )

            self.wfile.write(f"Round {round_id}/{ROUNDS}\n".encode())
            self.wfile.write(f"encoding: {codec_name}\n".encode())
            self.wfile.write(f"ciphertext: {ciphertext}\n".encode())
            self.wfile.write(b"answer: ")
            self.wfile.flush()

            try:
                answer = self.rfile.readline()
            except TimeoutError:
                logger.warning(
                    "client timeout ip=%s port=%s round=%s solved=%s",
                    client_host,
                    client_port,
                    round_id,
                    solved,
                )
                self.wfile.write(b"\nTimeout.\n")
                self.wfile.flush()
                return

            if not answer:
                logger.info(
                    "client disconnected ip=%s port=%s round=%s solved=%s",
                    client_host,
                    client_port,
                    round_id,
                    solved,
                )
                return

            guess = answer.decode("utf-8", errors="ignore").strip()
            if guess == plaintext:
                solved += 1
                if round_id == 1 or round_id % 100 == 0 or round_id == ROUNDS:
                    logger.info(
                        "round ok ip=%s port=%s round=%s solved=%s encoding=%s",
                        client_host,
                        client_port,
                        round_id,
                        solved,
                        codec_name,
                    )
                self.wfile.write(b"OK\n\n")
            else:
                logger.warning(
                    "round fail ip=%s port=%s round=%s solved=%s encoding=%s expected=%s got=%s",
                    client_host,
                    client_port,
                    round_id,
                    solved,
                    codec_name,
                    plaintext,
                    guess,
                )
                self.wfile.write(f"NOPE | expected: {plaintext}\n\n".encode())
            self.wfile.flush()

        winrate = solved / ROUNDS
        logger.info(
            "client finished ip=%s port=%s solved=%s rounds=%s winrate=%.2f%% got_flag=%s",
            client_host,
            client_port,
            solved,
            ROUNDS,
            winrate * 100,
            winrate > MIN_WINRATE,
        )
        self.wfile.write(
            (
                f"score: {solved}/{ROUNDS}\n"
                f"winrate: {winrate:.2%}\n"
            ).encode()
        )
        if winrate > MIN_WINRATE:
            self.wfile.write(f"flag: {FLAG}\n".encode())
        else:
            self.wfile.write(b"No flag for you this time.\n")
        self.wfile.flush()


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    with ThreadedTCPServer((HOST, PORT), ChallengeHandler) as server:
        logger.info(
            "server started host=%s port=%s rounds=%s timeout=%s min_winrate=%.2f%% log_level=%s",
            HOST,
            PORT,
            ROUNDS,
            TIMEOUT,
            MIN_WINRATE * 100,
            LOG_LEVEL,
        )
        server.serve_forever()


if __name__ == "__main__":
    main()
