#!/usr/bin/env python3
"""A kinetic Christmas tree for macOS and Linux terminals. Python 3, no packages."""
import math
import os
import random
import select
import signal
import sys
import termios
import time
import tty

sin, cos, tau = math.sin, math.cos, math.tau
# ANSI 256 colors: needles, ribbon, lights, drifting snow
themes = [
    ((23,29,35,42,48,85,122), (179,220,229), (203,196,213,227), (60,67,110,153,195)),
    ((24,25,32,38,45,81,159), (141,177,225), (219,231,87,117), (61,103,147,189,231)),
    ((53,89,125,161,204,211,218), (208,215,230), (226,220,231,214), (95,138,181,224,230)),
    ((54,56,63,99,135,171,213), (43,86,159), (198,51,201,226), (60,104,141,183,225))
]
esc = '\033['
colors = [esc+'38;5;%dm'%i for i in range(256)]
rng = random.Random(1225)
flakes = [(rng.random(),rng.random(),rng.random(),rng.random()*tau) for _ in range(3000)]
utf = 'utf' in (sys.stdout.encoding or '').lower()
spark = '✦' if utf else '*'
star = '★' if utf else '*'
bead = '●' if utf else 'o'
grain = '·' if utf else '.'

def scene(w,h,t,palette,snow,burst):
    rows = [[None]*w for _ in range(h)]
    def plot(x,y,char,col,z=0):
        x,y=round(x),round(y)
        if 0<=x<w and 0<=y<h and (not rows[y][x] or rows[y][x][0]<=z):
            rows[y][x]=(z,char,col)

    green,gold,lights,ice = themes[palette]
    cx=w//2
    base=h-5
    height=min(h-9,w*.61)
    top=base-height
    radius=height*.93
    # A wind field bends three layers of snow at different speeds.
    if snow:
        for x,y,d,a in flakes[:min(3000,int(w*h*.048))]:
            X=(x*w+t*(.6+d)+2*sin(a+t*.75)+sin(t*.4+y*8))%w
            Y=(y*h+t*(.7+2.9*d))%(h-2)
            plot(X,Y,('.'+grain+'+*')[int(d**3*3.99)],ice[int(d*4)],-2 if d<.94 else 6)
    for x in range(w):
        y=base+2+round(.65*sin(x*.14+t*.35)+.35*cos(x*.29-t*.3))
        plot(x,y,'~' if x%3 else grain,ice[1],-1)
        if sin(x*57+t*1.5)>.87: plot(x,y-1,grain,ice[3],-1)
    # A pair of expanding starbursts, with gravity.
    age=(t%9) if burst is None or t-burst>2.5 else t-burs
    t
    for side in (-1,1):
        a=age-.33*(side+1)
        if 0<=a<1.8:
            for i in range(18):
                angle=tau*i/18
                for k in range(3):
                    r=(1-math.exp(-2*a))*min(h*.27,w*.11)*(1-.085*k)
                    plot(cx+side*w*.34+2*r*cos(angle),top+height*.23+r*sin(angle)+a*a*1.7,
                         '+' if k==0 and a<1 else grain,lights[i%4] if k==0 and a<1.3 else ice[0],-1)
    for y in range(base,base+3):
        for x in (-1,0,1): plot(cx+x,y,'|', (94,179,130)[x+1])
    # Project helices on a cone. Nearer points win each character cell.
    for j in range(9):
        n=int(height*5)
        for i in range(n):
            u=((i+.5)/n)**.73
            angle=tau*(j/9+1.65*u)+t*.85+.28*sin(9*u-t*1.6)
            d=sin(angle)
            r=radius*u*(.92+.065*cos(8*tau*u-t*2))
            x=cx+r*cos(angle)
            y=top+height*u+.085*r*d-.075*r
            b=int((d+1)*2.5+1.8*(.5+.5*sin(28*u-t*3+j)))
            plot(x,y,('.'+grain+':+*x#')[b],green[b],d+1)
    # A counter-rotating ribbon carries blinking bulbs.
    n=int(height*22)
    for i in range(n):
        u=((i+t*4)%n/n)**.68
        a=tau*4.25*u-t*1.18
        d=sin(a)
        r=radius*u
        x=cx+r*cos(a)
        y=top+height*u+.09*r*d-.075*r
        if i%14==0:
            plot(x,y,spark if sin(i+t*5)>.77 else bead,lights[(i//14)%4],4 if d>0 else -.5)
        else:
            plot(x,y,grain if d<.45 else '+',gold[round(d+1)],3 if d>0 else -.6)
    # A shooting star traces a wide orbit.
    for i in range(14):
        a=t*1.65-i*.05
        plot(cx+radius*.93*cos(a),top+height*(.49+.34*sin(.8*a))+.07*radius*sin(a),
             spark if not i else grain, (231 if i==0 else gold[2-i//5]),5 if sin(a)>0 else -.7)
    for dx,dy,ch in [(-2,0,'-'),(2,0,'-'),(0,-1,'|'),(0,1,'|'),(0,0,star)]:
        plot(cx+dx,top-1+dy,ch,231 if not dx and not dy else gold[1+round(sin(4*t))],9)
    footer='SPACE colors   S snow   F fireworks   Q quit'
    if w<len(footer)+2: footer='SPACE  S  F  Q'
    for i,c in enumerate(footer): plot((w-len(footer))//2+i,h-1,c,ice[2],10)
    out=[esc+'H']
    for row in rows:
        last=None
        for cell in row:
            if not cell: out.append(' '); continue
            _,ch,col=cell
            if last!=col: out.append(colors[col]); last=col
            out.append(ch)
        out.append('\r\n')
    return ''.join(out[:-1])

def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        sys.exit('Run python3 xmas.py in an interactive terminal.')
    fd=sys.stdin.fileno()
    saved=termios.tcgetattr(fd)
    def stop(*_): raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGHUP,stop)
    start=time.monotonic()
    palette=0
    snow=True
    burst=None
    try:
        tty.setcbreak(fd)
        print(esc+'?1049h'+esc+'?25l'+esc+'0m'+esc+'48;5;16m'+esc+'2J',end='',flush=True)
        size=None
        while True:
            now=time.monotonic()
            t=now-start
            w,h=os.get_terminal_size()
            if size!=(w,h):
                size=(w,h)
                print(esc+'2J',end='')
            frame=scene(w-1,h,t,palette,snow,burst) if w>=24 and h>=14 else esc+'HResize or Q'
            print(frame,end='',flush=True)
            if select.select([fd],[],[],max(0,1/24-(time.monotonic()-now)))[0]:
                key=os.read(fd,1).lower()
                if key in (b'q',b'\x1b',b'\x04',b''): break
                if key==b' ': palette=(palette+1)%len(themes)
                if key==b's': snow=not snow
                if key==b'f': burst=t
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd,termios.TCSADRAIN,saved)
        print(esc+'0m'+esc+'?25h'+esc+'?1049l',end='',flush=True)

if __name__=='__main__': main()
