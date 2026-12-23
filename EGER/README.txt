YZ KOÇU – KURULUM (Vercel)

1) Bu klasörü bir GitHub deposuna yükle (index.html, api/koc.js, package.json).
2) vercel.com > Add New > Project > depoyu seç > Deploy.
3) Project > Settings > Environment Variables:
     KOC_PROVIDER   = gemini   (ya da grok)
     GEMINI_API_KEY = ...      (aistudio.google.com/apikey)
     XAI_API_KEY    = ...      (Grok kullanacaksan, console.x.ai)
   Kaydedip Deployments > Redeploy.
4) Siteyi aç, "YZ Koçu" sekmesinde durum "● YZ bağlı" olmalı.

Not: API anahtarını ASLA index.html içine yazma.
Not: GitHub Pages'te (api klasörü çalışmaz) koç otomatik olarak çevrimdışı moda geçer
     ve hazır formül bankasıyla çalışır.
