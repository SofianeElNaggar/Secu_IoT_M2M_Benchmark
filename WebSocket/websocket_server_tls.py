import asyncio
import websockets
import ssl

HOST = "0.0.0.0"
PORT = 8766

# 🔐 Configuration TLS (certificat auto-signé)
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")

async def websocket_handler(websocket, path=None):
    try:
        async for message in websocket:
            print(f"[WebSocket] Message reçu : {message}")
            await websocket.send(f"ACK|{message}")
    except websockets.exceptions.ConnectionClosedError:
        print("[WebSocket] Connexion fermée par le client.")

async def main():
    print(f"[WebSocket] Serveur WSS lancé sur {HOST}:{PORT}")
    async with websockets.serve(websocket_handler, HOST, PORT, ssl=ssl_context):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
