import math, random
from OpenGL.GL import *

# CORES
CIANO        = (0,   255, 255)
AMARELO      = (255, 255, 0)
VERDE_NEON   = (0,   255, 0)
VERMELHO_NEON= (255, 0,   0)
BRANCO       = (255, 255, 255)
COR_ANIMAL   = (102, 102, 255)
COR_VEGETAL  = (102, 255, 102)

#  UI

def desenhar_caixa_ui(x, y, largura, altura, cor):
    glColor3f(cor[0]/255.0, cor[1]/255.0, cor[2]/255.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y);           glVertex2f(x + largura, y)
    glVertex2f(x + largura, y + altura); glVertex2f(x, y + altura)
    glEnd()

#  HELPERS - MITOCÔNDRIA

def _bezier(t, p0, p1, p2, p3):
    u = 1.0 - t
    return u*u*u*p0 + 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t*p3

def _draw_bezier(x0, y0, x1, y1, x2, y2, x3, y3, steps=40):
    glBegin(GL_LINE_STRIP)
    for i in range(steps + 1):
        t = i / steps
        glVertex2f(_bezier(t, x0, x1, x2, x3),
                   _bezier(t, y0, y1, y2, y3))
    glEnd()

def _draw_crista_direita(cy, lx, length, hg):
    rx = lx + length
    _draw_bezier(lx, cy+hg,  lx+length*0.4, cy+hg,  rx-hg*0.8, cy+hg*0.9,  rx, cy+hg*0.15)
    _draw_bezier(lx, cy-hg,  lx+length*0.4, cy-hg,  rx-hg*0.8, cy-hg*0.9,  rx, cy-hg*0.15)
    glBegin(GL_LINE_STRIP)
    for i in range(25):
        a = -math.pi/2.0 + math.pi*i/24.0
        glVertex2f(rx + hg*math.cos(a), cy + hg*math.sin(a))
    glEnd()

def _draw_crista_esquerda(cy, rx_val, length, hg):
    lx = rx_val - length
    _draw_bezier(rx_val, cy+hg,  rx_val-length*0.4, cy+hg,  lx+hg*0.8, cy+hg*0.9,  lx, cy+hg*0.15)
    _draw_bezier(rx_val, cy-hg,  rx_val-length*0.4, cy-hg,  lx+hg*0.8, cy-hg*0.9,  lx, cy-hg*0.15)
    glBegin(GL_LINE_STRIP)
    for i in range(25):
        a = math.pi/2.0 + math.pi*i/24.0
        glVertex2f(lx + hg*math.cos(a), cy + hg*math.sin(a))
    glEnd()

def _draw_elipse(rx, ry, segs=120):
    glBegin(GL_LINE_LOOP)
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        glVertex2f(math.cos(a)*rx, math.sin(a)*ry)
    glEnd()

def desenhar_mitocondria(tamanho, r, g, b):
    s = tamanho
    glColor3f(r, g, b)
    glPushMatrix()
    glRotatef(-35.0, 0.0, 0.0, 1.0)
    _draw_elipse(s * 0.46, s * 1.0)
    _draw_elipse(s * 0.32, s * 0.85)
    LEFT, RIGHT = -s * 0.30, s * 0.30
    LEN,  HG    =  s * 0.40, s * 0.055
    _draw_crista_direita(  s*0.52,  LEFT, LEN,        HG)
    _draw_crista_direita(  s*0.29,  LEFT, LEN,        HG)
    _draw_crista_direita(  s*0.06,  LEFT, LEN,        HG)
    _draw_crista_direita( -s*0.17,  LEFT, LEN,        HG)
    _draw_crista_direita( -s*0.40,  LEFT, LEN,        HG)
    _draw_crista_esquerda( s*0.64, RIGHT, LEN*0.75,   HG)
    _draw_crista_esquerda( s*0.41, RIGHT, LEN*0.85,   HG)
    _draw_crista_esquerda( s*0.18, RIGHT, LEN*0.82,   HG)
    _draw_crista_esquerda(-s*0.05, RIGHT, LEN*0.85,   HG)
    _draw_crista_esquerda(-s*0.28, RIGHT, LEN*0.82,   HG)
    _draw_crista_esquerda(-s*0.51, RIGHT, LEN*0.75,   HG)
    glPopMatrix()

#  HELPERS - RE RUGOSO

def _draw_capsula_horizontal(cx, cy, largura, altura, r, g, b, ribossomos=False):
    glColor3f(r, g, b)
    glBegin(GL_LINE_LOOP)
    glVertex2f(cx - largura/2, cy + altura/2)
    glVertex2f(cx + largura/2, cy + altura/2)
    for i in range(-90, 91, 10):
        a = math.radians(i)
        glVertex2f(cx + largura/2 + math.cos(a)*altura/2,
                   cy            + math.sin(a)*altura/2)
    glVertex2f(cx + largura/2, cy - altura/2)
    glVertex2f(cx - largura/2, cy - altura/2)
    for i in range(90, 271, 10):
        a = math.radians(i)
        glVertex2f(cx - largura/2 + math.cos(a)*altura/2,
                   cy            + math.sin(a)*altura/2)
    glEnd()

    if ribossomos:
        glColor3f(1.0, 1.0, 1.0)
        glPointSize(3.0)
        glBegin(GL_POINTS)
        passo = 15
        for xp in range(int(cx - largura/2), int(cx + largura/2), passo):
            glVertex2f(xp + random.uniform(-2, 2), cy + altura/2 + random.uniform(-1, 1))
            glVertex2f(xp + random.uniform(-2, 2), cy - altura/2 + random.uniform(-1, 1))
        glVertex2f(cx + largura/2 + altura/2, cy)
        glVertex2f(cx - largura/2 - altura/2, cy)
        glEnd()

#  DESENHO ORGANELAS

def desenhar_organela_vetor(tipo, x, y, tamanho, r, g, b,
                             angulo=0, selecionada=False, escala=1.0):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(escala, escala, 1.0)
    glRotatef(angulo, 0, 0, 1) 
    glColor3f(r, g, b)

    if tipo == "Mitocôndria":
        desenhar_mitocondria(tamanho, r, g, b)

    elif tipo == "Núcleo":
        for rad in [tamanho, tamanho*0.3]:
            glBegin(GL_LINE_LOOP)
            for i in range(361):
                a = math.radians(i)
                glVertex2f(math.cos(a)*rad, math.sin(a)*rad)
            glEnd()

    elif tipo == "RE Rugoso":
        largura_base     = tamanho * 2.5
        altura_cisterna  = tamanho * 0.4
        espacamento      = tamanho * 0.15
        for i in range(4):
            larg   = largura_base - i * tamanho * 0.3
            y_cam  = (i * (altura_cisterna + espacamento)) - tamanho * 0.8
            _draw_capsula_horizontal(0, y_cam, larg, altura_cisterna, r, g, b, ribossomos=True)

    elif tipo == "Vacúolo Central":
        glBegin(GL_LINE_LOOP)
        for i in range(361):
            ang = math.radians(i)
            rad = tamanho * (1.5 + 0.2*math.sin(math.radians(i*3)))
            glVertex2f(math.cos(ang)*rad, math.sin(ang)*rad*0.8)
        glEnd()

    elif tipo == "Centríolo":
        for rot in [0, 90]:
            glPushMatrix()
            glRotatef(rot, 0, 0, 1)
            glBegin(GL_LINE_LOOP)
            glVertex2f(-5,-15); glVertex2f(5,-15)
            glVertex2f( 5, 15); glVertex2f(-5, 15)
            glEnd()
            glPopMatrix()

    elif tipo == "Lisossomo":
        glBegin(GL_LINE_LOOP)
        for i in range(361):
            ang = math.radians(i)
            glVertex2f(math.cos(ang)*tamanho*0.5, math.sin(ang)*tamanho*0.5)
        glEnd()

    elif tipo == "Cloroplasto":
        glBegin(GL_LINE_LOOP)
        for i in range(361):
            ang = math.radians(i)
            glVertex2f(math.cos(ang)*tamanho, math.sin(ang)*tamanho*0.5)
        glEnd()

    elif tipo == "Complexo de Golgi":
        espacamento = tamanho * 0.2
        for i in range(4):
            glBegin(GL_LINE_STRIP)
            for ang_deg in range(-60, 61, 10):
                a = math.radians(ang_deg)
                xc = (math.cos(a) - 0.75)*tamanho + (i - 1.5)*espacamento
                yc =  math.sin(a)*tamanho*0.5
                glVertex2f(xc, yc)
            glEnd()

    glPopMatrix()

#  CÉLULAS

def desenhar_celula_animal(x, y, raio):
    glColor3f(COR_ANIMAL[0]/255, COR_ANIMAL[1]/255, COR_ANIMAL[2]/255)
    glBegin(GL_LINE_LOOP)
    for i in range(361):
        a = math.radians(i)
        glVertex2f(x + math.cos(a)*raio, y + math.sin(a)*raio)
    glEnd()

def desenhar_celula_vegetal(cx, cy, r, p):
    glColor3f(COR_VEGETAL[0]/255, COR_VEGETAL[1]/255, COR_VEGETAL[2]/255)
    glBegin(GL_LINE_LOOP)
    for i in range(6):
        ang = math.radians(i * 60)
        vx, vy = cx + math.cos(ang)*r, cy + math.sin(ang)*r
        glVertex2f(vx, vy)
        glVertex2f(cx + math.cos(ang)*(r+p), cy + math.sin(ang)*(r+p))
        glVertex2f(vx, vy)
    glEnd()