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

## 4. Faza 3 — SaaS
- FastAPI backend (`api/`), auth, Stripe billing.
- Celery/Redis növbə (`workers/`) — video generasiya uzun çəkir.
- Next.js web UI (`web/`).

## 5. Faza 4 — data loop
- Baxış / retention datasını topla.
- Hansı stil/uzunluq/modelin daha yaxşı işlədiyini öyrən → seçimə qaytar.
