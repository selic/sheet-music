# Ноты и плееры

Фортепианные пьесы с плеерами: запись в темпе и медленно, плюс интерактивный режим — свой темп, руки по отдельности, повторы.

Открыть: https://selic.github.io/sheet-music/

## Пьесы

| Пьеса | Автор | Плеер | Папка |
|---|---|---|---|
| Этюд (до мажор, Allegretto) | А. Диабелли | [открыть](https://selic.github.io/sheet-music/diabelli-etude/) | [diabelli-etude](diabelli-etude/) |
| Марш ре мажор, BWV Anh. 122 | И. С. Бах («Нотная тетрадь Анны Магдалены Бах») | [открыть](https://selic.github.io/sheet-music/bach-march-in-d/) | [bach-march-in-d](bach-march-in-d/) |
| Гимнопедия № 1 | Э. Сати | [открыть](https://selic.github.io/sheet-music/satie-gymnopedie-1/) | [satie-gymnopedie-1](satie-gymnopedie-1/) |

## Как устроено

Каждая пьеса лежит в своей папке:

- `score.py` — ноты, набранные вручную по печатному изданию (высота, длительность, штрихи, динамика);
- `index.html` — плеер, работает без сборки и без сервера;
- `tempo.mp3`, `slow.mp3`, `score.mid` — запись и MIDI, собранные из `score.py`.

Общий код — в `tools/`: `notation.py` (текстовая запись нот), `player_template.html` (шаблон плеера), `build.py` (сборка).

Пересобрать пьесу:

```
pip install numpy tinysoundfont mido
python3 tools/build.py satie-gymnopedie-1 --audio /path/to/soundfont.sf2
```

Без `--audio` пересобираются только страница и MIDI.

## Что сюда попадает

Только музыка в общественном достоянии, в собственном наборе. Сканы изданий и сочинения, охраняемые авторским правом, не выкладываются.

## Лицензия

Код и набор нот — MIT, см. [LICENSE](LICENSE).
