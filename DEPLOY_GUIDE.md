# 🚀 PasturePro — Railway.app ga Deploy Qilish

## Kerakli narsalar
- GitHub akkaunt: https://github.com
- Railway akkaunt: https://railway.app (GitHub bilan kirish)

---

## 1-QADAM: GitHub ga yuklash

### GitHub Desktop (oson yo'l):
1. https://desktop.github.com — yuklab o'rnating
2. "Create New Repository" → papka: `PastureProject`
3. "Publish Repository" → nomini yozing (masalan: `epoda-app`)
4. ✅ Tugadi — kod GitHub da!

### Yoki terminal orqali:
```bash
cd D:\Manzura\PycharmProject\PastureProject
git init
git add .
git commit -m "first commit"
git remote add origin https://github.com/SIZNING_USERNAME/epoda-app.git
git push -u origin main
```

---

## 2-QADAM: Railway da loyiha ochish

1. https://railway.app ga kiring
2. "New Project" → "Deploy from GitHub repo"
3. Sizning `epoda-app` reponi tanlang
4. Railway avtomatik build boshlaydi ✅

---

## 3-QADAM: MySQL baza qo'shish

Railway da baza ham bepul:

1. Loyiha ichida → "+ New" → "Database" → "MySQL"
2. MySQL service ochilgach → "Variables" tabiga bosing
3. Quyidagi ma'lumotlarni ko'rasiz:
   - MYSQL_HOST
   - MYSQL_USER
   - MYSQL_PASSWORD
   - MYSQL_DATABASE

---

## 4-QADAM: Environment Variables sozlash

1. Railway da Flask ilovangizni bosing
2. "Variables" tabiga o'ting
3. Quyidagilarni qo'shing:

| Variable nomi | Qiymati (MySQL dan ko'chiring) |
|--------------|-------------------------------|
| DB_HOST      | (MYSQL_HOST dan)              |
| DB_USER      | (MYSQL_USER dan)              |
| DB_PASSWORD  | (MYSQL_PASSWORD dan)          |
| DB_NAME      | railway (yoki cattle_monitoring) |

---

## 5-QADAM: Ma'lumotlar bazasini ko'chirish

Lokal bazangizni Railway ga ko'chirish:

1. PhpMyAdmin → `cattle_monitoring` → **Export** → SQL format
2. Railway MySQL → **Connect** → TablePlus yoki phpMyAdmin bilan ulan
3. Export qilingan `.sql` faylni **Import** qiling

---

## Natija

Deploy muvaffaqiyatli bo'lgach Railway sizga manzil beradi:
```
https://epoda-app.up.railway.app
```

Bu manzilni istaganingizga yuboring — ular istalgan qurilmadan ochishi mumkin! 🌐

---

## Muammolar bo'lsa

Railway → loyiha → "Deployments" → "View Logs" — xatolarni ko'rasiz.

Umumiy xatolar:
- `ModuleNotFoundError` → requirements.txt ga kutubxona qo'shing
- `Connection refused` → DB_HOST env variable noto'g'ri
