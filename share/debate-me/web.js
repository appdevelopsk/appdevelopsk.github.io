'use strict';
(function () {
  var T = {
    en: ['A friend debated an AI', 'They argued', 'Which side are you on?', 'I agree', "I'd argue the opposite", "Prove it against the AI. It takes 3 minutes and it's free.", 'Get it on Google Play', 'Download on the App Store', 'Can you beat {s}/100?'],
    ja: ['友だちが AI と討論しました', 'この立場で主張', 'あなたはどっち?', '賛成', '反対の立場で論破する', 'AI 相手に証明しよう。3分・無料で遊べます。', 'Google Play で入手', 'App Store でダウンロード', '{s}/100 を超えられる?'],
    es: ['Un amigo debatió con una IA', 'Defendió', '¿De qué lado estás?', 'Estoy de acuerdo', 'Defendería lo contrario', 'Demuéstralo contra la IA. Son 3 minutos y es gratis.', 'Disponible en Google Play', 'Descargar en App Store', '¿Superas {s}/100?'],
    pt: ['Um amigo debateu com uma IA', 'Defendeu', 'De que lado você está?', 'Concordo', 'Eu defenderia o contrário', 'Prove contra a IA. Leva 3 minutos e é grátis.', 'Baixar no Google Play', 'Baixar na App Store', 'Consegue passar de {s}/100?'],
    fr: ['Un ami a débattu contre une IA', 'Position défendue', 'Et toi, quel camp ?', "D'accord", 'Je défendrais le contraire', "Prouve-le face à l'IA. 3 minutes, gratuit.", 'Disponible sur Google Play', "Télécharger dans l'App Store", 'Tu fais mieux que {s}/100 ?'],
    de: ['Ein Freund hat gegen eine KI debattiert', 'Position', 'Auf welcher Seite stehst du?', 'Stimme zu', 'Ich würde dagegen argumentieren', 'Beweis es gegen die KI. 3 Minuten, kostenlos.', 'Bei Google Play laden', 'Im App Store laden', 'Schaffst du mehr als {s}/100?'],
    it: ["Un amico ha discusso con un'IA", 'Ha sostenuto', 'Da che parte stai?', "Sono d'accordo", 'Sosterrei il contrario', "Dimostralo contro l'IA. 3 minuti, gratis.", 'Disponibile su Google Play', "Scarica dall'App Store", 'Riesci a superare {s}/100?'],
    ko: ['친구가 AI와 토론했어요', '주장한 입장', '당신은 어느 쪽?', '찬성', '반대 입장으로 반박하기', 'AI 상대로 증명해 보세요. 3분, 무료.', 'Google Play에서 받기', 'App Store에서 다운로드', '{s}/100점을 넘을 수 있나요?'],
    zh: ['朋友和 AI 辩论了', '其立场', '你站哪一边?', '同意', '我站反方', '和 AI 辩一场证明自己。3 分钟,免费。', '在 Google Play 下载', '在 App Store 下载', '你能超过 {s}/100 吗?'],
    id: ['Temanmu berdebat dengan AI', 'Posisinya', 'Kamu di pihak mana?', 'Setuju', 'Aku akan membantah', 'Buktikan melawan AI. 3 menit, gratis.', 'Dapatkan di Google Play', 'Unduh di App Store', 'Bisa lebih dari {s}/100?'],
    nl: ['Een vriend debatteerde met een AI', 'Standpunt', 'Aan welke kant sta jij?', 'Eens', 'Ik zou het tegendeel verdedigen', 'Bewijs het tegen de AI. 3 minuten, gratis.', 'Ontdek het op Google Play', 'Download in de App Store', 'Kun jij meer dan {s}/100?'],
    ar: ['صديقك ناظر ذكاءً اصطناعيًا', 'دافع عن', 'في أي جانب أنت؟', 'أوافق', 'سأدافع عن العكس', 'أثبت ذلك أمام الذكاء الاصطناعي. 3 دقائق ومجانًا.', 'احصل عليه من Google Play', 'نزّله من App Store', 'هل تتجاوز {s}/100؟']
  };
  var q = new URLSearchParams(location.search);
  function clean(v, n) {
    v = (v || '').replace(/[\u0000-\u001f\u007f<>]/g, '').trim();
    return v.length > n ? v.slice(0, n) + '…' : v;
  }
  var topic = clean(q.get('t'), 160), stance = clean(q.get('s'), 80);
  var sc = parseInt(q.get('sc') || '', 10);
  if (!(sc >= 0 && sc <= 100)) sc = NaN;
  var lang = (clean(q.get('l'), 8) || navigator.language || 'en').toLowerCase().split(/[-_]/)[0];
  var L = T[lang] || T.en;
  if (lang === 'ar') document.documentElement.dir = 'rtl';
  if (T[lang]) document.documentElement.lang = lang;
  function set(id, text) { var e = document.getElementById(id); if (e) e.textContent = text; }
  set('title', L[0]); set('lead', L[1]); set('question', L[2]);
  set('agree', L[3]); set('oppose', L[4]); set('ctaText', L[5]);
  set('play', L[6]); set('ios', L[7]);
  if (stance) set('stance', stance); else document.getElementById('lead').hidden = true;
  if (topic) set('topic', '“' + topic + '”');
  if (!isNaN(sc)) set('score', sc + '/100'); else document.getElementById('score').hidden = true;
  var ua = navigator.userAgent || '';
  var android = /Android/i.test(ua), ios = /iPhone|iPad|iPod/i.test(ua);
  if (android) document.getElementById('ios').hidden = true;
  if (ios) document.getElementById('play').hidden = true;
  function pick(side) {
    var play = document.getElementById('play');
    play.href = play.href.replace(/utm_campaign%3D[a-z_]+/, 'utm_campaign%3Ddebate_me_web_' + side);
    document.getElementById('pick').hidden = true;
    if (!isNaN(sc)) set('question', L[8].replace('{s}', String(sc)));
    document.getElementById('cta').hidden = false;
  }
  document.getElementById('agree').addEventListener('click', function () { pick('agree'); });
  document.getElementById('oppose').addEventListener('click', function () { pick('oppose'); });
})();
