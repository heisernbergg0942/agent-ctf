import socket,sys,time

class C:
    def __init__(self):
        self.s=socket.create_connection(("34.87.191.188",9006),timeout=10)
        self.s.settimeout(0.6)
        self.buf=b''
    def rd(self, timeout=0.6):
        self.s.settimeout(timeout)
        out=self.buf; self.buf=b''
        try:
            while True:
                d=self.s.recv(8192)
                if not d: break
                out+=d
                if d.endswith(b'> ') or b'> ' in d:
                    # keep anything after the last prompt? assume prompt at end
                    idx=d.rfind(b'> ')
                    if idx!=-1 and idx+2==len(d):
                        break
        except socket.timeout:
            pass
        return out.decode(errors='replace')
    def send(self, data, wait=True):
        self.s.sendall(data)
        return self.rd() if wait else None
    def menu(self, choice):
        return self.send(str(choice).encode()+b'\n')

if __name__=='__main__':
    c=C()
    print(c.rd(1.5))
