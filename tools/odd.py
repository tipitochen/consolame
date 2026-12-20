# busca accesos de 16/32 bits a desplazamientos impares sobre estructuras
import subprocess,re
d=subprocess.run(['m68k-linux-gnu-objdump','-d','build/game.o','build/main.o','build/md.o'],capture_output=True,text=True).stdout; n=0; fn=''
for l in d.split('\n'):
    if l.endswith('>:'): fn=l
    m=re.search(r'\t(\w+[wl]) (.*)',l)
    if m and not m[1].startswith(('lea','pea')) and re.search(r'%a[0-5]@\(-?\d*[13579]\)',m[2]): n+=1; print(fn,l)
print('accesos impares sospechosos:',n)
