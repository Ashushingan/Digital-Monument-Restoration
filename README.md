# Monument Restoration Platform

An AI-driven platform for damage detection and generative restoration of historical monuments. The application combines a modern Next.js user interface, a robust Node.js/Express backend queue system, and a Python-based FastAPI AI processing service powered by local machine learning models and Google Gemini.

---

## Architecture Overview

```mermaid
graph TD
    User([User / Browser]) -->|HTTP / WebSockets| FE[Next.js Frontend]
    FE -->|API Requests| BE[Express Backend API]
    BE -->|Store metadata| DB[(MongoDB)]
    BE -->|Enqueue job| Redis[(Redis Queue)]
    Worker[Queue Worker] -->|Listen to jobs| Redis
    Worker -->|Post processing request| AI[FastAPI AI Service]
    AI -->|Local ML Inference / Gemini API| AI
    AI -->|Upload results| Cloudinary[Cloudinary Storage]
    AI -->|Return result| Worker
    Worker -->|Update status / database| DB
```

The project is structured into three main microservices:
1. **Frontend (`frontend./frontend`)**: A Next.js web interface for uploading images, selecting damage types, interacting with masks, viewing processing logs, and downloading restored results.
2. **Backend & Worker (`backend./backend`)**: An Express server that handles upload endpoints, job submission, status tracking, database persistence (MongoDB), and job distribution via a Redis-backed queue worker.
3. **AI Service (`ai-service`)**: A FastAPI Python service that runs OpenCV/PyTorch image processing pipelines, local deep learning models (SegFormer, ControlNet, Stable Diffusion Inpainting, CLIP), and Gemini Vision API to restore images.

---

## Prerequisites

Make sure the following are installed on your device:
- **Git** (for version control)
- **Docker** (to run MongoDB and Redis)
- **Node.js** (v18+ recommended)
- **Python 3.10+** (v3.10 - v3.12 recommended) and `pip`

---

## Setup & Installation

Follow these steps to set up the project on a new device:

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd mini_project
```

### 2. Configure Environment Variables
You need to copy the configuration templates and fill in your credentials (like Cloudinary and Google Gemini API keys):

*   **Backend configuration**:
    ```bash
    cp backend./backend/.env.example backend./backend/.env
    ```
    *Open `backend./backend/.env` and replace `your_cloudinary_*` with your Cloudinary credentials.*

*   **AI Service configuration**:
    ```bash
    cp ai-service/.env.example ai-service/.env
    ```
    *Open `ai-service/.env` and replace the credentials with your Google Gemini API key and Cloudinary keys.*

*   **Frontend configuration**:
    ```bash
    cp frontend./frontend/.env.local.example frontend./frontend/.env.local
    ```

---

### 3. Install Dependencies

You need to install packages for each service:

#### A. Backend API & Worker
```bash
cd backend./backend
npm install
cd ../..
```

#### B. Frontend
```bash
cd frontend./frontend
npm install
cd ../..
```

#### C. AI Service (Python)
Create a Python virtual environment and install the required machine learning packages:
```bash
cd ai-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
```

---

## Running the Application

For convenience, startup and teardown shell scripts are provided in the root directory.

### Start all services
Run the startup script. It will automatically check for and start MongoDB and Redis Docker containers, start the backend, worker, AI service, and frontend in the background, and tail all service logs:
```bash
chmod +x start.sh stop.sh
./start.sh
```

Once running:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **AI Service**: http://localhost:8000
- **Logs**: Saved in `./logs/`

*Note: The AI Service downloads model weights (Stable Diffusion, ControlNet, SegFormer, CLIP) on its very first run, which may take several minutes depending on your internet connection. Subsequent startups will use cached models instantly.*

### Stop all services
To stop the services, press `Ctrl+C` in the terminal running `start.sh`, or run:
```bash
./stop.sh
```
This terminates all backend, worker, frontend, and Python processes.
