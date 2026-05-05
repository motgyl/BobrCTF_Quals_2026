FROM python:3.12-slim

WORKDIR /app

COPY server.py words.txt flag.txt ./

EXPOSE 1337

CMD ["python3", "server.py"]
