import base64

d = open("rev.py","rb").read()

while True:
    try:
        d = base64.b64decode(d.split(b"b'")[1].split(b"'")[0])
    except:
        print("Error: BobrCTF not found")

    if b"BobrCTF" in d:
        print(d.decode())
        break