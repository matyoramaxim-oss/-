# Промо «Волновой разбор» (моушн-версия)

`out/wave-promo.mp4`: 1080×1920, 30 fps, 26,7 с, lo-fi 90 BPM. Описание и теги лежат в `description.txt`.

Видео и музыка считаются от одной сетки долей из `timeline.js`:
- `motion_music.py` пишет трек: колокольчик на каждый визуальный акцент, «вздох» на переходах. Заодно он пишет `audio_env.js` — спектр по кадрам и моменты бочки.
- `motion.html` анимирует каждый элемент на свою долю. Пульсация, кольца и эквалайзер берут данные из `audio_env.js`.

Сборка:
```
python3 motion_music.py out/music.wav audio_env.js
node render.js out/silent.mp4 motion.html
ffmpeg -i out/silent.mp4 -i out/music.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-2 -c:a aac -b:a 192k -shortest out/wave-promo.mp4
```
Прошлая статичная версия: `index.html`.
