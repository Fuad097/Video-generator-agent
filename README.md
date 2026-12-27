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

| Faza | Əsas iş | Gate |
|------|---------|------|
| 0 | CLI pipeline, 1 kanal DNA | 1 tam video əl ilə |
| 1 | story_parser + şəkil + TTS + ffmpeg; CharacterBible v1 | prompt → video fayl |
| 2 | model_router + consistency + polish | ardıcıl personaj |
| 3 | SaaS (web, auth, Stripe, queue, publish) | ilk ödənişli istifadəçi |
| 4 | beta kreatorlar, data loop | retention datası |

## Lisenziya

MIT — bax `LICENSE`.
