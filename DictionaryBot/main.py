# -*- coding: utf-8 -*-
"""
KOREAN-O'ZBEK LUG'AT BOT
Yangilangan versiya - 2.2
User-based tizim
FIX: state (context) tekshiruvi endi eng birinchi bo'lib ishlaydi,
     shuning uchun so'z qo'shish/o'chirish paytida qidiruv/tahrirlash
     bilan aralashib ketmaydi.
YANGI: "rmall" - joriy savoldagi barcha so'zlarni o'chirish
YANGI: "*" - butun lug'atdan yulduzli (muhim) so'zlarni topish
YANGI (2.2): FOYDALANUVCHILARNI BOSHQARISH
   - 👥 Users tugmasi bosilsa -> har bir user ISM bilan inline tugmada chiqadi
   - User tugmasi bosilsa -> to'liq ma'lumoti (holati bilan) chiqadi
   - 🔒/🔓 Bloklash-Blokdan chiqarish (bitta tugma, ikkita vazifa)
   - 🗑️ Userni o'chirish - FAQAT lug'at ma'lumotlari o'chadi,
     akkaunt ma'lumotlari (ism, username) saqlanib qoladi.
     Har doim tasdiqlash so'raladi.
   - Parolni o'zgartirish endi: avval ESKI parol, keyin YANGI parol
   - DIQQAT: ADMIN va BOT EGASI (ADMIN_ID) HECH QACHON
     bloklanmaydi va ma'lumotlari o'chirilmaydi (is_protected_user)
"""

import telebot
import os
import re
import threading
import time

# IMPORT CONFIG
from config import *

# IMPORT UTILS
from utils.auth import *
from utils.data_handler import *
from utils.language import *
from utils.inline_keyboards import *

# IMPORT ADMIN
from admin.monitoring import *
from admin.user_manager import *

from telebot import types
from utils.inline_keyboards import (
    get_topics_inline,
    get_sections_inline,
    get_questions_inline,
    get_question_actions_inline,
    get_users_list_inline,
    get_user_detail_inline
)
from utils.bug_log import is_bug_message, save_bug, list_bugs, delete_bugs, clear_bugs, parse_command, BUG_FILE
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from bot_tokens import DICT_BOT_TOKEN
bot = telebot.TeleBot(DICT_BOT_TOKEN)

# USER CONTEXT
user_context = {}

# ============================================
# YORDAMCHI FUNKSIYALAR
# ============================================

def get_help_text(user_id):
    """Yordam matni"""
    header = f"<b>{get_text(user_id, 'help_title')}</b>\n"
    header += "━━━━━━━━━━━━━━━━━\n\n"
    body  = f"{get_text(user_id, 'help_add')}\n\n"
    body += f"{get_text(user_id, 'help_search')}\n\n"
    body += f"{get_text(user_id, 'help_edit')}\n\n"
    body += f"{get_text(user_id, 'help_delete')}\n\n"
    body += f"{get_text(user_id, 'help_export')}\n\n"
    body += f"{get_text(user_id, 'help_bug')}\n\n"
    body += f"{get_text(user_id, 'help_tip')}"
    return header + body

def get_location_text(user_id):
    """Hozirgi joying"""
    if user_id not in user_context:
        return "❌ Hozir hech qayerda emasmiz"
    
    ctx = user_context[user_id]
    location = []
    
    if ctx.get("topic"):
        topic_num = ctx["topic"].replace("Topik-", "")
        location.append(f"{topic_num}-topik")
    
    if ctx.get("section"):
        location.append(ctx["section"])
    
    if ctx.get("question"):
        q_info = ctx["question"].replace("-savol so'zlari", "")
        location.append(f"{q_info}-savol")
    
    if not location:
        return "❌ Hozir hech qayerda emasmiz"
    
    return "📍 " + " > ".join(location)


def check_and_notify_blocked(uid):
    """
    Agar foydalanuvchi administrator tomonidan DOIMIY bloklangan bo'lsa
    (va himoyalangan - admin/bot egasi - bo'lmasa), unga xabar yuboradi
    va True qaytaradi. Chaqiruvchi handler shu holatda darhol return
    qilishi kerak.
    """
    if is_user_admin_blocked(uid) and not is_protected_user(uid):
        bot.send_message(uid, "🚫 Siz administrator tomonidan bloklangansiz.\nBot bilan ishlash imkoni yo'q.")
        return True
    return False


# ============================================
# SO'Z TAHRIRLASH YORDAMCHILARI
# ============================================

EDIT_SEP = re.compile(r'\s+-\s+|\s*=\s*')


NUM_EDIT = re.compile(r'^(\d+)\s*[-=]\s*(.+)$')


def parse_edit_items(text):
    """'a - b, c - d, 5- e, 5-e, 5 - e' -> [('a','b'), ...]. Tahrir formati bo'lmasa None"""
    items = []
    for line in text.splitlines():
        for tok in line.split(','):
            tok = tok.strip()
            if not tok:
                continue
            m = NUM_EDIT.match(tok)
            if m:
                items.append([m.group(1), m.group(2)])       # raqam: 131-omil, 131- omil, 131 - omil
            elif EDIT_SEP.search(tok):
                items.append(list(EDIT_SEP.split(tok, 1)))   # so'z: a - b yoki a=b
            elif items:
                items[-1][1] += ", " + tok                   # vergulli tarjima davomi
            else:
                return None
    result = [(l.strip(), r.strip()) for l, r in items if l.strip() and r.strip()]
    return result or None

SECTION_NAMES_UZ = {'reading': 'Reading', 'writing': 'Writing', 'listening': 'Listening'}


def find_hits(data, left):
    """Chap tomon bo'yicha barcha mos so'zlar (koreys yoki o'zbek, to'liq mos)"""
    l = left.lstrip('*').lower()
    hits = []
    for tk, td in data.items():
        if not tk.startswith("Topik-"):
            continue
        for sn, qs in td.items():
            for qk, words in qs.items():
                for kr, uz in words.items():
                    if l == kr.lstrip('*').lower() or l == uz.lstrip('*').lower():
                        hits.append({'tk': tk, 'sn': sn, 'qk': qk, 'kr': kr})
    return hits


def hit_location(hit):
    topic = hit['tk'].replace("Topik-", "")
    return f"{topic}-topik › {SECTION_NAMES_UZ.get(hit['sn'], hit['sn'])}"


def apply_edit_hit(data, hit, right):
    """Aniq bitta so'zni tahrirlaydi. So'z yo'q bo'lsa None."""
    words = data.get(hit['tk'], {}).get(hit['sn'], {}).get(hit['qk'])
    if words is None or hit['kr'] not in words:
        return None

    kr = hit['kr']
    uz = words[kr]
    prefix = '*' * (len(kr) - len(kr.lstrip('*')))   # * yoki ** belgisini saqlaydi

    right = right.strip()
    if is_korean(right):
        kor_parts = [p for p in right.split() if is_korean(p)]
        uz_parts = [p for p in right.split() if not is_korean(p)]
        new_kr = prefix + " ".join(kor_parts).lstrip('*')
        new_uz = " ".join(uz_parts) if uz_parts else uz   # ikkalasi bo'lsa - birdan almashadi
    else:
        new_kr, new_uz = kr, right

    # O'rnini saqlab almashtirish
    items = list(words.items())
    words.clear()
    for k, v in items:
        if k == kr:
            words[new_kr] = new_uz
        else:
            words[k] = v
    return (f"{kr} → {uz}", f"{new_kr} → {new_uz}")


def apply_edit(data, left, right):
    """Qaytaradi: ('ok', eski, yangi) | ('notfound',) | ('many', hits)"""
    hits = find_hits(data, left)
    if not hits:
        return ('notfound',)
    if len(hits) > 1:
        return ('many', hits)
    res = apply_edit_hit(data, hits[0], right)
    if res is None:
        return ('notfound',)
    return ('ok', res[0], res[1])


def ask_pick(uid, pending):
    """Birinchi kutilayotgan tahrir uchun natijalar ro'yxatini ko'rsatadi"""
    p = pending[0]
    data = load_user_data(uid)
    msg = f"⚠️ <b>{p['left']}</b> — {len(p['hits'])} ta natija.\n"
    msg += f"Qaysi birini <b>{p['right']}</b> ga o'zgartiray?\n\n"
    for i, h in enumerate(p['hits'], 1):
        uz = data.get(h['tk'], {}).get(h['sn'], {}).get(h['qk'], {}).get(h['kr'], '')
        msg += f"{i}. <b>{h['kr'].lstrip('*')}</b> → {uz}\n   📍 {hit_location(h)}\n"
    msg += "\nRaqamini yuboring (<code>0</code> — bekor qilish)"
    user_context[uid] = {'action': 'pick_edit', 'pending': pending}
    bot.send_message(uid, msg, parse_mode='HTML')


# ============================================
# BO'LIM SAHIFALARI (savol raqamlarisiz)
# ============================================

# ============================================
# BO'LIM SAHIFALARI (savol raqamlarisiz)
# ============================================

SECTION_MAP = {'r': 'reading', 'w': 'writing', 'l': 'listening'}
SECTION_TITLES = {'r': '📖 Reading', 'w': '✍️ Writing', 'l': '🎧 Listening'}
LAST_SECTION = {}   # uid -> (topik_raqami, bo'lim_turi): raqam bilan tahrirlash shu ro'yxatga tegishli

def _q_sort_key(q_key):
    m = re.match(r"(\d+)", q_key)
    return int(m.group(1)) if m else 0


def get_section_words(data, topic_key, section_name):
    """Bo'limdagi BARCHA savollardagi so'zlar: [(savol_kaliti, koreys, o'zbek), ...]"""
    result = []
    sec = data.get(topic_key, {}).get(section_name, {})
    for q_key in sorted(sec.keys(), key=_q_sort_key):
        for kr, uz in sec[q_key].items():
            result.append((q_key, kr, uz))
    return result


def build_topic_page(uid, topic_num):
    """Topik sahifasi: jami so'zlar + har bir bo'lim soni"""
    LAST_SECTION.pop(uid, None)
    data = load_user_data(uid)
    topic_key = f'Topik-{topic_num}'
    counts = {s: len(get_section_words(data, topic_key, name)) for s, name in SECTION_MAP.items()}
    total = sum(counts.values())

    msg = f"📖 <b>{topic_num}-TOPIK</b>\n"
    msg += "━━━━━━━━━━━━━━━━━\n\n"
    msg += f"📚 Jami so'zlar: <b>{total}</b> ta\n\n"
    msg += f"📖 Reading: {counts['r']} ta\n"
    msg += f"✍️ Writing: {counts['w']} ta\n"
    msg += f"🎧 Listening: {counts['l']} ta\n\n"
    msg += get_text(uid, 'select_section_inline')
    return msg, get_sections_inline(topic_num, uid, counts)


def build_section_page(uid, topic_num, section_type, note=""):
    """Bo'lim sahifasi: so'zlar soni, ro'yxat, tugmalar"""
    LAST_SECTION[uid] = (topic_num, section_type)
    data = load_user_data(uid)
    topic_key = f'Topik-{topic_num}'
    words = get_section_words(data, topic_key, SECTION_MAP[section_type])

    msg = f"📖 <b>{topic_num}-TOPIK > {SECTION_TITLES[section_type]}</b>\n"
    msg += "━━━━━━━━━━━━━━━━━\n\n"
    if note:
        msg += note + "\n\n"
    msg += f"📊 Jami: <b>{len(words)}</b> ta so'z\n\n"

    if words:
        for idx, (_, kr, uz) in enumerate(words, 1):
            msg += f"{idx}. {kr} → {uz}\n"
    else:
        msg += get_text(uid, 'words_empty')

    return msg, get_section_actions_inline(topic_num, section_type, uid, bool(words))


def send_long(uid, msg, markup=None, edit_id=None):
    """
    Uzun matnni 4096 chegarasidan oshirmay, bir nechta xabarga bo'lib yuboradi.
    Tugmalar (markup) faqat OXIRGI xabarda turadi.
    edit_id berilsa - birinchi bo'lak shu xabarni tahrirlaydi, qolganlari yangi xabar.
    """
    chunks, cur = [], ""
    for line in msg.split("\n"):
        if cur and len(cur) + len(line) + 1 > 3800:
            chunks.append(cur)
            cur = ""
        cur += line + "\n"
    if cur.strip():
        chunks.append(cur)

    last = len(chunks) - 1
    for i, ch in enumerate(chunks):
        kb = markup if i == last else None
        if i == 0 and edit_id:
            try:
                bot.edit_message_text(ch, uid, edit_id, parse_mode='HTML', reply_markup=kb)
                continue
            except Exception as e:
                if 'not modified' in str(e):
                    continue
        bot.send_message(uid, ch, parse_mode='HTML', reply_markup=kb)

# ============================================
# TUGMALI O'CHIRISH PANELI
# ============================================

DEL_PANEL = {}   # uid -> panel holati (bot qayta ishga tushsa tozalanadi)
DEL_BLOCK = 45   # bitta xabardagi so'zlar soni (tugmalar 100 dan oshmasligi uchun)


def _del_block_text(st, b):
    start = b * DEL_BLOCK
    end = min(start + DEL_BLOCK, len(st['items']))
    nblocks = (len(st['items']) + DEL_BLOCK - 1) // DEL_BLOCK
    msg = f"🗑 <b>{st['topic']}-topik > {SECTION_TITLES[st['stype']]}</b>\n"
    msg += f"Blok {b + 1}/{nblocks} · {start + 1}–{end} / {len(st['items'])}\n\n"
    msg += "So'zni bosib belgilang, keyin 💾 Saqlash.\n"
    msg += "🗑 Hozir — shu zahoti o'chiradi."
    if b == 0:
        msg += "\n\n<i>Yozib ham bo'ladi: 1,3,5 · so'z · rmall</i>"
    return msg


def _del_block_markup(st, b):
    pid = st['pid']
    start = b * DEL_BLOCK
    end = min(start + DEL_BLOCK, len(st['items']))
    markup = types.InlineKeyboardMarkup()
    for i in range(start, end):
        kr = st['items'][i][1]
        label = kr.lstrip('*')[:28]
        if i in st['deleted']:
            markup.row(types.InlineKeyboardButton(f"✔️ o'chirildi: {label}", callback_data=f"dl_x_{pid}"))
        elif i in st['marked']:
            markup.row(
                types.InlineKeyboardButton(f"🗑 {label}", callback_data=f"dl_t_{pid}_{i}"),
                types.InlineKeyboardButton("🗑 Hozir", callback_data=f"dl_n_{pid}_{i}")
            )
        else:
            markup.row(types.InlineKeyboardButton(f"⬜ {label}", callback_data=f"dl_t_{pid}_{i}"))
    markup.row(
        types.InlineKeyboardButton("💾 Saqlash", callback_data=f"dl_s_{pid}"),
        types.InlineKeyboardButton("✖️ Yopish", callback_data=f"dl_c_{pid}")
    )
    return markup


def open_delete_panel(uid, topic_num, section_type):
    """Bo'limdagi so'zlarni tugmali bloklar qilib yuboradi. So'z yo'q bo'lsa False."""
    data = load_user_data(uid)
    words = get_section_words(data, f'Topik-{topic_num}', SECTION_MAP[section_type])
    if not words:
        bot.send_message(uid, "❌ Bu bo'limda so'zlar yo'q!")
        return False

    st = {
        'pid': int(time.time() * 1000) % 1000000,
        'topic': topic_num,
        'stype': section_type,
        'items': [(q, kr) for q, kr, uz in words],   # (savol_kaliti, koreys) - tartib o'zgarmaydi
        'marked': set(),
        'deleted': set(),
        'msgs': []
    }
    DEL_PANEL[uid] = st

    nblocks = (len(st['items']) + DEL_BLOCK - 1) // DEL_BLOCK
    for b in range(nblocks):
        sent = bot.send_message(
            uid, _del_block_text(st, b), parse_mode='HTML',
            reply_markup=_del_block_markup(st, b)
        )
        st['msgs'].append(sent.message_id)
    return True


def _del_refresh(uid, st, blocks):
    for b in blocks:
        try:
            bot.edit_message_reply_markup(uid, st['msgs'][b], reply_markup=_del_block_markup(st, b))
        except Exception:
            pass   # "message is not modified" va hokazo


def del_words_by_idx(uid, st, idxs):
    """Belgilangan o'rindagi so'zlarni fayldan o'chiradi (oldin backup). Haqiqatan o'chganlar sonini qaytaradi."""
    data = load_user_data(uid)
    tk = f"Topik-{st['topic']}"
    sec = data.get(tk, {}).get(SECTION_MAP[st['stype']], {})
    create_backup(uid, 'section_words', {k: dict(v) for k, v in sec.items()}, f"{st['topic']}_{st['stype']}_btn")

    n = 0
    for i in idxs:
        q, kr = st['items'][i]
        if kr in sec.get(q, {}):
            del sec[q][kr]
            n += 1
    if n:
        save_user_data(uid, data)
    return n

# ============================================
# START VA AUTENTIFIKATSIYA
# ============================================
"""
DictionaryBot main.py - START HANDLER qismi
"""

from admin.user_manager import save_user_info

@bot.message_handler(commands=['start'])
def start_handler(message):
    uid = message.from_user.id
    
    # 1. User ma'lumotlarini saqlash
    save_user_info(
        uid, 
        message.from_user.first_name, 
        message.from_user.last_name, 
        message.from_user.username
    )
    
    # 2. DOIMIY (admin tomonidan) bloklanganlikni tekshirish
    if check_and_notify_blocked(uid):
        return
    
    # 3. VAQTINCHALIK (parol urinishi) bloklanganlikni tekshirish
    if is_user_blocked(uid):
        bot.send_message(uid, get_text(uid, 'password_blocked'))
        return

    # 4. Login tekshirish
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'), parse_mode="HTML")
        bot.register_next_step_handler(message, password_handler)
        return
    
    # 5. Statistika tayyorlash
    from admin.user_manager import get_all_users
    
    # Topiklar soni
    data = load_user_data(uid)
    topics_count = len([k for k in data.keys() if k.startswith('Topik-')])
    
    # So'zlar soni
    words_count = get_user_words_count(uid)
    
    # Barcha foydalanuvchilar
    all_users = get_all_users()
    users_count = len(all_users)
    
    stats_msg = get_text(uid, 'home_stats').format(
        users=users_count,
        topics=topics_count,
        words=words_count
    )
    
    # 6. FAQAT Welcome + Stats (Help ALOHIDA!)
    combined_msg = f"{get_text(uid, 'welcome')}\n\n{stats_msg}"
    
    bot.send_message(
        uid,
        combined_msg,
        parse_mode="HTML",
        reply_markup=get_main_keyboard(uid)
    )

# ============================================
# /help KOMANDASI
# ============================================

@bot.message_handler(commands=['help'])
def help_handler(message):
    """Yordam matni"""
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    # Login tekshirish
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
    
    bot.send_message(uid, get_help_text(uid), parse_mode="HTML")

# ============================================
# PAROL HANDLER
# ============================================

def password_handler(message):
    """Parol tekshirish"""
    uid = message.from_user.id
    password = message.text.strip()
    
    # Doimiy admin bloki
    if check_and_notify_blocked(uid):
        return
    
    # Bloklangan userlarni tekshirish (vaqtinchalik)
    if is_user_blocked(uid):
        bot.send_message(uid, get_text(uid, 'password_blocked'))
        return
    
    # Parolni tekshirish
    role = verify_password(uid, password)
    
    if role:
        # Login qilish
        login_user(uid, role)
        
        bot.send_message(
            uid,
            get_text(uid, 'password_correct'),
            reply_markup=get_main_keyboard(uid)
        )
        
        bot.send_message(
            uid,
            get_help_text(uid),
            parse_mode="HTML"
        )
    else:
        # Noto'g'ri parol
        blocked = add_login_attempt(uid)
        
        if blocked:
            bot.send_message(uid, get_text(uid, 'password_blocked'))
        else:
            bot.send_message(uid, get_text(uid, 'password_wrong'))
            bot.register_next_step_handler(message, password_handler)

# ============================================
# BO'LIMLAR - YANGI INLINE VERSIYA
# ============================================

@bot.message_handler(func=lambda m: m.text in ['📂 BO\'LIMLAR', '📂 섹션'])
def sections_handler(message):
    """BO'LIMLAR bosilsa -> Topiklar inline chiqadi"""
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
    
    data = load_user_data(uid)

    # Topiklar ro'yxati (bo'sh bo'lsa ham ADD tugmasi chiqadi)
    topics = []
    for topic_key in data.keys():
        if topic_key.startswith("Topik-"):
            topic_num = topic_key.replace("Topik-", "")
            if topic_num.isdigit():
                topics.append(int(topic_num))
    
    # Inline klaviatura
    markup = get_topics_inline(topics, uid)
    
    msg = get_text(uid, 'topics_title') + '\n\n'
    msg += get_text(uid, 'topics_count').format(len(topics)) + '\n\n'
    msg += get_text(uid, 'select_topic_inline')
    
    bot.send_message(uid, msg, reply_markup=markup)


@bot.message_handler(func=lambda m: m.text in ['⚙️ SOZLAMALAR', '⚙️ 설정'])
def settings_handler(message):
    """Sozlamalar menyusi - INLINE"""
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
    
    lang = get_user_language(uid)
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    if lang == 'uz':
        markup.add(types.InlineKeyboardButton('👥 users', callback_data='settings_users'))
        markup.add(types.InlineKeyboardButton('🌐 language', callback_data='settings_language'))
        markup.add(types.InlineKeyboardButton('🔐 password', callback_data='settings_password'))
        markup.add(types.InlineKeyboardButton('ℹ️ about', callback_data='settings_about'))
        markup.add(types.InlineKeyboardButton('🔙 back', callback_data='settings_back'))
    else:
        markup.add(types.InlineKeyboardButton('👥 사용자', callback_data='settings_users'))
        markup.add(types.InlineKeyboardButton('🌐 언어', callback_data='settings_language'))
        markup.add(types.InlineKeyboardButton('🔐 비밀번호', callback_data='settings_password'))
        markup.add(types.InlineKeyboardButton('ℹ️ 정보', callback_data='settings_about'))
        markup.add(types.InlineKeyboardButton('🔙 뒤로', callback_data='settings_back'))
    
    bot.send_message(
        uid,
        get_text(uid, 'settings_menu'),
        reply_markup=markup
    )

# ============================================
# EXPORT (JSON VA PYTHON)
# ============================================

@bot.message_handler(func=lambda m: m.text in ['📥 JSON'])
def export_json_handler(message):
    """JSON export"""
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
    
    user_file = get_user_file(uid)
    
    if os.path.exists(user_file):
        with open(user_file, 'rb') as f:
            bot.send_document(
                uid,
                f,
                caption=get_text(uid, 'export_json_caption')
            )
    else:
        bot.send_message(uid, get_text(uid, 'export_empty'))

@bot.message_handler(func=lambda m: m.text in ['🐍 PYTHON'])
def export_python_handler(message):
    """Python export"""
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
        
    data = load_user_data(uid)
    if not data:
        bot.send_message(uid, get_text(uid, 'export_empty'))
        return
        
    py_code = json_to_python(uid)
    py_file = f"dictionary_{uid}.py"
    
    with open(py_file, 'w', encoding='utf-8') as f:
        f.write(py_code)
    
    # Mana shu joyda kod ulandi
    with open(py_file, 'rb') as f:
        bot.send_document(
            uid,
            f,
            caption=get_text(uid, 'export_python_caption')
        )

    try:
        os.remove(py_file)
    except:
        pass

# ============================================
# CALLBACK HANDLER
# ============================================

from admin.user_manager import (
    get_all_users, 
    format_users_list, 
    get_user_details,
    format_user_details,
    set_user_blocked,
    delete_user_dictionary_only
)

# ============================================
# CALLBACK HANDLERS
# ============================================

@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    """Barcha inline tugmalar uchun"""
    uid = call.from_user.id
    data_str = call.data
    
    # Doimiy admin bloki - bloklangan user hech qanday tugmani bosolmaydi
    if is_user_admin_blocked(uid) and not is_protected_user(uid):
        bot.answer_callback_query(call.id, "🚫 Siz administrator tomonidan bloklangansiz.", show_alert=True)
        return
    
    # ============================================
    # TOPIK TANLASH: topic_35
    # ============================================
    if data_str.startswith('topic_'):
        topic_num = data_str.replace('topic_', '')
        user_context.pop(uid, None)

        msg, markup = build_topic_page(uid, topic_num)
        bot.edit_message_text(
            msg, uid, call.message.id,
            parse_mode='HTML', reply_markup=markup
        )
    
    # ============================================
    # BO'LIM TANLASH: section_35_r (SO'ZLAR SONI BILAN)
    # ============================================
    elif data_str.startswith('section_'):
        parts = data_str.split('_')  # ['section', '83', 'r']
        topic_num = parts[1]
        section_type = parts[2]
        user_context.pop(uid, None)

        msg, markup = build_section_page(uid, topic_num, section_type)
        send_long(uid, msg, markup, edit_id=call.message.id)
    
    # ============================================
    # SAVOL TANLASH: question_35_r_13
    # ============================================
    elif data_str.startswith('question_'):
        parts = data_str.split('_')  # ['question', '35', 'r', '13']
        topic_num = parts[1]
        section_type = parts[2]
        question_num = parts[3]
        
        # Ma'lumotlarni yuklash
        data = load_user_data(uid)
        topic_key = f'Topik-{topic_num}'
        
        # Bo'lim nomi
        section_map = {
            'r': 'reading',
            'w': 'writing',
            'l': 'listening'
        }
        section_name = section_map[section_type]
        
        # Savol kaliti
        question_key = f'{question_num}-savol so\'zlari'
        
        # So'zlarni olish
        words = {}
        if topic_key in data:
            if section_name in data[topic_key]:
                if question_key in data[topic_key][section_name]:
                    words = data[topic_key][section_name][question_key]
        
        # Xabar tayyorlash
        section_display = {
            'r': 'Reading',
            'w': 'Writing',
            'l': 'Listening'
        }
        
        msg = get_text(uid, 'question_location').format(
            topic_num, 
            section_display[section_type], 
            question_num
        ) + '\n\n'
        
        if words:
            msg += get_text(uid, 'words_title') + '\n'
            for idx, (kr, uz) in enumerate(words.items(), 1):
                msg += f'{idx}. {kr} → {uz}\n'
            msg += '\n' + get_text(uid, 'words_count').format(len(words))
        else:
            msg += get_text(uid, 'words_empty')
        
        # Inline tugmalar
        markup = get_question_actions_inline(
            topic_num, 
            section_type, 
            question_num, 
            bool(words), 
            uid
        )
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    # ============================================
    # SO'Z QO'SHISH: add_word_35_r_13
    # ============================================
    elif data_str.startswith('add_word_'):
        parts = data_str.split('_')  # ['add','word','83','r','1']
        topic_num = parts[2]
        section_type = parts[3]
        question_num = parts[4]

        msg = f"📍 <b>{topic_num}-topik > {SECTION_TITLES[section_type]}</b>\n\n"
        msg += "So'zlarni yuboring (har qatorda bittadan):\n\n"
        msg += "<code>안녕 salom</code>\n<code>감사합니다 rahmat</code>\n\n"
        msg += "⭐ Muhim so'z uchun boshiga <code>*</code> qo'ying."
        bot.send_message(uid, msg, parse_mode='HTML')

        user_context[uid] = {
            'action': 'add_word',
            'topic': topic_num,
            'section': section_type,
            'question': question_num
        }
        bot.answer_callback_query(call.id)
    
    # ============================================
    # SO'Z O'CHIRISH: remove_word_35_r_13
    # ============================================
    elif data_str.startswith('remove_word_'):
        parts = data_str.split('_')  # ['remove','word','83','r','all']
        topic_num = parts[2]
        section_type = parts[3]

        # Eski matnli o'chirish (1,3,5 / so'z / rmall) ham ishlayveradi
        user_context[uid] = {
            'action': 'remove_word',
            'topic': topic_num,
            'section': section_type,
            'question': 'all'
        }
        if not open_delete_panel(uid, topic_num, section_type):
            user_context.pop(uid, None)
        bot.answer_callback_query(call.id)

    # ============================================
    # TUGMALI O'CHIRISH PANELI: dl_t_<pid>_<i>, dl_n_<pid>_<i>, dl_s_<pid>, dl_c_<pid>, dl_x_<pid>
    # ============================================
    elif data_str.startswith('dl_'):
        parts = data_str.split('_')
        act = parts[1]
        pid = parts[2] if len(parts) > 2 else ''

        if act == 'x':                       # allaqachon o'chirilgan so'z tugmasi
            bot.answer_callback_query(call.id)
            return

        st = DEL_PANEL.get(uid)
        if not st or str(st['pid']) != pid:
            bot.answer_callback_query(call.id, "Panel eskirgan. 🗑 So'z o'chirish ni qayta bosing", show_alert=True)
            return

        # Tugmalar ishlatilganda matnli o'chirish rejimi o'chiriladi (tasodifiy matn so'z o'chirib yubormasin)
        if user_context.get(uid, {}).get('action') == 'remove_word':
            user_context.pop(uid, None)

        if act == 't':                       # belgilash / belgini olib tashlash
            i = int(parts[3])
            if i in st['deleted']:
                bot.answer_callback_query(call.id)
                return
            if i in st['marked']:
                st['marked'].discard(i)
            else:
                st['marked'].add(i)
            _del_refresh(uid, st, [i // DEL_BLOCK])
            bot.answer_callback_query(call.id)

        elif act == 'n':                     # shu zahoti o'chirish
            i = int(parts[3])
            if i in st['deleted']:
                bot.answer_callback_query(call.id)
                return
            n = del_words_by_idx(uid, st, [i])
            st['marked'].discard(i)
            st['deleted'].add(i)
            _del_refresh(uid, st, [i // DEL_BLOCK])
            bot.answer_callback_query(call.id, "✅ O'chirildi" if n else "Bu so'z allaqachon yo'q")

        elif act == 's':                     # belgilanganlarning hammasini (barcha bloklardan) o'chirish
            idxs = sorted(st['marked'] - st['deleted'])
            if not idxs:
                bot.answer_callback_query(call.id, "Belgilangan so'z yo'q", show_alert=True)
                return
            n = del_words_by_idx(uid, st, idxs)
            st['deleted'].update(idxs)
            st['marked'].clear()
            _del_refresh(uid, st, range(len(st['msgs'])))
            bot.answer_callback_query(call.id, f"✅ {n} ta so'z o'chirildi")

        elif act == 'c':                     # panelni yopish
            for mid in st['msgs']:
                try:
                    bot.delete_message(uid, mid)
                except Exception:
                    pass
            DEL_PANEL.pop(uid, None)
            bot.answer_callback_query(call.id)

        return
    
    # ============================================
    # YANGI TOPIK QO'SHISH: add_topic
    # ============================================
    elif data_str == 'add_topic':
        msg = get_text(uid, 'enter_topic_number')
        bot.send_message(uid, msg)
        
        user_context[uid] = {
            'action': 'create_topic'
        }
        
        bot.answer_callback_query(call.id)
    
    # ============================================
    # TOPIKNI O'CHIRISH: delete_topic
    # ============================================
    elif data_str == 'delete_topic':
        msg = "🗑️ <b>TOPIKNI O'CHIRISH</b>\n\n"
        msg += "Qaysi topikni o'chirmoqchisiz?\n\n"
        msg += "Topik raqamini kiriting:\n"
        msg += "Masalan: <code>45</code>"
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(
            text="◀️ Bekor qilish",
            callback_data="back_topics"
        ))
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode="HTML",
            reply_markup=markup
        )
        
        # State saqlash
        user_context[uid] = {
            'action': 'deleting_topic',
            'message_id': call.message.id
        }
        
        bot.answer_callback_query(call.id)
    
    # ============================================
    # TOPIK O'CHIRISHNI TASDIQLASH: confirm_delete_45
    # ============================================
    elif data_str.startswith('confirm_delete_'):
        topic_num = int(data_str.replace('confirm_delete_', ''))
        topic_key = f"Topik-{topic_num}"
        
        # Ma'lumotlarni yuklash
        data = load_user_data(uid)
        
        if topic_key not in data:
            bot.answer_callback_query(call.id, "❌ Topik topilmadi!")
            return
        
        # Backup yaratish
        backup_data = {
            'type': 'topic',
            'topic': topic_key,
            'content': data[topic_key]
        }
        create_backup(uid, 'topic', backup_data, f"{topic_num}")
        
        # O'chirish
        del data[topic_key]
        save_user_data(uid, data)
        
        # Xabar
        msg = f"✅ <b>{topic_num}-topik o'chirildi!</b>\n\n"
        msg += "🔄 Tiklash uchun:\n"
        msg += f"<code>rs.{topic_num}</code>"
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(
            text="◀️ Topiklar ro'yxatiga qaytish",
            callback_data="back_topics"
        ))
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode="HTML",
            reply_markup=markup
        )
        
        bot.answer_callback_query(call.id, "✅ O'chirildi!")
    
    # ============================================
    # ORTGA TUGMALARI
    # ============================================
    
    # Topiklarqa qaytish
    elif data_str == 'back_topics':
        data = load_user_data(uid)
        topics = []
        for topic_key in data.keys():
            if topic_key.startswith("Topik-"):
                topic_num = topic_key.replace("Topik-", "")
                if topic_num.isdigit():
                    topics.append(int(topic_num))
        
        markup = get_topics_inline(topics, uid)
        
        msg = get_text(uid, 'topics_title') + '\n\n'
        msg += get_text(uid, 'topics_count').format(len(topics)) + '\n\n'
        msg += get_text(uid, 'select_topic_inline')
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    # Bo'limlarga qaytish
    elif data_str.startswith('back_sections_'):
        topic_num = data_str.replace('back_sections_', '')
        user_context.pop(uid, None)

        msg, markup = build_topic_page(uid, topic_num)
        bot.edit_message_text(
            msg, uid, call.message.id,
            parse_mode='HTML', reply_markup=markup
        )
    
    # Savollarga qaytish
    elif data_str.startswith('back_questions_'):
        parts = data_str.replace('back_questions_', '').split('_')
        topic_num = parts[0]
        section_type = parts[1]
        
        # Context tozalash (savol sahifasidan chiqayotganda)
        if uid in user_context:
            del user_context[uid]
        
        # Ma'lumotlarni yuklash
        data = load_user_data(uid)
        topic_key = f'Topik-{topic_num}'
        
        # Bo'lim nomi
        section_map = {
            'r': 'reading',
            'w': 'writing',
            'l': 'listening'
        }
        section = section_map[section_type]
        
        # So'zlar sonini hisoblash har bir savol uchun
        questions_data = {}
        
        if topic_key in data and section in data[topic_key]:
            questions = data[topic_key][section]
            
            # Savol raqamlarini aniqlash
            if section_type == 'w':
                question_range = range(51, 55)  # 51-54
            else:
                question_range = range(1, 51)   # 1-50
            
            for q_num in question_range:
                q_key = f"{q_num}-savol so'zlari"
                if q_key in questions:
                    questions_data[q_num] = len(questions[q_key])
                else:
                    questions_data[q_num] = 0
        
        # Savollar inline - so'zlar soni bilan
        markup = get_questions_inline(topic_num, section_type, uid, questions_data)
        
        section_names = {
            'r': 'reading',
            'w': 'writing',
            'l': 'listening'
        }
        
        msg = get_text(uid, f'questions_header_{section_names[section_type]}').format(topic_num) + '\n\n'
        msg += get_text(uid, 'select_question')
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            reply_markup=markup
        )

    # ============================================
    # RMALL TASDIQLASH: confirm_rmall_83_r
    # ============================================
    elif data_str.startswith('confirm_rmall_'):
        parts = data_str.replace('confirm_rmall_', '').split('_')
        topic_num, section_type = parts[0], parts[1]

        topic_key = f'Topik-{topic_num}'
        section_name = SECTION_MAP[section_type]

        data = load_user_data(uid)
        sec = data.get(topic_key, {}).get(section_name, {})
        removed_count = sum(len(w) for w in sec.values())

        if removed_count == 0:
            bot.answer_callback_query(call.id, "❌ So'zlar yo'q!")
            return

        # Backup (tiklash uchun)
        create_backup(uid, 'section_words', {k: dict(v) for k, v in sec.items()}, f"{topic_num}_{section_type}")

        for q_key in sec:
            sec[q_key] = {}
        save_user_data(uid, data)

        msg, markup = build_section_page(
            uid, topic_num, section_type,
            note=f"🗑 <b>Barcha so'zlar o'chirildi! ({removed_count} ta)</b>"
        )
        send_long(uid, msg, markup, edit_id=call.message.id)
        bot.answer_callback_query(call.id, "✅ O'chirildi!")

    # ============================================
    # RMALL BEKOR QILISH: cancel_rmall_83_r
    # ============================================
    elif data_str.startswith('cancel_rmall_'):
        parts = data_str.replace('cancel_rmall_', '').split('_')
        topic_num, section_type = parts[0], parts[1]

        msg, markup = build_section_page(uid, topic_num, section_type)
        send_long(uid, msg, markup, edit_id=call.message.id)
        bot.answer_callback_query(call.id, "❌ Bekor qilindi")

    # ============================================
    # SOZLAMALAR CALLBACKS
    # ============================================
    elif data_str == 'settings_language':
        lang = get_user_language(uid)
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        markup.add(
            types.InlineKeyboardButton('🇺🇿 O\'zbek', callback_data='set_lang_uz'),
            types.InlineKeyboardButton('🇰🇷 한국어', callback_data='set_lang_ko')
        )
        markup.add(types.InlineKeyboardButton('◀️ Ortga' if lang == 'uz' else '◀️ 뒤로', callback_data='settings_back'))
        
        bot.edit_message_text(
            get_text(uid, 'select_language'),
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    elif data_str.startswith('set_lang_'):
        new_lang = data_str.replace('set_lang_', '')
        set_user_language(uid, new_lang)
        
        bot.answer_callback_query(call.id, get_text(uid, 'language_changed'))
        
        # Sozlamalarga qaytish
        lang = get_user_language(uid)
        markup = types.InlineKeyboardMarkup(row_width=1)
        
        if lang == 'uz':
            markup.add(types.InlineKeyboardButton('👥 users', callback_data='settings_users'))
            markup.add(types.InlineKeyboardButton('🌐 language', callback_data='settings_language'))
            markup.add(types.InlineKeyboardButton('🔐 password', callback_data='settings_password'))
            markup.add(types.InlineKeyboardButton('ℹ️ about', callback_data='settings_about'))
            markup.add(types.InlineKeyboardButton('🔙 back', callback_data='settings_back'))
        else:
            markup.add(types.InlineKeyboardButton('👥 사용자', callback_data='settings_users'))
            markup.add(types.InlineKeyboardButton('🌐 언어', callback_data='settings_language'))
            markup.add(types.InlineKeyboardButton('🔐 비밀번호', callback_data='settings_password'))
            markup.add(types.InlineKeyboardButton('ℹ️ 정보', callback_data='settings_about'))
            markup.add(types.InlineKeyboardButton('🔙 뒤로', callback_data='settings_back'))
        
        bot.edit_message_text(
            get_text(uid, 'settings_menu'),
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    elif data_str == 'settings_about':
        lang = get_user_language(uid)
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton('◀️ Ortga' if lang == 'uz' else '◀️ 뒤로', callback_data='settings_back'))
        
        bot.edit_message_text(
            get_text(uid, 'about_bot'),
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    # ============================================
    # YANGI: PAROLNI O'ZGARTIRISH (avval eski, keyin yangi)
    # ============================================
    elif data_str == 'settings_password':
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Faqat admin parolni o'zgartira oladi!")
            return
        
        lang = get_user_language(uid)
        markup = types.InlineKeyboardMarkup(row_width=1)
        
        if lang == 'uz':
            markup.add(types.InlineKeyboardButton('👤 User paroli', callback_data='changepass_user'))
            markup.add(types.InlineKeyboardButton('👑 Admin paroli', callback_data='changepass_admin'))
            markup.add(types.InlineKeyboardButton('◀️ Ortga', callback_data='back_to_settings_menu'))
            msg = "🔐 <b>PAROLNI O'ZGARTIRISH</b>\n\nQaysi parolni o'zgartirmoqchisiz?"
        else:
            markup.add(types.InlineKeyboardButton('👤 사용자 비밀번호', callback_data='changepass_user'))
            markup.add(types.InlineKeyboardButton('👑 관리자 비밀번호', callback_data='changepass_admin'))
            markup.add(types.InlineKeyboardButton('◀️ 뒤로', callback_data='back_to_settings_menu'))
            msg = "🔐 <b>비밀번호 변경</b>\n\n어떤 비밀번호를 변경하시겠습니까?"
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode="HTML",
            reply_markup=markup
        )
    
    elif data_str in ('changepass_user', 'changepass_admin'):
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Faqat admin parolni o'zgartira oladi!")
            return
        
        role = 'user' if data_str == 'changepass_user' else 'admin'
        
        user_context[uid] = {
            'action': 'change_password_old',
            'role': role
        }
        
        lang = get_user_language(uid)
        if lang == 'uz':
            msg = f"🔐 <b>{role.upper()} PAROLINI O'ZGARTIRISH</b>\n\n🔑 Avval ESKI parolni kiriting:"
        else:
            msg = f"🔐 <b>{role.upper()} 비밀번호 변경</b>\n\n🔑 먼저 기존 비밀번호를 입력하세요:"
        
        bot.send_message(uid, msg, parse_mode='HTML')
        bot.answer_callback_query(call.id)
    
    # ============================================
    # YANGI: FOYDALANUVCHILAR RO'YXATI (ISM bilan tugmalar)
    # ============================================
    elif data_str == 'settings_users':
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Admin emas!")
            return
        
        users = get_all_users()
        users_details = [get_user_details(u) for u in users]
        
        markup = get_users_list_inline(users_details, uid)
        
        msg = f"👥 <b>Foydalanuvchilar</b> — {len(users)} ta\n"
        msg += "👑 admin · 🔒 blok · 👤 faol"
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode='HTML',
            reply_markup=markup
        )
    
    # ============================================
    # YANGI: BITTA USER TAFSILOTI
    # ============================================
    elif data_str.startswith('user_detail_'):
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Admin emas!")
            return
        
        target_id = data_str.replace('user_detail_', '')
        details = get_user_details(target_id)
        
        msg = format_user_details(uid, details)
        markup = get_user_detail_inline(target_id, details['blocked'], details['protected'], uid)
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode='HTML',
            reply_markup=markup
        )
        bot.answer_callback_query(call.id)
    
    # ============================================
    # YANGI: BLOKLASH / BLOKDAN CHIQARISH (bitta tugma)
    # ============================================
    elif data_str.startswith('toggle_block_'):
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Admin emas!")
            return
        
        target_id = data_str.replace('toggle_block_', '')
        
        # DIQQAT: himoyalangan (admin/bot egasi) userlarni bloklab bo'lmaydi
        if is_protected_user(target_id):
            bot.answer_callback_query(
                call.id,
                "🚫 Bu foydalanuvchi himoyalangan (admin/bot egasi) - bloklab bo'lmaydi!",
                show_alert=True
            )
            return
        
        current_details = get_user_details(target_id)
        new_status = not current_details['blocked']
        
        success = set_user_blocked(target_id, new_status)
        
        if success:
            alert = "🔒 Foydalanuvchi bloklandi!" if new_status else "✅ Foydalanuvchi blokdan chiqarildi!"
            bot.answer_callback_query(call.id, alert)
        else:
            bot.answer_callback_query(call.id, "❌ Amalga oshmadi!")
        
        # Sahifani yangilash
        details = get_user_details(target_id)
        msg = format_user_details(uid, details)
        markup = get_user_detail_inline(target_id, details['blocked'], details['protected'], uid)
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode='HTML',
            reply_markup=markup
        )
    
    # ============================================
    # YANGI: USERNI O'CHIRISH - TASDIQLASH SO'RASH
    # (faqat lug'at ma'lumotlari o'chadi, akkaunt qoladi)
    # ============================================
    elif data_str.startswith('delete_user_'):
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Admin emas!")
            return
        
        target_id = data_str.replace('delete_user_', '')
        
        # DIQQAT: himoyalangan (admin/bot egasi) userlarni o'chirib bo'lmaydi
        if is_protected_user(target_id):
            bot.answer_callback_query(
                call.id,
                "🚫 Bu foydalanuvchi himoyalangan (admin/bot egasi) - o'chirib bo'lmaydi!",
                show_alert=True
            )
            return
        
        details = get_user_details(target_id)
        full_name = f"{details['first_name']} {details['last_name']}".strip()
        
        msg = f"⚠️ <b>TASDIQLASH</b>\n\n"
        msg += f"<b>{full_name}</b> (ID: <code>{target_id}</code>)\n"
        msg += f"ning LUG'AT ma'lumotlarini butunlay o'chirmoqchimisiz?\n\n"
        msg += f"📚 Topiklar: {details['topics']} ta\n"
        msg += f"📝 So'zlar: {details['words']} ta\n\n"
        msg += "ℹ️ Akkaunt ma'lumotlari (ism, username) saqlanib qoladi.\n"
        msg += "❗ Lug'at ma'lumotlari ortga qaytarilmaydi!"
        
        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_deluser_{target_id}"),
            types.InlineKeyboardButton(text="❌ Yo'q", callback_data=f"user_detail_{target_id}")
        )
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode="HTML",
            reply_markup=markup
        )
        bot.answer_callback_query(call.id)
    
    # ============================================
    # YANGI: USERNI O'CHIRISHNI TASDIQLASH
    # ============================================
    elif data_str.startswith('confirm_deluser_'):
        if not is_admin(uid):
            bot.answer_callback_query(call.id, "❌ Admin emas!")
            return
        
        target_id = data_str.replace('confirm_deluser_', '')
        
        # Yana bir bor DIQQAT bilan tekshiramiz - himoyalangan bo'lsa hech qachon o'chmaydi
        if is_protected_user(target_id):
            bot.answer_callback_query(
                call.id,
                "🚫 Bu foydalanuvchi himoyalangan (admin/bot egasi) - o'chirib bo'lmaydi!",
                show_alert=True
            )
            return
        
        delete_user_dictionary_only(target_id)
        
        msg = f"✅ <b>Foydalanuvchi (ID: {target_id}) lug'at ma'lumotlari o'chirildi!</b>\n\n"
        msg += "ℹ️ Akkaunt ma'lumotlari (ism, username, qo'shilgan sana) saqlanib qoldi."
        
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(text="◀️ Userlar ro'yxati", callback_data="settings_users"))
        
        bot.edit_message_text(
            msg,
            uid,
            call.message.id,
            parse_mode="HTML",
            reply_markup=markup
        )
        
        bot.answer_callback_query(call.id, "✅ O'chirildi!")
    
    # ============================================
    # SOZLAMALAR MENYUSIGA QAYTISH (users ro'yxatidan/parol menyusidan)
    # ============================================
    elif data_str == 'back_to_settings_menu':
        lang = get_user_language(uid)
        markup = types.InlineKeyboardMarkup(row_width=1)
        
        if lang == 'uz':
            markup.add(types.InlineKeyboardButton('👥 users', callback_data='settings_users'))
            markup.add(types.InlineKeyboardButton('🌐 language', callback_data='settings_language'))
            markup.add(types.InlineKeyboardButton('🔐 password', callback_data='settings_password'))
            markup.add(types.InlineKeyboardButton('ℹ️ about', callback_data='settings_about'))
            markup.add(types.InlineKeyboardButton('🔙 back', callback_data='settings_back'))
        else:
            markup.add(types.InlineKeyboardButton('👥 사용자', callback_data='settings_users'))
            markup.add(types.InlineKeyboardButton('🌐 언어', callback_data='settings_language'))
            markup.add(types.InlineKeyboardButton('🔐 비밀번호', callback_data='settings_password'))
            markup.add(types.InlineKeyboardButton('ℹ️ 정보', callback_data='settings_about'))
            markup.add(types.InlineKeyboardButton('🔙 뒤로', callback_data='settings_back'))
        
        bot.edit_message_text(
            get_text(uid, 'settings_menu'),
            uid,
            call.message.id,
            reply_markup=markup
        )
    
    elif data_str == 'settings_back':
        # Xabarni o'chirish
        try:
            bot.delete_message(uid, call.message.id)
        except:
            pass
        
        bot.answer_callback_query(call.id)
        return
    
    bot.answer_callback_query(call.id)
# ============================================
# /STATUS KOMANDASI
# ============================================

@bot.message_handler(commands=['status'])
def status_command_handler(message):
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    # 1. Login tekshirish
    if not is_logged_in(uid):
        bot.send_message(uid, get_text(uid, 'enter_password'))
        return
    
    # 2. Admin tekshirish
    if not is_admin(uid):
        bot.send_message(uid, "❌ Bu buyruq faqat admin uchun!")
        return
    
    # 3. Status yuborish
    try:
        stats = get_system_stats()
        status_text = format_system_status(uid, stats)
        bot.send_message(
            uid, 
            f"📊 <b>Tizim holati:</b>\n\n{status_text}", 
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"❌ Status xatolik: {e}")
        bot.send_message(uid, f"❌ Xatolik: {e}")

# ============================================
# PAROL O'ZGARTIRISH BUYRUQLARI
# YANGI: endi bu komandalar ham AVVAL ESKI, KEYIN YANGI parol
# so'raydigan bitta oqim (state) ni ishga tushiradi - argument
# sifatida parol yuborish endi ishlamaydi (xavfsizroq).
# ============================================
@bot.message_handler(commands=['newpass_user', 'newpass_admin'])
def change_password_handlers(message):
    uid = message.from_user.id
    
    if check_and_notify_blocked(uid):
        return
    
    if not is_logged_in(uid):
        bot.reply_to(message, "⚠️ Avval botga kiring!")
        return
    
    if not is_admin(uid):
        bot.reply_to(message, "❌ Bu buyruq faqat admin uchun!")
        return
    
    role = 'user' if 'newpass_user' in message.text else 'admin'
    
    user_context[uid] = {
        'action': 'change_password_old',
        'role': role
    }
    
    bot.reply_to(
        message,
        f"🔐 <b>{role.upper()} PAROLINI O'ZGARTIRISH</b>\n\n🔑 Avval ESKI parolni kiriting:",
        parse_mode="HTML"
    )


# ============================================
# YULDUZLI SO'ZLAR (*) - butun lug'atdan qidirish
# ============================================

def handle_starred_words(uid):
    """
    Boshida '*' bo'lgan (muhim/yulduzli) so'zlarni butun
    lug'atdan (barcha topik/bo'lim/savollardan) topib, chiroyli
    ro'yxat qilib beradi: shunchaki so'z → tarjima, hammasi bittada.
    """
    data = load_user_data(uid)
    results = []
    
    for topic_key, topic_data in data.items():
        if not topic_key.startswith("Topik-"):
            continue
        
        for section_name, questions in topic_data.items():
            for question_key, words in questions.items():
                for korean, uzbek in words.items():
                    if korean.strip().startswith('*'):
                        results.append((korean, uzbek))
    
    if not results:
        bot.send_message(uid, "❌ Yulduzli so'zlar topilmadi")
        return
    
    header = f"⭐ <b>YULDUZLI SO'ZLAR</b>\n"
    header += f"━━━━━━━━━━━━━━━━━\n"
    header += f"Jami: {len(results)} ta\n\n"
    footer = f"\n━━━━━━━━━━━━━━━━━"
    
    # Telegram xabar chegarasi ~4096 belgi. Hammasini bittada
    # yuborishga harakat qilamiz; faqat juda katta bo'lganda
    # xavfsizlik uchun bir nechta xabarga bo'lib yuboramiz
    # (hech qanday so'z kesib tashlanmaydi).
    chunks = []
    current = header
    for idx, (kr, uz) in enumerate(results, 1):
        line = f"{idx}. <b>{kr}</b> → {uz}\n"
        if len(current) + len(line) > 3900:
            chunks.append(current)
            current = ""
        current += line
    current += footer
    chunks.append(current)
    
    for chunk in chunks:
        bot.send_message(uid, chunk, parse_mode='HTML')


# ============================================
# STATE (CONTEXT) GA BOG'LIQ AMALLAR
# Bu funksiya endi text_handler ichida ENG BIRINCHI chaqiriladi,
# shuning uchun qidiruv/tahrirlash bilan hech qachon aralashib
# ketmaydi.
# ============================================

def handle_stateful_text(message, uid, text):
    """User biror action (context) ichida bo'lganda ishlaydigan handler"""
    ctx = user_context[uid]
    action = ctx.get('action')

    # ============================================
    # TAHRIR: bir nechta natijadan raqam bilan tanlash
    # ============================================
    if action == 'pick_edit':
        pending = ctx['pending']
        t = text.strip()

        if t == '0':
            user_context.pop(uid, None)
            bot.send_message(uid, "❌ Tahrirlash bekor qilindi")
            return
        if not t.isdigit():
            bot.send_message(uid, "Raqam yuboring (<code>0</code> — bekor qilish)", parse_mode='HTML')
            return

        p = pending[0]
        n = int(t)
        if not (1 <= n <= len(p['hits'])):
            bot.send_message(uid, f"❌ 1 dan {len(p['hits'])} gacha raqam yuboring")
            return

        data = load_user_data(uid)
        res = apply_edit_hit(data, p['hits'][n - 1], p['right'])
        if res is None:
            bot.send_message(uid, "❌ Bu so'z endi mavjud emas, tahrirlanmadi")
        else:
            save_user_data(uid, data)
            bot.send_message(uid, f"✅ <s>{res[0]}</s>\n    <b>{res[1]}</b>", parse_mode='HTML')

        pending.pop(0)
        if pending:
            ask_pick(uid, pending)
        else:
            user_context.pop(uid, None)
        return

    # ============================================
    # YANGI TOPIK YARATISH
    # ============================================
    elif action == 'create_topic':
        if not text.isdigit():
            bot.send_message(uid, get_text(uid, 'invalid_topic_number'))
            return
        
        topic_num = int(text)
        topic_key = f'Topik-{topic_num}'
        
        data = load_user_data(uid)
        if topic_key in data:
            bot.send_message(uid, get_text(uid, 'topic_exists').format(topic_num))
            return
        
        # Yangi topik yaratish
        data[topic_key] = {
            'reading': {},
            'writing': {},
            'listening': {}
        }
        # Har bir bo'limga bitta ichki kalit (so'zlar shu yerga yoziladi)
        data[topic_key]['reading']['1-savol so\'zlari'] = {}
        data[topic_key]['writing']['51-savol so\'zlari'] = {}
        data[topic_key]['listening']['1-savol so\'zlari'] = {}
        save_user_data(uid, data)
        bot.send_message(uid, get_text(uid, 'topic_created').format(topic_num))
        del user_context[uid]
    
    # ============================================
    # TOPIKNI O'CHIRISH
    # ============================================
    elif action == 'deleting_topic':
        try:
            topic_num = int(text)
            topic_key = f"Topik-{topic_num}"
            
            data = load_user_data(uid)
            
            if topic_key not in data:
                bot.send_message(uid, f"❌ {topic_num}-topik topilmadi!")
                return
            
            # Statistika
            stats = {}
            total_words = 0
            
            for section, questions in data[topic_key].items():
                section_words = 0
                for q_key, words in questions.items():
                    section_words += len(words)
                stats[section] = section_words
                total_words += section_words
            
            # Tasdiqlash
            msg = f"⚠️ <b>TASDIQLASH</b>\n\n"
            msg += f"<b>{topic_num}-topikni</b> o'chirmoqchimisiz?\n\n"
            msg += "📊 <b>Statistika:</b>\n"
            
            if 'reading' in stats:
                msg += f"📖 Reading: {stats['reading']} ta so'z\n"
            if 'writing' in stats:
                msg += f"✍️ Writing: {stats['writing']} ta so'z\n"
            if 'listening' in stats:
                msg += f"🎧 Listening: {stats['listening']} ta so'z\n"
            
            msg += f"\n<b>JAMI: {total_words} ta so'z</b>\n\n"
            msg += "❗ Barcha ma'lumotlar o'chib ketadi!"
            
            markup = types.InlineKeyboardMarkup()
            markup.row(
                types.InlineKeyboardButton(
                    text="✅ Ha, o'chirish",
                    callback_data=f"confirm_delete_{topic_num}"
                ),
                types.InlineKeyboardButton(
                    text="❌ Yo'q",
                    callback_data="back_topics"
                )
            )
            
            message_id = ctx.get('message_id')
            if message_id:
                try:
                    bot.edit_message_text(msg, uid, message_id, parse_mode="HTML", reply_markup=markup)
                except:
                    bot.send_message(uid, msg, parse_mode="HTML", reply_markup=markup)
            else:
                bot.send_message(uid, msg, parse_mode="HTML", reply_markup=markup)
            
            try:
                bot.delete_message(uid, message.message_id)
            except:
                pass
            
            user_context[uid]['action'] = None
            
        except ValueError:
            bot.send_message(uid, "❌ Noto'g'ri format! Raqam kiriting.")
        except Exception as e:
            bot.send_message(uid, f"❌ Xatolik: {e}")
            user_context[uid]['action'] = None
    
    # ============================================
    # YANGI: PAROLNI O'ZGARTIRISH - ESKI PAROL
    # ============================================
    elif action == 'change_password_old':
        role = ctx['role']
        passwords = load_passwords()
        current_pwd = passwords.get(f'{role}_password')
        
        if current_pwd is None:
            current_pwd = DEFAULT_ADMIN_PASSWORD if role == 'admin' else DEFAULT_USER_PASSWORD
        
        if text.strip() != str(current_pwd):
            bot.send_message(uid, "❌ Eski parol noto'g'ri! Qaytadan urinib ko'ring:")
            return
        
        user_context[uid] = {'action': 'change_password_new', 'role': role}
        bot.send_message(uid, "✅ Eski parol to'g'ri!\n\n🔑 Endi YANGI parolni kiriting:")
    
    # ============================================
    # YANGI: PAROLNI O'ZGARTIRISH - YANGI PAROL
    # ============================================
    elif action == 'change_password_new':
        role = ctx['role']
        new_pwd = text.strip()
        
        if len(new_pwd) < 4:
            bot.send_message(uid, "❌ Parol kamida 4 ta belgidan iborat bo'lishi kerak! Qaytadan kiriting:")
            return
        
        if update_password(role, new_pwd):
            bot.send_message(uid, f"✅ <b>{role.capitalize()} paroli muvaffaqiyatli o'zgartirildi!</b>", parse_mode="HTML")
        else:
            bot.send_message(uid, "❌ Xatolik yuz berdi. passwords.json faylini tekshiring.")
        
        del user_context[uid]
    
    # ============================================
    # SO'Z QO'SHISH
    # ============================================
    elif action == 'add_word':
        topic_num = ctx['topic']
        section_type = ctx['section']

        topic_key = f'Topik-{topic_num}'
        section_name = SECTION_MAP[section_type]

        words = parse_multiline_words(text)
        if not words:
            bot.send_message(uid, get_text(uid, 'no_words_parsed'))
            return

        data = load_user_data(uid)
        sec = data.setdefault(topic_key, {}).setdefault(section_name, {})

        # Yangi so'zlar bo'limdagi ENG OXIRGI savol kalitiga yoziladi (oxirida chiqadi)
        if sec:
            target_key = sorted(sec.keys(), key=_q_sort_key)[-1]
        else:
            target_key = "51-savol so'zlari" if section_type == 'w' else "1-savol so'zlari"
        sec.setdefault(target_key, {})

        def norm(s):
            """Solishtirish uchun: yulduz, harf kattaligi, apostrof turlari, ortiqcha bo'shliq"""
            s = s.strip().lstrip('*').lower()
            for ch in ("‘", "’", "ʻ", "ʼ", "`", "´"):
                s = s.replace(ch, "'")
            return " ".join(s.split())

        def split_parts(uz):
            return [p.strip() for p in uz.split(',') if p.strip()]

        # Bo'limdagi mavjud so'zlar: yulduzsiz koreys -> (savol_kaliti, asl_kalit)
        existing = {}
        for qk, wd in sec.items():
            for kr in wd:
                existing[kr.lstrip('*')] = (qk, kr)

        added = 0
        merged = 0
        skipped = []   # avvaldan mavjud bo'lgani uchun qo'shilmaganlar

        for w in words:
            kr, uz = w['korean'], w['uzbek']
            key = kr.lstrip('*')
            new_parts = split_parts(uz)

            if key in existing:
                qk, old_kr = existing[key]
                old_uz = sec[qk][old_kr]
                old_norm = {norm(p) for p in split_parts(old_uz)}

                fresh = []
                for p in new_parts:
                    n = norm(p)
                    if n not in old_norm:
                        fresh.append(p)
                        old_norm.add(n)

                if fresh:
                    sec[qk][old_kr] = old_uz + ", " + ", ".join(fresh)
                    merged += 1
                else:
                    skipped.append(f"{kr.lstrip('*')} → {uz}")
            else:
                seen, uniq = set(), []
                for p in new_parts:
                    n = norm(p)
                    if n not in seen:
                        seen.add(n)
                        uniq.append(p)
                sec[target_key][kr] = ", ".join(uniq) if uniq else uz
                existing[key] = (target_key, kr)
                added += 1

        save_user_data(uid, data)

        # 1) Avval: izohsiz bo'lim sahifasi (so'zlar jadvali + tugmalar)
        msg, markup = build_section_page(uid, topic_num, section_type)
        send_long(uid, msg, markup)

        # 2) Oxirida: natija + avvaldan mavjudlar - BITTA xabarda
        summary = ""
        if added:
            summary += f"✅ <b>{added} ta yangi so'z qo'shildi</b>\n"
        if merged:
            summary += f"🔗 {merged} ta so'zga yangi ma'no qo'shildi\n"
        if not added and not merged:
            summary += "❌ Yangi so'z qo'shilmadi\n"

        if skipped:
            summary += f"\n⏭ <b>{len(skipped)} ta so'z avvaldan mavjud edi, qo'shilmadi:</b>\n\n"

        chunk = summary
        for s in skipped:
            line = f"• {s}\n"
            if len(chunk) + len(line) > 3900:
                bot.send_message(uid, chunk, parse_mode='HTML')
                chunk = ""
            chunk += line
        if chunk.strip():
            bot.send_message(uid, chunk, parse_mode='HTML')

        # 3) Bitta xabar qabul qilingach qo'shish rejimidan AVTOMATIK chiqadi
        #    (yana qo'shish uchun bo'lim sahifasidagi ➕ tugmasi turadi)
        user_context.pop(uid, None)

    # ============================================
    # SO'Z O'CHIRISH (+ rmall = barchasini o'chirish)
    # ============================================
    elif action == 'remove_word':
        topic_num = ctx['topic']
        section_type = ctx['section']

        topic_key = f'Topik-{topic_num}'
        section_name = SECTION_MAP[section_type]

        data = load_user_data(uid)
        merged = get_section_words(data, topic_key, section_name)  # [(q_key, kr, uz)]

        if not merged:
            bot.send_message(uid, "❌ Bu bo'limda so'zlar yo'q!")
            user_context.pop(uid, None)
            return

        # ---------- RMALL: tasdiqlash so'raladi ----------
        if text.strip().lower() == 'rmall':
            user_context.pop(uid, None)

            msg = "⚠️ <b>TASDIQLASH</b>\n\n"
            msg += f"<b>{topic_num}-topik > {SECTION_TITLES[section_type]}</b>\n"
            msg += f"ichidagi <b>barcha {len(merged)} ta so'zni</b> o'chirmoqchimisiz?\n\n"
            msg += "❗ Ushbu amal ortga qaytarilmaydi (biroq backup saqlanadi)"

            markup = types.InlineKeyboardMarkup()
            markup.row(
                types.InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data=f"confirm_rmall_{topic_num}_{section_type}"),
                types.InlineKeyboardButton(text="❌ Yo'q", callback_data=f"cancel_rmall_{topic_num}_{section_type}")
            )
            bot.send_message(uid, msg, parse_mode='HTML', reply_markup=markup)
            return

        # ---------- Raqam yoki so'z bo'yicha ----------
        sec = data[topic_key][section_name]
        words_to_remove = [w.strip() for w in text.split(',') if w.strip()]

        removed_list = []
        not_found_list = []
        done = set()  # (q_key, kr)

        for word in words_to_remove:
            target = None

            if word.isdigit():
                i = int(word) - 1
                if 0 <= i < len(merged):
                    target = merged[i]
                else:
                    not_found_list.append(f"{word} (raqam xato)")
                    continue
            else:
                clean = word.lstrip('*')
                for item in merged:
                    if item[1].lstrip('*') == clean:
                        target = item
                        break
                if not target:
                    for item in merged:
                        if item[2].lstrip('*') == clean:
                            target = item
                            break

            if target and (target[0], target[1]) not in done:
                q_key, kr, uz = target
                if kr in sec.get(q_key, {}):
                    del sec[q_key][kr]
                    done.add((q_key, kr))
                    removed_list.append(f"{kr} → {uz}")
            elif not target:
                not_found_list.append(word)

        if removed_list:
            save_user_data(uid, data)

        note = ""
        if removed_list:
            note += f"✅ <b>O'chirildi ({len(removed_list)} ta):</b>\n"
            note += "\n".join(f"• {r}" for r in removed_list)
        if not_found_list:
            if note:
                note += "\n\n"
            note += f"❌ <b>Topilmadi ({len(not_found_list)} ta):</b>\n"
            note += "\n".join(f"• {n}" for n in not_found_list)

        msg, markup = build_section_page(uid, topic_num, section_type, note=note)
        send_long(uid, msg, markup)

        # O'chirish BITTA marta ishlaydi - qayta o'chirish uchun 🗑 ni qayta bosing
        user_context.pop(uid, None)
        return


# ============================================
# TEXT MESSAGE HANDLER (Context asosida)
# ============================================

@bot.message_handler(func=lambda m: True, content_types=['text'])
def text_handler(message):
    """Barcha text xabarlar uchun"""
    uid = message.from_user.id
    text = message.text.strip()

    # ============================================
    # 0) DOIMIY ADMIN BLOKI - hamma narsadan oldin!
    # ============================================
    if check_and_notify_blocked(uid):
        return
    # Sessiya tugagan bo'lsa - yuborilgan matn PAROL deb tekshiriladi
    # (qidiruv/tahrirlashga ketib qolmaydi)
    if not is_logged_in(uid):
        password_handler(message)
        return
    if is_bug_message(text):
        if not is_logged_in(uid):
            bot.send_message(uid, get_text(uid, 'enter_password'))
            return
        cmd, arg = parse_command(text)
        if cmd == 'list':
            bot.send_message(uid, list_bugs())
        elif cmd == 'file':
            if os.path.exists(BUG_FILE) and os.path.getsize(BUG_FILE) > 0:
                with open(BUG_FILE, 'rb') as f:
                    bot.send_document(uid, f, caption="🐞 bug.txt")
            else:
                bot.send_message(uid, "📭 Bug ro'yxati bo'sh")
        elif cmd == 'del':
            n, err = delete_bugs(arg)
            if err:
                bot.send_message(uid, err)
            else:
                bot.send_message(uid, f"🗑 {n} ta bug o'chirildi\n\n" + list_bugs())
        elif cmd == 'clear':
            n = clear_bugs()
            bot.send_message(uid, f"🗑 Hammasi o'chirildi ({n} ta)")
        else:
            num = save_bug(text)
            if num:
                bot.send_message(uid, f"🐞 Bug #{num} yozildi")
            else:
                bot.send_message(uid, "❌ Matn bo'sh. Format: Bb bug matni")
        return

    # ============================================
    # 1) STATE (CONTEXT) BOR-YO'QLIGINI TEKSHIRISH — ENG BIRINCHI!
    # ============================================
    if uid in user_context and user_context[uid].get('action'):
        handle_stateful_text(message, uid, text)
        return

    # ============================================
    # 2) YULDUZLI SO'ZLAR: hohlagan joydan aynan "*" yuborilsa
    # ============================================
    if text == '*':
        handle_starred_words(uid)
        return

    # ============================================
    # 2.5) SO'Z TAHRIRLASH: "a - b", "a=b" yoki "133 - b" (raqam = bo'limdagi hozirgi raqam)
    # ============================================
    edit_items = parse_edit_items(text)
    if edit_items:
        data = load_user_data(uid)
        if not data:
            bot.send_message(uid, "❌ Lug'atingiz bo'sh!")
            return

        lines, changed, pending = [], False, []
        for left, right in edit_items:

            # ---- RAQAM BO'YICHA (bo'lim sahifasidagi hozirgi raqam) ----
            if left.isdigit():
                cur = LAST_SECTION.get(uid)
                if not cur:
                    lines.append(f"❌ <b>{left}</b>: avval bo'limni oching (📂 BO'LIMLAR → topik → bo'lim)")
                    continue
                t_num, s_type = cur
                tk = f'Topik-{t_num}'
                sn = SECTION_MAP[s_type]
                items = get_section_words(data, tk, sn)
                i = int(left)
                if not (1 <= i <= len(items)):
                    lines.append(f"❌ <b>{left}</b> raqami mavjud emas (jami {len(items)} ta), tahrirlanmadi")
                    continue
                q_key, kr, uz = items[i - 1]
                res = apply_edit_hit(data, {'tk': tk, 'sn': sn, 'qk': q_key, 'kr': kr}, right)
                if res is None:
                    lines.append(f"❌ <b>{left}</b> mavjud emas, tahrirlanmadi")
                else:
                    changed = True
                    lines.append(f"✅ <b>{i}.</b> <s>{res[0]}</s>\n    <b>{res[1]}</b>")
                continue

            # ---- SO'Z BO'YICHA ----
            res = apply_edit(data, left, right)
            if res[0] == 'ok':
                changed = True
                lines.append(f"✅ <s>{res[1]}</s>\n    <b>{res[2]}</b>")
            elif res[0] == 'many':
                pending.append({'left': left, 'right': right, 'hits': res[1]})
            else:
                lines.append(f"❌ <b>{left}</b> mavjud emas, tahrirlanmadi")

        if changed:
            save_user_data(uid, data)
        if lines:
            bot.send_message(uid, "\n\n".join(lines), parse_mode='HTML')
        if pending:
            ask_pick(uid, pending)
        return

    # ============================================
    # 3) SO'Z QIDIRISH - oddiy matn yoki s.matn
    # ============================================
    if not text.startswith('/') and len(text) >= 2:
        search_word = text[2:].strip() if text.lower().startswith('s.') else text.strip()

        data = load_user_data(uid)
        results = []

        for topic_key, topic_data in data.items():
            if not topic_key.startswith("Topik-"):
                continue

            topic_num = topic_key.replace("Topik-", "")

            for section_name, questions in topic_data.items():
                for question_key, words in questions.items():
                    question_num = question_key.replace("-savol so'zlari", "")

                    for korean, uzbek in words.items():
                        if search_word.lower() in korean.lower() or search_word.lower() in uzbek.lower():
                            results.append({
                                'korean': korean,
                                'uzbek': uzbek,
                                'location': f"{topic_num}>{question_num}"
                            })

        if results:
            msg = f"🔍 <b>{search_word}</b> ({len(results)} ta)\n\n"

            for idx, r in enumerate(results[:20], 1):
                msg += f"{idx}. <b>{r['korean']}</b> → {r['uzbek']}\n"
                msg += f"   📍 {r['location']}\n"

            if len(results) > 20:
                msg += f"\n... va yana {len(results) - 20} ta"

            bot.send_message(uid, msg, parse_mode='HTML')
        else:
            bot.send_message(
                uid,
                f"❌ <b>{search_word}</b> lug'atda mavjud emas",
                parse_mode='HTML'
            )
        return

    # Hech biriga to'g'ri kelmadi - hech narsa qilmaymiz

# ============================================
# MONITORING (AUTO)
# ============================================
def auto_monitor():
    """Avtomatik monitoring"""
    while True:
        try:
            if ADMIN_ID:
                check_battery_warning(bot, ADMIN_ID)
        except:
            pass
        time.sleep(600)

def clean_old_backups():
    """Eski backuplarni tozalash"""
    while True:
        try:
            now = time.time()
            cutoff = now - (BACKUP_CLEANUP_HOURS * 3600)

            if os.path.exists(BACKUPS_DIR):
                deleted_count = 0
                for f in os.listdir(BACKUPS_DIR):
                    if f.startswith("backup_") and f.endswith(".json"):
                        file_path = os.path.join(BACKUPS_DIR, f)
                        if os.path.getmtime(file_path) < cutoff:
                            os.remove(file_path)
                            deleted_count += 1
                
                if deleted_count > 0:
                    print(f"🧹 Tozalash: {deleted_count} ta eski backup o'chirildi.")
        except Exception as e:
            print(f"❌ Tozalashda xato: {e}")
        
        time.sleep(3600)
# ==================== ISHGA TUSHIRISH (YANGILANGAN) ====================

if __name__ == "__main__":
    # 1. Monitoringni fonda ishga tushirish
    threading.Thread(target=clean_old_backups, daemon=True).start()

    try:
        # 2. MENU BUYRUQLARINI O'RNATISH (YANGI!)
        bot.set_my_commands([
            types.BotCommand("start", "🏠 Botni qayta ishga tushirish"),
            types.BotCommand("help", "❓ Yordam va yo'riqnoma"),
            types.BotCommand("status", "📊 Tizim holati (Admin)")
        ])

        me = bot.get_me()
        print(f"\n{'='*40}")
        print(f"BOT: @{me.username}")
        print(f"STATUS: RUNNING ✅")
        print(f"MENU: COMMANDS SET SUCCESSFULLY ✅")
        print(f"{'='*40}\n")
        
        # 3. Pollingni boshlash
        bot.infinity_polling()
        
    except Exception as e:
        print(f"CRITICAL ERROR: {e}")