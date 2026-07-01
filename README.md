# Pose Detection Camera Blur

Program Python yang menggunakan deteksi pose tangan untuk memblur tampilan kamera ketika 2 jari terdeteksi.

## Cara Kerja

- Program membuka kamera dan menampilkan video secara real-time
- Menggunakan MediaPipe untuk mendeteksi posisi tangan
- Ketika 2 jari terdeteksi, layar akan blur (tidak bisa melihat dengan jelas)
- Ketika jumlah jari selain 2 (0, 1, 3, 4, 5+), layar akan kembali jelas

## Instalasi Dependensi

Sebelum menjalankan program, instal dependensi yang diperlukan:

```bash
pip install opencv-python mediapipe pillow numpy
```

Atau gunakan file requirements.txt:

```bash
pip install -r requirements.txt
```

## Cara Menjalankan

```bash
python pose_blur_camera.py
```

## Fitur

- Deteksi 5 jari (ibu jari, telunjuk, jari tengah, jari manis, kelingking)
- Blur effect menggunakan Gaussian Blur
- GUI dengan Tkinter
- Real-time processing dengan threading
- Informasi status deteksi jari

## Kontrol

- Tutup jendela untuk menghentikan program
- Tunjukkan 2 jari ke kamera untuk mengaktifkan blur
- Tunjukkan jumlah jari lain untuk menonaktifkan blur

## Catatan

- Pastikan kamera sudah terhubung dan diizinkan digunakan
- Pencahayaan yang baik akan meningkatkan akurasi deteksi
- Jarak tangan ideal: 30-60 cm dari kamera