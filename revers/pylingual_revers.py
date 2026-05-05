# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: 'source.py'
# Bytecode version: 3.9.0beta5 (3425)
# Source timestamp: 2026-04-21 20:33:20 UTC (1776803600)

def _mix(state, ch):
    return state * 131 + ord(ch) & 255
def _step(state, ch, idx):
    return (ord(ch) ^ state) + idx * 17 & 255
def check_flag(user_input: str) -> bool:
    if len(user_input)!= 26:
        return False
    else:
        table = [0, 120, 7, 56, 88, 241, 80, 168, 197, 47, 82, 175, 229, 213, 93, 215, 20, 214, 240, 104, 244, 121, 209, 193, 41, 237]
        state = 66
        for i in range(len(user_input)):
            ch = user_input[i]
            if _step(state, ch, i)!= table[i]:
                return False
            else:
                state = _mix(state, ch)
        return True
def main():
    print('=== Bobr Secure Flag Checker ===')
    print('Please enter the format flag BobrCTF{...}')
    s = input('flag: ')
    if check_flag(s):
        print('Congradulations, you finally did it <3')
    else:
        print('Nope :\'(')
if __name__ == '__main__':
    main()