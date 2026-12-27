# Arxitektura

## Axın

```
prompt
  → story_parser     hekayəni janr/ton/səhnələrə bölür
  → model_router     hər səhnəyə ən uyğun modeli seçir (video | image)
  → consistency      CharacterBible stil + seed-i prompt-lara kilidləyir
  → scene_generator  şəkil/video + səs (TTS) yaradır
  → assembler        ffmpeg: birləşdir, sinxronla, audio/axıcılıq polish
  → publisher        SEO metadata + thumbnail; YouTube upload (təsdiqlə)
```

## Əsas komponentlər

- `core/state.py` — `VideoState` (node-lar arası ötürülən vəziyyət).
- `core/character_bible.py` — kanalın DNA-sı (moat).
- `core/providers/base.py` — LLM/Image/Video/TTS üçün dəyişdirilə bilən protokollar.
- `graph.py` — LangGraph `StateGraph` montajı.

## Qeydlər

- `publisher` heç vaxt istifadəçi təsdiqi olmadan yükləməməlidir (human-in-the-loop).
- `model_router` xərc nəzarətinin mərkəzidir: ucuz səhnə → ucuz model.
- Provayderlər abstraksiya arxasındadır — bir API-yə bağlı qalma.
