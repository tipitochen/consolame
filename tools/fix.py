import sys
f=sys.argv[1]; d=bytearray(open(f,'rb').read()); n=1<<17
while n<len(d): n*=2
d+=b'\xff'*(n-len(d)); d[0x1a4:0x1a8]=(len(d)-1).to_bytes(4,'big')
s=sum(int.from_bytes(d[i:i+2],'big') for i in range(0x200,len(d),2))&0xffff; d[0x18e:0x190]=s.to_bytes(2,'big'); open(f,'wb').write(d); print(f,len(d),'bytes suma %04X'%s)
