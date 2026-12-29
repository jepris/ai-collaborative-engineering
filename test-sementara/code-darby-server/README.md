# Jarvis Server: bot Telegram 24 jam

Versi Jarvis untuk server Linux (VPS). Bot tetap menyala walau laptop mati, dan bisa dipakai dari Telegram di HP, desktop, atau web.

Folder ini berdiri sendiri. Versi laptop (Windows, mikrofon, jendela aplikasi) ada di `../jarvis-mvp` dan tidak diperlukan di server.

## Yang dibutuhkan

- VPS Ubuntu 24.04 dengan akses `sudo`. RAM 1 GB untuk teks saja, 2 GB untuk mencoba voice note, 4 GB supaya lega (perkiraan, belum diukur di VPS).
- Token bot dari @BotFather.
- API key Gemini dari https://aistudio.google.com/apikey (opsional).
- Domain **tidak** diperlukan. Bot mengambil pesan sendiri dari Telegram, jadi tidak ada port yang perlu dibuka.

## Pemasangan

Masuk ke server lewat SSH, lalu jalankan berurutan.

1. Pasang program yang dibutuhkan:

   ```bash
   sudo apt update && sudo apt install -y git nano python3-venv ffmpeg espeak-ng
   ```

2. Buat pengguna khusus, supaya bot tidak berjalan sebagai root:

   ```bash
   sudo adduser --system --group --home /opt/jarvis jarvis
   ```

3. Ambil kodenya:

   ```bash
   sudo -u jarvis git clone -b testing-tambahan-api-gemini https://github.com/jepris/ai-collaborative-engineering /opt/jarvis/repo
   ```

   ```bash
   cd /opt/jarvis/repo/test-sementara/code-darby-server
   ```

4. Pasang library Python:

   ```bash
   sudo -u jarvis python3 -m venv .venv
   ```

   ```bash
   sudo -u jarvis .venv/bin/pip install --no-cache-dir -r requirements.txt
   ```

5. Buat file `.env` yang hanya bisa dibaca bot, lalu isi token dan API key:

   ```bash
   sudo -u jarvis install -m 600 .env.example .env
   ```

   ```bash
   sudo -u jarvis nano .env
   ```

   Tulis nilainya tanpa spasi atau tanda kutip. Simpan dengan Ctrl+O, Enter, lalu Ctrl+X. `TELEGRAM_ALLOWED_USER_ID` boleh kosong dulu.

6. **Matikan bot di laptop.** Satu token hanya boleh dipakai satu bot. Lalu coba jalankan:

   ```bash
   sudo -u jarvis .venv/bin/python bot.py
   ```

   Tunggu "terhubung sebagai @...", kirim `/id` ke bot, lalu tekan Ctrl+C. Isi angka itu ke `TELEGRAM_ALLOWED_USER_ID` di `.env`. Selama kosong, bot menolak semua pesan selain `/id`.

7. Jadikan layanan yang menyala otomatis, termasuk setelah server restart:

   ```bash
   sudo cp jarvis-bot.service /etc/systemd/system/
   ```

   ```bash
   sudo systemctl daemon-reload && sudo systemctl enable --now jarvis-bot
   ```

8. Kirim "Siapa gua?" ke bot.

## Perintah harian

| Keperluan | Perintah |
|---|---|
| Cek status | `systemctl status jarvis-bot` |
| Lihat log | `sudo journalctl -u jarvis-bot -n 50` |
| Restart (wajib setelah mengubah `.env`) | `sudo systemctl restart jarvis-bot` |
| Matikan | `sudo systemctl stop jarvis-bot` |

Memperbarui kode, dari folder ini:

```bash
sudo -u jarvis git pull && sudo -u jarvis .venv/bin/pip install --no-cache-dir -r requirements.txt && sudo systemctl restart jarvis-bot
```

## Cara pakai

- `/chat`: balasan teks (awal). `/voice`: balasan suara. Pilihan kembali ke `/chat` setelah restart.
- "Siapa gua?", "Halo Jarvis", dan "Siapa kamu?" dijawab langsung. Teks lain dijawab Gemini jika API key terisi.
- Voice note maksimal 60 detik. Yang pertama lama, karena server mengunduh model Whisper `small` (beberapa ratus MB) ke `models/`.

## Kalau bermasalah

| Pesan di log | Tindakan |
|---|---|
| `Isi TELEGRAM_BOT_TOKEN` | Token di `.env` masih kosong |
| `Token ditolak Telegram` | Ganti token di `.env`, lalu restart. Bot sengaja tidak mencoba ulang |
| `membatasi request (429)` atau `Koneksi ke Telegram gagal` | Tunggu, bot mencoba lagi tiap 60 detik |
| `Conflict` | Bot dengan token yang sama masih berjalan di tempat lain |
| `Killed` atau `oom-kill` | RAM tidak cukup untuk Whisper, pakai teks saja atau tambah RAM |

## Catatan

- Jangan commit `.env` atau membagikan isinya. Token tidak ditulis ke log.
- Rekaman suara diproses di server lalu dihapus. Teksnya dikirim ke Google jika Gemini aktif; di paket gratis, Google dapat memakainya untuk mengembangkan produk.
- Suara balasan memakai espeak-ng: gratis dan ringan, tetapi terdengar seperti robot.
- Jarvis belum mengingat percakapan sebelumnya.
- Pesan yang masuk saat bot mati tidak dibalas setelah bot hidup lagi.
- Zona waktu WIB diatur di `TIMEZONE` dalam `gemini.py`.
- `commands.py`, `gemini.py`, dan `logsafe.py` adalah salinan dari `jarvis-mvp`. Perubahan di satu tempat perlu disalin ke tempat lain.

Tes: `.venv/bin/python -m unittest discover tests`
