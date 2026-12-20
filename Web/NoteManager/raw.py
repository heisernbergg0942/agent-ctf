import socket,time
class C:
    def __init__(self):
        self.s=socket.create_connection(("34.87.191.188",9006),timeout=10)
        self.s.settimeout(5); self.buf=b''
        self.expect(b'> ')
    def expect(self,token,timeout=6):
        end=time.time()+timeout
        while token not in self.buf and time.time()<end:
            try:
                d=self.s.recv(8192)
                if not d: break
                self.buf+=d
            except socket.timeout: pass
        i=self.buf.find(token)
        if i<0: r=self.buf; self.buf=b''; return r
        r=self.buf[:i+len(token)]; self.buf=self.buf[i+len(token):]; return r
    def send(self,d): self.s.sendall(d)
    def add(self,i,sz,content):
        self.send(b'1\n'); self.expect(b'Index: '); self.send(f'{i}\n'.encode())
        self.expect(b'Size: '); self.send(f'{sz}\n'.encode()); self.expect(b'Content: ')
        self.send(content); return self.expect(b'> ')
    def edit(self,i,content):
        self.send(b'2\n'); self.expect(b'Index: '); self.send(f'{i}\n'.encode())
        self.expect(b'Content: '); self.send(content); return self.expect(b'> ')
    def show(self,i):
        self.send(b'3\n'); self.expect(b'Index: '); self.send(f'{i}\n'.encode())
        return self.expect(b'> ')
    def delete(self,i):
        self.send(b'4\n'); self.expect(b'Index: '); self.send(f'{i}\n'.encode())
        return self.expect(b'> ')
    def menu(self,n):
        self.send(f'{n}\n'.encode()); return self.expect(b'> ')
