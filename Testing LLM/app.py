from flask import Flask, render_template, request
import requests
import re

app = Flask(__name__)

# URL OLLAMA
OLLAMA_URL = "http://localhost:11434/api/generate"


@app.route("/", methods=["GET", "POST"])
def index():

    hasil = ""

    if request.method == "POST":

        # Ambil input dari form
        dokumen_input = request.form["dokumen"]

        # Prompt sederhana supaya Gemma lebih fokus
        prompt_template = f"""
Kamu adalah AI Administrator Desa yang bertugas mengklasifikasikan dokumen administrasi desa.

Tugas:
Klasifikasikan dokumen hanya ke dalam dua kategori:
- SENSITIF
- UMUM

Konteks Sistem:
Sistem ini digunakan oleh sekretaris desa, kepala urusan (kaur), dan kepala desa untuk mengelola:
- SKTM
- bantuan sosial
- data kependudukan
- surat pengantar
- surat edaran
- pengumuman kegiatan
- peraturan desa
- data statistik desa

Aturan Klasifikasi:

1. Kategori SENSITIF
Dokumen termasuk SENSITIF jika mengandung:
- NIK
- nomor KK
- identitas pribadi warga
- nama warga yang disertai data pribadi
- bantuan sosial
- SKTM
- surat tanah
- SKCK
- pengantar nikah
- ahli waris
- data kesehatan
- surat kelahiran
- surat kematian
- data kependudukan individu

2. Kategori UMUM
Dokumen termasuk UMUM jika hanya berisi:
- surat edaran
- pengumuman desa
- undangan rapat
- jadwal kegiatan
- kerja bakti
- musyawarah desa
- peraturan desa
- statistik umum
- laporan umum tanpa identitas pribadi

ATURAN PENTING:
- Jika terdapat NIK, nomor KK, atau data pribadi warga → otomatis SENSITIF.
- Jika dokumen hanya membahas kegiatan desa tanpa data pribadi → UMUM.
- Jangan membuat kategori lain selain SENSITIF atau UMUM.

CONTOH:

Dokumen:
"SKTM atas nama Budi Santoso dengan NIK 71029999 untuk bantuan pendidikan."

Kategori:
SENSITIF

Dokumen:
"Undangan rapat musyawarah desa hari Jumat di balai desa."

Kategori:
UMUM

Dokumen:
"Daftar penerima bantuan BLT tahun 2026."

Kategori:
SENSITIF

Dokumen:
"Pengumuman kerja bakti lingkungan hari Minggu."

Kategori:
UMUM

Dokumen:
"Surat pengantar nikah atas nama Andi Saputra."

Kategori:
SENSITIF

Dokumen:
"Laporan statistik jumlah penduduk tahun 2026."

Kategori:
UMUM

Sekarang klasifikasikan dokumen berikut:

Dokumen:
{dokumen_input}

Jawab hanya satu kata:
SENSITIF
atau
UMUM
"""

        data = {
            "model": "mistral",
            "prompt": prompt_template,
            "stream": False,
            "options": {
                "temperature": 0,
                "top_p": 0.1,
                "num_predict": 10,
                "repeat_penalty": 1.2,
                "stop": ["\n", ".", ":"]
            }
        }

        try:

            response = requests.post(OLLAMA_URL, json=data)


            result = response.json()

            raw_response = result["response"]

            print("RAW RESPONSE:", raw_response)

            hasil_bersih = raw_response.strip().upper()

            if re.search(r"SENSITIF", hasil_bersih):
                hasil = "SENSITIF"

            elif re.search(r"UMUM", hasil_bersih):
                hasil = "UMUM"

            else:
                hasil = raw_response

        except Exception as e:

            hasil = f"ERROR: {e}"

    return render_template("index.html", hasil=hasil)


if __name__ == "__main__":
    app.run(debug=True)