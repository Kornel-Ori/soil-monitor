import asyncio
import json
import os
import threading

import paho.mqtt.client as mqtt

from database import SessionLocal, engine
import models


MQTT_BROKER = os.getenv("MQTT_BROKER", "100.96.150.86")
MQTT_PORT = int(os.getenv("MQTT_PORT", "8883"))


# Dedicated asyncio event loop for database operations
async_loop = asyncio.new_event_loop()

async def save_reading(node_id: int, moisture_percent: float):
    async with SessionLocal() as db:
        node = await db.get(models.Node, node_id)

async def save_reading(node_id: int, moisture_percent: float):
    async with SessionLocal() as db:
        node = await db.get(models.Node, node_id)

        if node is None:
            print(f"Node {node_id} does not exist.")
            return

        reading = models.Reading(
            moisture_percent=moisture_percent,
            node_id=node_id
        )

        try:
            db.add(reading)
            await db.commit()

            print(
                f"Reading saved: Node {node_id}, "
                f"Moisture {moisture_percent}%"
            )

        except Exception as error:
            await db.rollback()
            print(f"Database error: {error}")


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker.")
        client.subscribe("soilmonitor/+/reading")
    else:
        print(f"MQTT connection failed: {reason_code}")


def on_message(client, userdata, msg):
    try:
        topic_parts = msg.topic.split("/")

        if (
            len(topic_parts) != 3
            or topic_parts[0] != "soilmonitor"
            or topic_parts[2] != "reading"
        ):
            print(f"Ignoring unexpected topic: {msg.topic}")
            return

        node_id = int(topic_parts[1])

        payload = json.loads(msg.payload.decode())
        moisture_percent = payload["moisture_percent"]

        if (
            isinstance(moisture_percent, bool)
            or not isinstance(moisture_percent, (int, float))
            or not 0 <= moisture_percent <= 100
        ):
            print("Invalid moisture percentage.")
            return

        print(f"Node ID: {node_id}")
        print(f"Moisture: {moisture_percent}%")

        # Schedule the async database operation
        future = asyncio.run_coroutine_threadsafe(
            save_reading(node_id, float(moisture_percent)),
            async_loop
        )

        def report_result(future):
            try:
                future.result()
            except Exception as error:
                print(f"Database task failed: {error}")

        future.add_done_callback(report_result)

    except (ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Invalid MQTT message: {error}")

    except Exception as error:
        print(f"Error processing MQTT message: {error}")


client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

client.on_connect = on_connect
client.on_message = on_message
client.tls_set()
client.tls_insecure_set(True)


# Start the asyncio database loop in a background thread
loop_thread = threading.Thread(
    target=async_loop.run_forever,
    daemon=True
)
loop_thread.start()


try:
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_forever()

finally:
    client.disconnect()

    # Close the async database engine cleanly
    asyncio.run_coroutine_threadsafe(
        engine.dispose(),
        async_loop
    ).result()

    async_loop.call_soon_threadsafe(async_loop.stop)
    loop_thread.join()
    async_loop.close()