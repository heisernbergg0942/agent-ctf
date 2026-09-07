FROM python:3.12-slim

WORKDIR /srv/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

ENV PORT=5002
EXPOSE 5002

# Single worker: the realm's RSA keypair is generated once per process at
# startup and held in memory. Multiple worker processes would each mint a
# different keypair, so a token issued by one worker would fail
# verification against another's JWKS.
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:5002", "run:app"]
