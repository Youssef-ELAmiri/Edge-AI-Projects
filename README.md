# 🚦 Smart Traffic Edge
### Edge AI-Based Intelligent Traffic Monitoring System

<p align="center">
  **An Embedded AI Solution for Real-Time Vehicle Detection, Tracking and Traffic Monitoring**
</p>

---

## 📌 Project Overview

**Smart Traffic Edge** is an Edge AI project designed to develop an intelligent traffic monitoring system capable of detecting, classifying, and tracking vehicles directly on an embedded platform.

The system leverages Deep Learning and Computer Vision to analyze traffic video streams in real time, extract traffic statistics, and transmit relevant information to a remote monitoring dashboard.

Unlike traditional cloud-based AI solutions, this project focuses on **Edge Computing**, performing AI inference locally on a Raspberry Pi 5 to reduce latency, network dependency, and data transmission.

The main objective is to demonstrate how embedded AI can be deployed in real-world Intelligent Transportation Systems (ITS).

## 🎯 Main Objectives

- Real-time vehicle detection and classification.
- Multi-object tracking across video frames.
- Edge AI deployment on Raspberry Pi 5.
- Traffic density estimation and congestion monitoring.
- Real-time communication using MQTT.
- Remote visualization through an interactive dashboard.
- Optimization of AI inference for resource-constrained hardware.

## 🏗️ System Architecture

The system is organized into four main layers:

1. **Video Acquisition:** Capturing traffic video streams using a camera.
2. **Edge AI Processing:** Detecting and classifying road users using YOLO.
3. **Object Tracking & Data Processing:** Tracking detected vehicles and calculating traffic indicators.
4. **Communication & Visualization:** Publishing traffic statistics through MQTT and displaying them on a dashboard.

```text
             Traffic Camera
                   |
                   v
          Video Acquisition
                   |
                   v
          Raspberry Pi 5
             (Edge AI)
                   |
                   v
          YOLO Object Detection
                   |
                   v
           ByteTrack Tracking
                   |
                   v
         Traffic Data Processing
                   |
                   v
              MQTT Broker
                   |
                   v
          Monitoring Dashboard
              (Streamlit)
```

## 🧠 AI & Computer Vision

### Object Detection

The project uses YOLO-based object detection models trained on a customized version of the **UA-DETRAC dataset**.

The model is designed to recognize five classes:

| Class ID | Object Class |
|---|---|
| 0 | Bus |
| 1 | Car |
| 2 | Truck |
| 3 | Van |
| 4 | Pedestrian |

### Multi-Object Tracking

**ByteTrack** is integrated to maintain object identities across consecutive video frames.

This allows the system to:
- Assign unique IDs to detected objects.
- Track vehicle movements.
- Avoid counting the same vehicle in every frame.
- Generate traffic statistics based on tracked objects.

## 💻 Hardware & Embedded Platform

| Component | Technology |
|---|---|
| Embedded platform | Raspberry Pi 5 |
| Camera | Raspberry Pi Camera Module (OV5647) |
| AI inference | ONNX Runtime / Ultralytics |
| Operating system | Raspberry Pi OS |
| Programming language | Python |

## ⚙️ Software & Technologies

| Category | Technologies |
|---|---|
| Programming | Python |
| Deep Learning | YOLO, PyTorch |
| Computer Vision | OpenCV |
| Object Tracking | ByteTrack |
| AI Deployment | ONNX Runtime |
| Communication | MQTT, Paho-MQTT |
| Messaging Broker | Mosquitto |
| Dashboard | Streamlit |
| Dataset | UA-DETRAC |
| Embedded AI | Raspberry Pi 5 |
| Version Control | Git & GitHub |

## 📊 Traffic Monitoring Dashboard

The monitoring dashboard provides a visualization interface for traffic information received from the embedded system.

Main functionalities include:

- Real-time traffic statistics.
- Vehicle counting by category.
- Traffic density monitoring.
- Congestion detection and alerts.
- Visualization of traffic conditions.

## 📡 Communication Architecture

The system uses the MQTT protocol to exchange information between the Raspberry Pi and the monitoring dashboard.

Example MQTT configuration:

```python
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQ
