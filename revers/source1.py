st = """
if input("В какой школе мы учимся? ") == "2009":
    print("Молодец, верно!")
    if input("На каком языке написана эта программа? ") == "python":
        print("верно!")
        if input("Какой правильный флаг? ") == "BobrCTF{ev3ntu@lly_y0u_r3v_thi$_4lm0st_1nf1nit3_b4s364_1o0p}":
            print("Молодец, ты прошел отбор!")
        else:
            print("не верно(")
    else:
        print("не верно(")
else:
    print("не верно(")
"""
from base64 import b64decode, b64encode


for i in range(34):
    st = "exec(b64decode(" + str(b64encode(bytes(st, 'utf-8'))) +"))"
    
# print(st)
# with open("/Users/lebed/ctf/save/myctf/school_otbor/rev.py", "w") as f:
#     f.write("from base64 import b64decode\n" + st)
exec(st)
