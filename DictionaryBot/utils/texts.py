# -*- coding: utf-8 -*-
"""
MATNLAR - IKKI TIL
O'zbek va Koreys tillarida barcha matnlar
"""

TEXTS = {
    'uz': {
            # TOPIKLAR
        'topics_title': '📚 TOPIKLAR',
        'topics_count': 'Jami: {} ta topik',
        'select_topic_inline': 'Topikni tanlang:',
        
        # YANGI TOPIK
        'add_topic_button': '➕ ADD',
        'enter_topic_number': '📚 YANGI TOPIK YARATISH\n\nTopik raqamini kiriting:\n(masalan: 43)',
        'topic_created': '✅ Topik-{} yaratildi!\n\n📖 Reading\n✍️ Writing\n🎧 Listening\n\nBo\'limni tanlab, so\'z qo\'shing.',
        'topic_exists': '❌ Topik-{} allaqachon mavjud!',
        'invalid_topic_number': '❌ Noto\'g\'ri raqam. Faqat raqam kiriting (masalan: 43)',
        
        # BO'LIMLAR
        'topic_header': '📖 TOPIK-{}',
        'select_section_inline': 'Bo\'limni tanlang:',
        'section_reading': '📖 Reading',
        'section_writing': '✍️ Writing',
        'section_listening': '🎧 Listening',
        
        # SAVOLLAR
        'questions_header_reading': '📖 TOPIK-{} > READING',
        'questions_header_writing': '📖 TOPIK-{} > WRITING',
        'questions_header_listening': '📖 TOPIK-{} > LISTENING',
        'select_question': 'Savol raqamini tanlang:',
        
        # SAVOL ICHIDA
        'question_location': '📍 Topik-{} > {} > {}-savol',
        'words_title': '📝 SO\'ZLAR:',
        'words_empty': '❌ So\'zlar yo\'q',
        'words_count': 'Jami: {} ta so\'z',
        
        # SO'Z QO'SHISH
        'add_word_button': '➕ So\'z qo\'shish',
        'enter_words': '📍 Topik-{} > {} > {}-savol\n\nSo\'zlarni kiriting (har qatorda):\n\nKoreyscha O\'zbekcha (bo\'sh joy bilan)\n\nMasalan:\n안녕 salom\n감사합니다 rahmat\n좋아요 yaxshi\n\nSo\'zlaringizni yuboring:',
        'words_added': '✅ {} ta so\'z qo\'shildi!',
        'no_words_parsed': '❌ So\'zlar tanilmadi. To\'g\'ri formatda yuboring:\n\n안녕 salom\n감사합니다 rahmat',
        
        # SO'Z O'CHIRISH
        'remove_word_button': '🗑 So\'z o\'chirish',
        'enter_word_to_remove': '📍 Topik-{} > {} > {}-savol\n\nO\'chiriladigan so\'zni kiriting:\n\nMasalan:\n안녕\n감사합니다',
        'word_removed': '✅ "{}" o\'chirildi!',
        'word_not_found': '❌ So\'z topilmadi: "{}"',
        'rmall_hint': '\n\n🗑 Shu savoldagi <b>barcha</b> so\'zlarni o\'chirish uchun: <code>rmall</code>\n(tasdiqlash so\'raladi)',
        
        # ORTGA
        'back_button': '◀️ Ortga',

        # ASOSIY
        'welcome': '👋 Korean-O\'zbek Lug\'at Botiga xush kelibsiz!',
        'enter_password': '🔐 Botdan foydalanish uchun parolni kiriting:',
        'password_correct': '✅ Xush kelibsiz!',
        'password_wrong': '❌ Noto\'g\'ri parol. Qayta urinib ko\'ring.',
        'password_blocked': '🚫 Siz 5 daqiqaga bloklangansiz.',
        
        # TUGMALAR
        'btn_sections': '📂 BO\'LIMLAR',
        'btn_settings': '⚙️ SOZLAMALAR',
        'btn_export_json': '📥 JSON',
        'btn_export_python': '🐍 PYTHON',
        'btn_back': '« Orqaga',
        
        # SOZLAMALAR
        'settings_menu': '⚙️ SOZLAMALAR',
        'btn_system_status': '📊 Tizim holati',
        'btn_users': '👥 Foydalanuvchilar',
        'btn_language': '🌐 Tilni o\'zgartirish',
        'btn_reset_password': '🔐 Parolni o\'zgartirish',
        'btn_about': 'ℹ️ Bot haqida',
        'back_to_main': '🏠 Asosiy menyuga qaytdingiz',
        
        # TIL
        'select_language': '🌐 Tilni tanlang:',
        'language_changed': '✅ Til o\'zgartirildi!',
        
        # BO'LIMLAR
        'topics_list': '📂 MAVJUD TOPIKLAR:',
        'no_topics': '❌ Lug\'at bo\'sh',
        'select_topic': '💡 Topikni tanlash uchun bosing',
        'topic_selected': '📌 {topic_num}-TOPIK',
        'select_section': '💡 Bo\'limni tanlash uchun bosing',
        
        # ADMIN
        'admin_panel': '👑 ADMIN PANEL',
        'users_list': '👥 FOYDALANUVCHILAR:',
        'no_users': '❌ Hozircha foydalanuvchilar yo\'q',
        'user_details': '📊 USER {user_id} MA\'LUMOTLARI',
        'user_topics': '📚 Topiklar: {count} ta',
        'user_words': '📖 So\'zlar: {count} ta',
        'user_file_size': '💾 Fayl hajmi: {size}',
        'btn_download_file': '📥 Faylni yuklash',
        'btn_details': '📂 Tafsilotlar',
        
        # TIZIM
        'system_status': '📊 TIZIM HOLATI',
        'uptime': '⏱ Ishlash vaqti: {time}',
        'battery': '🔋 Batareya: {percent}%',
        'temperature': '🌡 Harorat: {temp}°C',
        'battery_status': '⚡ Holat: {status}',
        'battery_unavailable': '🔋 Batareya: Termux API yo\'q',
        'ram_usage': '🧠 RAM: {percent}%',
        'ram_size': '💾 RAM hajmi: {used}MB / {total}MB',
        'dict_size': '📦 Lug\'at hajmi: {size}',
        
        # EXPORT
        'export_json_caption': '📥 Lug\'at fayli (JSON format)',
        'export_python_caption': '🐍 Lug\'at fayli (Python format)',
        'export_empty': '❌ Lug\'at bo\'sh',
        
        # SO'ZLAR
        'word_added': '✅ {count} ta so\'z saqlandi!',
        'word_saved_location': '📍 Manzil: {topic} > {section} > {question}',
        'word_deleted': '🗑 So\'z o\'chirildi: {word}',
        'word_restored': '✅ So\'z tiklandi!',
        'word_not_found': '❌ Lug\'atda bunday so\'z topilmadi',
        'word_updated': '📝 Yangilandi: {old} → {new}',
        
        # XATOLAR
        'error_format': '❌ Format xato!',
        'error_not_found': '❌ Topilmadi',
        
        # YORDAM
        'help_title': '📚 YORDAM — FOYDALANISH YO\'RIQNOMASI',
        'help_add': (
            '➕ <b>SO\'Z QO\'SHISH</b>\n'
            '📂 BO\'LIMLAR → topik → bo\'lim (Reading / Writing / Listening) ga kiring, '
            '<b>➕ So\'z qo\'shish</b> tugmasini bosing va har qatorda yozing:\n'
            '<code>안녕 salom</code>\n'
            '<code>감사합니다 rahmat</code>\n'
            '(Koreys va o\'zbek orasida bo\'sh joy bo\'lsin)\n'
            '⭐ Muhim so\'z uchun boshiga <code>*</code> qo\'ying: <code>*안녕 salom</code>'
        ),
        'help_search': (
            '🔍 <b>SO\'Z QIDIRISH</b>\n'
            'Har yerdan shunchaki yozing:\n'
            '<code>안녕</code>  — koreys so\'z\n'
            '<code>salom</code>  — o\'zbek so\'z\n'
            'yoki <code>s.so\'z</code> formatida ham ishlaydi\n'
            '💡 Topilmasa — "mavjud emas" deb xabar beradi\n\n'
            '⭐ <b>YULDUZLI (MUHIM) SO\'ZLAR</b>\n'
            'Lug\'at yaratganda so\'z boshiga <code>*</code> qo\'ysangiz, u '
            '"muhim so\'z" hisoblanadi. Ularning barchasini ko\'rish uchun '
            'har yerdan shunchaki <code>*</code> belgisini yuboring — '
            'ro\'yxat darhol chiqadi'
        ),
        'help_edit': (
            '✏️ <b>SO\'Z TAHRIRLASH</b>\n'
            'Eski so\'z <b>-</b> yangi tarjima (tire atrofida bo\'sh joy bilan) yoki <b>=</b>:\n'
            '<code>안녕 - assalomu alaykum</code>\n'
            '<code>salom=안녕하세요</code>\n'
            '📝 Bir nechtasini vergul yoki yangi qator bilan ajrating:\n'
            '<code>안녕 - salom, 감사합니다 - rahmat</code>\n'
            '💡 Tarjimada vergul bo\'lsa ham xato bermaydi: '
            '<code>안녕 - salom, assalomu alaykum</code> bitta tarjima bo\'ladi\n'
            '💡 Koreys yoki o\'zbek tomondan yozsa ham bo\'ladi. '
            'O\'ng tomon koreyscha bo\'lsa koreys so\'zi, aks holda tarjima almashadi'
        ),
        'help_delete': (
            '🗑 <b>SO\'Z O\'CHIRISH</b>\n'
            'Bo\'lim ichida <b>🗑 So\'z o\'chirish</b> tugmasini bosing, so\'ng:\n'
            '<code>1</code>  — ro\'yxatdagi 1-so\'zni o\'chirish\n'
            '<code>1,3,5</code>  — bir nechtasini o\'chirish\n'
            '<code>안녕</code>  — so\'zning o\'zi bilan\n'
            '<code>rmall</code>  — shu bo\'limdagi <b>BARCHA</b> so\'zlarni '
            'o\'chirish (avval tasdiqlash so\'raladi)\n'
            '⚠️ Har safar faqat <b>bitta</b> o\'chirish amali bajariladi — '
            'yana o\'chirish uchun 🗑 tugmasini qaytadan bosing'
        ),
        'help_export': (
            '📥 <b>EKSPORT</b>\n'
            '• <b>JSON</b> tugmasi — barcha so\'zlar JSON faylda\n'
            '• <b>PYTHON</b> tugmasi — Python dict formatida'
        ),
        'help_tip': (
            '━━━━━━━━━━━━━━━━━\n'
            '💡 <b>ESLATMALAR:</b>\n'
            '• Qidirish, yulduzli so\'zlar va tahrirlash <b>har yerdan</b> ishlaydi\n'
            '• So\'z qo\'shish va o\'chirish faqat <b>bo\'lim ichida</b> ishlaydi\n'
            '• <b>/status</b> — tizim holati (Admin)\n'
            '• <b>/help</b> — shu yo\'riqnomani qayta ko\'rish'
        ),
            'help_bug': (
            '🐞 <b>BUG YOZISH</b>\n'
            '<code>Bb matn</code>  — bug yozadi\n'
            '<code>Bb list</code>  — ro\'yxat, <code>Bb file</code>  — fayl\n'
            '<code>Bb del 3</code> yoki <code>Bb del 1,3</code>  — o\'chirish\n'
            '<code>Bb clear</code>  — hammasini tozalash'
        ),
        
        # BOT HAQIDA
        'about_bot': 'ℹ️ BOT HAQIDA\n\n'
                     '📚 Korean-O\'zbek Lug\'at Bot\n'
                     '🤖 Versiya: 2.1\n'
                     '👨‍💻 Yaratuvchi: sir🤫\n\n'
                     '📝 Tavsif:\n'
                     'Bu bot koreys tilini o\'rganuvchilar uchun shaxsiy lug\'at yaratish imkonini beradi.\n\n'
                     '✨ Xususiyatlar:\n'
                     '• Shaxsiy lug\'at\n'
                     '• Ikki tilda (O\'zbek/Koreys)\n'
                     '• So\'zlarni saqlash va boshqarish\n'
                     '• Yulduzli (muhim) so\'zlar\n'
                     '• Export (JSON/Python)\n'
                     '• Admin panel',
        # MAIN MENU TUGMASI
        "home_stats": (
            "📊 <b>Statistika</b>\n\n"
            "👥 Jami foydalanuvchilar: <b>{users}</b>\n"
            "📚 Sizning topiklar: <b>{topics}</b>\n"
            "📝 Sizning so'zlar: <b>{words}</b>\n\n"
            "Tizim holati: <b> /status </b>\n\n"
            "💡 Kerakli tugmani bosing"
        ),
    
    },
    
    'ko': {

        # TOPIKLAR
        'topics_title': '📚 토픽',
        'topics_count': '총: {}개 토픽',
        'select_topic_inline': '토픽을 선택하세요:',
        
        # YANGI TOPIK
        'add_topic_button': '➕ 추가',
        'enter_topic_number': '📚 새 토픽 만들기\n\n토픽 번호를 입력하세요:\n(예: 43)',
        'topic_created': '✅ 토픽-{} 생성 완료!\n\n📖 읽기\n✍️ 쓰기\n🎧 듣기\n\n섹션을 선택해서 단어를 추가하세요.',
        'topic_exists': '❌ 토픽-{}이(가) 이미 있습니다!',
        'invalid_topic_number': '❌ 잘못된 번호입니다. 숫자만 입력하세요 (예: 43)',
        
        # BO'LIMLAR
        'topic_header': '📖 토픽-{}',
        'select_section_inline': '섹션을 선택하세요:',
        'section_reading': '📖 읽기',
        'section_writing': '✍️ 쓰기',
        'section_listening': '🎧 듣기',
        
        # SAVOLLAR
        'questions_header_reading': '📖 토픽-{} > 읽기',
        'questions_header_writing': '📖 토픽-{} > 쓰기',
        'questions_header_listening': '📖 토픽-{} > 듣기',
        'select_question': '질문 번호를 선택하세요:',
        
        # SAVOL ICHIDA
        'question_location': '📍 토픽-{} > {} > {}-질문',
        'words_title': '📝 단어:',
        'words_empty': '❌ 단어 없음',
        'words_count': '총: {}개 단어',
        
        # SO'Z QO'SHISH
        'add_word_button': '➕ 단어 추가',
        'enter_words': '📍 토픽-{} > {} > {}-질문\n\n단어를 입력하세요 (각 줄에):\n\n한국어 우즈베크어 (공백으로 구분)\n\n예:\n안녕 salom\n감사합니다 rahmat\n좋아요 yaxshi\n\n단어를 입력하세요:',
        'words_added': '✅ {}개 단어 추가됨!',
        'no_words_parsed': '❌ 단어를 인식할 수 없습니다. 올바른 형식으로 보내세요:\n\n안녕 salom\n감사합니다 rahmat',
        
        # SO'Z O'CHIRISH
        'remove_word_button': '🗑 단어 삭제',
        'enter_word_to_remove': '📍 토픽-{} > {} > {}-질문\n\n삭제할 단어를 입력하세요:\n\n예:\n안녕\n감사합니다',
        'word_removed': '✅ "{}" 삭제됨!',
        'word_not_found': '❌ 단어를 찾을 수 없음: "{}"',
        'rmall_hint': '\n\n🗑 이 질문의 <b>모든</b> 단어를 삭제하려면: <code>rmall</code>\n(확인 필요)',
        
        # ORTGA
        'back_button': '◀️ 뒤로',
        
        # ASOSIY
        'welcome': '👋 한국어-우즈베크어 사전 봇에 오신 것을 환영합니다!',
        'enter_password': '🔐 봇을 사용하려면 비밀번호를 입력하세요:',
        'password_correct': '✅ 환영합니다!',
        'password_wrong': '❌ 잘못된 비밀번호입니다. 다시 시도하세요.',
        'password_blocked': '🚫 5분 동안 차단되었습니다.',
        
        # TUGMALAR
        'btn_sections': '📂 섹션',
        'btn_settings': '⚙️ 설정',
        'btn_export_json': '📥 JSON',
        'btn_export_python': '🐍 PYTHON',
        'btn_back': '« 뒤로',
        
        # SOZLAMALAR
        'settings_menu': '⚙️ 설정',
        'btn_system_status': '📊 시스템 상태',
        'btn_users': '👥 사용자',
        'btn_language': '🌐 언어 변경',
        'btn_reset_password': '🔐 비밀번호 변경',
        'btn_about': 'ℹ️ 봇 정보',
        'back_to_main': '🏠 메인 메뉴로 돌아갔습니다',
        
        # TIL
        'select_language': '🌐 언어를 선택하세요:',
        'language_changed': '✅ 언어가 변경되었습니다!',
        
        # BO'LIMLAR
        'topics_list': '📂 사용 가능한 주제:',
        'no_topics': '❌ 사전이 비어 있습니다',
        'select_topic': '💡 주제를 선택하려면 클릭하세요',
        'topic_selected': '📌 {topic_num}-주제',
        'select_section': '💡 섹션을 선택하려면 클릭하세요',
        
        # ADMIN
        'admin_panel': '👑 관리자 패널',
        'users_list': '👥 사용자:',
        'no_users': '❌ 아직 사용자가 없습니다',
        'user_details': '📊 사용자 {user_id} 정보',
        'user_topics': '📚 주제: {count}개',
        'user_words': '📖 단어: {count}개',
        'user_file_size': '💾 파일 크기: {size}',
        'btn_download_file': '📥 파일 다운로드',
        'btn_details': '📂 자세히',
        
        # TIZIM
        'system_status': '📊 시스템 상태',
        'uptime': '⏱ 가동 시간: {time}',
        'battery': '🔋 배터리: {percent}%',
        'temperature': '🌡 온도: {temp}°C',
        'battery_status': '⚡ 상태: {status}',
        'battery_unavailable': '🔋 배터리: Termux API 없음',
        'ram_usage': '🧠 RAM: {percent}%',
        'ram_size': '💾 RAM 크기: {used}MB / {total}MB',
        'dict_size': '📦 사전 크기: {size}',
        
        # EXPORT
        'export_json_caption': '📥 사전 파일 (JSON 형식)',
        'export_python_caption': '🐍 사전 파일 (Python 형식)',
        'export_empty': '❌ 사전이 비어 있습니다',
        
        # SO'ZLAR
        'word_added': '✅ {count}개 단어가 저장되었습니다!',
        'word_saved_location': '📍 위치: {topic} > {section} > {question}',
        'word_deleted': '🗑 단어가 삭제되었습니다: {word}',
        'word_restored': '✅ 단어가 복원되었습니다!',
        'word_not_found': '❌ 사전에서 단어를 찾을 수 없습니다',
        'word_updated': '📝 업데이트됨: {old} → {new}',
        
        # XATOLAR
        'error_no_location': '⚠️ 먼저 주제와 섹션을 선택하세요\n\n예: >35r',
        'error_format': '❌ 형식 오류!',
        'error_not_found': '❌ 찾을 수 없음',
        
        # YORDAM
        'help_title': '📚 도움말 — 사용 가이드',
        'help_add': (
            '➕ <b>단어 추가</b>\n'
            '📂 섹션 → 토픽 → 분야(읽기 / 쓰기 / 듣기)에 들어가서 '
            '<b>➕ 단어 추가</b> 버튼을 누르고 각 줄에 입력:\n'
            '<code>안녕 salom</code>\n'
            '<code>감사합니다 rahmat</code>\n'
            '(한국어와 우즈베크어 사이에 공백 필요)\n'
            '⭐ 중요 단어는 앞에 <code>*</code>: <code>*안녕 salom</code>'
        ),

        'help_search': (
            '🔍 <b>단어 검색</b>\n'
            '어디서나 바로 입력:\n'
            '<code>안녕</code>  — 한국어 검색\n'
            '<code>salom</code>  — 우즈베크어 검색\n'
            '또는 <code>s.단어</code> 형식도 가능\n'
            '💡 찾지 못하면 "존재하지 않음" 메시지가 표시됩니다\n\n'
            '⭐ <b>중요(별표) 단어</b>\n'
            '단어를 만들 때 앞에 <code>*</code>를 붙이면 "중요 단어"로 '
            '표시됩니다. 모두 보려면 어디서나 <code>*</code>만 입력하세요 — '
            '즉시 목록이 표시됩니다'
        ),
        'help_edit': (
            '✏️ <b>단어 수정</b>\n'
            '이전 단어 <b>-</b> 새 번역 (하이픈 앞뒤에 공백) 또는 <b>=</b>:\n'
            '<code>안녕 - assalomu alaykum</code>\n'
            '<code>salom=안녕하세요</code>\n'
            '📝 여러 개는 쉼표 또는 줄바꿈으로 구분:\n'
            '<code>안녕 - salom, 감사합니다 - rahmat</code>\n'
            '💡 번역에 쉼표가 있어도 오류 없음: '
            '<code>안녕 - salom, assalomu alaykum</code> 은 하나의 번역\n'
            '💡 한국어나 우즈베크어 어느 쪽으로든 가능. '
            '오른쪽이 한국어면 한국어 단어, 아니면 번역이 바뀝니다'
        ),        'help_delete': (
            '🗑 <b>단어 삭제</b>\n'
            '분야 안에서 <b>🗑 단어 삭제</b> 버튼을 누른 후:\n'
            '<code>1</code>  — 목록의 1번 단어 삭제\n'
            '<code>1,3,5</code>  — 여러 개 삭제\n'
            '<code>안녕</code>  — 단어명으로 삭제\n'
            '<code>rmall</code>  — 이 분야의 <b>모든</b> 단어 삭제 '
            '(먼저 확인을 요청함)\n'
            '⚠️ 한 번에 <b>하나</b>의 삭제 동작만 실행됩니다 — 다시 '
            '삭제하려면 🗑 버튼을 다시 누르세요'
        ),
        'help_export': (
            '📥 <b>내보내기</b>\n'
            '• <b>JSON</b> 버튼 — 전체 단어 JSON 파일\n'
            '• <b>PYTHON</b> 버튼 — Python dict 형식'
        ),
        'help_tip': (
            '━━━━━━━━━━━━━━━━━\n'
            '💡 <b>참고사항:</b>\n'
            '• 검색, 중요 단어, 수정은 <b>어디서나</b> 가능\n'
            '• 단어 추가/삭제는 <b>분야 안에서만</b> 작동\n'
            '• <b>/status</b> — 시스템 상태 (관리자)\n'
            '• <b>/help</b> — 이 가이드 다시 보기'
        ),
        'help_bug': (
            '🐞 <b>버그 기록</b>\n'
            '<code>Bb 내용</code>  — 버그 기록\n'
            '<code>Bb list</code>  — 목록, <code>Bb file</code>  — 파일\n'
            '<code>Bb del 3</code> 또는 <code>Bb del 1,3</code>  — 삭제\n'
            '<code>Bb clear</code>  — 전체 삭제'
        ),
        
        # BOT HAQIDA
        'about_bot': 'ℹ️ 봇 정보\n\n'
                     '📚 한국어-우즈베크어 사전 봇\n'
                     '🤖 버전: 2.1\n'
                     '👨‍💻 개발자: 비밀🤫\n\n'
                     '📝 설명:\n'
                     '이 봇은 한국어 학습자를 위한 개인 사전을 만들 수 있습니다.\n\n'
                     '✨ 기능:\n'
                     '• 개인 사전\n'
                     '• 두 언어 (우즈베크어/한국어)\n'
                     '• 단어 저장 및 관리\n'
                     '• 중요(별표) 단어\n'
                     '• 내보내기 (JSON/Python)\n'
                     '• 관리자 패널',
        # MAIN MENU TUGMASI
                "home_stats": (
            "📊 <b>통계</b>\n\n"
            "👥 전체 사용자: <b>{users}</b>\n"
            "📚 내 주제: <b>{topics}</b>\n"
            "📝 내 단어: <b>{words}</b>\n\n"
            "💡 버튼을 선택하세요"
        ),
    }
}