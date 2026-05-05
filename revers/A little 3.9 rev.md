### Название

A little 3.9 rev

### Описание

Опять какая-то угадайка, сколько же оно будет перебираться...

Формат флага: BobrCTF{l33tsp34k_t3xt}

### Выдать

[chall.pyc](chall.pyc)

### Автор
motgyl

### Решение

При запуске chall.pyc видим сразу проверку флага

```plain
=== Bobr Secure Flag Checker ===
Please enter the format flag BobrCTF{...}
```

Погуглив про pyc узнаем что это python compiled и что из него можно получить исходный код например при помощи сайта https://pylingual.io/view_chimera?identifier=312918cf14e488ee6fd19954118993fa05d53273e6d9d18f08b2efc301684bb3
Сохраняем полученный код как [pylingual_revers.py](pylingual_revers.py) и идем анализировать его
Проверка строится на двух функциях:

```python
def _mix(state, ch):
    return state * 131 + ord(ch) & 255
```

и

```python
def _step(state, ch, idx):
    return (ord(ch) ^ state) + idx * 17 & 255
```

Есть внутреннее состояние state, изначально равное 66
Для каждого символа флага:

1) Вычисляется _step(state, ch, i)
2) Результат сравнивается с заранее заданным значением из table
3) Если совпало — состояние обновляется через _mix

То есть происходит проверка `(ord(ch) ^ state) + i*17 = table[i] (mod 256)`
Её можно обратить как `ord(ch) = (table[i] - i*17) ^ state   (mod 256)`

Реализация декодера на питоне [solve_chall.py](solve_chall.py)

### Флаг

`BobrCTF{dyn4m1c_pyc_m@g!c}`
