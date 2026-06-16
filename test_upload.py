import requests
import json
import time

url = "http://localhost:5000"
file_path = "ai-service/venv/lib/python3.12/site-packages/skimage/data/camera.png"

# 1. Upload
with open(file_path, "rb") as f:
    files = {"image": ("camera.png", f, "image/png")}
    r = requests.post(f"{url}/api/upload", files=files)
    
print("Upload:", r.status_code, r.text)
if r.status_code != 200:
    exit(1)
    
original_url = r.json()["original_url"]

# 2. Process
r = requests.post(f"{url}/api/process", json={"original_url": original_url})
print("Process:", r.status_code, r.text)
if r.status_code != 200:
    exit(1)

job_id = r.json()["job_id"]

# 3. Poll Status
while True:
    r = requests.get(f"{url}/api/status/{job_id}")
    status = r.json()["status"]
    print("Status:", status)
    if status in ["completed", "failed"]:
        print(r.text)
        break
    time.sleep(2)
