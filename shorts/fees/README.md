# Шортс: комиссии бирж (BingX, Binance, OKX, Bybit)

Готовое видео: `out/fees-short.mp4` (1080×1920, 30 fps, 30 с, с музыкой, −14 LUFS).
Превью: `out/thumbnail.png`. Название, описание, теги, закреп: `description.txt`.

Музыка оригинальная, фонк/трэп, синтезирована `../phonk.py` с нуля (без сэмплов), так что Content ID не сработает. Старый спокойный вариант: `music.py`.

Пересобрать (нужны Playwright, ffmpeg, numpy):
```
node render.js && python3 music.py out/music.wav && \
ffmpeg -y -i out/fees-short.mp4 -i out/music.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k -shortest out/final.mp4
```
Ставки и кэшбэк задаются в `data.js`, превью — в `thumb.html`.

## Расчёт
- Фьючерсы: $1 000 × плечо 10 = $10 000, 3 сделки/день, 30 дней, вход+выход по рынку → $1 800 000 оборота/мес.
- Спот: $50 000 оборота/мес, тейкер.

| Биржа | Фьючерсы тейкер | За месяц | Спот тейкер | За месяц |
|---|---|---|---|---|
| Bybit | 0,055% | $990 | 0,10% | $50 |
| Binance | 0,05% | $900 | 0,10% | $50 |
| OKX | 0,05% | $900 | 0,10% | $50 |
| Binance + BNB | 0,045% | $810 | 0,075% | $37,5 |
| BingX | 0,05% | $900 | 0,10% | $50 |
| **BingX + реф. кэшбэк 50%** | 0,025% | **$450** | 0,05% | **$25** |

Без реф. кэшбэка BingX не самый дешёвый: на фьючерсах наравне с Binance/OKX, на споте дороже Binance с BNB. Утверждение «дешевле всех» верно только с кэшбэком 50% — в ролике это указано.

## Источники (проверить перед публикацией)
- Binance Futures fee structure: https://www.binance.com/support/faq/360033544231
- OKX fee tiers (notice, авг. 2026): https://www.okx.com/help/important-notice-consolidation-token-pairs
- Bybit Trading Fee Structure: https://www.bybit.com/en/help-center/article/Trading-Fee-Structure
- BingX (сводка, официальной страницы в выдаче не было — сверить на bingx.com): https://feeedge.com/exchanges/bingx

## Описание и теги
См. `description.txt`.
