# Фильм «Такафуль: пальмы сирот Медины»

Короткий фильм (2:59) об ассоциации «Такафуль» (جمعية تكافل الخيرية لرعاية الأيتام بالمدينة المنورة)
и её вакфе «Нахиль аль-ятама». Плюс 4 коротких ролика и обложка.

## Состояние (16.12.2026)
Сдано пользователю: `takaful-film.mp4`, `out/short1..4-*.mp4`, `out/takaful-cover.jpg`.
Отзыва на последнюю версию пока нет.

Сделано: начало с цифрой 160 000, субтитры по словам (активное слово золотом), глобус и карта
Медина → Хайбар, главы «1/4 Быт … 4/4 Жильё», строка источника у каждой цифры, тихие звуки
(без нашида), 4 коротких ролика, обложка.

Ждёт материалов от пользователя:
- настоящие съёмки фермы и пальм (вставить вместо части рисованных сцен);
- оригинальный логотип «Такафуль» (сейчас знак двух пальцев вырезан со скриншота, `assets/takaful_hand.png`);
- согласие «Такафуль» на использование названия и логотипа.

## Файлы
- `voice/lines.txt` — текст озвучки, одна строка = одна сцена (19 строк, ударения U+0301).
- `voice/t1..t19.wav` — готовая озвучка по строкам (голос «Ravkhan - Ваша садака», speed 1.0).
- `voice/words.json` — тайминг слов (из `tools/words.py`), из него `make_subs.py` делает `subs.js`.
- `scene.html` — все сцены (19 + концовка с логотипом и WhatsApp), `sources` — строки источников.
- `make_subs.py` — разбивка субтитров и замены «словами → цифрами» (таблица SUBS).
- `sfx/*.mp3` + `sfx/place.py` — звуки и их моменты (таблица EV).
- `make_shorts.py` — какие сцены идут в короткие ролики (таблица SHORTS).
- `cover.html` — обложка.

## Как пересобрать (из папки projects/sadaqa-reels)
```bash
python3 tools/words.py takaful            # только если менялась озвучка
python3 takaful/make_subs.py              # субтитры
node tools/render.js takaful --design     # длины сцен
LEAD=0.25 TAIL=0.4 python3 tools/retime.py takaful   # подгонка под голос (итог должен быть ≤ 180 с)
node tools/render.js takaful takaful/video.mp4        # видео без звука, ~10 мин
python3 tools/mix.py takaful && python3 takaful/sfx/place.py   # голос + звуки → voice/final.wav
cd takaful && ffmpeg -y -i video.mp4 -i voice/final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart takaful-film.mp4
python3 make_shorts.py takaful-film.mp4   # короткие ролики → out/
```
Кадры для проверки: `node tools/render.js takaful /tmp/x --stills 10,60,150`.

## Как править
- **Поменять фразу:** исправить строку в `voice/lines.txt`, переозвучить только её
  (с previous_text/next_text соседних строк), сохранить как `voice/tN.wav`, затем всё по списку выше.
- **Новая сцена:** добавить объект в `V.scenes` в `scene.html`, строку в `lines.txt`, элемент в `sources`
  и пустой элемент в `cues`; номера сцен после неё сдвигаются (cam/Q/twinkle, SFX, SHORTS, главы).
- **Короткий ролик:** добавить строку в SHORTS в `make_shorts.py` (номера сцен с 0).
