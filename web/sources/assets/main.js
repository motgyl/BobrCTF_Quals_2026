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
