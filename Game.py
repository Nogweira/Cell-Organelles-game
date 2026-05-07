import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import Modelos
import math, time, random

# --- CONFIGURAÇÕES ---
LARGURA, ALTURA = 1024, 850
MENU, JOGANDO, FIM_DE_JOGO = 0, 1, 2
estado_atual = MENU
indice_pergunta = 0
mensagem_feedback = ""; tempo_feedback = 0; pontuacao = 0
acertos_na_pergunta = {"animal": False, "vegetal": False}
organelas_reveladas = []
angulo_global = 0
inventario_embaralhado = []

perguntas = [
    {"pergunta": "Controla a célula e guarda o DNA", "resposta": "Núcleo", "local": "ambas"},
    {"pergunta": "Gera energia (ATP) para a célula", "resposta": "Mitocôndria", "local": "ambas"},
    {"pergunta": "Transporte e síntese de proteínas", "resposta": "RE Rugoso", "local": "ambas"},
    {"pergunta": "Faz a fotossíntese", "resposta": "Cloroplasto", "local": "vegetal"},
    {"pergunta": "Grande bolsa de água", "resposta": "Vacúolo Central", "local": "vegetal"},
    {"pergunta": "Responsável pela digestão intracelular", "resposta": "Lisossomo", "local": "animal"},
    {"pergunta": "Auxilia na divisão celular", "resposta": "Centríolo", "local": "animal"},
    {"pergunta": "Modifica e envia proteínas em vesículas", "resposta": "Complexo de Golgi", "local": "ambas"}
]

posicoes_design = {
    "Núcleo": {"animal": (320, 350), "vegetal": (750, 350)},
    "RE Rugoso": {"animal": (320, 350), "vegetal": (750, 350)},
    "Mitocôndria": {"animal": (250, 280), "vegetal": (660, 250)},
    "Cloroplasto": {"vegetal": (820, 430)},
    "Vacúolo Central": {"vegetal": (750, 350)},
    "Lisossomo": {"animal": (400, 420)},
    "Centríolo": {"animal": (240, 400)},
    "Complexo de Golgi": {"animal": (390, 280), "vegetal": (660, 440)}
}

def inicializar_janela():
    pygame.init()
    pygame.display.set_mode((LARGURA, ALTURA), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Organelas em OpenGL - BioAtari HD")
    glMatrixMode(GL_PROJECTION); glLoadIdentity(); glOrtho(0, LARGURA, ALTURA, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glLineWidth(2.0); glClearColor(0.0, 0.0, 0.0, 1.0)

def desenhar_texto(texto, x, y, cor=Modelos.BRANCO, tamanho=18):
    fonte = pygame.font.SysFont("monospace", tamanho, bold=True)
    superficie = fonte.render(texto, True, cor)
    larg_t, alt_t = superficie.get_size()
    dados = pygame.image.tostring(superficie, "RGBA", True)
    glPushAttrib(GL_CURRENT_BIT); glColor3f(cor[0]/255.0, cor[1]/255.0, cor[2]/255.0)
    glRasterPos2d(x - larg_t//2, y + alt_t); glDrawPixels(larg_t, alt_t, GL_RGBA, GL_UNSIGNED_BYTE, dados); glPopAttrib()

def resetar_jogo():
    global indice_pergunta, mensagem_feedback, pontuacao, acertos_na_pergunta, organelas_reveladas, estado_atual, inventario_embaralhado
    indice_pergunta, pontuacao = 0, 0
    mensagem_feedback = "Construa as células!"
    acertos_na_pergunta = {"animal": False, "vegetal": False}
    organelas_reveladas, estado_atual = [], JOGANDO
    
    orgs = [
        {"nome": "Núcleo", "cor": (1, 0, 1)}, {"nome": "Mitocôndria", "cor": (1, 0.5, 0)},
        {"nome": "RE Rugoso", "cor": (0.5, 0.5, 1)}, {"nome": "Cloroplasto", "cor": (0, 1, 0)},
        {"nome": "Vacúolo Central", "cor": (0, 0.5, 1)}, {"nome": "Lisossomo", "cor": (1, 1, 0)},
        {"nome": "Centríolo", "cor": (1, 1, 1)}, {"nome": "Complexo de Golgi", "cor": (0.8, 0.4, 1)}
    ]
    random.shuffle(orgs)
    inventario_embaralhado = []
    for i, o in enumerate(orgs):
        o["x"] = 212 + (i % 4) * 200
        o["y"] = 620 + (i // 4) * 110 
        inventario_embaralhado.append(o)

def main():
    global indice_pergunta, mensagem_feedback, acertos_na_pergunta, pontuacao, estado_atual, angulo_global, tempo_feedback
    inicializar_janela()
    selecionada = None

    while True:
        mx, my = pygame.mouse.get_pos()
        angulo_global = (angulo_global + 2) % 360
        if mensagem_feedback != "" and time.time() > tempo_feedback: mensagem_feedback = ""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        for ev in pygame.event.get():
            if ev.type == QUIT: pygame.quit(); return
            if ev.type == MOUSEBUTTONDOWN:
                if estado_atual == MENU: resetar_jogo()
                elif estado_atual == JOGANDO:
                    for org in inventario_embaralhado:
                        if math.sqrt((mx - org["x"])**2 + (my - org["y"])**2) < 45: selecionada = org; break

            if ev.type == MOUSEBUTTONUP and selecionada:
                d_animal = math.sqrt((mx - 320)**2 + (my - 350)**2) < 160
                d_vegetal = (600 < mx < 900 and 200 < my < 500)
                alvo = perguntas[indice_pergunta]

                if selecionada["nome"] == alvo["resposta"]:
                    ok = False
                    if d_animal and alvo["local"] in ["animal", "ambas"] and not acertos_na_pergunta["animal"]:
                        acertos_na_pergunta["animal"] = True; ok = True
                    elif d_vegetal and alvo["local"] in ["vegetal", "ambas"] and not acertos_na_pergunta["vegetal"]:
                        acertos_na_pergunta["vegetal"] = True; ok = True
                    
                    if ok:
                        lado = "animal" if d_animal else "vegetal"
                        pos = posicoes_design[selecionada["nome"]][lado]
                        organelas_reveladas.append({"tipo": selecionada["nome"], "x": pos[0], "y": pos[1], "cor": selecionada["cor"]})
                        pontuacao += 10; mensagem_feedback = "Boa!"; tempo_feedback = time.time() + 2
                        if (alvo["local"] == "ambas" and acertos_na_pergunta["animal"] and acertos_na_pergunta["vegetal"]) or (alvo["local"] != "ambas"):
                            if indice_pergunta < len(perguntas) - 1:
                                indice_pergunta += 1; acertos_na_pergunta = {"animal": False, "vegetal": False}
                            else: estado_atual = FIM_DE_JOGO
                    elif d_animal or d_vegetal: 
                        pontuacao -= 2; mensagem_feedback = "Local errado! -2"; tempo_feedback = time.time() + 2
                else:
                    if d_animal or d_vegetal: pontuacao -= 2; mensagem_feedback = "Incorreto! -2"; tempo_feedback = time.time() + 2
                selecionada = None

        if estado_atual == MENU:
            desenhar_texto("BIOLOGIA ATARI HD", 512, 250, Modelos.CIANO, 32)
            Modelos.desenhar_caixa_ui(412, 350, 200, 80, Modelos.VERDE_NEON)
            desenhar_texto("INICIAR", 512, 380, Modelos.VERDE_NEON, 24)
        
        elif estado_atual == JOGANDO:
            Modelos.desenhar_caixa_ui(50, 20, 924, 100, Modelos.CIANO)
            desenhar_texto(perguntas[indice_pergunta]["pergunta"], 512, 40, Modelos.CIANO, 24)
            desenhar_texto(mensagem_feedback, 512, 80, Modelos.AMARELO, 18)
            desenhar_texto(f"PONTOS: {pontuacao}", 880, 55, Modelos.BRANCO, 18)

            Modelos.desenhar_celula_animal(320, 350, 160)
            Modelos.desenhar_celula_vegetal(750, 350, 150, 25)

            for r in organelas_reveladas: Modelos.desenhar_organela_vetor(r["tipo"], r["x"], r["y"], 30, *r["cor"], angulo_global)

            Modelos.desenhar_caixa_ui(50, 530, 924, 280, Modelos.BRANCO)
            desenhar_texto("INVENTÁRIO", 512, 545, Modelos.BRANCO, 14)
            for o in inventario_embaralhado:
                cx, cy = (mx, my) if selecionada == o else (o["x"], o["y"])
                Modelos.desenhar_organela_vetor(o["nome"], cx, cy, 30, *o["cor"], angulo_global, selecionada==o)
                if selecionada != o: desenhar_texto(o["nome"], o["x"], o["y"] + 40, Modelos.BRANCO, 14)

        elif estado_atual == FIM_DE_JOGO:
            desenhar_texto("PARABÉNS!", 512, 300, Modelos.VERDE_NEON, 40)
            desenhar_texto(f"PONTUAÇÃO FINAL: {pontuacao}", 512, 360, Modelos.BRANCO, 24)
            desenhar_texto("Clique para reiniciar", 512, 420, Modelos.AMARELO, 18)
            if pygame.mouse.get_pressed()[0]: resetar_jogo()

        pygame.display.flip(); pygame.time.wait(15)

if __name__ == "__main__": main()