# Archaea 🧬 Ты — архея

**▶️ Смотреть / Watch:** [YouTube Shorts](https://www.youtube.com/shorts/jPMNsCFktRY) · [Instagram](https://www.instagram.com/p/DhRWqM0oZNF/)

**EN.** Source of a 1:53 vertical animated short (in Russian) about how an archaeon and a bacterium teamed up about 2 billion years ago, and why we may be just a twig on the archaeal branch. Everything is procedural: Blender scenes written in Python, titles in Remotion, voice, music and sound effects from ElevenLabs. Written and rendered by Claude Opus 5.6 in Claude Code: the first version came from one prompt, followed by a few rounds of fixes. The video files are not in this repo: watch via the links above.

---

Исходники вертикального мультика на 1:53 для Reels и Shorts: какой была Земля 3 млрд лет назад, кто испортил ей атмосферу кислородом, откуда взялись митохондрии и почему ветвей жизни, возможно, не три, а две.

Ролик целиком сделан кодом. Сцены Blender написаны на Python, титры — на Remotion, голос, музыка и звуки созданы в ElevenLabs. Первую версию Claude Opus 5.6 сделал в Claude Code по одному промпту, потом было несколько раундов правок. Самих видеофайлов в репозитории нет, ролик можно посмотреть по ссылкам выше.

## Две версии

**Мультяшная** (`film/`, `edit/src/`)

![Кадры мультяшной версии](docs/preview_v1.jpg)

**Более серьёзная** (`film2/`, `edit/src2/`)

![Кадры серьёзной версии](docs/preview_v2.jpg)

## Что где лежит

| Путь | Что внутри |
|---|---|
| `script.json` | текст диктора по сценам |
| `timeline.json` | точное время каждого слова, к нему привязаны анимация и субтитры |
| `film/`, `film2/` | сцены Blender: `lib.py` — материалы и персонажи, `shots1–3.py` — 23 сцены, `render.py` — рендер |
| `edit/src/`, `edit/src2/` | монтаж, титры и субтитры на Remotion |
| `tools/` | озвучка, музыка, эффекты, сведение звука, проверка кадров, сборка |
| `источники.md` | на каких статьях основан каждый тезис и насколько он твёрдый |

## Как собрать

Проверено только на Mac с Apple Silicon: Blender 5.3 Beta (Cycles, Metal), Node.js, Python 3.12. Команды запускаются из корня проекта.

```bash
# окружение
python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd edit && npm install)

# звук: нужен свой ключ ElevenLabs в файле text-to-speech-key.txt (он в .gitignore)
mkdir -p audio/sfx
node tools/voice.mjs b
.venv/bin/python tools/timeline.py b
node tools/music.mjs
node tools/sfx.mjs
.venv/bin/python tools/mix.py        # для серьёзной версии: tools/mix2.py

# кадры: 1080×1920, 30 к/с, три процесса Blender
film/render_all.sh 100 48 "$PWD/build/frames" 1 3
.venv/bin/python tools/check_frames.py
.venv/bin/python tools/find_glitches.py

# титры, монтаж и звук → готовый файл
tools/final.sh archaea.mp4
```

Для серьёзной версии: `film2/render_all.sh` с папкой `build2/frames`, затем `check_frames2.py`, `find_glitches2.py` и `final2.sh`.

**Что стоит знать:**

- Полный рендер серьёзной версии занял около 4 часов. Уже готовые кадры скрипт пропускает, его можно перезапускать.
- Время действий в сценах задано вручную под исходную озвучку. Новый дубль голоса будет звучать с другими паузами, и анимацию придётся подгонять.
- Бета Blender иногда падает на старте сцены, поэтому после рендера обязательно запускай `check_frames`.
- `film2/prep_human.py` нужен, только если хочется пересобрать фигуру человека. Готовый результат уже лежит в `film2/tex/human.npz`.

## Насколько это научно

Митохондрии произошли от бактерий — это консенсус. То, что эукариоты растут внутри архей, — ведущая версия, у которой есть критики. Роль кислорода в этом союзе — одна из гипотез. Подробности и ссылки — в [источники.md](источники.md).

## Чужие материалы

- Карта Земли: NASA Blue Marble Next Generation. Карта Луны: NASA SVS, данные LRO. Общественное достояние.
- Контуры материков: Natural Earth, общественное достояние.
- Фигура человека: [Human Base Meshes](https://www.blender.org/download/demo-files/) от Blender, CC0.
- Шрифты Unbounded и Rubik: SIL Open Font License, ставятся через npm.
- Озвучка, музыка и эффекты созданы в ElevenLabs и в репозиторий не включены.

## Лицензия

[MIT](LICENSE). На материалы из раздела «Чужие материалы» действуют их собственные условия.
