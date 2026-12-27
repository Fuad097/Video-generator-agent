# Qeydlər — gələcək işlər (backlog)

Bu fayl sonrakı addımları izləmək üçündür. Hazırda pipeline **açarsız placeholder
provayderlərlə** işləyir (PIL şəkil + səssiz TTS). Real model bağlantıları qəsdən
təxirə salınıb.

## 1. Real provayderlərə bağlanmaq (hələlik bağlı deyil) ⬅️ əsas növbəti iş
Placeholder-lər `core/providers/factory.py`-də seçilir. Real provayderləri
`core/providers/` altında əlavə et və factory-də aç:
- **LLM** (story_parser): OpenAI / Claude — `llm_openai.py` hazırdır, açar lazımdır.
- **Şəkil** (scene_generator, `tier` = standard): SDXL / Flux.
- **Video** (scene_generator, `model` = video): Runway / Kling / Veo.
- **TTS** (scene_generator): ElevenLabs — kanal başına `voice_id`.
- Hər biri `core/providers/base.py` protokollarını yerinə yetirməlidir.

## 2. YouTube yükləmə (publisher)
- YouTube Data API v3 OAuth axını.
- Yükləmə YALNIZ istifadəçi təsdiqindən sonra (human-in-the-loop).
- Thumbnail generasiyası.

## 3. Unit economics
- Hər səhnə üçün API xərc hesablayıcısı (model + tier əsasında).
- `model_router` seçimini xərc büdcəsinə bağla.

## 4. Faza 3 — SaaS: qalan işlər
Hazırdır: FastAPI backend, API-key auth, kredit sistemi, thread növbəsi, sadə veb UI.
Qalan:
- **Stripe** — `POST /billing/checkout` hazırda 501 qaytarır; Checkout + webhook ilə kredit əlavə et.
- **Celery/Redis** — `workers/queue.py`-də eyni `submit()` imzası ilə adapter (çoxlu server üçün).
- **Postgres** — `core/db.py` sxemi SQLite-dadır; production üçün köçür.
- **Next.js UI** — `web/index.html` hazırda tək səhifədir; tam SaaS paneli.
- **Kanal sahibliyi** — kanallar hələ `channels/<id>/bible.json` fayllarıdır və bütün
  istifadəçilər arasında paylaşılır. İctimai buraxılışdan əvvəl kanallar istifadəçiyə
  bağlanmalı və CharacterBible bazaya köçürülməlidir.
- **Rate limit** — API açarı başına sorğu limiti.

## 5. Faza 4 — data loop: qalan işlər
Hazırdır: qapalı beta (dəvət kodu), metrika qəbulu, retention-dan öyrənən video həddi.
Qalan:
- **YouTube Analytics API** — metrikaları əl ilə göndərmək əvəzinə avtomatik çək.
- Öyrənməni genişləndir: video uzunluğu, səhnə sayı, stil, thumbnail (CTR) üzrə.
- 3–5 beta kreatoru real dəvət et, ilk retention datasını topla.
