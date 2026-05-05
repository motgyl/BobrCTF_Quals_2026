### Название
Stegano II

### Описание
Сайт: https://otbor.bobrctf.ru

Каждый из флагов для стеганографии подходит только к одному заданию, если он не принимается, попробуйте сдать в другое задание

### Автор
motgyl

### Решение 1
Работаем также с картинкой, при просмотре bitplane'ов замечаем странные пиксели в верхнем левом углу на слоях red 0 green 0 blue 0
Такие следы оставляет lsb на картинках с однородным фоном
Для извлеченяи можно использовать утилиту StegSolve.jar или сайт я [тык](https://georgeom.net/StegOnline/extract)

### Решение 2
Если проверять инструментами, то zsteg сразу выдает флаг
```zsh
❯ zsteg logo.png
b1,g,lsb,xy         .. file: OpenPGP Public Key
b1,g,msb,xy         .. file: OpenPGP Public Key
b1,rgb,lsb,xy       .. text: "BobrCTF{y0u_mus7_l0v3_lsb_2_s0lv3_@ny_s73gan0}"
```
### Флаг

``