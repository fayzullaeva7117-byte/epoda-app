# 🌿 PasturePro — Yaylov Boshqaruv Tizimi

## 📁 Papka tuzilmasi
```
PastureProject/
├── app.py
├── requirements.txt
└── templates/
    ├── dashboard.html   ← Bosh sahifa
    ├── xarita.html      ← Xarita sahifasi
    └── detail.html      ← Yaylov detail sahifasi
```

## ⚙️ O'rnatish

### 1. MySQL bazasini tayyorlash (PhpMyAdmin)
1. PhpMyAdmin oching: http://localhost/phpmyadmin
2. Yangi baza yarating: **pasture_db**
3. Faqat shu — qolganini `app.py` o'zi yaratadi!

### 2. app.py da sozlamalar
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',       # sizning username
    'password': '',       # sizning parol (XAMPP da odatda bo'sh)
    'database': 'pasture_db'
}
```

### 3. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 4. Ishga tushirish
```bash
python app.py
```

Brauzerda oching: http://localhost:5001

## 🗺️ Sahifalar
- `/` — Dashboard (statistika, jadval, grafik)
- `/xarita` — OpenStreetMap xarita + sidebar
- `/yaylov/<id>` — Yaylov batafsil ma'lumoti
- `/yaylov/qoshish` — Yangi yaylov qo'shish (POST)
