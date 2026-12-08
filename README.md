# Raspberry Pi Soil Moisture Monitoring System

### Visit
[soilmonitor.ie](https://soilmonitor.ie)

### Web Dashboard
![Soil Monitor Homepage](images/homepage.jpg)

### Hardware Setup
![Raspberry Pi Soil Monitor Device](images/soil-monitor-device.jpg)

## Project Overview

A Raspberry Pi-based IoT system that monitors soil moisture using an analogue sensor and an ADS1115 analogue-to-digital converter. Sensor readings are processed on the Raspberry Pi and transmitted through MQTT to a FastAPI web application hosted on AWS.

Users can log in to view their plants, monitor the latest moisture readings and access historical data.

## Objectives

- Monitor soil moisture using an analogue sensor.
- Collect and process readings using a Raspberry Pi 5 and ADS1115.
- Transmit sensor data using MQTT.
- Store historical readings in an SQLite database.
- Develop a web dashboard with user authentication.
- Deploy the application on AWS using Docker.

## How It Works

1. The soil moisture sensor measures the moisture level and produces an analogue signal.
2. The ADS1115 converts the signal into digital readings.
3. A Python script calculates the moisture percentage using calibration values.
4. The Raspberry Pi publishes readings to an MQTT broker over TLS every 10 minutes.
5. The AWS MQTT listener receives and stores the readings in SQLite.
6. The FastAPI dashboard displays the latest measurements and historical readings.

## Features

- User registration and login.
- Plant management.
- Soil moisture monitoring.
- Sensor status and last measurement time.
- Historical readings.
- Automated data collection every 10 minutes.
- Responsive web dashboard.

## Technologies Used

- **Hardware:** Raspberry Pi 5, soil moisture sensor, ADS1115.
- **Backend:** Python, FastAPI, SQLAlchemy, SQLite.
- **Frontend:** HTML, CSS, Bootstrap 5, JavaScript, Jinja2.
- **Communication:** MQTT, Eclipse Mosquitto, TLS.
- **Deployment:** AWS EC2, Docker, Docker Compose, Apache, Let's Encrypt, Tailscale.

## Project Structure

```text
soil-monitor/
├── images/
├── docs/
│   └── hardware-setup.md
├── fastapi/
│   ├── routers/
│   ├── hardware/
│   ├── database/
│   ├── static/
│   ├── templates/
│   ├── tests/
│   ├── main.py
│   ├── auth.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── mqtt_listener.py
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
├── .gitignore
└── README.md
```

## Hardware Requirements

- Raspberry Pi 5.
- Analogue soil moisture sensor with LM393 comparator module.
- ADS1115 16-bit ADC module.
- Breadboard and jumper wires.
- Plant pot and soil for testing.

The sensor's analogue output (AO) is connected to the ADS1115. The digital output (DO) is not used.

## Wiring Diagram

The ADS1115 communicates with the Raspberry Pi through I2C.

![Soil Monitor Hardware Wiring Diagram](images/soil-monitor-wiring.png)

See [Hardware Setup](docs/hardware-setup.md) for wiring details.

## Deployment and Hosting

The application is hosted on an AWS EC2 Ubuntu server and accessed through [soilmonitor.ie](https://soilmonitor.ie).

- **AWS EC2:** Hosts the application.
- **Docker Compose:** Manages the application and MQTT listener containers.
- **Uvicorn:** Runs the FastAPI application.
- **Apache:** Handles incoming web requests through a reverse proxy.
- **Let's Encrypt:** Provides HTTPS certificates.
- **SQLite:** Stores plant information and sensor readings.
- **Tailscale:** Provides private network connectivity for MQTT communication.

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Kornel-Ori/soil-monitor.git
cd soil-monitor/fastapi
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
uvicorn main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

**Note:** Required environment variables and database configuration must be set up before running locally.

## Future Improvements

- Display historical readings using graphical charts.
- Add notifications when soil moisture reaches configured thresholds.
- Support additional sensors and plants.
- Integrate an automatic watering system.
- Improve calibration for different soil types.

## Safety and Reliability

- Verify wiring before powering the circuit.
- Keep electronics away from water and damp soil.
- Calibrate the sensor before setting moisture thresholds.
- Avoid leaving ordinary resistive moisture probes powered continuously, as they may corrode.