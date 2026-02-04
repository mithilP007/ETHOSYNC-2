# 🛰️ ETHOSYNC-2: Ω-GELIN Logistics OS

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Stack: Next.js 14](https://img.shields.io/badge/Stack-Next.js%2014-blue)](https://nextjs.org/)
[![Backend: FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)](https://fastapi.tiangolo.com/)
[![Engine: RL--GELIN](https://img.shields.io/badge/Engine-RL--GELIN-purple)](https://github.com/mithilP007/ETHOSYNC-2)

**ETHOSYNC-2** (Powered by the Ω-GELIN Engine) is a futuristic, reinforcement learning-driven logistics orchestration platform. It replaces traditional "shortest-path" algorithms with a multi-layered **Ethical Resource Allocation** logic, ensuring life-critical medical supplies and perishable goods are prioritized with zero-latency deterministic reliability.

---

## 🌌 Core Philosophy: The Ethical Pivot
Most logistics systems only care about **Distance** and **Time**. **Ω-GELIN** cares about **Impact**. 
By mathematically quantifying the "Ethical Weight" of cargo, the system can make autonomous decisions to bypass traffic for an organ transplant while standard consumer goods wait in a lower-cost, safer buffer.

### 🧠 The Intelligence Stack
- **Layer 1: Deterministic Domain Filter**: High-speed keyword analysis for 10 specialized shipping domains.
- **Layer 2: Ethical Hierarchy Arbitration**: Maps domains to 5 non-negotiable priority levels (Critical to Low).
- **Layer 3: CPS Scoring Engine**: Generates a **Criticality Priority Score** used by the RL policy for optimal batching.
- **Layer 4: Contextual Routing**: Real-time adaptation to weather, infrastructure faults, and traffic.

---

## 🛠️ Key Features

- **🚀 Instant Optimistic UI**: Zero-latency priority prediction. The system classifies your shipment before the backend even returns a response.
- **🗺️ Real-Time Map Intelligence**: Integrated Google Maps SDK with live traffic-aware routing and automatic warehouse geolocation.
- **📉 CPS scoring System**: technical decimal-based scoring (0.0 - 1.0) providing high-granularity weights for the RL optimizer.
- **🌦️ Context-Aware Safety**: Automatically detects risk factors (Strike, Weather, Disruption) and re-routes cargo through the most reliable path.
- **💎 Glassmorphic Design**: A premium, high-fidelity UI built for modern logistics command centers.

---

## 📐 Scoring Formulas

### 1. Criticality Priority Score (CPS)
$$CPS = \sum(Domain\_Weight) + Priority\_Delta$$
*Determines the absolute ethical weight of the cargo.*

### 2. Road Reliability Score (RRS)
$$RRS = (T \times 0.4) + (D \times 0.3) + (W \times 0.2) + (I \times 0.1)$$
*Where T=Time, D=Delay Frequency, W=Weather Risk, I=Infrastructure Faults.*

---

## 🚀 Getting Started

### 1. Requirements
- Python 3.10+
- Node.js 18+
- Google Maps API Key

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
# Create .env with GOOGLE_MAPS_API_KEY
uvicorn main:app --reload --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
# Create .env.local with NEXT_PUBLIC_GOOGLE_MAPS_API_KEY
npm run dev
```

---

## 🏗️ Tech Architecture

- **Frontend**: Next.js (App Router), TypeScript, Framer Motion, Vanilla CSS.
- **Backend**: FastAPI (Asynchronous), Pydantic v2, SQLModel.
- **Intelligence**: Custom Deterministic Keyword Engine (Ω-GELIN v2), Mock RL-Policy Hooks.
- **Services**: Google Maps Platform (Directions, Geocoding, Places).

---

## 📜 License
Project Ω-GELIN is released under the **MIT License**. Distributed as open-source for the advancement of ethical AI in logistics.

---
*Built with ❤️ by [Mithil](https://github.com/mithilP007)*
