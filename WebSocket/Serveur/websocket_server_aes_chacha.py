import asyncio
import websockets
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

HOST = "0.0.0.0"
PORT = 8766
ALGO = "CHACHA"  # ou "CHACHA"
KEY_AES = b'0123456789abcdef'
KEY_CHACHA = b'0123456789abcdef0123456789abcdef'
NONCE_SIZE = 12

def decrypt_message(payload: str):
    raw = base64.b64decode(payload.encode())
    nonce, ciphertext = raw[:NONCE_SIZE], raw[NONCE_SIZE:]
    if ALGO == "AES":
        return AESGCM(KEY_AES).decrypt(nonce, ciphertext, None).decode()
    else:
        return ChaCha20Poly1305(KEY_CHACHA).decrypt(nonce, ciphertext, None).decode()

async def websocket_handler(websocket, path=None):
    try:
        async for message in websocket:
            try:
                decrypted = decrypt_message(message)
                print(f"[WS] Message déchiffré reçu : {decrypted}")
                await websocket.send("ACK")
            except Exception as e:
                print(f"[WS] Erreur de déchiffrement : {e}")
    except websockets.exceptions.ConnectionClosedError:
        print("[WS] Connexion fermée.")

async def main():
    print(f"[WS] Serveur lancé sur ws://{HOST}:{PORT} - Chiffrement : {ALGO}")
    async with websockets.serve(websocket_handler, HOST, PORT):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
