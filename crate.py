import subprocess, json, random, string, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True).strip()
    except subprocess.CalledProcessError:
        return ""

def random_suffix(n=6):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=n))

# --- LOGIN SEKALI SAJA DI AWAL ---
os.environ["PATH"] += r";C:\Users\user\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin"
print("🔑 Pastikan sudah login ke gcloud (browser muncul sekali)...")
run("gcloud auth login")
print("✅ Auth sukses, mulai buat project...\n")

file_path = os.path.join(os.getcwd(), "keys23.txt")
total_projects = 12
max_threads = 12 # ubah kalau mau lebih banyak paralel
services = "serviceusage.googleapis.com apikeys.googleapis.com generativelanguage.googleapis.com"

def create_project(i):
    project_id = f"cfpt-{i+1}-{random_suffix()}"
    print(f"[{project_id}] 🚀 Creating project...")

    run(f"gcloud projects create {project_id}")
    run(f"gcloud config set project {project_id}")
    run(f"gcloud auth application-default set-quota-project {project_id}")
    run(f"gcloud services enable {services} --project {project_id}")
    time.sleep(2)

    key_json = run(f"gcloud alpha services api-keys create --project {project_id} --display-name='gemini-key' --format=json")
    
    key = ""
    try:
        key_data = json.loads(key_json)
        key = key_data.get("keyString", "")
        if not key:
            for line in key_json.splitlines():
                if "keyString" in line:
                    key = line.split(":")[-1].strip().replace('"','').replace(',','')
                    break
    except:
        pass

    if key:
        with open(file_path, "a") as f:
            f.write(f"{key}\n")
        print(f"[{project_id}] ✅ Key saved: {key}")
    else:
        print(f"[{project_id}] ❌ Failed to get key")

# --- MULTITHREAD ---
with ThreadPoolExecutor(max_workers=max_threads) as executor:
    futures = [executor.submit(create_project, i) for i in range(total_projects)]
    for future in as_completed(futures):
        future.result()

print("\n🔥 Semua project selesai dibuat, cek keys.txt cok!")
# --- LOGOUT SETELAH SELESAI ---
accounts = run("gcloud auth list --format=value(account)")
if accounts:
    print(f"🔒 Ditemukan akun aktif: {accounts}")
    print("🧹 Logout semua akun...")
    run("gcloud auth revoke --all")
    run("gcloud auth application-default revoke")
else:
    print("✅ Tidak ada akun aktif, udah bersih!")

