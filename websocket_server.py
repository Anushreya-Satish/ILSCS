import asyncio
import json
from db_logger import get_latest_event, init_db
from state_machine import ElevatorStateMachine
import websockets

init_db()
fsm = ElevatorStateMachine()
connected_clients = set()


def build_telemetry_payload():
  latest = get_latest_event()
  return {
      "system_status": "ONLINE",
      "current_floor": fsm.current_floor,
      "queue": fsm.queue,
      "state": fsm.state,
      "last_call_status": fsm.last_call_status,
      "last_fusion_score": fsm.last_fusion_score,
      "latest_db_event": latest,
  }


async def broadcast_telemetry():
  if not connected_clients:
    return
  message = json.dumps(build_telemetry_payload())
  await asyncio.gather(
      *(client.send(message) for client in list(connected_clients)),
      return_exceptions=True,
  )


async def handle_incoming_message(raw_message):
  data = json.loads(raw_message)
  if data.get("type") == "test_call":
    fsm.process_call(
        floor=int(data.get("floor", 2)),
        camera_confidence=float(data.get("camera_confidence", 0.5)),
        distance_cm=float(data.get("distance_cm", 90.0)),
        crowd_count=int(data.get("crowd_count", 1)),
        latency=float(data.get("latency_ms", 420.0)),
    )
    await broadcast_telemetry()


async def periodic_broadcaster():
  while True:
    await broadcast_telemetry()
    await asyncio.sleep(2)


async def client_handler(websocket):
  print("Dashboard UI client connected.")
  connected_clients.add(websocket)
  try:
    await websocket.send(json.dumps(build_telemetry_payload()))
    async for message in websocket:
      try:
        await handle_incoming_message(message)
      except (json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"Ignoring invalid test payload: {exc}")
  except websockets.exceptions.ConnectionClosed:
    print("Dashboard UI client disconnected.")
  except Exception as exc:
    print(f"WebSocket stream error: {exc}")
  finally:
    connected_clients.discard(websocket)


async def main():
  print("Starting WebSocket Server on ws://localhost:8765...")
  async with websockets.serve(client_handler, "localhost", 8765):
    await periodic_broadcaster()


if __name__ == "__main__":
  asyncio.run(main())
