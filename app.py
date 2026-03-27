from flask import Flask, render_template, request, jsonify
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__)

# ===== MA'LUMOTLAR BAZASI SOZLAMASI =====
# Lokal: localhost/XAMPP | Deploy (Railway): env variable orqali
DB_CONFIG = {
    'host':     os.environ.get('DB_HOST',     'localhost'),
    'user':     os.environ.get('DB_USER',     'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME',     'cattle_monitoring'),
    'charset':  'utf8mb4'
}

def get_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"❌ Baza xatosi: {e}")
        return None

def init_db():
    """Yetishmayotgan ustunlarni va demo ma'lumotlarni qo'shish"""
    conn = get_db()
    if not conn:
        print("❌ Bazaga ulanib bo'lmadi!")
        return
    cursor = conn.cursor()

    # yaylovlar jadvaliga yetishmayotgan ustunlar (agar yo'q bo'lsa)
    extra_cols = [
        ("latitude",  "ALTER TABLE yaylovlar ADD COLUMN latitude  DOUBLE DEFAULT 41.2995"),
        ("longitude", "ALTER TABLE yaylovlar ADD COLUMN longitude DOUBLE DEFAULT 69.2401"),
        ("holati",    "ALTER TABLE yaylovlar ADD COLUMN holati    VARCHAR(20) DEFAULT 'yaxshi'"),
    ]
    for col, sql in extra_cols:
        try:
            cursor.execute(sql)
            conn.commit()
        except Error:
            pass  # ustun allaqachon mavjud

    # cattle jadvaliga yetishmayotgan ustunlar
    cattle_cols = [
        ("status", "ALTER TABLE cattle ADD COLUMN status VARCHAR(20) DEFAULT 'sog\\'lom'"),
        ("weight", "ALTER TABLE cattle ADD COLUMN weight FLOAT DEFAULT 0"),
    ]
    for col, sql in cattle_cols:
        try:
            cursor.execute(sql)
            conn.commit()
        except Error:
            pass

    # Demo yaylov ma'lumotlari (agar bo'sh bo'lsa)
    cursor.execute("SELECT COUNT(*) FROM yaylovlar")
    if cursor.fetchone()[0] == 0:
        demo = [
            ("Shimoliy yaylov", "Toshkent", "Bekabad", 150.5, "Qumli", "Bug'doy", "Kanal", "O't yaylov", "Asosiy yaylov", 41.3995, 69.1401, "yaxshi"),
            ("Janubiy yaylov",  "Samarqand", "Jomboy", 200.0, "Loy",   "Beda",   "Quduq", "O't yaylov", "Qo'shimcha",   39.6500, 66.9650, "o'rtacha"),
            ("G'arbiy yaylov",  "Toshkent", "Chinoz",  80.0, "Shag'al","Yonca",  "Ariq",  "Yozgi",      "Mavsumiy",     41.0500, 68.7500, "yomon"),
            ("Sharqiy yaylov",  "Farg'ona", "Rishton", 320.0, "Unumdor","Aralash","Daryo","Asosiy",     "Katta yaylov", 40.3600, 71.2800, "yaxshi"),
        ]
        cursor.executemany("""
            INSERT INTO yaylovlar
              (nomi, region, district, area_ha, soil_type, vegetation_type, water_source, usage_type, description, latitude, longitude, holati)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, demo)
        conn.commit()

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ Ma'lumotlar bazasi tayyor")


# ============================================================
#  SAHIFALAR
# ============================================================

@app.route('/')
def dashboard():
    conn = get_db()
    stats = {
        'jami_chorva': 0, 'jami_yaylov': 0,
        'jami_hudud': 0,  'yaxshi': 0,
        'kasal': 0,       'sog_lom': 0
    }
    yaylovlar    = []
    chorva_stats = []
    iqlim_last   = None

    if conn:
        cursor = conn.cursor(dictionary=True)

        # Chorva statistikasi
        cursor.execute("SELECT COUNT(*) as c FROM cattle")
        stats['jami_chorva'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM cattle WHERE status='kasal'")
        stats['kasal'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM cattle WHERE status='sog\\'lom' OR status IS NULL")
        stats['sog_lom'] = cursor.fetchone()['c']

        # Yaylov statistikasi
        cursor.execute("SELECT COUNT(*) as c, ROUND(SUM(area_ha),1) as h FROM yaylovlar")
        row = cursor.fetchone()
        stats['jami_yaylov'] = row['c'] or 0
        stats['jami_hudud']  = row['h'] or 0

        cursor.execute("SELECT COUNT(*) as c FROM yaylovlar WHERE holati='yaxshi'")
        stats['yaxshi'] = cursor.fetchone()['c']

        # Yaylovlar ro'yxati
        cursor.execute("""
            SELECT y.*,
                   COUNT(DISTINCT c.cattle_id) as jami_chorva
            FROM yaylovlar y
            LEFT JOIN cattle c ON 1=1
            GROUP BY y.pasture_id
            ORDER BY y.pasture_id
        """)
        yaylovlar = cursor.fetchall()

        # Chorva jinsi bo'yicha grafik
        cursor.execute("""
            SELECT breed as nomi, COUNT(*) as jami
            FROM cattle
            GROUP BY breed
            ORDER BY jami DESC
        """)
        chorva_stats = cursor.fetchall()

        # Oxirgi iqlim ma'lumoti
        cursor.execute("""
            SELECT i.*, y.nomi as yaylov_nomi
            FROM iqlim_malumotlari i
            LEFT JOIN yaylovlar y ON i.pasture_id = y.pasture_id
            ORDER BY i.date DESC LIMIT 1
        """)
        iqlim_last = cursor.fetchone()

        cursor.close()
        conn.close()

    return render_template('dashboard.html',
        stats=stats,
        yaylovlar=yaylovlar,
        chorva_stats=chorva_stats,
        iqlim=iqlim_last
    )


@app.route('/xarita')
def xarita():
    conn = get_db()
    yaylovlar = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT y.*,
                   COUNT(DISTINCT c.cattle_id) as jami_chorva
            FROM yaylovlar y
            LEFT JOIN cattle c ON 1=1
            GROUP BY y.pasture_id
        """)
        yaylovlar = cursor.fetchall()
        cursor.close()
        conn.close()
    return render_template('xarita.html', yaylovlar=yaylovlar)


@app.route('/chorva')
def chorva_list():
    conn = get_db()
    chorva = []
    stats = {'jami': 0, 'erkak': 0, 'urg_oq': 0, 'kasal': 0}
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.*, y.nomi as yaylov_nomi
            FROM cattle c
            LEFT JOIN yaylovlar y ON 1=1
            ORDER BY c.cattle_id DESC
        """)
        chorva = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) as c FROM cattle")
        stats['jami'] = cursor.fetchone()['c']
        cursor.execute("SELECT COUNT(*) as c FROM cattle WHERE gender='male'")
        stats['erkak'] = cursor.fetchone()['c']
        cursor.execute("SELECT COUNT(*) as c FROM cattle WHERE gender='female'")
        stats['urg_oq'] = cursor.fetchone()['c']
        cursor.execute("SELECT COUNT(*) as c FROM cattle WHERE status='kasal'")
        stats['kasal'] = cursor.fetchone()['c']
        cursor.close()
        conn.close()
    return render_template('chorva.html', chorva=chorva, stats=stats)


@app.route('/yaylov/qoshish', methods=['GET', 'POST'])
def yaylov_qoshish():
    if request.method == 'POST':
        data = request.form
        conn = get_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO yaylovlar
                  (nomi, region, district, area_ha, soil_type, vegetation_type,
                   water_source, usage_type, description, latitude, longitude, holati)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                data.get('nomi',''),
                data.get('region',''),
                data.get('district',''),
                data.get('area_ha', 0),
                data.get('soil_type',''),
                data.get('vegetation_type',''),
                data.get('water_source',''),
                data.get('usage_type',''),
                data.get('description',''),
                data.get('lat', 41.2995),
                data.get('lng', 69.2401),
                data.get('holati','yaxshi')
            ))
            conn.commit()
            cursor.close()
            conn.close()
        return jsonify({'success': True})
    return jsonify({'success': False})


@app.route('/yaylov/<int:yid>')
def yaylov_detail(yid):
    conn = get_db()
    yaylov = None
    iqlim  = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM yaylovlar WHERE pasture_id=%s", (yid,))
        yaylov = cursor.fetchone()
        cursor.execute("""
            SELECT * FROM iqlim_malumotlari
            WHERE pasture_id=%s ORDER BY date DESC LIMIT 10
        """, (yid,))
        iqlim = cursor.fetchall()
        cursor.close()
        conn.close()
    return render_template('detail.html', yaylov=yaylov, iqlim=iqlim)


@app.route('/api/iqlim')
def api_iqlim():
    conn = get_db()
    data = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT i.*, y.nomi
            FROM iqlim_malumotlari i
            LEFT JOIN yaylovlar y ON i.pasture_id = y.pasture_id
            ORDER BY i.date DESC LIMIT 50
        """)
        data = cursor.fetchall()
        # date ni string ga o'girish
        for row in data:
            if row.get('date'):
                row['date'] = str(row['date'])
        cursor.close()
        conn.close()
    return jsonify(data)


@app.route('/api/chorva')
def api_chorva():
    conn = get_db()
    data = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM cattle ORDER BY cattle_id DESC LIMIT 100")
        data = cursor.fetchall()
        for row in data:
            if row.get('birth_date'):
                row['birth_date'] = str(row['birth_date'])
        cursor.close()
        conn.close()
    return jsonify(data)


@app.route('/api/yaylovlar')
def api_yaylovlar():
    conn = get_db()
    data = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM yaylovlar")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
    return jsonify(data)


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5001)
