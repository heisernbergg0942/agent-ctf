FROM python:3.12-slim

WORKDIR /srv/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

ENV PORT=5001
EXPOSE 5001

CMD ["gunicorn", "-w", "2", "--threads", "4", "-b", "0.0.0.0:5001", "run:app"]
