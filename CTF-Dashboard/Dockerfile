FROM python:3.12-slim

# Solver dependencies (pwntools, pycryptodome, requests, Pillow, monocypher)
# so solvers can actually run inside the container.
RUN pip install --no-cache-dir \
        flask \
        pwntools \
        pycryptodome \
        requests \
        Pillow \
        numpy \
        sympy \
        urllib3
# Note: monocypher (used only by Crypto/popcnt-oracle) has no manylinux
# wheel — install it manually inside the container if that solver is needed.

WORKDIR /opt/ctf-dashboard
COPY app.py scanner.py tracker.py ./
COPY static ./static

ENV CTF_DASHBOARD_WORKSPACE=/workspace \
    PYTHONUNBUFFERED=1

EXPOSE 7331
CMD ["python3", "app.py", "--host", "0.0.0.0", "--port", "7331"]
