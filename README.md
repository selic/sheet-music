# Ноты и плееры

Фортепианные пьесы с плеерами: запись в темпе и медленно, плюс интерактивный режим — свой темп, руки по отдельности, повторы.

Открыть: https://selic.github.io/sheet-music/

## Пьесы

| Пьеса | Автор | Плеер | Файлы |
|---|---|---|---|
| Этюд (до мажор, Allegretto) | А. Диабелли | [открыть](https://selic.github.io/sheet-music/diabelli-etude/) | [MIDI](diabelli-etude/etude.mid), [mp3 в темпе](diabelli-etude/tempo.mp3), [mp3 медленно](diabelli-etude/slow.mp3) |

## Как устроено

Каждая пьеса лежит в своей папке:

- `score.py` — ноты, набранные вручную по печатному изданию (высота, длительность, штрихи, динамика);
- `index.html` — плеер, работает без сборки и без сервера;
- `tempo.mp3`, `slow.mp3`, `etude.mid` — запись и MIDI, собранные из `score.py`.

Пересобрать звук:

```
pip install numpy tinysoundfont mido
python3 tools/render.py diabelli-etude /path/to/soundfont.sf2
```

Сканы изданий сюда не выкладываются — только собственный набор нот.
