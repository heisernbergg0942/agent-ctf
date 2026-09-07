FROM python:3.12-slim

WORKDIR /srv/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

ENV PORT=5000
EXPOSE 5000

# Single worker, multiple threads: challenge state is in-process memory, so
# it must not be sharded across multiple worker processes.
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:5000", "run:app"]
