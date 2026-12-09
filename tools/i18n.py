#!/usr/bin/env python3
"""Builds the English (/en/) and Arabic (/ar/) pages from the Turkish index.html.

    python3 tools/i18n.py          # writes en/index.html and ar/index.html, then checks them

index.html (Turkish) is the only page you edit. After changing Turkish text,
add or update its row in T below and run the script again. The build stops if
a Turkish string in T is no longer found, and the check at the end lists any
visible text that is still Turkish.
"""
import html.parser
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://partimarti.com.tr'
MAPS = 'https://www.google.com/maps/dir//J7R5%2BVP+Yalova+Merkez,+Yalova'
PHONE = '<span class="ltr">+90 552 456 35 99</span>'

# --------------------------------------------------------------------------
# Script text (replaces the /*L10N*/ … /*/L10N*/ block)
# --------------------------------------------------------------------------
L_EN = f"""const L = {{
  locale: 'en-GB',
  words: ['Balloon decor', 'Themed concepts', 'Cake tables', 'Welcome boards', "Let's party"],
  cols: [
    ['Services', [['Concept balloon decor', '#bolge'], ['Cartoon character decor', '#bolge'], ['Cake table', '#drop'], ['Packages', '#paketler']]],
    ['Service area', [['Central Yalova', '#bolge'], ['Çiftlikköy', '#bolge'], ['Kadıköy', '#bolge'], ['Oyun Moyun', 'http://www.oyunmoyun.tr/']]],
    ['Parti Marti', [['Gallery', '#galeri'], ['FAQ', '#sss'], ['Get a quote', '#teklif'], ['Contact', '#iletisim']]],
    ['Follow us', [['Instagram', 'https://instagram.com/oyunmoyun.tr'], ['Directions', '{MAPS}'], ['Call: {PHONE}', 'tel:+905524563599']]],
  ],
  waDefault: 'Hello Parti Marti',
  gallery: {{ tak: 'Balloon arch + 3 tables', fon: '3 backdrop panels', full: 'Full panel setup', karakter: 'Character-themed party', karakterTag: 'Character', alt: 'Parti Marti birthday decoration, Yalova' }},
  prices: ['4,000 TL', '6,000 TL', '10,000 TL'],
  form: {{ intro: 'Hello Parti Marti, I would like a quote for a birthday decoration.', name: 'Name', child: 'Child', date: 'Date', guests: 'Guests', pkg: 'Package', area: 'Area', venue: 'Venue', note: 'Theme / notes' }},
  toastWa: "Opening WhatsApp — don't forget to press send 🎈",
  addedPkg: p => `${{p}} added to the form`,
  themeNote: t => `${{t}} theme`,
  themeRemoved: t => `${{t}} removed`,
  themeAdded: t => `${{t}} added to the quote form`,
  loading: 'Inflating balloons',
  starting: "Let's party",
  themes: {{
    roseGold: ['Dusty Rose', 'Soft rose and powder tones — an elegant start that suits any theme.'],
    pinkBlush: ['Pearl', 'Pearl white and light powder — for princess & unicorn parties.'],
    voltLime: ['Champagne', 'Warm champagne and gold tones — for chic, elegant celebrations.'],
    arcticBlue: ['Sage', 'Natural sage green — for safari & woodland parties.'],
    royal: ['Lilac', 'Light lilac and lavender — for fairy & space parties.'],
  }},
}};"""

L_AR = f"""const L = {{
  locale: 'ar',
  words: ['تزيين بالبالونات', 'ثيمات مميزة', 'طاولة الكيك', 'لوحة الترحيب', 'لتبدأ الحفلة'],
  cols: [
    ['خدماتنا', [['تزيين بالبالونات حسب الثيم', '#bolge'], ['ديكور شخصيات الكرتون', '#bolge'], ['طاولة الكيك', '#drop'], ['الباقات', '#paketler']]],
    ['مناطق الخدمة', [['مركز يالوفا', '#bolge'], ['جفتلك كوي', '#bolge'], ['قاضي كوي', '#bolge'], ['Oyun Moyun', 'http://www.oyunmoyun.tr/']]],
    ['Parti Marti', [['معرض الصور', '#galeri'], ['الأسئلة الشائعة', '#sss'], ['اطلب عرض سعر', '#teklif'], ['تواصل معنا', '#iletisim']]],
    ['تابعونا', [['إنستغرام', 'https://instagram.com/oyunmoyun.tr'], ['الاتجاهات', '{MAPS}'], ['اتصل: {PHONE}', 'tel:+905524563599']]],
  ],
  waDefault: 'مرحبًا Parti Marti',
  gallery: {{ tak: 'قوس بالونات + 3 طاولات', fon: '3 لوحات خلفية', full: 'تجهيز اللوحة الكاملة', karakter: 'حفلة بثيم شخصية كرتونية', karakterTag: 'شخصيات', alt: 'تزيين عيد ميلاد من Parti Marti في يالوفا' }},
  prices: ['4,000 ليرة', '6,000 ليرة', '10,000 ليرة'],
  form: {{ intro: 'مرحبًا Parti Marti، أود الحصول على عرض سعر لتزيين حفلة عيد ميلاد.', name: 'الاسم', child: 'الطفل', date: 'التاريخ', guests: 'عدد الضيوف', pkg: 'الباقة', area: 'المنطقة', venue: 'المكان', note: 'الثيم / ملاحظات' }},
  toastWa: 'جارٍ فتح واتساب — لا تنسَ الضغط على إرسال 🎈',
  addedPkg: p => `تمت إضافة ${{p}} إلى النموذج`,
  themeNote: t => `ثيم ${{t}}`,
  themeRemoved: t => `تمت إزالة ${{t}}`,
  themeAdded: t => `تمت إضافة ${{t}} إلى نموذج الطلب`,
  loading: 'ننفخ البالونات',
  starting: 'لتبدأ الحفلة',
  themes: {{
    roseGold: ['الوردي الهادئ', 'درجات الورد والبودرة الناعمة — بداية أنيقة تناسب كل ثيم.'],
    pinkBlush: ['اللؤلؤي', 'أبيض لؤلؤي وبودرة فاتحة — لحفلات الأميرات ووحيد القرن.'],
    voltLime: ['الشمبانيا', 'درجات الشمبانيا والذهبي الدافئة — للاحتفالات الأنيقة.'],
    arcticBlue: ['المريمية', 'أخضر المريمية الطبيعي — لحفلات السفاري والغابة.'],
    royal: ['الليلكي', 'ليلكي فاتح ولافندر — لحفلات الجنيات والفضاء.'],
  }},
}};"""

# --------------------------------------------------------------------------
# Page text: (Turkish as in index.html, English, Arabic)
# Applied longest-first, so a long sentence wins over a word inside it.
# --------------------------------------------------------------------------
T = [
    # ---------- <head> ----------
    ('Parti Marti | Doğum Günü Süsleme Yalova, Çiftlikköy, Kadıköy',
     'Parti Marti | Birthday Party Decoration in Yalova, Çiftlikköy & Kadıköy',
     'Parti Marti | تزيين حفلات أعياد الميلاد في يالوفا وجفتلك كوي وقاضي كوي'),
    ("Yalova Merkez, Çiftlikköy ve Kadıköy için çocuk doğum günü süslemesi: konsept balon, çizgi film dekoru, pasta masası ve parti kurulumu.",
     "Kids' birthday party decoration in central Yalova, Çiftlikköy and Kadıköy: concept balloons, cartoon character decor, cake tables and full party setup.",
     'تزيين حفلات أعياد ميلاد الأطفال في مركز يالوفا وجفتلك كوي وقاضي كوي: بالونات حسب الثيم، ديكور شخصيات الكرتون، طاولة الكيك وتجهيز الحفلة بالكامل.'),
    ('Parti Marti | Doğum Günü Süsleme · Yalova, Çiftlikköy, Kadıköy',
     'Parti Marti | Birthday Decoration · Yalova, Çiftlikköy, Kadıköy',
     'Parti Marti | تزيين أعياد الميلاد · يالوفا، جفتلك كوي، قاضي كوي'),
    ('Konsept balon süsleme, çizgi film karakteri dekorları, pasta masası ve parti kurulumu. Bir Oyun Moyun markası.',
     'Concept balloon decor, cartoon character decorations, cake tables and party setup. An Oyun Moyun brand.',
     'تزيين بالبالونات حسب الثيم، ديكورات شخصيات الكرتون، طاولة الكيك وتجهيز الحفلات. علامة تابعة لـ Oyun Moyun.'),
    ('Parti Marti — Yalova doğum günü süsleme',
     'Parti Marti — birthday decoration in Yalova',
     'Parti Marti — تزيين أعياد الميلاد في يالوفا'),
    ('Parti Marti | Doğum Günü Süsleme · Yalova',
     'Parti Marti | Birthday Decoration · Yalova',
     'Parti Marti | تزيين أعياد الميلاد · يالوفا'),
    ('Konsept balon süsleme ve çizgi film karakteri dekorları — Yalova, Çiftlikköy, Kadıköy.',
     'Concept balloon decor and cartoon character decorations — Yalova, Çiftlikköy, Kadıköy.',
     'تزيين بالبالونات حسب الثيم وديكورات شخصيات الكرتون — يالوفا، جفتلك كوي، قاضي كوي.'),

    # ---------- structured data ----------
    ("Yalova, Çiftlikköy ve Kadıköy'de çocuk doğum günleri için konsept balon süsleme, çizgi film karakteri dekorları, pasta masası ve parti kurulumu.",
     "Concept balloon decor, cartoon character decorations, cake tables and party setup for kids' birthdays in Yalova, Çiftlikköy and Kadıköy.",
     'تزيين بالبالونات حسب الثيم، ديكورات شخصيات الكرتون، طاولة الكيك وتجهيز حفلات أعياد ميلاد الأطفال في يالوفا وجفتلك كوي وقاضي كوي.'),
    ('"name": "Doğum günü süsleme hizmetleri"', '"name": "Birthday decoration services"', '"name": "خدمات تزيين أعياد الميلاد"'),
    ('Balon tak ve önünde 3 masa düzeni.', 'A balloon arch with 3 tables set up in front of it.', 'قوس بالونات مع 3 طاولات مرتبة أمامه.'),
    ('3 adet arka fon panosu.', '3 backdrop panels.', '3 لوحات خلفية.'),
    ('Full pano + Balon Tak Paketi veya Arka Fon Paketi.',
     'A full panel + the Balloon Arch Package or the Backdrop Package.',
     'لوحة كاملة + باقة قوس البالونات أو باقة الخلفية.'),
    ('Çocuğunuzun sevdiği çizgi film ve animasyon karakterlerine göre pano, figür, masa ve balon dekoru.',
     "Boards, figures, table and balloon decor based on your child's favourite cartoon and animation characters.",
     'لوحات ومجسمات وديكور الطاولة والبالونات حسب شخصيات الكرتون والرسوم المتحركة المفضلة لطفلك.'),
    ("Balon Tak Paketi (balon tak ve önünde 3 masa) 4.000 TL, Arka Fon Paketi (3 adet arka fon panosu) 6.000 TL, Full Pano Paketi (full pano + Balon Tak veya Arka Fon paketi) 10.000 TL'dir. Rezervasyon için +90 552 456 35 99 numarasından WhatsApp ile yazabilirsiniz.",
     'The Balloon Arch Package (balloon arch with 3 tables in front) is 4,000 TL, the Backdrop Package (3 backdrop panels) is 6,000 TL and the Full Panel Package (full panel + the Balloon Arch or Backdrop package) is 10,000 TL. To book, message us on WhatsApp at +90 552 456 35 99.',
     'باقة قوس البالونات (قوس بالونات مع 3 طاولات أمامه) بسعر 4,000 ليرة، وباقة الخلفية (3 لوحات خلفية) بسعر 6,000 ليرة، وباقة اللوحة الكاملة (لوحة كاملة + باقة قوس البالونات أو باقة الخلفية) بسعر 10,000 ليرة. للحجز راسلونا عبر واتساب على الرقم +90 552 456 35 99.'),
    ("Evet. Parti Marti, Yalova Merkez'deki Oyun Moyun çocuk oyun alanının parti markasıdır. Oyun Moyun'un doğum günü alanında partinizi kurabiliriz; Altın VIP üyelere doğum günü organizasyonunda 10.000 TL indirim uygulanır.",
     "Yes. Parti Marti is the party brand of Oyun Moyun, the kids' play centre in central Yalova. We can set up your party in Oyun Moyun's birthday area, and Gold VIP members get 10,000 TL off their birthday party.",
     'نعم. Parti Marti هي علامة الحفلات التابعة لمركز ألعاب الأطفال Oyun Moyun في مركز يالوفا. يمكننا تجهيز حفلتكم في قاعة أعياد الميلاد في Oyun Moyun، ويحصل أعضاء VIP الذهبي على خصم 10,000 ليرة على تنظيم حفلة عيد الميلاد.'),

    # ---------- loader + header ----------
    ('>Balonlar şişiriliyor<', '>Inflating balloons<', '>ننفخ البالونات<'),
    ('<a href="#bolge">Hizmetler</a><a href="#paketler">Paketler</a><a href="#galeri">Galeri</a><a href="#sss">SSS</a><a href="#teklif">Teklif Al</a>',
     '<a href="#bolge">Services</a><a href="#paketler">Packages</a><a href="#galeri">Gallery</a><a href="#sss">FAQ</a><a href="#teklif">Get a Quote</a>',
     '<a href="#bolge">خدماتنا</a><a href="#paketler">الباقات</a><a href="#galeri">معرض الصور</a><a href="#sss">الأسئلة الشائعة</a><a href="#teklif">اطلب عرض سعر</a>'),
    ('aria-label="Dil"', 'aria-label="Language"', 'aria-label="اللغة"'),
    ('aria-label="Menüyü aç"', 'aria-label="Open menu"', 'aria-label="فتح القائمة"'),
    ('Merhaba Parti Marti, doğum günü süsleme hakkında bilgi almak istiyorum.',
     "Hello Parti Marti, I'd like some information about birthday decoration.",
     'مرحبًا Parti Marti، أود الاستفسار عن تزيين حفلات أعياد الميلاد.'),

    # ---------- 01 hero ----------
    ('[ Doğum günü süsleme · Yalova · Çiftlikköy · Kadıköy ]',
     '[ Birthday decoration · Yalova · Çiftlikköy · Kadıköy ]',
     '[ تزيين أعياد الميلاد · يالوفا · جفتلك كوي · قاضي كوي ]'),
    ('Renkli anlar.<br>Unutulmaz partiler.', 'Colourful moments.<br>Unforgettable parties.', 'لحظات ملوّنة.<br>حفلات لا تُنسى.'),
    ("Konsept balon süslemeden çizgi film karakterli dekorlara, çocuğunuzun doğum gününü baştan sona biz hazırlıyoruz.",
     "From concept balloon decor to cartoon character setups, we take care of your child's birthday from start to finish.",
     'من تزيين البالونات حسب الثيم إلى ديكورات شخصيات الكرتون، نجهّز حفلة عيد ميلاد طفلك من البداية إلى النهاية.'),
    ('Ücretsiz teklif al', 'Get a free quote', 'اطلب عرض سعر مجاني'),
    ('<a href="#paketler" class="pill">Paketler</a>', '<a href="#paketler" class="pill">Packages</a>', '<a href="#paketler" class="pill">الباقات</a>'),
    ("Paketler 4.000 TL'den başlar · Her gün 09:00–20:00",
     'Packages from 4,000 TL · Open daily <span class="ltr">09:00–20:00</span>',
     'الباقات تبدأ من 4,000 ليرة · يوميًا من 09:00 إلى 20:00'),
    ('</svg>Kaydır</div>', '</svg>Scroll</div>', '</svg>مرّر للأسفل</div>'),

    # ---------- 02 services ----------
    ('[ 02 — Hizmetler ]', '[ 02 — Services ]', '[ 02 — خدماتنا ]'),
    ('Partinin her detayı<br>tek elden.', 'Every detail of the party,<br>all in one place.', 'كل تفاصيل الحفلة<br>في مكان واحد.'),
    ("""Her türlü konsept balon süslemeden çizgi film karakterli dekorlara kadar partinizi baştan sona hazırlıyoruz. <a class="inl" href="https://partimarti.com.tr/#bolge">Yalova, Çiftlikköy ve Kadıköy</a>'de; Oyun Moyun'un doğum günü alanında ya da evinizde, bahçede veya seçtiğiniz mekânda kurulum yapıyoruz. <a class="inl" href="https://partimarti.com.tr/#paketler">Paketlerimizi inceleyin</a>, <a class="inl" href="https://partimarti.com.tr/#galeri">örnek çalışmalarımıza</a> göz atın ya da <a class="inl" href="https://partimarti.com.tr/#teklif">teklif formunu</a> doldurun.""",
     """From every kind of concept balloon decor to cartoon character setups, we prepare your party from start to finish. We set up in <a class="inl" href="https://partimarti.com.tr/#bolge">Yalova, Çiftlikköy and Kadıköy</a> — in Oyun Moyun's birthday area, at your home, in your garden or at a venue of your choice. <a class="inl" href="https://partimarti.com.tr/#paketler">See our packages</a>, browse <a class="inl" href="https://partimarti.com.tr/#galeri">our past work</a> or fill in the <a class="inl" href="https://partimarti.com.tr/#teklif">quote form</a>.""",
     """من جميع أنواع تزيين البالونات حسب الثيم إلى ديكورات شخصيات الكرتون، نجهّز حفلتكم من البداية إلى النهاية. نقوم بالتجهيز في <a class="inl" href="https://partimarti.com.tr/#bolge">يالوفا وجفتلك كوي وقاضي كوي</a>: في قاعة أعياد الميلاد في Oyun Moyun، أو في منزلكم أو حديقتكم أو في المكان الذي تختارونه. <a class="inl" href="https://partimarti.com.tr/#paketler">اطّلعوا على باقاتنا</a>، وتصفّحوا <a class="inl" href="https://partimarti.com.tr/#galeri">نماذج من أعمالنا</a> أو املؤوا <a class="inl" href="https://partimarti.com.tr/#teklif">نموذج طلب عرض السعر</a>."""),
    ('<span class="key">Balon</span>', '<span class="key">Balloons</span>', '<span class="key">بالونات</span>'),
    ('<span class="key">Karakter</span>', '<span class="key">Characters</span>', '<span class="key">شخصيات</span>'),
    ('<span class="key">Masa</span>', '<span class="key">Table</span>', '<span class="key">طاولة</span>'),
    ('<span class="key">Pano</span>', '<span class="key">Board</span>', '<span class="key">لوحة</span>'),
    ('<div class="val">Konsept balon süsleme</div>', '<div class="val">Concept balloon decor</div>', '<div class="val">تزيين بالبالونات حسب الثيم</div>'),
    ('Her türlü konsept: organik zincir, balon takı, kapı, rakam & folyo balon',
     'Any concept: organic garlands, balloon arches, doorways, number & foil balloons',
     'كل الثيمات: سلاسل عضوية، أقواس بالونات، مداخل، بالونات أرقام وبالونات فويل'),
    ('Çizgi film karakteri dekorları', 'Cartoon character decorations', 'ديكورات شخصيات الكرتون'),
    ('Sevilen karakterlerle pano, figür ve masa dekoru', 'Boards, figures and table decor with favourite characters', 'لوحات ومجسمات وديكور طاولة بالشخصيات المحبوبة'),
    ('<div class="val">Pasta & ikram masası</div>', '<div class="val">Cake & treats table</div>', '<div class="val">طاولة الكيك والضيافة</div>'),
    ('Örtü, standlar, cupcake kulesi, sunum', 'Tablecloth, stands, cupcake tower, presentation', 'مفارش، حوامل، برج الكب كيك وتنسيق التقديم'),
    ('<div class="val">Karşılama panosu</div>', '<div class="val">Welcome board</div>', '<div class="val">لوحة الترحيب</div>'),
    ('İsim ve fotoğrafla kişiye özel tasarım', 'Personalised with name and photo', 'تصميم خاص بالاسم والصورة'),

    # ---------- 03 heart ----------
    ('[ 03 — Sevgiyle ]', '[ 03 — With love ]', '[ 03 — بكل حب ]'),
    ('Her detayda<br>sevgi var.', 'Love in<br>every detail.', 'الحب في<br>كل تفصيلة.'),
    ("Unicorn, prenses, uzay, dinozor, süper kahraman ya da en sevdiği çizgi film karakteri… Çocuğunuzun hayalini dinliyor, renklerini seçiyor ve her balonu tek tek yerine koyuyoruz.",
     "Unicorns, princesses, space, dinosaurs, superheroes or their favourite cartoon character… We listen to your child's dream, choose the colours and place every balloon by hand.",
     'وحيد القرن، الأميرات، الفضاء، الديناصورات، الأبطال الخارقون أو شخصية الكرتون المفضلة… نستمع إلى حلم طفلك، ونختار الألوان، ونضع كل بالونة في مكانها بأيدينا.'),
    ('Balonlara dokun', 'Touch the balloons', 'المس البالونات'),

    # ---------- 04 release ----------
    ('[ 04 — Kutlama ]', '[ 04 — Celebration ]', '[ 04 — الاحتفال ]'),
    ('Ve şimdi,<br>parti başlasın!', "And now,<br>let's party!", 'والآن،<br>لتبدأ الحفلة!'),
    ("Siz misafirlerinizle ilgilenin, çocuğunuz eğlensin. Kurulumdan toplamaya kadar her şey Parti Marti'de.",
     'You look after your guests while your child has fun. From setup to clean-up, Parti Marti handles it all.',
     'اهتمّوا بضيوفكم ودعوا طفلكم يستمتع. من التجهيز حتى الترتيب بعد الحفلة، Parti Marti تتكفّل بكل شيء.'),

    # ---------- 05 service area ----------
    ('[ 05 — Hizmet bölgemiz ]', '[ 05 — Service area ]', '[ 05 — مناطق خدمتنا ]'),
    ("Yalova, Çiftlikköy ve Kadıköy'deyiz.", "We cover Yalova, Çiftlikköy and Kadıköy.", 'نخدم يالوفا وجفتلك كوي وقاضي كوي.'),
    ("Parti Marti, Yalova Merkez'deki Oyun Moyun çocuk oyun alanının parti markasıdır. Doğum günü süsleme ekibimiz Yalova Merkez, Çiftlikköy ve Kadıköy'de eve, bahçeye, salona ya da Oyun Moyun'a kurulum yapar.",
     "Parti Marti is the party brand of Oyun Moyun, the kids' play centre in central Yalova. Our birthday decoration team sets up at homes, gardens, venues or at Oyun Moyun across central Yalova, Çiftlikköy and Kadıköy.",
     'Parti Marti هي علامة الحفلات التابعة لمركز ألعاب الأطفال Oyun Moyun في مركز يالوفا. يقوم فريق تزيين أعياد الميلاد لدينا بالتجهيز في المنازل والحدائق والقاعات أو في Oyun Moyun في مركز يالوفا وجفتلك كوي وقاضي كوي.'),
    ('<span class="key">Merkez</span>', '<span class="key">Centre</span>', '<span class="key">المركز</span>'),
    ('<h3 class="val">Yalova Merkez</h3>', '<h3 class="val">Central Yalova</h3>', '<h3 class="val">مركز يالوفا</h3>'),
    ('Oyun Moyun doğum günü alanı (Hisar Sk. No:36) veya evinizde kurulum',
     'Setup in the Oyun Moyun birthday area (Hisar Sk. No:36) or at your home',
     'التجهيز في قاعة أعياد الميلاد في Oyun Moyun (Hisar Sk. No:36) أو في منزلكم'),
    ('<span class="key">İlçe</span>', '<span class="key">District</span>', '<span class="key">بلدة</span>'),
    ('<h3 class="val">Çiftlikköy</h3>', '<h3 class="val">Çiftlikköy</h3>', '<h3 class="val">جفتلك كوي</h3>'),
    ('Ev, bahçe, site ve salonlarda doğum günü süsleme', 'Birthday decoration at homes, gardens, residential complexes and venues', 'تزيين أعياد الميلاد في المنازل والحدائق والمجمعات السكنية والقاعات'),
    ('<h3 class="val">Kadıköy</h3>', '<h3 class="val">Kadıköy</h3>', '<h3 class="val">قاضي كوي</h3>'),
    ("Yalova Kadıköy'de ev, bahçe ve mekân partileri için kurulum", 'Setup for home, garden and venue parties in Kadıköy, Yalova', 'تجهيز حفلات المنازل والحدائق والقاعات في قاضي كوي بيالوفا'),
    ('<h3 class="svc-h">Her türlü konsept balon süsleme</h3>', '<h3 class="svc-h">Every kind of concept balloon decor</h3>', '<h3 class="svc-h">جميع أنواع تزيين البالونات حسب الثيم</h3>'),
    ('Temanıza ve renklerinize göre tasarlanan balon dekorları:', 'Balloon decor designed around your theme and colours:', 'ديكورات بالونات مصمّمة حسب الثيم والألوان التي تختارونها:'),
    ('<ul class="svc-list"><li>Organik balon zinciri ve balon takı</li><li>Balon kapı ve karşılama kemerleri</li><li>Rakam ve harf folyo balonlar</li><li>Uçan (helyum) balon buketleri ve tavan balonları</li><li>Pasta masası arka plan balon duvarı</li><li>Pastel, metalik, krom ve şeffaf konfetili balonlar</li></ul>',
     '<ul class="svc-list"><li>Organic balloon garlands and balloon arches</li><li>Balloon doorways and welcome arches</li><li>Number and letter foil balloons</li><li>Floating (helium) balloon bouquets and ceiling balloons</li><li>Balloon walls behind the cake table</li><li>Pastel, metallic, chrome and clear confetti balloons</li></ul>',
     '<ul class="svc-list"><li>سلاسل بالونات عضوية وأقواس بالونات</li><li>مداخل بالونات وأقواس ترحيب</li><li>بالونات فويل على شكل أرقام وحروف</li><li>باقات بالونات طائرة (هيليوم) وبالونات للسقف</li><li>جدار بالونات خلف طاولة الكيك</li><li>بالونات باستيل ومعدنية وكروم وشفافة بالكونفيتي</li></ul>'),
    ('<h3 class="svc-h">Çizgi film karakteri dekorları</h3>', '<h3 class="svc-h">Cartoon character decorations</h3>', '<h3 class="svc-h">ديكورات شخصيات الكرتون</h3>'),
    ('Çocuğunuzun en sevdiği çizgi film ve animasyon kahramanlarıyla:', "With your child's favourite cartoon and animation heroes:", 'بأبطال الكرتون والرسوم المتحركة المفضلين لدى طفلك:'),
    ('<ul class="svc-list"><li>Karakterli karşılama panosu ve fotoğraf köşesi</li><li>Karakter figürleri ve maket dekorlar</li><li>Karaktere uygun pasta & ikram masası</li><li>Karakter renklerinde balon süsleme</li><li>Tabak, bardak, şapka ve hediyelik çantalar</li></ul>',
     '<ul class="svc-list"><li>Character welcome board and photo corner</li><li>Character figures and cut-out decorations</li><li>Character-themed cake & treats table</li><li>Balloon decor in the character\'s colours</li><li>Plates, cups, hats and party favour bags</li></ul>',
     '<ul class="svc-list"><li>لوحة ترحيب بالشخصية وركن للتصوير</li><li>مجسمات الشخصيات وديكورات مقصوصة</li><li>طاولة كيك وضيافة بثيم الشخصية</li><li>تزيين بالبالونات بألوان الشخصية</li><li>أطباق وأكواب وقبعات وأكياس هدايا</li></ul>'),
    ("""İstediğiniz karakteri <a class="inl wa-link" href="#" data-msg="Merhaba Parti Marti, çizgi film karakterli doğum günü dekoru hakkında bilgi almak istiyorum.">WhatsApp'tan yazın</a>, size özel tasarlayalım.""",
     """<a class="inl wa-link" href="#" data-msg="Hello Parti Marti, I'd like some information about a cartoon character birthday decoration.">Message us on WhatsApp</a> with the character you want and we'll design it just for you.""",
     """<a class="inl wa-link" href="#" data-msg="مرحبًا Parti Marti، أود الاستفسار عن ديكور عيد ميلاد بشخصيات الكرتون.">راسلونا عبر واتساب</a> باسم الشخصية التي تريدونها، وسنصمّم الديكور خصيصًا لكم."""),

    # ---------- 06 packages ----------
    ('[ 06 — Paketler ]', '[ 06 — Packages ]', '[ 06 — الباقات ]'),
    ('Size uygun paketi seçin.', 'Choose the package that suits you.', 'اختاروا الباقة المناسبة لكم.'),
    ('Balon tak, arka fon ve full pano paketlerimizle her bütçeye uygun bir kutlama.',
     'Balloon arch, backdrop and full panel packages — a celebration for every budget.',
     'باقات قوس البالونات والخلفية واللوحة الكاملة — احتفال يناسب كل ميزانية.'),
    ('<span>Fiyatlar</span><b>4.000 · 6.000 · 10.000 TL</b>', '<span>Prices</span><b>4,000 · 6,000 · 10,000 TL</b>', '<span>الأسعار</span><b>4,000 · 6,000 · 10,000 ليرة</b>'),
    ('<span class="key">Balon tak</span>', '<span class="key">Balloon arch</span>', '<span class="key">قوس بالونات</span>'),
    ('<p class="sub">Balon tak ve önünde 3 masa</p>', '<p class="sub">Balloon arch with 3 tables in front</p>', '<p class="sub">قوس بالونات مع 3 طاولات أمامه</p>'),
    ('<ul><li>Temanıza uygun renklerde balon tak</li><li>Balon takın önünde 3 masa düzeni</li><li>Pasta ve ikram sunumu için hazır alan</li><li>Yerinde kurulum</li></ul>',
     '<ul><li>Balloon arch in colours that match your theme</li><li>3 tables arranged in front of the arch</li><li>A ready area for cake and treats</li><li>On-site setup</li></ul>',
     '<ul><li>قوس بالونات بألوان تناسب الثيم</li><li>3 طاولات مرتبة أمام القوس</li><li>مساحة جاهزة لتقديم الكيك والضيافة</li><li>التجهيز في الموقع</li></ul>'),
    ('Merhaba Parti Marti, *Balon Tak Paketi* (4.000 TL) için rezervasyon / bilgi almak istiyorum.',
     "Hello Parti Marti, I'd like to book / ask about the *Balloon Arch Package* (4,000 TL).",
     'مرحبًا Parti Marti، أود الحجز / الاستفسار عن *باقة قوس البالونات* (4,000 ليرة).'),
    ("WhatsApp'tan rezervasyon", 'Book on WhatsApp', 'احجز عبر واتساب'),
    ('</svg>Örnekleri gör</a>', '</svg>See examples</a>', '</svg>شاهد أمثلة</a>'),
    ('</svg>Teklif formu</a>', '</svg>Quote form</a>', '</svg>نموذج عرض السعر</a>'),
    ('Balon Tak Paketi', 'Balloon Arch Package', 'باقة قوس البالونات'),
    ('<span class="key">Arka fon</span>', '<span class="key">Backdrop</span>', '<span class="key">خلفية</span>'),
    ('<p class="sub">3 adet arka fon panosu</p>', '<p class="sub">3 backdrop panels</p>', '<p class="sub">3 لوحات خلفية</p>'),
    ('<ul><li>3 adet arka fon panosu (plan)</li><li>Temaya ve karaktere göre tasarım</li><li>Fotoğraf çekimi için şık bir köşe</li><li>Yerinde kurulum</li></ul>',
     '<ul><li>3 backdrop panels (layout)</li><li>Designed around your theme and character</li><li>A stylish corner for photos</li><li>On-site setup</li></ul>',
     '<ul><li>3 لوحات خلفية (حسب المخطط)</li><li>تصميم حسب الثيم والشخصية</li><li>ركن أنيق لالتقاط الصور</li><li>التجهيز في الموقع</li></ul>'),
    ('Merhaba Parti Marti, *Arka Fon Paketi* (6.000 TL) için rezervasyon / bilgi almak istiyorum.',
     "Hello Parti Marti, I'd like to book / ask about the *Backdrop Package* (6,000 TL).",
     'مرحبًا Parti Marti، أود الحجز / الاستفسار عن *باقة الخلفية* (6,000 ليرة).'),
    ('Arka Fon Paketi', 'Backdrop Package', 'باقة الخلفية'),
    ('<span class="key">Full pano</span>', '<span class="key">Full panel</span>', '<span class="key">لوحة كاملة</span>'),
    ('<span class="tag">En kapsamlı</span>', '<span class="tag">Most complete</span>', '<span class="tag">الأشمل</span>'),
    ('<p class="sub">Full pano + bir paket seçimi</p>', '<p class="sub">Full panel + one package of your choice</p>', '<p class="sub">لوحة كاملة + باقة من اختياركم</p>'),
    ('<ul><li>Full pano dekor</li><li><b>+ Balon Tak Paketi</b> veya <b>Arka Fon Paketi</b> (birini seçin)</li><li>Temaya ve karaktere göre tasarım</li><li>Yerinde kurulum</li></ul>',
     '<ul><li>Full panel decor</li><li><b>+ Balloon Arch Package</b> or <b>Backdrop Package</b> (choose one)</li><li>Designed around your theme and character</li><li>On-site setup</li></ul>',
     '<ul><li>ديكور لوحة كاملة</li><li><b>+ باقة قوس البالونات</b> أو <b>باقة الخلفية</b> (اختاروا واحدة)</li><li>تصميم حسب الثيم والشخصية</li><li>التجهيز في الموقع</li></ul>'),
    ('Merhaba Parti Marti, *Full Pano Paketi* (10.000 TL) için rezervasyon / bilgi almak istiyorum.',
     "Hello Parti Marti, I'd like to book / ask about the *Full Panel Package* (10,000 TL).",
     'مرحبًا Parti Marti، أود الحجز / الاستفسار عن *باقة اللوحة الكاملة* (10,000 ليرة).'),
    ('Full Pano Paketi', 'Full Panel Package', 'باقة اللوحة الكاملة'),
    ('<b>4.000 TL</b>', '<b>4,000 TL</b>', '<b>4,000 ليرة</b>'),
    ('<b>6.000 TL</b>', '<b>6,000 TL</b>', '<b>6,000 ليرة</b>'),
    ('<b>10.000 TL</b>', '<b>10,000 TL</b>', '<b>10,000 ليرة</b>'),
    ('👑 Oyun Moyun <b>Altın VIP</b> üyelerine doğum günü organizasyonunda <b>10.000 TL indirim</b>',
     '👑 Oyun Moyun <b>Gold VIP</b> members get <b>10,000 TL off</b> their birthday party',
     '👑 خصم <b>10,000 ليرة</b> على تنظيم حفلة عيد الميلاد لأعضاء <b>VIP الذهبي</b> في Oyun Moyun'),
    ('Kesin fiyat tema, kişi sayısı ve mekâna göre belirlenir · Size özel teklif için WhatsApp\'tan yazın',
     'The final price depends on theme, number of guests and venue · Message us on WhatsApp for a personal quote',
     'يُحدَّد السعر النهائي حسب الثيم وعدد الضيوف والمكان · راسلونا عبر واتساب للحصول على عرض سعر خاص'),
    ('Bir tema seçin, teklif formuna ekleyelim:', "Pick a theme and we'll add it to the quote form:", 'اختاروا ثيمًا وسنضيفه إلى نموذج الطلب:'),
    ('<button type="button" data-tema="Çizgi film karakterleri">🎬 Çizgi film karakterleri</button><button type="button" data-tema="Unicorn">🦄 Unicorn</button><button type="button" data-tema="Prenses">👑 Prenses</button><button type="button" data-tema="Uzay">🚀 Uzay</button><button type="button" data-tema="Dinozor">🦖 Dinozor</button><button type="button" data-tema="Süper Kahraman">🦸 Süper Kahraman</button><button type="button" data-tema="Deniz Kızı">🧜 Deniz Kızı</button><button type="button" data-tema="Arabalar">🚗 Arabalar</button><button type="button" data-tema="Safari">🦁 Safari</button><button type="button" data-tema="Futbol">⚽ Futbol</button><button type="button" data-tema="Gökkuşağı">🌈 Gökkuşağı</button><button type="button" data-tema="Sirk">🎪 Sirk</button><button type="button" data-tema="Korsan">🏴‍☠️ Korsan</button>',
     '<button type="button" data-tema="Cartoon characters">🎬 Cartoon characters</button><button type="button" data-tema="Unicorn">🦄 Unicorn</button><button type="button" data-tema="Princess">👑 Princess</button><button type="button" data-tema="Space">🚀 Space</button><button type="button" data-tema="Dinosaur">🦖 Dinosaur</button><button type="button" data-tema="Superhero">🦸 Superhero</button><button type="button" data-tema="Mermaid">🧜 Mermaid</button><button type="button" data-tema="Cars">🚗 Cars</button><button type="button" data-tema="Safari">🦁 Safari</button><button type="button" data-tema="Football">⚽ Football</button><button type="button" data-tema="Rainbow">🌈 Rainbow</button><button type="button" data-tema="Circus">🎪 Circus</button><button type="button" data-tema="Pirate">🏴‍☠️ Pirate</button>',
     '<button type="button" data-tema="شخصيات الكرتون">🎬 شخصيات الكرتون</button><button type="button" data-tema="وحيد القرن">🦄 وحيد القرن</button><button type="button" data-tema="الأميرات">👑 الأميرات</button><button type="button" data-tema="الفضاء">🚀 الفضاء</button><button type="button" data-tema="الديناصورات">🦖 الديناصورات</button><button type="button" data-tema="الأبطال الخارقون">🦸 الأبطال الخارقون</button><button type="button" data-tema="حورية البحر">🧜 حورية البحر</button><button type="button" data-tema="السيارات">🚗 السيارات</button><button type="button" data-tema="السفاري">🦁 السفاري</button><button type="button" data-tema="كرة القدم">⚽ كرة القدم</button><button type="button" data-tema="قوس قزح">🌈 قوس قزح</button><button type="button" data-tema="السيرك">🎪 السيرك</button><button type="button" data-tema="القراصنة">🏴‍☠️ القراصنة</button>'),
    ('<span class="key">Yazın</span><span class="dot"></span></div><div class="val">Bize ulaşın</div><div class="desc">Tarih, tema ve kişi sayısını paylaşın</div>',
     '<span class="key">Message</span><span class="dot"></span></div><div class="val">Get in touch</div><div class="desc">Share the date, theme and number of guests</div>',
     '<span class="key">راسلونا</span><span class="dot"></span></div><div class="val">تواصلوا معنا</div><div class="desc">أخبرونا بالتاريخ والثيم وعدد الضيوف</div>'),
    ('<span class="key">Konsept</span><span class="dot"></span></div><div class="val">Tasarım</div><div class="desc">Renk ve detayları birlikte seçelim</div>',
     '<span class="key">Concept</span><span class="dot"></span></div><div class="val">Design</div><div class="desc">We choose the colours and details together</div>',
     '<span class="key">الفكرة</span><span class="dot"></span></div><div class="val">التصميم</div><div class="desc">نختار الألوان والتفاصيل معًا</div>'),
    ('<span class="key">Kurulum</span><span class="dot"></span></div><div class="val">Hazırlık</div><div class="desc">Parti günü ekibimiz her şeyi kurar</div>',
     '<span class="key">Setup</span><span class="dot"></span></div><div class="val">Preparation</div><div class="desc">On the day, our team sets everything up</div>',
     '<span class="key">التجهيز</span><span class="dot"></span></div><div class="val">التحضير</div><div class="desc">في يوم الحفلة يجهّز فريقنا كل شيء</div>'),
    ('<span class="key">Kutlama</span><span class="dot"></span></div><div class="val">Eğlence!</div><div class="desc">Siz kutlayın, toplamayı biz yapalım</div>',
     '<span class="key">Celebrate</span><span class="dot"></span></div><div class="val">Fun!</div><div class="desc">You celebrate, we clear up</div>',
     '<span class="key">الاحتفال</span><span class="dot"></span></div><div class="val">المرح!</div><div class="desc">احتفلوا أنتم، ونحن نتولّى الترتيب</div>'),

    # ---------- 07 gallery ----------
    ('[ 07 — Galeri ]', '[ 07 — Gallery ]', '[ 07 — معرض الصور ]'),
    ('Örnek çalışmalarımız.', 'Our work.', 'نماذج من أعمالنا.'),
    ("Hazırladığımız partilerden bir seçki. Daha fazlası Instagram'da.", "A selection of parties we've decorated. More on Instagram.", 'مختارات من الحفلات التي جهّزناها. المزيد على إنستغرام.'),
    ('''        <button class="on" data-f="all">Tümü</button>
        <button data-f="tak">Balon tak</button>
        <button data-f="fon">Arka fon</button>
        <button data-f="full">Full pano</button>
        <button data-f="karakter">Karakter</button>''',
     '''        <button class="on" data-f="all">All</button>
        <button data-f="tak">Balloon arch</button>
        <button data-f="fon">Backdrop</button>
        <button data-f="full">Full panel</button>
        <button data-f="karakter">Characters</button>''',
     '''        <button class="on" data-f="all">الكل</button>
        <button data-f="tak">قوس بالونات</button>
        <button data-f="fon">خلفية</button>
        <button data-f="full">لوحة كاملة</button>
        <button data-f="karakter">شخصيات</button>'''),
    ("Instagram'da daha fazlası", 'More on Instagram', 'المزيد على إنستغرام'),

    # ---------- 08 FAQ ----------
    ('[ 08 — Sıkça sorulan sorular ]', '[ 08 — Frequently asked questions ]', '[ 08 — الأسئلة الشائعة ]'),
    ('Merak edilenler.', 'Good to know.', 'ما يهمّكم معرفته.'),
    ('Hangi bölgelerde hizmet veriyorsunuz?', 'Which areas do you serve?', 'ما المناطق التي تخدمونها؟'),
    ("Yalova Merkez, Çiftlikköy ve Kadıköy'de hizmet veriyoruz. Kurulumu Oyun Moyun'un doğum günü alanında, evinizde, bahçenizde ya da seçtiğiniz bir salonda yapabiliriz.",
     "We serve central Yalova, Çiftlikköy and Kadıköy. We can set up in Oyun Moyun's birthday area, at your home, in your garden or at a venue of your choice.",
     'نخدم مركز يالوفا وجفتلك كوي وقاضي كوي. يمكننا التجهيز في قاعة أعياد الميلاد في Oyun Moyun، أو في منزلكم أو حديقتكم أو في قاعة تختارونها.'),
    ('Hangi balon süsleme konseptlerini yapıyorsunuz?', 'Which balloon decoration concepts do you offer?', 'ما أنواع تزيين البالونات التي تقدّمونها؟'),
    ('Organik balon zinciri ve balon takı, balon kapı ve kemerler, rakam ve harf folyo balonlar, uçan balon buketleri ve tavan balonları gibi her türlü konsept balon süslemeyi yapıyoruz. Renkleri ve tasarımı temanıza göre birlikte seçiyoruz.',
     'We do every kind of concept balloon decor: organic balloon garlands and arches, balloon doorways, number and letter foil balloons, floating balloon bouquets and ceiling balloons. We choose the colours and design together to match your theme.',
     'نقدّم جميع أنواع تزيين البالونات حسب الثيم: سلاسل البالونات العضوية والأقواس، مداخل البالونات، بالونات الفويل على شكل أرقام وحروف، باقات البالونات الطائرة وبالونات السقف. ونختار الألوان والتصميم معًا بما يناسب الثيم.'),
    ('Çizgi film karakterli doğum günü dekoru yapıyor musunuz?', 'Do you do cartoon character birthday decor?', 'هل تقدّمون ديكور أعياد ميلاد بشخصيات الكرتون؟'),
    ('Evet. Çocuğunuzun sevdiği çizgi film ve animasyon karakterlerine göre karşılama panosu, figür ve maket dekorları, pasta masası ve balon süslemesi hazırlıyoruz.',
     "Yes. We prepare welcome boards, figures and cut-out decorations, cake tables and balloon decor based on your child's favourite cartoon and animation characters.",
     'نعم. نجهّز لوحة الترحيب والمجسمات والديكورات المقصوصة وطاولة الكيك وتزيين البالونات حسب شخصيات الكرتون والرسوم المتحركة المفضلة لطفلك.'),
    ('Doğum günü süsleme fiyatları ne kadar?', 'How much does birthday decoration cost?', 'كم تبلغ أسعار تزيين أعياد الميلاد؟'),
    ("""Balon tak ve önünde 3 masa <b>4.000 TL</b>, 3 adet arka fon panosu <b>6.000 TL</b>, full pano ile birlikte bu iki paketten biri <b>10.000 TL</b>'dir. Tüm <a class="inl" href="https://partimarti.com.tr/#paketler">paketleri</a> inceleyebilir, <a class="inl" href="https://partimarti.com.tr/#teklif">Teklif formunu</a> doldurarak ya da <span class="ltr">+90 552 456 35 99</span> numarasından WhatsApp ile yazarak rezervasyon yapabilirsiniz.""",
     """A balloon arch with 3 tables in front is <b>4,000 TL</b>, 3 backdrop panels are <b>6,000 TL</b>, and a full panel together with one of these two packages is <b>10,000 TL</b>. You can see all the <a class="inl" href="https://partimarti.com.tr/#paketler">packages</a> and book by filling in the <a class="inl" href="https://partimarti.com.tr/#teklif">quote form</a> or messaging us on WhatsApp at <span class="ltr">+90 552 456 35 99</span>.""",
     """قوس بالونات مع 3 طاولات أمامه بسعر <b>4,000 ليرة</b>، و3 لوحات خلفية بسعر <b>6,000 ليرة</b>، ولوحة كاملة مع إحدى هاتين الباقتين بسعر <b>10,000 ليرة</b>. يمكنكم الاطلاع على جميع <a class="inl" href="https://partimarti.com.tr/#paketler">الباقات</a> والحجز عبر ملء <a class="inl" href="https://partimarti.com.tr/#teklif">نموذج طلب عرض السعر</a> أو مراسلتنا عبر واتساب على الرقم <span class="ltr">+90 552 456 35 99</span>."""),
    ('Ne kadar önceden rezervasyon yapmalıyım?', 'How far in advance should I book?', 'قبل كم من الوقت يجب أن أحجز؟'),
    ('Tarihiniz ve temanız netleştiğinde hemen yazmanızı öneririz. Özellikle hafta sonları ve özel karakter dekorları için erken rezervasyon, istediğiniz tarihi ayırmanızı kolaylaştırır.',
     'We recommend messaging us as soon as your date and theme are set. Booking early — especially for weekends and custom character decor — makes it easier to secure the date you want.',
     'ننصحكم بمراسلتنا فور تحديد التاريخ والثيم. الحجز المبكر، خاصةً لعطلات نهاية الأسبوع وديكورات الشخصيات الخاصة، يسهّل حجز التاريخ الذي تريدونه.'),
    ("Oyun Moyun'da doğum günü yapabilir miyim?", 'Can I have the birthday party at Oyun Moyun?', 'هل يمكنني إقامة حفلة عيد الميلاد في Oyun Moyun؟'),
    ("""Evet. Parti Marti, Yalova Merkez'deki <a class="inl" href="http://www.oyunmoyun.tr/" target="_blank" rel="noopener">Oyun Moyun</a> çocuk oyun alanının parti markasıdır. Oyun Moyun'un doğum günü alanında partinizi kurabiliriz; Altın VIP üyelere doğum günü organizasyonunda 10.000 TL indirim uygulanır.""",
     """Yes. Parti Marti is the party brand of <a class="inl" href="http://www.oyunmoyun.tr/" target="_blank" rel="noopener">Oyun Moyun</a>, the kids' play centre in central Yalova. We can set up your party in Oyun Moyun's birthday area, and Gold VIP members get 10,000 TL off their birthday party.""",
     """نعم. Parti Marti هي علامة الحفلات التابعة لمركز ألعاب الأطفال <a class="inl" href="http://www.oyunmoyun.tr/" target="_blank" rel="noopener">Oyun Moyun</a> في مركز يالوفا. يمكننا تجهيز حفلتكم في قاعة أعياد الميلاد في Oyun Moyun، ويحصل أعضاء VIP الذهبي على خصم 10,000 ليرة على تنظيم حفلة عيد الميلاد."""),

    # ---------- 09 quote + contact ----------
    ('[ 09 — Teklif & İletişim ]', '[ 09 — Quote & Contact ]', '[ 09 — عرض السعر والتواصل ]'),
    ('Partinizi birlikte<br>planlayalım.', "Let's plan your<br>party together.", 'لنخطّط لحفلتكم<br>معًا.'),
    ('<span class="key">Adres</span>', '<span class="key">Address</span>', '<span class="key">العنوان</span>'),
    ('>Yol tarifi</a>', '>Directions</a>', '>الاتجاهات</a>'),
    ('aria-label="Yol tarifi"', 'aria-label="Directions"', 'aria-label="الاتجاهات"'),
    ('<span class="key">Telefon & WhatsApp</span>', '<span class="key">Phone & WhatsApp</span>', '<span class="key">الهاتف وواتساب</span>'),
    ("WhatsApp'tan yazın", 'Message on WhatsApp', 'راسلونا عبر واتساب'),
    ('Hemen arayın', 'Call now', 'اتصلوا الآن'),
    ('<span class="key">Çalışma saatleri</span>', '<span class="key">Opening hours</span>', '<span class="key">ساعات العمل</span>'),
    ('<div class="val">Her gün · 09:00 – 20:00</div>', '<div class="val">Daily · <span class="ltr">09:00 – 20:00</span></div>', '<div class="val">يوميًا · من 09:00 إلى 20:00</div>'),
    ('title="Oyun Moyun konumu"', 'title="Oyun Moyun location"', 'title="موقع Oyun Moyun"'),
    ('Teklif formu · WhatsApp ile gönderilir', 'Quote form · sent via WhatsApp', 'نموذج طلب عرض السعر · يُرسَل عبر واتساب'),
    ('<label>Adınız<input name="ad" required placeholder="Ad Soyad" /></label>',
     '<label>Your name<input name="ad" required placeholder="Full name" /></label>',
     '<label>اسمكم<input name="ad" required placeholder="الاسم الكامل" /></label>'),
    ('<label>Çocuğun adı & yaşı<input name="cocuk" placeholder="Örn. Elif, 5 yaş" /></label>',
     "<label>Child's name & age<input name=\"cocuk\" placeholder=\"e.g. Elif, 5\" /></label>",
     '<label>اسم الطفل وعمره<input name="cocuk" placeholder="مثال: ليان، 5 سنوات" /></label>'),
    ('<label>Parti tarihi<input', '<label>Party date<input', '<label>تاريخ الحفلة<input'),
    ('<label>Kişi sayısı<input name="kisi" type="number" min="1" placeholder="Örn. 20" /></label>',
     '<label>Number of guests<input name="kisi" type="number" min="1" placeholder="e.g. 20" /></label>',
     '<label>عدد الضيوف<input name="kisi" type="number" min="1" placeholder="مثال: 20" /></label>'),
    ('<label>Paket<select name="paket" id="fPaket"><option>Balon Tak Paketi (4.000 TL)</option><option selected>Arka Fon Paketi (6.000 TL)</option><option>Full Pano + Balon Tak (10.000 TL)</option><option>Full Pano + Arka Fon (10.000 TL)</option><option>Henüz karar vermedim</option></select></label>',
     '<label>Package<select name="paket" id="fPaket"><option>Balloon Arch Package (4,000 TL)</option><option selected>Backdrop Package (6,000 TL)</option><option>Full Panel + Balloon Arch (10,000 TL)</option><option>Full Panel + Backdrop (10,000 TL)</option><option>Not decided yet</option></select></label>',
     '<label>الباقة<select name="paket" id="fPaket"><option>باقة قوس البالونات (4,000 ليرة)</option><option selected>باقة الخلفية (6,000 ليرة)</option><option>لوحة كاملة + قوس بالونات (10,000 ليرة)</option><option>لوحة كاملة + خلفية (10,000 ليرة)</option><option>لم أقرر بعد</option></select></label>'),
    ('<label>Bölge<select name="bolge"><option>Yalova Merkez</option><option>Çiftlikköy</option><option>Kadıköy</option></select></label>',
     '<label>Area<select name="bolge"><option>Central Yalova</option><option>Çiftlikköy</option><option>Kadıköy</option></select></label>',
     '<label>المنطقة<select name="bolge"><option>مركز يالوفا</option><option>جفتلك كوي</option><option>قاضي كوي</option></select></label>'),
    ('<label>Mekân<select name="mekan"><option>Oyun Moyun</option><option>Ev / Bahçe</option><option>Salon / Başka bir mekân</option></select></label>',
     '<label>Venue<select name="mekan"><option>Oyun Moyun</option><option>Home / Garden</option><option>Hall / Another venue</option></select></label>',
     '<label>المكان<select name="mekan"><option>Oyun Moyun</option><option>المنزل / الحديقة</option><option>قاعة / مكان آخر</option></select></label>'),
    ('<label class="full">Tema / karakter / notlar<textarea name="not" id="fNot" rows="3" placeholder="Örn. Unicorn teması, pembe-lila renkler"></textarea></label>',
     '<label class="full">Theme / character / notes<textarea name="not" id="fNot" rows="3" placeholder="e.g. Unicorn theme, pink and lilac colours"></textarea></label>',
     '<label class="full">الثيم / الشخصية / ملاحظات<textarea name="not" id="fNot" rows="3" placeholder="مثال: ثيم وحيد القرن، ألوان وردي وليلكي"></textarea></label>'),
    ('WhatsApp ile gönder', 'Send via WhatsApp', 'أرسل عبر واتساب'),
    ('Bilgileriniz WhatsApp mesajı olarak hazırlanır, gönder tuşuna siz basarsınız.',
     'Your details are prepared as a WhatsApp message — you press send yourself.',
     'تُجهَّز بياناتكم كرسالة واتساب، وأنتم من يضغط على زر الإرسال.'),

    # ---------- footer + floating UI ----------
    ('[ Hadi kutlayalım ]', "[ Let's celebrate ]", '[ هيا نحتفل ]'),
    ('Hayalinizdeki<br>partiyi kuralım.', "Let's build the party<br>you've dreamed of.", 'لنجهّز الحفلة<br>التي تحلمون بها.'),
    ('Bir Oyun Moyun markasıdır · Hisar Sk. No:36, Yalova', 'An Oyun Moyun brand · Hisar Sk. No:36, Yalova', 'علامة تابعة لـ Oyun Moyun · Hisar Sk. No:36, Yalova'),
    ('data-msg="Merhaba Parti Marti"', 'data-msg="Hello Parti Marti"', 'data-msg="مرحبًا Parti Marti"'),
    ('aria-label="WhatsApp ile yazın"', 'aria-label="Message us on WhatsApp"', 'aria-label="راسلونا عبر واتساب"'),
    ('aria-label="Hızlı iletişim"', 'aria-label="Quick contact"', 'aria-label="تواصل سريع"'),
    ('</svg>Ara</a>', '</svg>Call</a>', '</svg>اتصال</a>'),
    ('</svg>Teklif al</a>', '</svg>Get a quote</a>', '</svg>عرض سعر</a>'),
    ('aria-label="Galeri"', 'aria-label="Gallery"', 'aria-label="معرض الصور"'),
    ('aria-label="Kapat"', 'aria-label="Close"', 'aria-label="إغلاق"'),
    ('aria-label="Önceki"', 'aria-label="Previous"', 'aria-label="السابق"'),
    ('aria-label="Sonraki"', 'aria-label="Next"', 'aria-label="التالي"'),

    # ---------- drawer ----------
    ('<div class="dr-sec">Menü</div>', '<div class="dr-sec">Menu</div>', '<div class="dr-sec">القائمة</div>'),
    ('<span class="t-name">Hizmetler & Bölgemiz</span>', '<span class="t-name">Services & Area</span>', '<span class="t-name">الخدمات ومناطقنا</span>'),
    ('<span class="t-name">Paketler</span>', '<span class="t-name">Packages</span>', '<span class="t-name">الباقات</span>'),
    ('<span class="t-name">Galeri</span>', '<span class="t-name">Gallery</span>', '<span class="t-name">معرض الصور</span>'),
    ('<span class="t-name">Sıkça Sorulan Sorular</span>', '<span class="t-name">Frequently Asked Questions</span>', '<span class="t-name">الأسئلة الشائعة</span>'),
    ('<span class="t-name">Teklif Al & İletişim</span>', '<span class="t-name">Get a Quote & Contact</span>', '<span class="t-name">عرض السعر والتواصل</span>'),
    ('<div class="dr-sec">Dil</div>', '<div class="dr-sec">Language</div>', '<div class="dr-sec">اللغة</div>'),
    ('Balon renkleri</div>', 'Balloon colours</div>', 'ألوان البالونات</div>'),
    ('Partinizin rengini seçin — kaydırdıkça balonlar sarıya, sonra pembe bir kalbe dönüşür.',
     'Pick your party colour — as you scroll, the balloons turn yellow, then into a pink heart.',
     'اختاروا لون حفلتكم — مع التمرير تتحوّل البالونات إلى الأصفر ثم إلى قلب وردي.'),
    ('<span>TELEFON</span>', '<span>PHONE</span>', '<span>الهاتف</span>'),
    ('<span>SAATLER</span><span>HER GÜN 09:00 – 20:00</span>', '<span>HOURS</span><span>DAILY <span class="ltr">09:00 – 20:00</span></span>', '<span>الساعات</span><span>يوميًا 09:00 إلى 20:00</span>'),
    ('Varsayılan renk', 'Default colour', 'اللون الافتراضي'),
]


def build(lang):
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    out = src

    def swap(a, b, required=True):
        nonlocal out
        if a not in out:
            if required:
                sys.exit(f'[{lang}] not found in index.html: {a[:90]!r}')
            return
        out = out.replace(a, b)

    # 1. script text block
    start, end = out.index('/*L10N*/'), out.index('/*/L10N*/')
    out = out[:start] + '/*L10N*/\n' + (L_EN if lang == 'en' else L_AR) + '\n' + out[end:]

    # 2. page text, longest first (a sentence is swapped before a word inside it)
    col = 1 if lang == 'en' else 2
    for row in sorted(T, key=lambda r: -len(r[0])):
        swap(row[0], row[col])

    # 3. language, direction, URLs, locale
    page = f'{SITE}/{lang}/'
    swap('<html lang="tr">', '<html lang="en">' if lang == 'en' else '<html lang="ar" dir="rtl">')
    swap(f'<link rel="canonical" href="{SITE}/" />', f'<link rel="canonical" href="{page}" />')
    swap(f'<meta property="og:url" content="{SITE}/" />', f'<meta property="og:url" content="{page}" />')
    own = 'en_US' if lang == 'en' else 'ar_AR'
    other = 'ar_AR' if lang == 'en' else 'en_US'
    swap('<meta property="og:locale" content="tr_TR" />\n<meta property="og:locale:alternate" content="en_US" />\n<meta property="og:locale:alternate" content="ar_AR" />',
         f'<meta property="og:locale" content="{own}" />\n<meta property="og:locale:alternate" content="tr_TR" />\n<meta property="og:locale:alternate" content="{other}" />')
    swap('"inLanguage": "tr-TR"', f'"inLanguage": "{lang}"')
    swap(f'"@id": "{SITE}/#webpage",\n      "url": "{SITE}/",', f'"@id": "{page}#webpage",\n      "url": "{page}",')
    swap(f'"@id": "{SITE}/#faq"', f'"@id": "{page}#faq"')
    swap(f'href="{SITE}/#', f'href="{page}#')
    # language switch: mark this page as current
    swap(' title="Türkçe" aria-current="page">', ' title="Türkçe">')
    swap(' title="English">', ' title="English" aria-current="page">' if lang == 'en' else ' title="English">')
    if lang == 'ar':
        swap(' title="العربية">', ' title="العربية" aria-current="page">')
        swap('family=JetBrains+Mono:wght@500;700&display=swap', 'family=JetBrains+Mono:wght@500;700&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600&family=Noto+Naskh+Arabic:wght@400;500;600&display=swap')

    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    open(os.path.join(ROOT, lang, 'index.html'), 'w', encoding='utf-8').write(out)
    return out


# --------------------------------------------------------------------------
# Check: list any visible text or user-facing attribute still in Turkish
# --------------------------------------------------------------------------
KEEP = ['Çiftlikköy', 'Kadıköy', 'Türkçe', 'Hisar Sk. No:36', 'Adnan Menderes Mah.', 'Yalova Merkez', 'Oyun Moyun', 'Parti Marti']
TR_WORDS = r"(?<![\w'])(ve|için|ile|bir|veya|ya da|Merhaba|Paket\w*|balon\w*|süsle\w*|doğum|günü|masa\w*|pano\w*|Teklif|Galeri|Hizmet\w*|Kapat|Önceki|Sonraki|Menü|Dil|Ara|Her gün|Karakter\w*|Tema\w*|Mekân|Bölge|Tümü|indirim|Kurulum|kurulum)\b"
ATTRS = {'content', 'alt', 'title', 'aria-label', 'placeholder', 'data-msg', 'data-tema', 'data-paket'}
SKIP_META = {'geo.region', 'geo.placename', 'viewport', 'robots', 'theme-color', 'twitter:card'}


class Collect(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items, self.stack = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.stack.append((tag, a.get('type', '')))
        if tag == 'meta' and (a.get('name') in SKIP_META or a.get('property') in ('og:type', 'og:image:width', 'og:image:height')):
            return
        for k, v in attrs:
            if k in ATTRS and v:
                self.items.append((f'<{tag} {k}>', v))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        if not data.strip():
            return
        tag, typ = self.stack[-1] if self.stack else ('', '')
        if tag == 'style':
            return
        if tag == 'script':
            if typ == 'application/ld+json':
                for m in re.finditer(r'"(?:name|description|text)": "([^"]+)"', data):
                    self.items.append(('json-ld', m.group(1)))
            elif '/*L10N*/' in data:
                block = data[data.index('/*L10N*/'):data.index('/*/L10N*/')]
                for m in re.finditer(r"""(['"`])((?:(?!\1).)+)\1""", block):
                    self.items.append(('script text', m.group(2)))
            return
        self.items.append((f'<{tag}> text', data.strip()))


def check(lang, page):
    p = Collect()
    p.feed(page)
    bad = []
    for where, text in p.items:
        t = text
        for k in KEEP:
            t = t.replace(k, '')
        if t.startswith(('http', 'tel:', '#', '/')):
            continue
        if re.search(r'[çğıöşüÇĞİÖŞÜ]', t) or re.search(TR_WORDS, t):
            bad.append((where, text))
    print(f'[{lang}] checked {len(p.items)} strings: ' + ('all translated' if not bad else f'{len(bad)} still Turkish'))
    for where, text in bad:
        print(f'    {where}: {text[:110]}')
    return not bad


if __name__ == '__main__':
    ok = True
    for lang in ('en', 'ar'):
        ok &= check(lang, build(lang))
    sys.exit(0 if ok else 1)
