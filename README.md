# Di Balik Kenyataan

Sistem produksi dokumenter animasi sinematik 2.5D untuk YouTube.

## Tujuan

Membangun alur kerja modular yang membantu menghasilkan video dokumenter berbahasa Indonesia dengan visual yang mengikuti narasi, ritme yang bervariasi, serta pemeriksaan kualitas otomatis.

## Episode pertama

**Jika Seluruh Manusia Tiba-Tiba Menghilang, Apa yang Terjadi pada Bumi?**

Durasi sasaran: 15 menit. Format akhir sasaran: MP4, 1920×1080, 16:9.

## Prinsip editorial

- Bedakan fakta yang sudah mapan, proyeksi ilmiah, hipotesis, dan hal yang belum diketahui.
- Jangan menyajikan spekulasi sebagai kepastian.
- Pastikan visualisasi ilmiah tidak menyesatkan.
- Pilih teknik visual berdasarkan isi adegan; hindari pengulangan gambar diam yang monoton.
- Periksa kesesuaian narasi dan visual, tempo, audio, format, serta sumber aset dan lisensinya.

## Rencana teknologi

- Claude Free melalui situs web untuk membantu naskah, storyboard, dan arahan kreatif. Penggunaan dilakukan secara manual; Claude API tidak diasumsikan gratis.
- GitHub sebagai pusat kode, dokumentasi, dan aset.
- GitHub Actions untuk menjalankan proses otomatis.
- Python dan Pillow untuk pengolahan serta pembuatan visual.
- FFmpeg untuk penyusunan animasi, audio, dan video.

## Prinsip biaya dan keamanan

- Utamakan perangkat lunak dan aset yang legal serta gratis.
- Jangan menambahkan API berbayar, langganan, atau layanan berbayar tanpa persetujuan.
- Jangan menyimpan kata sandi, token, atau kunci API di dalam repositori.
- Uji proses dengan video pendek sebelum mencoba render 15 menit.
- Jangan mengubah repositori proyek lain sebagai bagian dari proyek ini.

## Rencana pembangunan

1. Fondasi repositori dan dokumentasi.
2. Struktur proyek dan pemeriksaan konfigurasi.
3. Mesin naskah dan storyboard.
4. Mesin visual 2.5D dan gerakan kamera.
5. Mesin audio dan penyuntingan.
6. Otomatisasi GitHub Actions.
7. Pengujian kualitas dan ekspor video.

## Status

Tahap awal: fondasi repositori. Komponen produksi akan ditambahkan dan diuji secara bertahap.
