from flask import Flask, request, redirect, url_for, session, jsonify, render_template_string, flash
import sqlite3
import os
from datetime import datetime

current_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.secret_key = 'super_secret_key_for_university_library_final_fixed_v8'

# --- 1. CSS СТИЛЬДЕРІ ---
COMMON_CSS = """
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; }
header { padding: 15px 30px; display: flex; justify-content: space-between; align-items: center; color: white; }
header a { color: white; text-decoration: none; margin-left: 15px; font-weight: 500; }
.container { max-width: 1100px; margin: 30px auto; padding: 25px; background: white; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); }
table { width: 100%; border-collapse: collapse; margin-top: 20px; margin-bottom: 30px; border-radius: 8px; overflow: hidden; }
th, td { padding: 14px; border: 1px solid #eef2f5; text-align: left; }
input, select { padding: 10px; margin: 8px 0; width: 100%; box-sizing: border-box; border: 1px solid #ccc; border-radius: 6px; }
.badge { padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 12px; display: inline-block; }
.status-pending { background-color: #ffeaa7; color: #d35400; }
.status-approved { background-color: #d4edda; color: #155724; }
.status-rejected { background-color: #f8d7da; color: #721c24; }
.status-returned { background-color: #dff9fb; color: #0984e3; }
.btn { display: inline-block; padding: 10px 16px; color: white; text-decoration: none; border: none; border-radius: 6px; cursor: pointer; font-weight: 500; transition: background 0.2s; }
.btn-approve { background-color: #2ecc71; margin-right: 5px; }
.btn-approve:hover { background-color: #27ae60; }
.btn-reject { background-color: #e74c3c; }
.btn-reject:hover { background-color: #c0392b; }
.alert-error { padding: 12px; background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; border-radius: 6px; margin-bottom: 15px; font-weight: bold; }
.alert-success { padding: 12px; background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; border-radius: 6px; margin-bottom: 15px; font-weight: bold; }
"""

ADMIN_CSS = COMMON_CSS + """
body { background-color: #1e272e; color: #f5f6fa; }
header { background-color: #2f3640; border-bottom: 3px solid #718093; }
.container { background: #2f3640; color: white; }
th { background-color: #718093; color: white; }
td { border-color: #4b5563; }
"""

MANAGER_CSS = COMMON_CSS + """
body { background-color: #fdfaf6; color: #2c3e50; }
header { background-color: #e67e22; }
th { background-color: #d35400; color: white; }
.container { border-top: 5px solid #e67e22; }
"""

LIBRARIAN_CSS = COMMON_CSS + """
body { background-color: #f4fbf7; color: #2d3748; }
header { background-color: #2ecc71; }
th { background-color: #27ae60; color: white; }
.container { border-top: 5px solid #2ecc71; }
.btn-lib { background: #2ecc71; }
.btn-lib:hover { background: #27ae60; }
"""

USER_CSS = COMMON_CSS + """
body { background-color: #f8fafc; color: #1e293b; }
header { background-color: #3b82f6; }
th { background-color: #1e3a8a; color: white; }
.btn-user { background: #3b82f6; }
.btn-user:hover { background: #2563eb; }
"""

# --- 2. HTML ИНТЕРФЕЙСТЕРІ ---
LOGIN_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Кіру</title><style>{USER_CSS}</style></head>
<body>
<header><span style="font-size:20px; font-weight:bold;">📚 UniLibrary</span></header>
<div class="container" style="max-width: 400px; margin-top: 100px;">
    <h2>Жүйеге кіру</h2>
    <form method="POST">
        <label>Логин:</label><input type="text" name="username" required>
        <label>Құпия сөз:</label><input type="password" name="password" required>
        <button type="submit" class="btn btn-user" style="width:100%; margin-top:10px;">Кіру</button>
    </form>
    <p style="text-align:center;">Аккаунт жоқ па? <a href="/register" style="color:#3b82f6;">Тіркелу</a></p>
</div>
</body>
</html>
"""

REGISTER_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Тіркелу</title><style>{USER_CSS}</style></head>
<body>
<header><span style="font-size:20px; font-weight:bold;">📚 UniLibrary</span></header>
<div class="container" style="max-width: 400px; margin-top: 50px;">
    <h2>Жүйеге тіркелу</h2>
    <form method="POST">
        <label>Толық аты-жөніңіз:</label><input type="text" name="full_name" required>
        <label>Логин:</label><input type="text" name="username" required>
        <label>Құпия сөз:</label><input type="password" name="password" required>
        <label>Рөліңізді таңдаңыз:</label>
        <select name="role">
            <option value="Student">Student (Студент)</option>
            <option value="Teacher">Teacher (Мұғалім)</option>
        </select>
        <button type="submit" class="btn btn-user" style="width:100%; margin-top:10px;">Тіркелу</button>
    </form>
    <p style="text-align:center;"><a href="/login" style="color:#3b82f6;">Кіру бетіне қайту</a></p>
</div>
</body>
</html>
"""

STUDENT_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Студент кабинеті</title><style>{USER_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">🎓 Студенттік Портал</span>
    <div><span>Сәлем, {{{{ session['user']['full_name'] }}}}</span><a href="/logout">Шығу</a></div>
</header>
<div class="container">
    <h2>Студенттің жеке кабинеті</h2>
    <div style="margin:20px 0; background:#f1f5f9; padding:15px; border-radius:8px;">
        <h3>Кітаптарды іздеу (API Requests)</h3>
        <input type="text" id="searchInput" placeholder="Кітап атын немесе авторын жазып іздеңіз..." style="width:78%; display:inline-block; margin-right:10px;">
        <button onclick="searchBooks()" class="btn btn-user" style="width:18%;">Іздеу</button>
    </div>

    <h3>📚 Қолжетімді университет кітаптары</h3>
    <div style="max-height: 250px; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 8px;">
        <table>
            <thead style="position: sticky; top: 0; background: #1e3a8a;"><tr><th>Атауы</th><th>Авторы</th><th>ISBN</th><th>Әрекет</th></tr></thead>
            <tbody id="booksTableBody">
                {{% for b in books %}}
                <tr><td>{{{{ b.title }}}}</td><td>{{{{ b.author }}}}</td><td>{{{{ b.isbn }}}}</td><td><a href="/student/order/{{{{ b.id }}}}" class="btn btn-user">Алуға өтінім беру</a></td></tr>
                {{% endfor %}}
            </tbody>
        </table>
    </div>

    <h3 style="margin-top:40px; color:#1e3a8a;">📋 Менің кітап алуға берген өтінімдерім</h3>
    <table>
        <thead><tr><th>Кітап атауы</th><th>Өтінім берілген уақыт</th><th>Күйі (Статус)</th></tr></thead>
        <tbody>
            {{% for o in my_orders %}}
            <tr>
                <td><strong>{{{{ o.title }}}}</strong></td>
                <td><code>{{{{ o.order_date }}}}</code></td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <span class="badge status-pending">⏳ Күтілуде</span>
                    {{% elif o.status == 'Бекітілді' %}}
                    <span class="badge status-approved">✅ Қолында (Бекітілді)</span>
                    {{% elif o.status == 'Қабылданбады' %}}
                    <span class="badge status-rejected">❌ Қабылданбады</span>
                    {{% else %}}
                    <span class="badge status-returned">🔵 Қайтарылды</span>
                    {{% endif %}}
                </td>
            </tr>
            {{% else %}}
            <tr><td colspan="3" style="text-align:center; color:gray;">Сіз әлі ешқандай кітапқа өтінім берген жоқсыз.</td></tr>
            {{% endfor %}}
        </tbody>
    </table>
</div>
<script>
async function searchBooks() {{
    const q = document.getElementById('searchInput').value;
    const res = await fetch('/api/books?search=' + encodeURIComponent(q));
    const books = await res.json();
    const tbody = document.getElementById('booksTableBody');
    tbody.innerHTML = '';
    books.forEach(b => {{
        tbody.innerHTML += "<tr><td>" + b.title + "</td><td>" + b.author + "</td><td>" + b.isbn + "</td><td><a href='/student/order/" + b.id + "' class='btn btn-user'>Алуға өтінім беру</a></td></tr>";
    }});
}}
</script>
</body>
</html>
"""

ORDER_FORM_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Өтінімді толтыру</title><style>{USER_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">📚 Өтінімді ресімдеу</span>
    <a href="/">Артқа қайту</a>
</header>
<div class="container" style="max-width: 500px;">
    <h2>Кітап алу үшін мәліметтерді толтырыңыз</h2>
    <p>Сұратылған кітап: <strong>{{{{ book.title }}}}</strong> ({{{{ book.author }}}})</p>
    <p>Қордағы қолжетімді саны: <span style="color:#2ecc71; font-weight:bold;">{{{{ book.available_copies }}}} дана</span></p>
    
    {{% if book.available_copies > 0 %}}
    <form method="POST">
        <label>Аты-жөніңіз (Толық):</label>
        <input type="text" name="student_name" value="{{{{ session['user']['full_name'] }}}}" required>
        
        <label>Тобыңыз (Группа, мысалы: ВТиПО-21):</label>
        <input type="text" name="group_name" placeholder="Мысалы: ИС-22К" required>
        
        <label>Телефон нөміріңіз:</label>
        <input type="text" name="phone_number" placeholder="+7 (707) 123-4567" required>
        
        <button type="submit" class="btn btn-user" style="width:100%; margin-top:15px;">Өтінімді жіберу</button>
    </form>
    {{% else %}}
    <div class="alert-error" style="text-align:center; margin-top:20px;">Кешіріңіз, бұл кітаптың барлық данасы қолданыста. Қазіргі уақытта алу мүмкін емес!</div>
    {{% endif %}}
</div>
</body>
</html>
"""

TEACHER_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Мұғалім кабинеті</title><style>{USER_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">🏛️ Оқытушылар Кабинеті</span>
    <div><span>Қош келдіңіз, {{{{ session['user']['full_name'] }}}}</span><a href="/logout">Шығу</a></div>
</header>
<div class="container">
    <h2>Мұғалімнің жеке жұмыс кеңістігі</h2>
    <h3>📚 Әдебиеттер мен ғылыми еңбектер каталогы</h3>
    <div style="max-height: 250px; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 8px;">
        <table>
            <thead style="position: sticky; top: 0; background: #1e3a8a;"><tr><th>Кітап аты</th><th>Авторы</th><th>ISBN</th><th>Әрекет</th></tr></thead>
            <tbody>
                {{% for b in books %}}
                <tr><td>{{{{ b.title }}}}</td><td>{{{{ b.author }}}}</td><td>{{{{ b.isbn }}}}</td><td><a href="/student/order/{{{{ b.id }}}}" class="btn btn-user">Алуға өтінім беру</a></td></tr>
                {{% endfor %}}
            </tbody>
        </table>
    </div>

    <h3 style="margin-top:40px; color:#1e3a8a;">📋 Менің кітап алуға берген өтінімдерім</h3>
    <table>
        <thead><tr><th>Кітап атауы</th><th>Өтінім берілген уақыт</th><th>Күйі (Статус)</th></tr></thead>
        <tbody>
            {{% for o in my_orders %}}
            <tr>
                <td><strong>{{{{ o.title }}}}</strong></td>
                <td><code>{{{{ o.order_date }}}}</code></td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <span class="badge status-pending">⏳ Күтілуде</span>
                    {{% elif o.status == 'Бекітілді' %}}
                    <span class="badge status-approved">✅ Қолында (Бекітілді)</span>
                    {{% elif o.status == 'Қабылданбады' %}}
                    <span class="badge status-rejected">❌ Қабылданбады</span>
                    {{% else %}}
                    <span class="badge status-returned">🔵 Қайтарылды</span>
                    {{% endif %}}
                </td>
            </tr>
            {{% else %}}
            <tr><td colspan="3" style="text-align:center; color:gray;">Сіз әлі ешқандай кітапқа өтінім берген жоқсыз.</td></tr>
            {{% endfor %}}
        </tbody>
    </table>
</div>
</body>
</html>
"""

LIBRARIAN_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Кітапханашы панелі</title><style>{LIBRARIAN_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">🌿 UniLibrary (Кітапханашы)</span>
    <a href="/logout">Шығу</a>
</header>
<div class="container">
    
    <h2 style="color:#27ae60;">🔄 Студенттерден кітаптарды қайтаруды қабылдау журналы</h2>
    <table>
        <thead style="background:#27ae60; color:white;">
            <tr><th>Деректері (Аты, Тобы, Тел)</th><th>Рөлі</th><th>Кітап атауы</th><th>Берілген уақыт</th><th>Күйі</th><th>Әрекет</th></tr>
        </thead>
        <tbody>
            {{% for o in active_orders %}}
            <tr>
                <td>
                    <strong>{{{{ o.student_name or o.full_name }}}}</strong><br>
                    <small style="color:gray;">Тобы: {{{{ o.group_name or '-' }}}} | Тел: {{{{ o.phone_number or '-' }}}}</small>
                </td>
                <td>{{{{ o.role }}}}</td>
                <td>«{{{{ o.title }}}}»</td>
                <td><code>{{{{ o.order_date }}}}</code></td>
                <td>
                    {{% if o.status == 'Бекітілді' %}}
                    <span class="badge status-approved">✅ Студентте (Оқуда)</span>
                    {{% else %}}
                    <span class="badge status-returned">🔵 Қайтарылды</span>
                    {{% endif %}}
                </td>
                <td>
                    {{% if o.status == 'Бекітілді' %}}
                    <a href="/librarian/return/{{{{ o.id }}}}" class="btn" style="background:#0984e3;">Қайтарылды деп белгілеу</a>
                    {{% else %}}
                    <span style="color:gray; font-size:13px;">Қорға өткізілді</span>
                    {{% endif %}}
                </td>
            </tr>
            {{% else %}}
            <tr><td colspan="6" style="text-align:center; color:gray;">Қазіргі уақытта қолда жүрген (бекітілген) кітаптар жоқ.</td></tr>
            {{% endfor %}}
        </tbody>
    </table>

    <hr style="margin:40px 0; border:1px solid #d1fae5;">

    <h2>➕ Жаңа кітап қосу журналы (Librarian CRUD)</h2>
    {{% with messages = get_flashed_messages(with_categories=true) %}}
      {{% if messages %}}
        {{% for category, message in messages %}}
          <div class="alert-{{{{ category }}}}">{{{{ message }}}}</div>
        {{% endfor %}}
      {{% endif %}}
    {{% endwith %}}

    <form method="POST">
        <input type="text" name="title" placeholder="Кітап атауы">
        <input type="text" name="author" placeholder="Авторы">
        <input type="text" name="isbn" placeholder="ISBN коды">
        <input type="number" name="copies" placeholder="Қолжетімді дана саны" value="1">
        <button type="submit" class="btn btn-lib" style="margin-top:10px;">Базаға кітапты енгізу</button>
    </form>

    <h3 style="margin-top:40px;">📚 Қазіргі кітап қорының тізімі (Қолжетімді данасы)</h3>
    <div style="max-height: 250px; overflow-y: auto; border: 1px solid #d1fae5; border-radius: 8px;">
        <table>
            <thead style="position: sticky; top: 0; background: #27ae60;"><tr><th>Атауы</th><th>Авторы</th><th>ISBN</th><th style="background:#e67e22;">Қалдық саны (Қорда)</th></tr></thead>
            <tbody>
                {{% for b in books %}}
                <tr>
                    <td>{{{{ b.title }}}}</td>
                    <td>{{{{ b.author }}}}</td>
                    <td>{{{{ b.isbn }}}}</td>
                    <td>
                        {{% if b.available_copies > 0 %}}
                        <strong style="color:#27ae60;">{{{{ b.available_copies }}}} дана</strong>
                        {{% else %}}
                        <strong style="color:#e74c3c;">Таусылды (0)</strong>
                        {{% endif %}}
                    </td>
                </tr>
                {{% endfor %}}
            </tbody>
        </table>
    </div>
</div>
</body>
</html>
"""

MANAGER_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Менеджер панелі</title><style>{MANAGER_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">📋 UniLibrary Менеджері</span>
    <a href="/logout">Шығу</a>
</header>
<div class="container">
    <h2>📋 Кітап алуға түскен өтінімдерді өңдеу жұмыс орны</h2>
    <table>
        <thead><tr><th>Студент мәліметтері</th><th>Рөлі</th><th>Сұратқан кітабы</th><th>Мерзімі (Уақыты)</th><th>Күйі</th><th>Әрекет</th></tr></thead>
        <tbody>
            {{% for o in orders %}}
            <tr>
                <td>
                    <strong>{{{{ o.student_name or o.full_name }}}}</strong><br>
                    <small>Тобы: {{{{ o.group_name or '-' }}}} | Тел: {{{{ o.phone_number or '-' }}}}</small>
                </td>
                <td>{{{{ o.role }}}}</td>
                <td><strong>{{{{ o.title }}}}</strong></td>
                <td>{{{{ o.order_date }}}}</td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <span class="badge status-pending">⏳ Күтілуде</span>
                    {{% elif o.status == 'Бекітілді' %}}
                    <span class="badge status-approved">✅ Бекітілді</span>
                    {{% elif o.status == 'Қабылданбады' %}}
                    <span class="badge status-rejected">❌ Қабылданбады</span>
                    {{% else %}}
                    <span class="badge status-returned">🔵 Қайтарылды</span>
                    {{% endif %}}
                </td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <a href="/admin/approve/{{{{ o.id }}}}" class="btn btn-approve">Бекіту</a>
                    <a href="/admin/reject/{{{{ o.id }}}}" class="btn btn-reject">Қабылдамау</a>
                    {{% else %}}
                    <span style="color:gray;">Орындалған</span>
                    {{% endif %}}
                </td>
            </tr>
            {{% else %}}
            <tr><td colspan="6" style="text-align:center; color:gray;">Әлі ешқандай кітапқа өтінім берілмеген.</td></tr>
            {{% endfor %}}
        </tbody>
    </table>
</div>
</body>
</html>
"""

ADMIN_HTML = f"""
<!DOCTYPE html>
<html>
<head><title>Admin Панелі</title><style>{ADMIN_CSS}</style></head>
<body>
<header>
    <span style="font-size:20px; font-weight:bold;">🛡️ СЕҚУРТИИ / БАС ӘКІМШІ ПАНЕЛІ</span>
    <a href="/logout">Шығу</a>
</header>
<div class="container">
    <h2>📊 Жалпы кітап алу және мерзімдер журналы (Жүйелік бақылау)</h2>
    <table>
        <thead>
            <tr>
                <th>Алушы (Аты, Тобы, Тел)</th>
                <th>Рөлі</th>
                <th>Кітап атауы</th>
                <th>Алынған уақыты</th>
                <th>Статус</th>
                <th>Әрекет</th>
            </tr>
        </thead>
        <tbody>
            {{% for o in orders %}}
            <tr>
                <td>
                    <strong>{{{{ o.student_name or o.full_name }}}}</strong><br>
                    <small style="color:#bdc5cd;">Тобы: {{{{ o.group_name or '-' }}}} | Тел: {{{{ o.phone_number or '-' }}}}</small>
                </td>
                <td>{{{{ o.role }}}}</td>
                <td style="color:#3498db;">«{{{{ o.title }}}}»</td>
                <td><code>{{{{ o.order_date }}}}</code></td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <span class="badge status-pending">⏳ Күтілуде</span>
                    {{% elif o.status == 'Бекітілді' %}}
                    <span class="badge status-approved">✅ Бекітілді</span>
                    {{% elif o.status == 'Қабылданбады' %}}
                    <span class="badge status-rejected">❌ Қабылданбады</span>
                    {{% else %}}
                    <span class="badge status-returned">🔵 Қайтарылды</span>
                    {{% endif %}}
                </td>
                <td>
                    {{% if o.status == 'Күтілуде' %}}
                    <a href="/admin/approve/{{{{ o.id }}}}" class="btn btn-approve">Қабылдау</a>
                    <a href="/admin/reject/{{{{ o.id }}}}" class="btn btn-reject">Қабылдамау</a>
                    {{% else %}}
                    <span style="color:#718093;">Жабылған журнал</span>
                    {{% endif %}}
                </td>
            </tr>
            {{% else %}}
            <tr><td colspan="6" style="text-align:center; color:gray;">Әлі ешқандай кітапқа өтінім берілмеген.</td></tr>
            {{% endfor %}}
        </tbody>
    </table>

    <h2 style="margin-top:50px;">👥 Жүйедегі барлық тіркелген пайдаланушылар мен рөлдер</h2>
    <table>
        <thead>
            <tr><th>ID</th><th>Аты-жөні</th><th>Логин (Username)</th><th>Рөлі</th></tr>
        </thead>
        <tbody>
            {{% for u in users %}}
            <tr style="background: #3d4653;">
                <td>#{{{{ u.id }}}}</td>
                <td><strong>{{{{ u.full_name }}}}</strong></td>
                <td><code>{{{{ u.username }}}}</code></td>
                <td>{{{{ u.role }}}}</td>
            </tr>
            {{% endfor %}}
        </tbody>
    </table>
</div>
</body>
</html>
"""

# --- 3. ДЕРЕКТЕР ҚОРЫН БАПТАУ ---
def get_db_connection():
    db_path = os.path.join(current_dir, 'database.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        full_name TEXT NOT NULL
    );""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        isbn TEXT,
        available_copies INTEGER DEFAULT 1
    );""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        book_id INTEGER,
        order_date TEXT,
        status TEXT DEFAULT 'Күтілуде',
        student_name TEXT,
        group_name TEXT,
        phone_number TEXT
    );""")
    
    try:
        conn.execute("ALTER TABLE orders ADD COLUMN student_name TEXT;")
        conn.execute("ALTER TABLE orders ADD COLUMN group_name TEXT;")
        conn.execute("ALTER TABLE orders ADD COLUMN phone_number TEXT;")
    except sqlite3.OperationalError:
        pass

    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)", ('admin', 'admin123', 'Admin', 'Бас Әкімші'))
        cur.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)", ('manager', 'manager123', 'Manager', 'Серікбол Менеджер'))
        cur.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)", ('library1', 'lib123', 'Librarian', 'Айгүл Кітапханашы'))
        
        categories = [
            ("Абай жолы I-IV том", "Мұхтар Әуезов"), ("Қан мен тер", "Әбдіжәмил Нұрпейісов"),
            ("Көшпенділер", "Ілияс Есенберлин"), ("Ұлпан", "Ғабит Мүсірепов"),
            ("Қара сөздер", "Абай Құнанбаев"), ("Махаббат қызық мол жылдар", "Әзілхан Нұршайықов")
        ]
        
        count = 1
        for title, author in categories:
            cur.execute("INSERT INTO books (title, author, isbn, available_copies) VALUES (?, ?, ?, ?)", (title, author, f"978-601-{count:05d}-X", 5))
            count += 1
                
        conn.commit()
    conn.close()

# --- 4. МАРШРУТТАР ---
@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for(f"{session['user']['role'].lower()}_dashboard"))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
        conn.close()
        if user:
            session['user'] = {'id': user['id'], 'username': user['username'], 'role': user['role'], 'full_name': user['full_name']}
            return redirect(url_for(f"{user['role'].lower()}_dashboard"))
        else:
            return "Қате логин немесе пароль! <a href='/login'>Қайта көру</a>"
    return render_template_string(LOGIN_HTML)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        full_name = request.form['full_name']
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)", (username, password, role, full_name))
            conn.commit()
            return redirect(url_for('login'))
        except:
            return "Бұл логин бос емес! <a href='/register'>Қайта көру</a>"
        finally:
            conn.close()
    return render_template_string(REGISTER_HTML)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/student')
def student_dashboard():
    if 'user' not in session or session['user']['role'] != 'Student': return redirect(url_for('login'))
    conn = get_db_connection()
    books = conn.execute("SELECT * FROM books").fetchall()
    my_orders = conn.execute("""
        SELECT orders.id, books.title, orders.order_date, orders.status 
        FROM orders 
        JOIN books ON orders.book_id = books.id 
        WHERE orders.student_id = ? ORDER BY orders.id DESC
    """, (session['user']['id'],)).fetchall()
    conn.close()
    return render_template_string(STUDENT_HTML, books=books, my_orders=my_orders)

@app.route('/teacher')
def teacher_dashboard():
    if 'user' not in session or session['user']['role'] != 'Teacher': return redirect(url_for('login'))
    conn = get_db_connection()
    books = conn.execute("SELECT * FROM books").fetchall()
    my_orders = conn.execute("""
        SELECT orders.id, books.title, orders.order_date, orders.status 
        FROM orders 
        JOIN books ON orders.book_id = books.id 
        WHERE orders.student_id = ? ORDER BY orders.id DESC
    """, (session['user']['id'],)).fetchall()
    conn.close()
    return render_template_string(TEACHER_HTML, books=books, my_orders=my_orders)

@app.route('/librarian', methods=['GET', 'POST'])
def librarian_dashboard():
    if 'user' not in session or session['user']['role'] != 'Librarian': return redirect(url_for('login'))
    conn = get_db_connection()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn = request.form.get('isbn', '').strip()
        copies = request.form.get('copies', '').strip()
        
        if not title: flash("❌ Қате: Кітап атауы енгізілмеген!", "error")
        elif not author: flash("❌ Қате: Авторы жазылуы керек!", "error")
        elif not isbn: flash("❌ Қате: ISBN коды бос!", "error")
        elif not copies or int(copies) <= 0: flash("❌ Қате: Сан 1-ден кем болмасын!", "error")
        else:
            conn.execute("INSERT INTO books (title, author, isbn, available_copies) VALUES (?, ?, ?, ?)", (title, author, isbn, copies))
            conn.commit()
            flash("✅ Кітап сәтті қосылды!", "success")
            
    books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    
    active_orders = conn.execute("""
        SELECT orders.id, users.full_name, users.role, books.title, orders.order_date, orders.status,
               orders.student_name, orders.group_name, orders.phone_number
        FROM orders 
        JOIN users ON orders.student_id = users.id 
        JOIN books ON orders.book_id = books.id
        WHERE orders.status IN ('Бекітілді', 'Қайтарылды') ORDER BY orders.id DESC
    """).fetchall()
    
    conn.close()
    return render_template_string(LIBRARIAN_HTML, books=books, active_orders=active_orders)

@app.route('/librarian/return/<int:order_id>')
def return_book(order_id):
    if 'user' not in session or session['user']['role'] != 'Librarian': return redirect(url_for('login'))
    conn = get_db_connection()
    
    # 1. Алдымен бұл өтінімнің қай кітапқа тиесілі екенін табамыз
    order = conn.execute("SELECT book_id, status FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order and order['status'] == 'Бекітілді':
        # 2. Өтінім күйін өгертеміз
        conn.execute("UPDATE orders SET status = 'Қайтарылды' WHERE id = ?", (order_id,))
        # 3. Кітап қайтарылғандықтан оның санын 1-ге КӨБЕЙТЕМІЗ
        conn.execute("UPDATE books SET available_copies = available_copies + 1 WHERE id = ?", (order['book_id'],))
        conn.commit()
        
    conn.close()
    return redirect(url_for('librarian_dashboard'))

@app.route('/manager')
def manager_dashboard():
    if 'user' not in session or session['user']['role'] != 'Manager': return redirect(url_for('login'))
    conn = get_db_connection()
    orders = conn.execute("""
        SELECT orders.id, users.full_name, users.role, books.title, orders.order_date, orders.status,
               orders.student_name, orders.group_name, orders.phone_number
        FROM orders 
        JOIN users ON orders.student_id = users.id 
        JOIN books ON orders.book_id = books.id ORDER BY orders.id DESC
    """).fetchall()
    conn.close()
    return render_template_string(MANAGER_HTML, orders=orders)

@app.route('/student/order/<int:book_id>', methods=['GET', 'POST'])
def order_book(book_id):
    if 'user' not in session: return redirect(url_for('login'))
    conn = get_db_connection()
    book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    
    if request.method == 'POST':
        if book['available_copies'] > 0:
            student_name = request.form['student_name']
            group_name = request.form['group_name']
            phone_number = request.form['phone_number']
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            conn.execute("""
                INSERT INTO orders (student_id, book_id, order_date, student_name, group_name, phone_number) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session['user']['id'], book_id, now, student_name, group_name, phone_number))
            conn.commit()
        conn.close()
        return redirect(url_for(f"{session['user']['role'].lower()}_dashboard"))
        
    conn.close()
    return render_template_string(ORDER_FORM_HTML, book=book)

@app.route('/admin/approve/<int:order_id>')
def approve_order(order_id):
    if 'user' not in session or session['user']['role'] not in ['Admin', 'Manager']: return redirect(url_for('login'))
    conn = get_db_connection()
    
    # 1. Алдымен бұл өтінім қай кітапқа берілгенін және бұрын бекітілмегенін тексереміз
    order = conn.execute("SELECT book_id, status FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order and order['status'] == 'Күтілуде':
        # 2. Кітаптың қордағы санын тексереміз
        book = conn.execute("SELECT available_copies FROM books WHERE id = ?", (order['book_id'],)).fetchone()
        if book and book['available_copies'] > 0:
            # 3. Өтінімді бекітеміз
            conn.execute("UPDATE orders SET status = 'Бекітілді' WHERE id = ?", (order_id,))
            # 4. Кітап санын 1-ге АЗАЙТАМЫЗ
            conn.execute("UPDATE books SET available_copies = available_copies - 1 WHERE id = ?", (order['book_id'],))
            conn.commit()
            
    conn.close()
    if session['user']['role'] == 'Admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('manager_dashboard'))

@app.route('/admin/reject/<int:order_id>')
def reject_order(order_id):
    if 'user' not in session or session['user']['role'] not in ['Admin', 'Manager']: return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute("UPDATE orders SET status = 'Қабылданбады' WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    if session['user']['role'] == 'Admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('manager_dashboard'))

@app.route('/admin')
def admin_dashboard():
    if 'user' not in session or session['user']['role'] != 'Admin': return redirect(url_for('login'))
    conn = get_db_connection()
    users = conn.execute("SELECT id, username, role, full_name FROM users ORDER BY id DESC").fetchall()
    orders = conn.execute("""
        SELECT orders.id, users.full_name, users.role, books.title, orders.order_date, orders.status,
               orders.student_name, orders.group_name, orders.phone_number
        FROM orders 
        JOIN users ON orders.student_id = users.id 
        JOIN books ON orders.book_id = books.id ORDER BY orders.id DESC
    """).fetchall()
    conn.close()
    return render_template_string(ADMIN_HTML, users=users, orders=orders)

@app.route('/api/books')
def get_books_api():
    search = request.args.get('search', '')
    conn = get_db_connection()
    if search:
        books = conn.execute("SELECT * FROM books WHERE title LIKE ? OR author LIKE ?", ('%' + search + '%', '%' + search + '%')).fetchall()
    else:
        books = conn.execute("SELECT * FROM books").fetchall()
    conn.close()
    return jsonify([dict(b) for b in books])

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)