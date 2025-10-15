<!-- ========================= -->
<!--     SmartMart README       -->
<!-- ========================= -->

<h1 align="center">🛒 SmartMart</h1>

<p align="center">
  <i>“Bridging classic OS synchronization with modern real-time inventory management.”</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Frontend-React-blue?style=flat-square"/>
  <img src="https://img.shields.io/badge/Backend-Node.js-green?style=flat-square"/>
  <img src="https://img.shields.io/badge/Database-SQLite-orange?style=flat-square"/>
  <img src="https://img.shields.io/badge/RealTime-Socket.io-yellow?style=flat-square"/>
  <img src="https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square"/>
</p>

---

## 📘 About

**SmartMart** is a **real-time, AI-enhanced inventory management system** that modernizes the classic *Producer–Consumer problem* from Operating Systems.

Producers (suppliers) add items to the inventory buffer, while consumers (customers) remove them. Synchronization is maintained using **mutex locks** and **semaphores** to ensure safe concurrent access. A live React dashboard powered by **Socket.io** visualizes every change in real time, while AI-based analytics modules offer insights and optimization suggestions.

> 💡 *SmartMart turns OS synchronization theory into an interactive, modern web system.*

---

## 🛠️ Tech Stack

| Layer        | Technologies Used |
|--------------|------------------|
| **Frontend** | React, Socket.io-client, Lucide Icons |
| **Backend**  | Node.js, Express.js, Socket.io |
| **Database** | SQLite |
| **Auth**     | JWT + bcrypt |
| **Real-Time**| WebSockets (Socket.io) |
| **AI Engine**| Custom logic for monitoring & analytics |

---

## 🧩 Core OS Concepts Implemented

- 🧠 **Bounded Buffer** – Shared, finite buffer for inventory items  
- 🔄 **Producer Threads** – Simulated suppliers adding products  
- 🛍️ **Consumer Threads** – Simulated customers purchasing products  
- 🔐 **Mutex Locks** – Protect shared resources (critical section)  
- ⚙️ **Semaphores (`empty`, `full`)** – Control producer/consumer access  
- 🚦 **Critical Section Handling** – Prevents race conditions and data inconsistency  

---

## 🏗️ System Architecture

```text
React Frontend  <── Socket.io ──>  Node.js Backend  <── SQLite ──>  Database  
                              │
                              └── AI Engine (Monitoring & Analytics)
````

* **Frontend:** Interactive React dashboard with Lucide icons and smooth UI
* **Backend:** Express server with synchronization logic and real-time communication
* **Database:** SQLite for lightweight and persistent data storage
* **AI Engine:** Provides performance monitoring, utilization metrics, and optimization suggestions

---

## 🌟 Key Features

✅ Real-time producer–consumer simulation
✅ Mutex and semaphore synchronization logic
✅ AI-powered system monitoring and insights
✅ Secure login and registration using JWT
✅ Beautiful React UI with Lucide icons
✅ WebSocket-based real-time updates
✅ Detailed transaction and inventory analytics

---

## 🚀 Setup & Usage

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/smartmart.git
cd smartmart
```

### 2️⃣ Install and Run Backend

```bash
cd backend
npm install
node server.js
```

> Server runs at: **[http://localhost:5000](http://localhost:5000)**

### 3️⃣ Install and Run Frontend

```bash
cd ../frontend
npm install
npm run dev
```

> Client runs at: **[http://localhost:5173](http://localhost:5173)**

### 4️⃣ Explore SmartMart

* 🔑 Login / Register
* ➕ Add products as a producer
* 🛒 Purchase items as a consumer
* ⚡ Watch real-time updates with AI-driven insights

---

## 🔐 Authentication Flow

1. User registers or logs in
2. Backend verifies credentials and issues a **JWT token**
3. Token is stored securely in client storage
4. All protected routes and WebSocket communications require a valid token
5. Passwords are hashed using **bcrypt** for security

---

## 🧪 Testing & Validation

| Test Type               | Status | Notes                                |
| ----------------------- | ------ | ------------------------------------ |
| Unit Tests              | ✅ Pass | API endpoints verified               |
| Concurrency Stress Test | ✅ Pass | No race conditions or deadlocks      |
| WebSocket Communication | ✅ Pass | Stable real-time updates             |
| Authentication Tests    | ✅ Pass | JWT and bcrypt functioning correctly |
| AI Engine Analysis      | ✅ Pass | Metrics and suggestions consistent   |

---

## 🧭 Roadmap

📦 Add advanced analytics dashboard
📧 Email alerts for low stock
💳 Payment gateway (Razorpay) integration
🧮 ML-based demand prediction
🐳 Docker containerization
📱 Mobile version (React Native)

---

## 📦 Deliverables

* Full-stack real-time inventory management system
* AI-powered monitoring and analysis
* Secure authentication with JWT
* Interactive dashboard with live data visualization
* Documentation and deployment-ready structure

---

## 📈 Progress Overview

| Deliverable                     | Status      |
| ------------------------------- | ----------- |
| Backend Logic & Synchronization | ✅ Completed |
| Frontend Dashboard              | ✅ Completed |
| Authentication & JWT            | ✅ Completed |
| AI Engine                       | ✅ Completed |
| Testing & Validation            | ✅ Completed |
| Documentation                   | ✅ Completed |

---
