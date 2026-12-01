# Öğrenci Devam Takip Otomasyonu

PyQt6 ve SQLite kullanılarak geliştirilmiş masaüstü öğrenci devam takip uygulaması.

## Özellikler

- **Dashboard:** Toplam öğrenci, ders, yoklama sayısı, genel katılım oranı ve son 5 yoklama kaydı.
- **Öğrenci Yönetimi:** Öğrenci ekleme, listeleme, arama, güncelleme ve silme (CRUD).
- **Ders Yönetimi:** Ders ekleme, listeleme, arama, güncelleme ve silme (CRUD); toplam oturum ve izin verilen devamsızlık sayısını belirleme.
- **Yoklama Sistemi:** Öğrenci, ders ve tarihe göre katılım durumu (Present/Absent) kaydetme ve aynı gün mükerrer kaydı engelleme.
- **Raporlama:** Derse veya öğrenciye göre filtreleme, katılım yüzdesi ve devamsızlık risk durumu analizi.

## Veritabanı Yapısı (SQLite)

Uygulama 3 ilişkisel tablodan oluşmaktadır:

1. `students`: Öğrenci bilgileri (`id`, `student_no`, `first_name`, `last_name`, `created_at`)
2. `courses`: Ders bilgileri (`id`, `course_code`, `course_name`, `total_sessions`, `allowed_absences`, `created_at`)
3. `attendance`: Yoklama kayıtları (`id`, `student_id`, `course_id`, `attendance_date`, `status`)

## Kurulum ve Çalıştırma

1. Sanal ortamı oluşturun ve aktif edin:

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Gerekli kütüphaneleri yükleyin:

```bash
pip install -r requirements.txt
```

İsteğe bağlı olarak, uygulamayı başlatmadan önce örnek verileri ekleyin:

```bash
python seed_data.py
```

3. Uygulamayı başlatın:

```bash
python app/main.py
```
