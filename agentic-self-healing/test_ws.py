import asyncio
import websockets
import json

async def test_ws():
    uri = "ws://localhost:8001/ws/simulation/sensor_redundancy.csv"
    try:
        async with websockets.connect(uri) as websocket:
            msg = await websocket.recv()
            with open("ws_output.json", "w") as f:
                f.write(json.dumps(json.loads(msg), indent=2))
    except Exception as e:
        print("Error:", e)

asyncio.run(test_ws())
