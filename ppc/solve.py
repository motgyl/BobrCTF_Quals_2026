import argparse
import base64
import re
import socket


MORSE_MAP = {
    ".-": "a",
    "-...": "b",
    "-.-.": "c",
    "-..": "d",
    ".": "e",
    "..-.": "f",
    "--.": "g",
    "....": "h",
    "..": "i",
    ".---": "j",
    "-.-": "k",
    ".-..": "l",
    "--": "m",
    "-.": "n",
    "---": "o",
    ".--.": "p",
    "--.-": "q",
    ".-.": "r",
    "...": "s",
    "-": "t",
    "..-": "u",
    "...-": "v",
    ".--": "w",
    "-..-": "x",
    "-.--": "y",
    "--..": "z",
    "-----": "0",
    ".----": "1",
    "..---": "2",
    "...--": "3",
    "....-": "4",
    ".....": "5",
    "-....": "6",
    "--...": "7",
    "---..": "8",
    "----.": "9",
    "-.--.": "{",
    "-.--.-": "}",
}


def rot_char(char: str, shift: int) -> str:
    if "a" <= char <= "z":
        return chr((ord(char) - ord("a") - shift) % 26 + ord("a"))
    if "A" <= char <= "Z":
        return chr((ord(char) - ord("A") - shift) % 26 + ord("A"))
    return char


def decode_payload(codec: str, ciphertext: str) -> str:
    kind, _, params = codec.partition(" ")
    if kind == "base32":
        data = base64.b32decode(ciphertext.encode(), casefold=True)
        return data.decode()
    if kind == "base64":
        data = base64.b64decode(ciphertext.encode())
        return data.decode()
    if kind == "rot":
        shift = int(params.split("=", 1)[1])
        return "".join(rot_char(char, shift) for char in ciphertext)
    if kind == "xor":
        key = int(params.split("=", 1)[1], 16)
        data = bytes(byte ^ key for byte in bytes.fromhex(ciphertext))
        return data.decode()
    if kind == "morse":
        return "".join(MORSE_MAP[token] for token in ciphertext.split())
    if kind == "unicode":
        return "".join(chr(int(token[2:], 16)) for token in ciphertext.split())
    raise ValueError(f"Unsupported codec: {codec}")


def recv_until(sock_file, marker: bytes) -> bytes:
    data = b""
    while marker not in data:
        chunk = sock_file.read(1)
        if not chunk:
            break
        data += chunk
    return data


def read_challenge_block(sock_file) -> str:
    prompt_markers = (b"answer: ", b"> ")
    data = b""

    while True:
        chunk = sock_file.read(1)
        if not chunk:
            if data:
                raise ConnectionError(f"Connection closed before a full challenge arrived: {data.decode(errors='replace')!r}")
            raise ConnectionError("Connection closed before the next challenge block arrived")
        data += chunk

        if any(data.endswith(marker) for marker in prompt_markers):
            text = data.decode()
            if "encoding:" in text and "ciphertext:" in text:
                return text
            data = b""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=1337)
    args = parser.parse_args()

    with socket.create_connection((args.host, args.port)) as sock:
        sock_file = sock.makefile("rwb", buffering=0)
        for _ in range(1000):
            text = read_challenge_block(sock_file)
            codec_match = re.search(r"encoding:\s*(.+)", text)
            ciphertext_match = re.search(r"ciphertext:\s*(.+)", text)
            if not codec_match or not ciphertext_match:
                raise ValueError(f"Unexpected block: {text!r}")
            codec = codec_match.group(1)
            ciphertext = ciphertext_match.group(1).strip()
            plaintext = decode_payload(codec, ciphertext)
            sock_file.write(plaintext.encode() + b"\n")
            recv_until(sock_file, b"\n\n")

        print(sock_file.read().decode(), end="")


if __name__ == "__main__":
    main()
