import asyncio
import websockets

HOST = "0.0.0.0"
PORT = 8766  # Nouveau port

async def websocket_handler(websocket, path=None):
    try:
        async for message in websocket:
            print(f"[WebSocket] Message reçu : {message}")
            await websocket.send(f"ACK|{message}")
    except websockets.exceptions.ConnectionClosedError:
        print("[WebSocket] Connexion fermée par le client.")

async def main():
    print(f"[WebSocket] Serveur lancé sur {HOST}:{PORT}")
    async with websockets.serve(websocket_handler, HOST, PORT):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
