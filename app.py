from flask import Flask, request
import subprocess, json

app = Flask(__name__)

# ======================
# HALAMAN UTAMA (UPLOAD)
# ======================
@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Analisis FYP by Killua</title>
<style>
body{
  margin:0;
  min-height:100vh;
  background:
    linear-gradient(rgba(80,0,120,.6),rgba(255,0,150,.6)),
    url('/bg') center/cover no-repeat;
  font-family:system-ui;
  display:flex;
  align-items:center;
  justify-content:center;
  color:white;
}
.card{
  width:90%;
  max-width:420px;
  background:rgba(0,0,0,.45);
  backdrop-filter:blur(10px);
  border-radius:22px;
  padding:24px;
}
h1{
  text-align:center;
  margin-bottom:20px;
}
label{
  display:block;
  padding:16px;
  border:2px dashed rgba(255,255,255,.4);
  border-radius:16px;
  text-align:center;
  margin-bottom:14px;
}
input{display:none}
button{
  width:100%;
  padding:16px;
  border:none;
  border-radius:16px;
  font-size:16px;
  font-weight:700;
  background:linear-gradient(135deg,#ff0080,#7928ca);
  color:white;
}
</style>
</head>
<body>
<div class='card'>
<h1>Analisis FYP<br><small>by Killua</small></h1>
<form action='/upload' method='post' enctype='multipart/form-data'>
<label>
Pilih Video
<input type='file' name='video' accept='video/*'>
</label>
<button type='submit'>Analisis Sekarang</button>
</form>
</div>
</body>
</html>
"""

# ======================
# BACKGROUND IMAGE
# ======================
@app.route("/bg")
def bg():
    return open("background.jpg", "rb").read()

# ======================
# AMBIL DURASI VIDEO
# ======================
def get_duration(path):
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        path
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE)
    data = json.loads(r.stdout)
    return float(data["format"]["duration"])

# ======================
# UPLOAD + HASIL ANALISIS
# ======================
@app.route("/upload", methods=["POST"])
def upload():
    video = request.files["video"]
    path = "video.mp4"
    video.save(path)

    duration = get_duration(path)

    score = 100
    notes = []
    tips = []

    # RULE DURASI
    if duration < 20:
        score -= 30
        notes.append("Video terlalu pendek")
        tips.append("Tambahkan isi atau storytelling")

    if duration > 35:
        score -= 30
        notes.append("Video terlalu panjang")
        tips.append("Potong ke 20–30 detik")

    if 20 <= duration <= 35:
        notes.append("Durasi ideal (20–35 detik)")
        tips.append("Durasi sudah aman untuk FYP")

    tips.append("Gunakan teks besar di 3 detik pertama")
    tips.append("Pastikan hook langsung ke inti")

    # ======================
    # HALAMAN HASIL (RAPI)
    # ======================
    return f"""
<!DOCTYPE html>
<html>
<head>
<meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>Hasil Analisis</title>
<style>
body{{
  margin:0;
  min-height:100vh;
  background:
    linear-gradient(rgba(80,0,120,.6),rgba(255,0,150,.6)),
    url('/bg') center/cover no-repeat;
  font-family:system-ui;
  display:flex;
  align-items:center;
  justify-content:center;
  color:white;
}}
.box{{
  width:90%;
  max-width:420px;
  background:rgba(0,0,0,.45);
  border-radius:22px;
  padding:22px;
}}
.score{{
  text-align:center;
  font-size:36px;
  font-weight:800;
  margin:12px 0;
}}
.section{{margin-top:16px}}
.section h3{{margin:0 0 8px;font-size:15px;opacity:.8}}
.item{{
  background:rgba(255,255,255,.08);
  padding:10px 12px;
  border-radius:12px;
  margin-bottom:8px;
  font-size:14px;
}}
</style>
</head>
<body>
<div class='box'>
  <div style='text-align:center'>
    <b>Analisis FYP</b><br>
    <small>by Killua</small>
  </div>

  <div class='score'>{score}/100</div>

  <div class='section'>
    <h3>Catatan</h3>
    {''.join([f"<div class='item'>• {n}</div>" for n in notes])}
  </div>

  <div class='section'>
    <h3>Saran AI</h3>
    {''.join([f"<div class='item'>• {t}</div>" for t in tips])}
  </div>
</div>
</body>
</html>
"""

# ======================
app.run(host="0.0.0.0", port=5000)
