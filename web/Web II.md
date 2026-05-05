### Название
Web II

### Описание
Сайт: https://otbor.bobrctf.ru

Каждый из флагов для веба подходит только к одному заданию, если он не принимается, попробуйте сдать в другое задание

### Автор
striwer

### Решение 1
На главной странице есть заблокированная кнопка а также текст "Не все ограничения одинаково настоящие."
Изменив код страницы можно разблокировать кнопку и получить флаг нажав ее
```html
<button id="operator-button" class="button button--locked" disabled="">
            GET FLAG
          </button>
```
Удаляем параметры class и disabled, чем превращаем ее в обычную кнопку
```html
<button id="operator-button">
            GET FLAG
          </button>
```

### Решение 2
у нас есть main.js в котором из чаркодов выводятся символы, который вызывается при нажатии кнопки
```javascript
const operatorButton = document.getElementById('operator-button');
const flagOutput = document.getElementById('flag-output');

if (operatorButton && flagOutput) {
  const encodedFlag = [
    '42', '6f', '62', '72', '43', '54', '46', '7b', '64', '33', '76', 
    '74', '6f', '30', '6c', '24', '5f', '68', '33', '72', '6f', '5f',
    '2d', '5f', '66', '31', '67', '68', '37', '5f', '77', '31', '74',
    '68', '5f', '74', '68', '33', '5f', '62', '75', '37', '74', '30', '6e', '7d',
  ];

  operatorButton.addEventListener('click', () => {
    const flag = encodedFlag.map((char) => String.fromCharCode(parseInt(char, 16))).join('');

    flagOutput.textContent = `ACCESS GRANTED :: ${flag}`;
    flagOutput.classList.add('is-visible');
  });
}
```
можно переписать его на python или запустить в консоли браузера и получить флаг
```javascript
const encodedFlag = [
    '42', '6f', '62', '72', '43', '54', '46', '7b', '64', '33', '76', 
    '74', '6f', '30', '6c', '24', '5f', '68', '33', '72', '6f', '5f',
    '2d', '5f', '66', '31', '67', '68', '37', '5f', '77', '31', '74',
    '68', '5f', '74', '68', '33', '5f', '62', '75', '37', '74', '30', '6e', '7d',
];

const flag = encodedFlag.map((char) => String.fromCharCode(parseInt(char, 16))).join('');

console.log(`ACCESS GRANTED :: ${flag}`);
```

### Флаг

`BobrCTF{d3vto0l$_h3ro_-_f1gh7_w1th_th3_bu7t0n}`