import socket,time
class C:
    def __init__(self):
        self.s=socket.create_connection(("34.87.191.188",9006),timeout=10)
        self.s.settimeout(5)
        self.buf=b''
        self.expect(b'> ')
    def rd(self):
        # read all currently available bytes
        self.s.settimeout(0.35)
        out=b''
        try:
            while True:
                d=self.s.recv(8192)
                if not d: break
                out+=d
        except: pass
        return out
    def expect(self, token, timeout=5):
        self.s.settimeout(0.35)
        end=time.time()+timeout
        while token not in self.buf:
            if time.time()>end: break
            try:
                d=self.s.recv(8192)
                if not d: break
                self.buf+=d
            except socket.timeout:
                pass
        idx=self.buf.find(token)
        if idx==-1:
            ret=self.buf; self.buf=b''; return ret.decode(errors='replace')
        ret=self.buf[:idx+len(token)]; self.buf=self.buf[idx+len(token):]
        return ret.decode(errors='replace')
    def send(self,d):
        self.s.sendall(d)
    def add(self,i,sz,content):
        self.send(b'1\n'); a=self.expect(b'Index: ')
        self.send(f'{i}\n'.encode()); b=self.expect(b'Size: ')
        self.send(f'{sz}\n'.encode()); c=self.expect(b'Content: ')
        self.send(content); d=self.expect(b'> ')
        return a+b+c+d
    def edit(self,i,sz,content):
        self.send(b'2\n'); a=self.expect(b'Index: ')
        self.send(f'{i}\n'.encode()); b=self.expect(b'Size: ')
        self.send(f'{sz}\n'.encode()); c=self.expect(b'Content: ')
        self.send(content); d=self.expect(b'> ')
        return a+b+c+d
    def show(self,i):
        self.send(b'3\n'); a=self.expect(b'Index: ')
        self.send(f'{i}\n'.encode()); b=self.expect(b'> ')
        return a+b
    def delete(self,i):
        self.send(b'4\n'); a=self.expect(b'Index: ')
        self.send(f'{i}\n'.encode()); b=self.expect(b'> ')
        return a+b
    def menu(self,n):
        self.send(f'{n}\n'.encode()); return self.expect(b'> ')
