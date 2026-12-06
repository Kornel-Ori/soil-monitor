import asyncio
import json
import os

import paho.mqtt.client as mqtt
from sqlalchemy import select

from database import SessionLocal
import models


MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))


async def save_reading(node_id: int, moisture_percent: float):
    async with SessionLocal() as db:

        result = await db.execute(
            select(models.Node).where(models.Node.id == node_id)
        )

        node = result.scalar_one_or_none()

        if node is None:
            print(f"Node {node_id} does not exist.")
            return

        reading = models.Reading(
            moisture_percent=moisture_percent,
            node_id=node_id
        )

        db.add(reading)
        await db.commit()

        print(
            f"Reading saved: Node {node_id}, "
            f"Moisture {moisture_percent}%"
        )


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker.")
        client.subscribe("soilmonitor/+/reading")
    else:
        print(f"MQTT connection failed: {reason_code}")


def on_message(client, userdata, msg):
    try:
        topic_parts = msg.topic.split("/")

        if len(topic_parts) != 3 or topic_parts[0] != "soilmonitor":
            print(f"Ignoring unexpected topic: {msg.topic}")
            return

        node_id = int(topic_parts[1])

        if topic_parts[2] != "reading":
            return

        payload = json.loads(msg.payload.decode())

        moisture_percent = payload["moisture_percent"]

        if (
            isinstance(moisture_percent, bool)
            or not isinstance(moisture_percent, (int, float))
            or not 0 <= moisture_percent <= 100
        ):
            print("Invalid moisture percentage.")
            return

        asyncio.run(save_reading(node_id, float(moisture_percent)))

    except (ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Invalid MQTT message: {error}")

    except Exception as error:
        print(f"Error processing MQTT message: {error}")


client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_forever()
