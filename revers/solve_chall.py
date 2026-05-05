table = [0,120,7,56,88,241,80,168,197,47,82,175,229,213,93,215,20,214,240,104,244,121,209,193,41,237]

state = 66
flag = ""

for i, t in enumerate(table):
    ch = ((t - i*17) & 255) ^ state
    flag += chr(ch)
    state = (state * 131 + ch) & 255

print(flag)