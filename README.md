# Video Generator Agent

Hekayə əsaslı faceless YouTube kanalları üçün agentic video generasiya pipeline-ı.

İstifadəçi prompt-da sadəcə hekayəni danışır; agent qalanını görür:
**hekayəni anla → ən uyğun modeli seç → səhnələri yarat → personaj/stil ardıcıllığını qoru → birləşdir → səs və axıcılığı təkmilləşdir → YouTube-a hazırla**.

## Niş və fərqləndirici

- **Niş:** hekayə/nağıl kanalları (uşaq nağılları, horror/creepypasta, Reddit hekayələri).
- **Moat:**
  1. **Personaj/stil ardıcıllığı** — hər kanalın `CharacterBible`-i hər səhnəyə kilidlənir.
  2. **Tam avtomatik seriya** — bir dəfə "kanal DNA" qur, agent epizodları özü çıxarır.
  3. **Ağıllı model routing** — hər səhnə üçün optimal model (keyfiyyət + aşağı xərc).

## Arxitektura

```
prompt
  → story_parser     (hekayəni janr/ton/səhnələrə böl)
  → model_router     (hər səhnəyə ən uyğun modeli seç)
  → scene_generator  (şəkil/video + səs yarat)
  → consistency      (CharacterBible referanslarını tətbiq et)
  → assembler        (ffmpeg ilə birləşdir)
  → publisher        (YouTube metadata + upload, təsdiqlə)
```

LangGraph `StateGraph` üzərində qurulub; mərkəzi vəziyyət `core/state.py::VideoState`.

## Hansı dil və niyə — Python

Bu layihə **Python** ilə yazılıb. Səbəblər:

- **Agent ekosistemi Python-first-dir.** LangGraph/LangChain, agent orkestrasiyasının
  əsas alətləri, əvvəlcə Python üçün qurulub — nümunələr, pluginlər və icma dəstəyi burada ən güclüdür.
- **AI + media kitabxanaları ən zəngin Python-dadır.** Model SDK-ları (LLM, şəkil, video, TTS),
  `ffmpeg` bağlayıcıları, şəkil emalı (Pillow/OpenCV) və data alətləri hamısı birinci Python-da gəlir.
- **Solo builder üçün sürətli iterasiya.** Az kod, dinamik tiplər və `pydantic` ilə məlumat
  modelləri MVP-ni tez qurmağa imkan verir — Faza 0–2 üçün ideal.
- **SaaS qatı ayrıdır.** Backend (FastAPI) da Python-dadır; yalnız istifadəçi interfeysi
  (Faza 3, `web/`) TypeScript/Next.js olacaq. Beləcə bütün agent məntiqi tək dildə qalır.

## Quraşdırma

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # API açarlarını doldur
```

## İstifadə (Faza 0 — CLI)

```bash
python main.py --channel kids_tales --prompt "Balaca tülkü itmiş ulduzunu axtarır"
```

## Status

Bu repo **scaffold**-dır (Faza 0/1). Node-lar işlək struktura malikdir, amma model çağırışları
`TODO` ilə işarələnmiş stublardır — hər provayderi `core/providers/` altında doldur.

## Yol xəritəsi

| Faza | Status | Əsas iş | Gate |
|------|--------|---------|------|
| 0 | ✅ | CLI pipeline, 1 kanal DNA | 1 tam video əl ilə |
| 1 | ✅ | story_parser + şəkil + TTS + ffmpeg; CharacterBible v1 | prompt → video fayl |
| 2 | ✅ | model_router (səhnə analizi) + consistency (seed lock) + fade polish | ardıcıl personaj |
| 3 | ✅ | FastAPI SaaS: API-key auth, kredit sistemi, arxa plan növbəsi, veb UI | ilk ödənişli istifadəçi (Stripe gözləyir) |
| 4 | ✅ | qapalı beta (dəvət kodu), metrika qəbulu, retention-dan öyrənən routing | retention datası |

> Qeyd: real model provayderləri, Stripe və YouTube API hələ bağlı deyil — bax `NOTES.md`.

## SaaS serveri (Faza 3)

```bash
export BETA_CODES=BETA2027        # boş qalsa qeydiyyat hamıya açıqdır
uvicorn api.app:app --reload      # http://127.0.0.1:8000  -> veb UI
```

| Endpoint | Nə edir |
|----------|---------|
| `POST /users` | qeydiyyat (email + dəvət kodu) → API açarı + 20 pulsuz kredit |
| `GET /me` | email, kredit balansı |
| `POST /estimate` | render etmədən səhnələri və kredit xərcini göstərir |
| `POST /jobs` | video işini növbəyə qoyur |
| `GET /jobs`, `GET /jobs/{id}` | işlərin siyahısı və statusu |
| `GET /jobs/{id}/video` | hazır mp4 |
| `POST /jobs/{id}/metrics` | YouTube baxış/retention/CTR (Faza 4) |
| `GET /analytics/{channel}` | kanalın performans xülasəsi və öyrənilmiş hədd |

Bütün sorğular (qeydiyyatdan başqa) `X-API-Key` header-i tələb edir.

**Kredit qiymətləri (səhnə başına):** şəkil/standard 1 · şəkil/high 2 · video/standard 3 · video/high 5.
Kredit render-dən əvvəl atomik çıxılır, render uğursuz olarsa geri qaytarılır.

## Data loop (Faza 4)

Hər hazır video üçün YouTube metrikası (`avg_view_pct` = retention) göndərilir. Sistem kanalın
videolarını "video-ağır" və "şəkil-ağır" qruplara bölüb retention-u müqayisə edir:

- video-ağır qrup 5+ bənd yaxşıdırsa → daha çox səhnə video modelinə gedir (hədd 1)
- şəkil-ağır qrup yaxşıdırsa → ucuz şəklə üstünlük (hədd 3, xərc azalır)
- hər qrupda 2-dən az video varsa → dəyişiklik yoxdur (hədd 2)

`model_router` bu həddi hər yeni videoda avtomatik oxuyur.

## Testlər

```bash
pytest -q     # 18 test: node-lar, API, kredit, data loop
```

## Lisenziya

MIT — bax `LICENSE`.
