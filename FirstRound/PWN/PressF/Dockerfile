FROM ubuntu:22.04
RUN apt-get update && apt-get install -y --no-install-recommends socat && \
    rm -rf /var/lib/apt/lists/* && useradd -m -s /bin/sh ctf
WORKDIR /home/ctf
COPY pressf ./pressf
RUN echo 'MPTC{this_is_a_local_test_flag}' > flag.txt && \
    chmod 755 pressf && chown ctf:ctf pressf && \
    chown root:root flag.txt && chmod 444 flag.txt && \
    chown root:root /home/ctf && chmod 555 /home/ctf
USER ctf
EXPOSE 1342
CMD ["socat", "-T", "60", "TCP-LISTEN:1342,reuseaddr,fork", "EXEC:./pressf,stderr"]
