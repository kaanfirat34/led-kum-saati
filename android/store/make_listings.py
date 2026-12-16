"""8 dilin Play mağaza metinlerini listing-xx.txt olarak yazar ve uzunlukları denetler.
Kullanım: python make_listings.py"""
from pathlib import Path

OUT = Path(__file__).parent

L = {
'es': dict(
 title='Reloj de Arena LED',
 short='Gira el teléfono y mira fluir la arena LED. Un reloj de arena con sensor.',
 full="""Inspirado en los relojes de arena LED de escritorio, Reloj de Arena LED convierte tu teléfono en un auténtico temporizador de arena. Los granos de luz caen uno a uno entre dos matrices LED brillantes y siguen la gravedad gracias al sensor de movimiento del teléfono.

⏳ COMO UN RELOJ DE ARENA DE VERDAD
• Pon el teléfono boca abajo y la arena empieza a caer hacia el otro lado.
• Inclínalo de lado y el flujo se detiene; déjalo plano y la arena se queda quieta.
• Cada grano pasa por el cuello de uno en uno, al ritmo de la duración que elijas.

⏱ ELIGE LA DURACIÓN
1, 3, 5 y 10 minutos a un toque, o cualquier tiempo de 1 a 180 minutos. El tiempo restante se muestra arriba, segundo a segundo.

🔔 CUANDO TERMINA EL TIEMPO
Vibración y aviso sonoro. Desactiva el sonido con un toque.

🎨 6 COLORES LED
Ámbar, rojo, verde, azul, rosa y blanco.

✨ MÁS
• La pantalla permanece encendida mientras la app está abierta.
• Sal de la app y vuelve: el tiempo transcurrido se recupera.
• 10 idiomas.
• Descarga muy pequeña, sin necesidad de internet.

Úsalo en juegos de mesa, sesiones de estudio, en la cocina, en reuniones o simplemente como adorno de escritorio.

🔒 PRIVACIDAD
Sin anuncios, sin cuentas, sin seguimiento. No se recopila ningún dato.""",
 tag=['Gira el teléfono,', 'mira fluir la arena']),
'pt-BR': dict(
 title='Ampulheta LED',
 short='Vire o celular e veja a areia de LED escorrer. Uma ampulheta com sensor.',
 full="""Inspirada nas ampulhetas de LED de mesa, a Ampulheta LED transforma seu celular em um verdadeiro timer de areia. Grãos de luz caem um a um entre duas matrizes de LED brilhantes, seguindo a gravidade pelo sensor de movimento do celular.

⏳ COMO UMA AMPULHETA DE VERDADE
• Vire o celular de cabeça para baixo e a areia começa a escorrer para o outro lado.
• Deite-o de lado e o fluxo para; deixe-o na horizontal e a areia fica parada.
• Cada grão passa pelo gargalo um de cada vez, no ritmo da duração escolhida.

⏱ ESCOLHA A DURAÇÃO
1, 3, 5 e 10 minutos a um toque, ou qualquer tempo de 1 a 180 minutos. O tempo restante aparece no topo, segundo a segundo.

🔔 QUANDO O TEMPO ACABA
Vibração e alerta sonoro. Desative o som com um toque.

🎨 6 CORES DE LED
Âmbar, vermelho, verde, azul, rosa e branco.

✨ MAIS
• A tela fica ligada enquanto o app está aberto.
• Saia do app e volte: o tempo que passou é recuperado.
• 10 idiomas.
• Download minúsculo, não precisa de internet.

Use em jogos de tabuleiro, nos estudos, na cozinha, em reuniões ou simplesmente como enfeite de mesa.

🔒 PRIVACIDADE
Sem anúncios, sem contas, sem rastreamento. Nenhum dado é coletado.""",
 tag=['Vire o celular,', 'veja a areia escorrer']),
'de-DE': dict(
 title='LED Sanduhr',
 short='Dreh dein Handy um und sieh den LED-Sand rieseln. Eine Sanduhr mit Sensor.',
 full="""Inspiriert von LED-Sanduhren für den Schreibtisch verwandelt LED Sanduhr dein Handy in eine echte Sanduhr. Leuchtende Körner rieseln einzeln zwischen zwei LED-Matrizen und folgen dank Bewegungssensor der Schwerkraft.

⏳ WIE EINE ECHTE SANDUHR
• Dreh das Handy um, und der Sand rieselt in die andere Richtung.
• Leg es auf die Seite, und der Fluss stoppt; leg es flach hin, und der Sand bleibt liegen.
• Jedes Korn passiert die Engstelle einzeln, im Takt der gewählten Dauer.

⏱ DAUER WÄHLEN
1, 3, 5 und 10 Minuten mit einem Tipp, oder jede Zeit von 1 bis 180 Minuten. Die Restzeit steht oben, Sekunde für Sekunde.

🔔 WENN DIE ZEIT UM IST
Vibration und Signalton. Ton mit einem Tipp ausschalten.

🎨 6 LED-FARBEN
Bernstein, Rot, Grün, Blau, Pink und Weiß.

✨ MEHR
• Der Bildschirm bleibt an, solange die App geöffnet ist.
• App verlassen und zurückkehren: Die vergangene Zeit wird nachgeholt.
• 10 Sprachen.
• Winziger Download, kein Internet nötig.

Für Brettspiele, Lernphasen, beim Kochen, in Meetings oder einfach als Deko auf dem Schreibtisch.

🔒 DATENSCHUTZ
Keine Werbung, kein Konto, kein Tracking. Es werden keine Daten erhoben.""",
 tag=['Handy umdrehen,', 'Sand rieseln sehen']),
'fr-FR': dict(
 title='Sablier LED',
 short='Retournez le téléphone et regardez couler le sable LED. Un sablier à capteur.',
 full="""Inspiré des sabliers LED de bureau, Sablier LED transforme votre téléphone en un vrai sablier. Des grains de lumière s'écoulent un par un entre deux matrices LED lumineuses et suivent la gravité grâce au capteur de mouvement du téléphone.

⏳ COMME UN VRAI SABLIER
• Retournez le téléphone et le sable s'écoule dans l'autre sens.
• Posez-le sur le côté et l'écoulement s'arrête ; à plat, le sable reste immobile.
• Chaque grain passe le goulot un par un, au rythme de la durée choisie.

⏱ CHOISISSEZ LA DURÉE
1, 3, 5 et 10 minutes en un geste, ou n'importe quelle durée de 1 à 180 minutes. Le temps restant s'affiche en haut, seconde par seconde.

🔔 QUAND LE TEMPS EST ÉCOULÉ
Vibration et alerte sonore. Coupez le son d'un simple geste.

🎨 6 COULEURS LED
Ambre, rouge, vert, bleu, rose et blanc.

✨ ET AUSSI
• L'écran reste allumé tant que l'application est ouverte.
• Quittez l'application et revenez : le temps écoulé est rattrapé.
• 10 langues.
• Téléchargement minuscule, sans internet.

Pour les jeux de société, les révisions, la cuisine, les réunions ou simplement comme objet déco sur votre bureau.

🔒 CONFIDENTIALITÉ
Pas de publicité, pas de compte, pas de suivi. Aucune donnée n'est collectée.""",
 tag=['Retournez le téléphone,', 'le sable s’écoule']),
'ru-RU': dict(
 title='LED Песочные часы',
 short='Переверните телефон, и светодиодный песок посыплется. Часы с датчиком.',
 full="""Вдохновлённое настольными LED-часами, приложение «LED Песочные часы» превращает телефон в настоящие песочные часы. Светящиеся песчинки по одной пересыпаются между двумя LED-матрицами и подчиняются гравитации благодаря датчику движения телефона.

⏳ КАК НАСТОЯЩИЕ ПЕСОЧНЫЕ ЧАСЫ
• Переверните телефон, и песок посыплется в другую сторону.
• Положите его на бок, и поток остановится; положите плашмя, и песок замрёт.
• Каждая песчинка проходит через горлышко по одной, в темпе выбранного времени.

⏱ ВЫБОР ВРЕМЕНИ
1, 3, 5 и 10 минут в одно касание или любое время от 1 до 180 минут. Оставшееся время видно сверху, секунда за секундой.

🔔 КОГДА ВРЕМЯ ВЫШЛО
Вибрация и звуковой сигнал. Звук отключается одним касанием.

🎨 6 ЦВЕТОВ LED
Янтарный, красный, зелёный, синий, розовый и белый.

✨ ЕЩЁ
• Экран не гаснет, пока приложение открыто.
• Выйдите из приложения и вернитесь: прошедшее время будет учтено.
• 10 языков.
• Крошечный размер, интернет не нужен.

Для настольных игр, учёбы, готовки, встреч или просто как украшение рабочего стола.

🔒 КОНФИДЕНЦИАЛЬНОСТЬ
Без рекламы, без аккаунтов, без слежки. Никакие данные не собираются.""",
 tag=['Переверните телефон,', 'и песок посыплется']),
'ar': dict(
 title='ساعة رملية LED',
 short='اقلب هاتفك وشاهد رمال LED تتدفق. ساعة رملية تعمل بمستشعر الحركة.',
 full="""مستوحاة من الساعات الرملية المكتبية بإضاءة LED، تحوّل «ساعة رملية LED» هاتفك إلى مؤقت رملي حقيقي. تتساقط حبات الضوء واحدة تلو الأخرى بين مصفوفتين مضيئتين من LED، وتتبع الجاذبية بفضل مستشعر الحركة في هاتفك.

⏳ تمامًا مثل الساعة الرملية الحقيقية
• اقلب هاتفك رأسًا على عقب فتبدأ الرمال بالتدفق في الاتجاه الآخر.
• أمِله على جانبه فيتوقف التدفق، وضعه مسطّحًا فتبقى الرمال ساكنة.
• تمر كل حبة عبر العنق واحدة تلو الأخرى، بحسب المدة التي تختارها.

⏱ اختر المدة
1 و3 و5 و10 دقائق بلمسة واحدة، أو أي مدة من 1 إلى 180 دقيقة. يظهر الوقت المتبقي في الأعلى ثانيةً بثانية.

🔔 عند انتهاء الوقت
اهتزاز وتنبيه صوتي. أوقف الصوت بلمسة واحدة.

🎨 6 ألوان LED
كهرماني، أحمر، أخضر، أزرق، وردي وأبيض.

✨ المزيد
• تبقى الشاشة مضاءة ما دام التطبيق مفتوحًا.
• اخرج من التطبيق ثم عُد: يُحتسب الوقت الذي مضى.
• 10 لغات.
• حجم صغير جدًا، دون حاجة إلى الإنترنت.

استخدمها في ألعاب الطاولة وأوقات المذاكرة والطبخ والاجتماعات، أو ببساطة كزينة على مكتبك.

🔒 الخصوصية
بلا إعلانات، بلا حسابات، بلا تتبّع. لا يتم جمع أي بيانات.""",
 tag=['اقلب هاتفك،', 'وشاهد الرمال تتدفق']),
'hi-IN': dict(
 title='एलईडी रेत घड़ी',
 short='फ़ोन पलटें और एलईडी रेत को बहते देखें। सेंसर से चलने वाली रेत घड़ी।',
 full="""डेस्क पर रखी एलईडी रेत घड़ियों से प्रेरित, एलईडी रेत घड़ी आपके फ़ोन को असली रेत टाइमर में बदल देती है। रोशनी के दाने दो चमकदार एलईडी मैट्रिक्स के बीच एक-एक करके गिरते हैं और फ़ोन के मोशन सेंसर की मदद से गुरुत्वाकर्षण का पालन करते हैं।

⏳ बिल्कुल असली रेत घड़ी जैसी
• फ़ोन को उल्टा करें और रेत दूसरी ओर बहने लगती है।
• फ़ोन को बगल में झुकाएँ तो बहाव रुक जाता है; समतल रखें तो रेत स्थिर रहती है।
• हर दाना आपकी चुनी हुई अवधि के अनुसार गर्दन से एक-एक करके गुज़रता है।

⏱ अवधि चुनें
1, 3, 5 और 10 मिनट एक टैप पर, या 1 से 180 मिनट तक कोई भी समय। बचा हुआ समय ऊपर सेकंड-दर-सेकंड दिखता है।

🔔 समय पूरा होने पर
कंपन और ध्वनि अलर्ट। एक टैप से ध्वनि बंद करें।

🎨 6 एलईडी रंग
एम्बर, लाल, हरा, नीला, गुलाबी और सफ़ेद।

✨ और भी
• ऐप खुला रहने तक स्क्रीन चालू रहती है।
• ऐप से बाहर जाकर लौटें: बीता हुआ समय जोड़ दिया जाता है।
• 10 भाषाएँ।
• बहुत छोटा डाउनलोड, इंटरनेट की ज़रूरत नहीं।

बोर्ड गेम, पढ़ाई, खाना बनाते समय, मीटिंग में या बस डेस्क की सजावट के रूप में इस्तेमाल करें।

🔒 गोपनीयता
कोई विज्ञापन नहीं, कोई खाता नहीं, कोई ट्रैकिंग नहीं। कोई डेटा इकट्ठा नहीं किया जाता।""",
 tag=['फ़ोन पलटें,', 'रेत को बहते देखें']),
'id': dict(
 title='Jam Pasir LED',
 short='Balik ponselmu dan lihat pasir LED mengalir. Jam pasir dengan sensor gerak.',
 full="""Terinspirasi dari jam pasir LED meja, Jam Pasir LED mengubah ponselmu menjadi timer pasir sungguhan. Butiran cahaya jatuh satu per satu di antara dua matriks LED yang menyala, mengikuti gravitasi lewat sensor gerak ponsel.

⏳ SEPERTI JAM PASIR SUNGGUHAN
• Balik ponselmu dan pasir mulai mengalir ke arah sebaliknya.
• Miringkan ke samping dan aliran berhenti; letakkan mendatar dan pasir diam.
• Setiap butir melewati leher satu per satu, sesuai durasi yang kamu pilih.

⏱ PILIH DURASI
1, 3, 5, dan 10 menit dengan sekali ketuk, atau waktu apa pun dari 1 sampai 180 menit. Sisa waktu tampil di atas, detik demi detik.

🔔 SAAT WAKTU HABIS
Getar dan bunyi peringatan. Matikan suara dengan sekali ketuk.

🎨 6 WARNA LED
Kuning amber, merah, hijau, biru, merah muda, dan putih.

✨ LAINNYA
• Layar tetap menyala selama aplikasi terbuka.
• Keluar dari aplikasi lalu kembali: waktu yang berlalu tetap dihitung.
• 10 bahasa.
• Ukuran sangat kecil, tanpa internet.

Gunakan untuk permainan papan, belajar, memasak, rapat, atau sekadar hiasan meja.

🔒 PRIVASI
Tanpa iklan, tanpa akun, tanpa pelacakan. Tidak ada data yang dikumpulkan.""",
 tag=['Balik ponselmu,', 'lihat pasir mengalir']),
}

if __name__ == '__main__':
    for code, d in L.items():
        assert len(d['title']) <= 30 and len(d['short']) <= 80 and len(d['full']) <= 4000, code
        (OUT / f'listing-{code}.txt').write_text(
            f"== App name (max 30) ==\n{d['title']}\n\n== Short description (max 80) ==\n{d['short']}\n\n"
            f"== Full description ==\n{d['full']}\n", encoding='utf-8')
        print(code, len(d['title']), len(d['short']), len(d['full']))
