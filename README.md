# Raspberry Pi Soil Moisture Monitoring System

### Visit
[www.soilmonitor.ie](https://www.soilmonitor.ie)

### Web Dashboard

![Soil Monitor Homepage](images/homepage.jpeg)

### Hardware Setup

![Raspberry Pi Soil Monitor Device](images/soil-monitor-device.jpeg)

### Raspberry Pi Soil Moisture Monitoring System

A Raspberry Pi-based IoT project that monitors soil moisture levels using an analogue soil moisture sensor. The system collects and processes sensor readings using an ADS1115 analogue-to-digital converter and transmits the data through MQTT to a web application. Users can access the web dashboard to monitor soil moisture levels and view historical readings.

#### Project Overview

The aim of this project is to develop an IoT-based soil moisture monitoring system that collects readings from plant pots using a Raspberry Pi 5.

An analogue soil moisture sensor measures the moisture level in the soil. An ADS1115 analogue-to-digital converter allows the Raspberry Pi to read the sensor's analogue output. The Raspberry Pi processes the measurements and publishes the results to an MQTT broker.

A FastAPI web application hosted on AWS receives and stores the readings in an SQLite database. Users can log in to the web dashboard to view their plants, monitor the latest soil moisture measurements and access historical reading data.

#### Objectives

- Monitor soil moisture levels using an analogue soil moisture sensor.
- Collect and process sensor readings using a Raspberry Pi 5 and ADS1115 ADC.
- Transmit sensor measurements using MQTT communication.
- Store historical soil moisture readings in an SQLite database.
- Develop a web dashboard using FastAPI to display plant information and moisture measurements.
- Implement user authentication to provide access to individual plant data.
- Deploy and host the application on an AWS EC2 server using Docker.
- Develop a modular system that can be extended with additional sensors in the future.

### How It Works

1. Soil moisture sensor measures the moisture level of a plant.
2. The Raspberry Pi reads the sensor values.
3. The software compares each reading against configurable moisture thresholds.
4. The corresponding LED indicates the current moisture status.
5. The process repeats continuously, allowing the system to monitor multiple plants.
   
### Hardware Requirements

The Soil Monitor system uses the following hardware components:

- **Raspberry Pi 5** – collects sensor readings and communicates with the MQTT broker.
- **Soil Moisture Sensor Kit**
  - Moisture sensor probe (spade)
  - Moisture sensor comparator module (LM393)
  - LED indicators
- **ADS1115 16-bit ADC module** – converts the analogue sensor output into digital readings.
- Breadboard and jumper wires
- Plant pots and soil for testing

#### Wiring

**Soil Moisture Sensor to Raspberry Pi 5**

| Sensor connection | Raspberry Pi connection |
|---|---|
| VCC | 3.3V |
| GND | Common GND |
| AO | ADS1115 A0 |

**ADS1115 to Raspberry Pi 5**

| ADS1115 connection | Raspberry Pi physical pin | Raspberry Pi GPIO |
|---|---|---|
| VDD | Pin 1 (3.3V) | — |
| GND | Pin 6 (GND) | — |
| SDA | Pin 3 | GPIO 2 (SDA) |
| SCL | Pin 5 | GPIO 3 (SCL) |
| A0 | Sensor AO output | — |

The soil moisture sensor's digital output (DO) is not used. The analogue output (AO) is connected to channel A0 of the ADS1115, which communicates with the Raspberry Pi over I2C.

#### Wiring Diagram

The following diagram illustrates the connections between the soil moisture sensor, ADS1115 ADC module and Raspberry Pi 5.

![Soil Monitor Hardware Wiring](images/soil-monitor-wiring.png)
### Deployment & Hosting

The Soil Monitor application is deployed on an AWS EC2 Ubuntu server and accessed through the domain soilmonitor.ie.

The deployment uses the following technologies:

- AWS EC2: Hosts the application on a cloud-based Ubuntu server.
- Docker: Containerises the FastAPI application to provide a consistent deployment environment.
- Docker Compose: Manages the application container.
- Uvicorn: Runs the FastAPI application inside Docker.
- Apache: Acts as a reverse proxy, forwarding incoming web requests to the FastAPI application.
- SQLite: Stores plant information and historical sensor readings.

### Project Structure

A possible project structure is:

```text
raspberry-pi-soil-monitor/
├── README.md
├── main.py
├── sensors/
│   └── soil_sensor.py
├── indicators/
│   └── led_indicator.py
├── config.py
├── requirements.txt
├── tests/
│   └── test_soil_sensor.py
└── .gitignore
```

The structure may change as the project develops.

### Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Kornel-Ori/raspberry-pi-soil-monitor.git
cd raspberry-pi-soil-monitor
```

### 2. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

Once the required libraries have been added to `requirements.txt`, run:

```bash
pip install -r requirements.txt
```

### 4. Connect the hardware

Connect the soil moisture sensors, ADC if needed, and LEDs according to the selected hardware and GPIO pin configuration.

**Important:** Check the sensor and ADC voltage requirements before connecting them. Raspberry Pi GPIO pins use 3.3 V logic and are not 5 V tolerant.

### 5. Run the application

After implementing the main program, run:

```bash
python3 main.py
```

## Development Plan

- [ ] Select and test the soil moisture sensors.
- [ ] Connect and configure the ADC, if required.
- [ ] Read moisture values from a single sensor.
- [ ] Integrate multiple soil moisture sensors.
- [ ] Connect and test LED indicators.
- [ ] Implement moisture thresholds and status logic.
- [ ] Calibrate sensors using dry and moist soil.
- [ ] Test the complete system with multiple plants.
- [ ] Document the wiring and configuration.
- [ ] Add error handling and automated tests.

## Future Improvements

Potential future features include:

- A dashboard displaying readings from all sensors.
- Historical moisture data and graphs.
- Notifications when a plant needs watering.
- Wi-Fi-based monitoring from another device.
- Data logging to a file or database.
- Integration with an automatic watering system.

## Safety and Reliability

- Use appropriate current-limiting resistors with LEDs.
- Verify wiring before powering the circuit.
- Keep the Raspberry Pi and exposed electronics away from water and damp soil.
- Calibrate each sensor before setting moisture thresholds.
- Avoid leaving ordinary resistive moisture sensors powered continuously, as they may corrode more quickly.

## License

This project is developed for educational and personal use. A suitable open-source licence can be added as the project progresses.
