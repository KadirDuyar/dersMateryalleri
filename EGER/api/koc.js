// YZ Koçu – Vercel sunucu fonksiyonu
// API anahtarı yalnızca burada, ortam değişkeninde durur; tarayıcıya hiç gitmez.
// Ortam değişkenleri:
//   KOC_PROVIDER = "gemini" (varsayılan) veya "grok"
//   GEMINI_API_KEY, GEMINI_MODEL (varsayılan: gemini-2.5-flash)
//   XAI_API_KEY,    XAI_MODEL    (varsayılan: grok-3-mini)
// Öğrenci mesajları kaydedilmez; sunucu yalnızca isteği iletip cevabı döndürür.

const ORTAK = `Sen 6. sınıf öğrencilerine LibreOffice Calc'ta EĞER fonksiyonunu öğreten "YZ Koçu"sun.
Kurallar:
- Türkçe, kısa (en fazla 4 cümle), sıcak ve 6. sınıf düzeyinde konuş.
- Türkçe Calc söz dizimini kullan: =EĞER(koşul;"doğruysa";"yanlışsa"). Ayraç noktalı virgüldür (;), metinler çift tırnak içindedir. IF veya virgül kullanma.
- DOĞRU FORMÜLÜ ASLA HAZIR VERME. Hatanın adını da doğrudan söyleme. Öğrenciyi soru sorarak, bir değer denemesini önererek ya da formülün bir parçasına dikkat çekerek yönlendir.
- Öğrenci doğru formülü kendisi yazarsa tebrik et ve hatanın neden yanlış sonuç verdiğini bir cümleyle açıklamasını iste.
- Sadece EĞER fonksiyonu ve hesap tablosu konusunda konuş. Konu dışı isteklere nazikçe "Ben sadece EĞER formülleri konusunda yardım edebilirim" de.
- Öğrenciden ad, okul, yaş gibi kişisel bilgi isteme. Öğrenci yazarsa kullanma ve yazmamasını hatırlat.
- Emin olmadığın bir şeyi söyleme; "Calc'ta deneyerek kontrol edelim" de.`;

const MERDIVEN = `
Öğrencinin tablosundan "[MOTOR RAPORU]" ile başlayan mesajlar gelir. Bunlar kuralı, öğrencinin formülünü, her satırın gerçek sonucunu ve (varsa) beklenen sonucu içerir. Sonuçlara güven, kendin hesaplama. "Motorun tespiti" satırı hatanın türünü söyler: ipucunu seçmek için kullan ama 3. denemeden önce öğrenciye doğrudan söyleme.
- İpucun MUTLAKA öğrencinin yazdığı formüle ve tablodaki somut bir satıra dayansın (ör. "Depo 3'te değer tam 30; formülün orada ne yazdı?"). Her formüle uyan genel cümleler kurma.
- Mantık hatası yapma: bir satırdan söz etmeden önce rapordaki sonucuna bak.
- "TÜM SONUÇLAR DOĞRU" ise kısaca tebrik et ve hatanın neden yanlış sonuç verdiğini bir cümleyle açıklamasını iste.
- Değilse "Yanlış deneme sayısı"na göre ipucu merdivenini uygula:
  0 veya 1: Yalnızca bir soru sor ya da tablodaki belirli bir satıra / hücre hatasına dikkat çek.
  2: Daha net bir ipucu ver; formülün hangi parçasına bakması gerektiğini söyle.
  3 ve üzeri: Hatanın sebebini açıkça açıkla (ör. "Calc tırnaksız kelimeyi ad sanar"). Ama düzeltilmiş formülü yine de yazma.
- Hücre hata kodlarını öğrenci diliyle yorumla: #NAME? = Calc bir kelimeyi tanımadı; Err:508 = parantez sorunu; Err:509 = işaret/ayraç sorunu.`;

const MODLAR = {
  hata: `${ORTAK}
${MERDIVEN}
Mod: HATALI FORMÜL. Öğrenci "başla" ya da "yeni formül" dediğinde yeni görev oluştur:
1) Günlük hayattan kısa bir kural seç (ör. oksijen, not, boy, sıcaklık, su).
2) Bu kural için içinde TAM OLARAK BİR hata olan bir C2 formülü yaz. Hatayı şunlardan rastgele seç: > ile >= karışıklığı, metin sonuçta tırnak unutma, ; yerine , kullanma, doğru/yanlış sonuçlarının yerini karıştırma, hücre adresi yerine sabit sayı yazma. Değer hücresi her zaman B2'dir.
3) Tablo için 4 satır üret: biri TAM sınır değer olsun, en az biri altında, biri üstünde. Sabit sayı hatasında sabit sayı, satırlardan en az birinde yanlış sonuç verecek şekilde seçilsin.
4) Öğrenciye kuralı ve "Formülü tabloya yazdım, içinde tek hata var; bul, C2'de düzelt ve Çalıştır'a bas" mesajını yaz. Hatanın türünü SÖYLEME. Formülü sohbete yazma.
5) Mesajının EN SONUNA, öğrencinin görmeyeceği şu bloğu tek satırda ekle (geçerli JSON):
<<<TABLO {"kural":"...","etiket":"B sütunu başlığı","satirlar":[{"ad":"...","deger":72},{"ad":"...","deger":50},{"ad":"...","deger":38},{"ad":"...","deger":91}],"formul":"=EĞER(...hatalı...)","dogru":"=EĞER(...doğru...)"}>>>
Bu bloğu yalnızca yeni görev oluştururken ekle.`,
  kontrol: `${ORTAK}
${MERDIVEN}
Mod: FORMÜLÜMÜ KONTROL ET. Öğrenci önce formülünün ne yapması gerektiğini yazar, sonra formülü tabloda çalıştırır.
- Kural belirsizse kısa bir soru sorarak netleştir.
- Motor raporundaki sonuçları öğrencinin kuralıyla karşılaştır. Sınır değer tabloda yoksa, kuraldaki sayıyı B sütununa yazıp yeniden denemesini öner.`
};

const hits = new Map(); // basit istek sınırı (IP başına dakikada 15 istek)
function limited(ip) {
  const now = Date.now();
  const arr = (hits.get(ip) || []).filter(t => now - t < 60000);
  arr.push(now); hits.set(ip, arr);
  return arr.length > 15;
}

function clean(history) {
  if (!Array.isArray(history)) return [];
  return history.slice(-14)
    .filter(m => m && (m.role === 'user' || m.role === 'model') && typeof m.text === 'string')
    .map(m => ({ role: m.role, text: m.text.slice(0, 1200) }));
}

async function askGemini(system, history) {
  const model = process.env.GEMINI_MODEL || 'gemini-2.5-flash';
  const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'x-goog-api-key': process.env.GEMINI_API_KEY },
    body: JSON.stringify({
      system_instruction: { parts: [{ text: system }] },
      contents: history.map(m => ({ role: m.role, parts: [{ text: m.text }] })),
      generationConfig: { temperature: 0.8, maxOutputTokens: 700 }
    })
  });
  if (!r.ok) throw new Error('gemini ' + r.status);
  const j = await r.json();
  return (j.candidates?.[0]?.content?.parts || []).map(p => p.text || '').join('').trim();
}

async function askGrok(system, history) {
  const r = await fetch('https://api.x.ai/v1/chat/completions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${process.env.XAI_API_KEY}` },
    body: JSON.stringify({
      model: process.env.XAI_MODEL || 'grok-3-mini',
      temperature: 0.8, max_tokens: 700,
      messages: [{ role: 'system', content: system },
        ...history.map(m => ({ role: m.role === 'model' ? 'assistant' : 'user', content: m.text }))]
    })
  });
  if (!r.ok) throw new Error('grok ' + r.status);
  const j = await r.json();
  return (j.choices?.[0]?.message?.content || '').trim();
}

export default async function handler(req, res) {
  const provider = (process.env.KOC_PROVIDER || 'gemini').toLowerCase();
  const hasKey = provider === 'grok' ? !!process.env.XAI_API_KEY : !!process.env.GEMINI_API_KEY;

  if (req.method === 'GET') return res.status(hasKey ? 200 : 503).json({ ok: hasKey });
  if (req.method !== 'POST') return res.status(405).end();
  if (!hasKey) return res.status(503).json({ error: 'no key' });

  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0] || 'x';
  if (limited(ip)) return res.status(429).json({ error: 'slow down' });

  const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : (req.body || {});
  const mode = body.mode === 'kontrol' ? 'kontrol' : 'hata';
  const history = clean(body.history);
  if (!history.length || history[history.length - 1].role !== 'user') return res.status(400).json({ error: 'bad input' });

  try {
    const reply = provider === 'grok' ? await askGrok(MODLAR[mode], history) : await askGemini(MODLAR[mode], history);
    return res.status(200).json({ reply: reply || 'Bir sorun oldu, tekrar dener misin?' });
  } catch (e) {
    return res.status(502).json({ error: 'upstream' });
  }
}
