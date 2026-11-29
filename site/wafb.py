"""WhatsApp yedek temsilci: müşteri 1. numaraya WhatsApp'tan yazdıktan 60 dk sonra siteye dönerse
(veya sayfa açık kalırsa) "Diğer temsilcimize geçilsin mi?" kutusu ile 2. numarayı gösterir."""
import json

T = {
 'tr': dict(h='Diğer temsilcimize geçilsin mi?', p='WhatsApp mesajınıza 60 dakikadır yanıt alamadıysanız diğer temsilcimize yazabilir veya arayabilirsiniz.', wa='Diğer temsilciye WhatsApp’tan yaz', call='Ara', close='Kapat', msg='Merhaba, bilgi almak istiyorum.'),
 'en': dict(h='Switch to our other representative?', p='If you haven’t had a reply to your WhatsApp message within 60 minutes, you can message or call our other representative.', wa='Message the other representative', call='Call', close='Close', msg='Hello, I would like some information.'),
 'de': dict(h='Zu unserem zweiten Ansprechpartner wechseln?', p='Falls Sie seit 60 Minuten keine Antwort auf Ihre WhatsApp-Nachricht erhalten haben, schreiben oder rufen Sie unseren zweiten Ansprechpartner an.', wa='Zweiten Ansprechpartner anschreiben', call='Anrufen', close='Schließen', msg='Hallo, ich hätte gern einige Informationen.'),
 'fr': dict(h='Passer à notre autre conseiller ?', p='Si vous n’avez pas reçu de réponse à votre message WhatsApp depuis 60 minutes, écrivez ou appelez notre autre conseiller.', wa='Écrire à l’autre conseiller', call='Appeler', close='Fermer', msg='Bonjour, je souhaite des informations.'),
 'nl': dict(h='Overschakelen naar onze andere medewerker?', p='Heeft u binnen 60 minuten geen antwoord op uw WhatsApp-bericht gekregen? Stuur dan een bericht naar of bel onze andere medewerker.', wa='Stuur de andere medewerker een bericht', call='Bellen', close='Sluiten', msg='Hallo, ik wil graag wat informatie.'),
 'ar': dict(h='هل تريد التحويل إلى ممثلنا الآخر؟', p='إذا لم تتلقَّ ردًا على رسالتك عبر واتساب خلال 60 دقيقة، يمكنك مراسلة ممثلنا الآخر أو الاتصال به.', wa='راسل الممثل الآخر عبر واتساب', call='اتصال', close='إغلاق', msg='مرحبًا، أود الحصول على بعض المعلومات.'),
 'ka': dict(h='გსურთ ჩვენს სხვა წარმომადგენელთან გადასვლა?', p='თუ WhatsApp-ის შეტყობინებაზე 60 წუთის განმავლობაში პასუხი არ მიგიღიათ, მიწერეთ ან დაურეკეთ ჩვენს სხვა წარმომადგენელს.', wa='მიწერეთ სხვა წარმომადგენელს', call='დარეკვა', close='დახურვა', msg='გამარჯობა, მსურს ინფორმაციის მიღება.'),
}

JS = r"""(function(){var C=window.WAFB;if(!C)return;var K='wafb',H=36e5;
function g(){try{return JSON.parse(localStorage.getItem(K)||'null')}catch(e){return null}}
function s(v){try{v?localStorage.setItem(K,JSON.stringify(v)):localStorage.removeItem(K)}catch(e){}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.href||'';
if(h.indexOf('wa.me/'+C.p)>-1){var m='';try{m=new URL(h).searchParams.get('text')||''}catch(x){}s({t:Date.now(),m:m})}
else if(h.indexOf('wa.me/'+C.s)>-1||h.indexOf('tel:'+C.st)>-1){var v=g();if(v){v.done=1;s(v)}}},true);
function show(v){if(document.getElementById('wafb'))return;var T=C.t,d=document.createElement('div');d.id='wafb';d.className='wafb';d.setAttribute('role','dialog');d.setAttribute('aria-label',T.h);
var st=document.createElement('style');st.textContent='.wafb{position:fixed;left:16px;bottom:16px;z-index:9999;max-width:340px;background:#fff;color:#1d1d1f;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.22);padding:18px 18px 16px;font:14px/1.45 inherit;animation:wafbin .35s ease}[dir=rtl] .wafb{left:auto;right:16px}.wafb b{display:block;font-size:16px;margin:0 22px 6px 0}.wafb p{margin:0 0 12px;color:#555}.wafb-b{display:flex;flex-direction:column;gap:8px}.wafb-b a{display:block;text-align:center;border-radius:999px;padding:10px 14px;font-weight:600;text-decoration:none}.wafb-wa{background:#25d366;color:#fff}.wafb-c{border:1px solid #d2d2d7;color:#1d1d1f}.wafb-x{position:absolute;top:10px;right:10px;border:0;background:none;font-size:16px;cursor:pointer;color:#888}[dir=rtl] .wafb-x{right:auto;left:10px}@keyframes wafbin{from{transform:translateY(20px);opacity:0}to{transform:none;opacity:1}}';
d.innerHTML='<button class="wafb-x" aria-label="'+T.close+'">✕</button><b>'+T.h+'</b><p>'+T.p+'</p><div class="wafb-b"><a class="wafb-wa" href="https://wa.me/'+C.s+'?text='+encodeURIComponent(v.m||T.msg)+'" target="_blank" rel="noopener">'+T.wa+'</a><a class="wafb-c" href="tel:'+C.st+'"><span dir="ltr">'+T.call+' · '+C.sd+'</span></a></div>';
document.head.appendChild(st);document.body.appendChild(d);d.querySelector('.wafb-x').onclick=function(){v.done=1;s(v);d.remove()}}
function chk(){var v=g();if(!v||v.done)return;var a=Date.now()-v.t;if(a>7*864e5){s(null);return}if(a>=H)show(v);else setTimeout(chk,H-a+500)}
chk();document.addEventListener('visibilitychange',function(){if(!document.hidden)chk()})})();"""


def markup(L, primary, second, second_display):
    cfg = dict(p=primary, s=second, st='+' + second, sd=second_display, t=T.get(L, T['en']))
    return f'<script>window.WAFB={json.dumps(cfg, ensure_ascii=False)};{JS}</script>'
