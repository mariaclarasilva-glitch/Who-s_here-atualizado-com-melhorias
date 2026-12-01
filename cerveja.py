"""
cerveja.py - Minigame da cerveja do faroleiro (pygame)

Tudo e desenhado por codigo (nao precisa de imagens).
A musica (som_cervejaria.mp3) e tocada pelo audio.py durante o minigame.
Controles: ESPACO (ou clique do mouse) | ESC desiste.

Como usar no jogo:

    from cerveja import executar_cerveja

    resultado = executar_cerveja(tela, relogio)
    if resultado is None:
        pass  # desistiu: nao gasta a tentativa
    else:
        resultado["garrafas"]   # 1, 2 ou 3 cervejas ganhas
        resultado["qualidade"]  # "fraca", "boa" ou "excelente"
        resultado["nota"]       # 0 a 100

Para testar sozinho:  python cerveja.py
"""
import sys
import math
import random
import pygame

import audio

LARG, ALT = 320, 180  # resolucao interna (pixel art), escala sozinha p/ a tela

FUNDO = (22, 26, 42)
PAREDE = (44, 48, 72)
MADEIRA = (120, 78, 44)
MADEIRA_ESC = (80, 50, 28)
CERVEJA = (236, 168, 40)
ESPUMA = (250, 240, 200)
VIDRO = (150, 200, 190)
FOGO1 = (240, 100, 30)
FOGO2 = (250, 200, 60)
BRANCO = (240, 240, 240)
VERDE = (90, 200, 110)
VERMELHO = (220, 70, 70)
CINZA = (90, 94, 110)
OURO = (250, 210, 80)


# ---------------------------------------------------------------- base
class _Contexto:
    def __init__(self, tela, relogio):
        if not pygame.font.get_init():
            pygame.font.init()
        self.tela = tela
        self.relogio = relogio or pygame.time.Clock()
        self.surf = pygame.Surface((LARG, ALT))
        self.fonte = pygame.font.Font(None, 16)
        self.fonte_g = pygame.font.Font(None, 24)
        self.tremor = 0.0

    def tick(self):
        dt = min(self.relogio.tick(60) / 1000.0, 0.05)
        self.tremor = max(0.0, self.tremor - dt)
        return dt

    def eventos(self):
        """Retorna (apertou_espaco, desistiu)."""
        espaco = False
        desistiu = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    desistiu = True
                elif e.key == pygame.K_SPACE:
                    espaco = True
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                espaco = True
        return espaco, desistiu

    def segurando(self):
        return bool(pygame.key.get_pressed()[pygame.K_SPACE] or pygame.mouse.get_pressed()[0])

    def texto(self, msg, x, y, cor=BRANCO, grande=False):
        f = self.fonte_g if grande else self.fonte
        img = f.render(msg, False, cor)
        sombra = f.render(msg, False, (0, 0, 0))
        r = img.get_rect(center=(x, y))
        self.surf.blit(sombra, r.move(1, 1))
        self.surf.blit(img, r)

    def mostrar(self):
        w, h = self.tela.get_size()
        esc = min(w / LARG, h / ALT)
        tam = (int(LARG * esc), int(ALT * esc))
        img = pygame.transform.scale(self.surf, tam)
        ox = (w - tam[0]) // 2
        oy = (h - tam[1]) // 2
        if self.tremor > 0:
            ox += random.randint(-6, 6)
            oy += random.randint(-6, 6)
        self.tela.fill((0, 0, 0))
        self.tela.blit(img, (ox, oy))
        pygame.display.flip()


def _fundo(ctx):
    s = ctx.surf
    s.fill(FUNDO)
    pygame.draw.rect(s, PAREDE, (0, 0, LARG, 140))
    for y in range(0, 140, 14):
        for x in range((y // 14 % 2) * 12 - 12, LARG, 24):
            pygame.draw.rect(s, (52, 56, 82), (x, y, 22, 12), 1)
    # janela com lua e mar
    pygame.draw.rect(s, (12, 18, 40), (252, 14, 50, 44))
    pygame.draw.rect(s, (20, 70, 90), (252, 40, 50, 18))
    pygame.draw.circle(s, (240, 240, 210), (270, 26), 4)
    pygame.draw.rect(s, MADEIRA_ESC, (252, 14, 50, 44), 2)
    pygame.draw.line(s, MADEIRA_ESC, (277, 14), (277, 58), 2)
    # chao
    pygame.draw.rect(s, MADEIRA, (0, 140, LARG, 40))
    for x in range(0, LARG, 32):
        pygame.draw.line(s, MADEIRA_ESC, (x, 140), (x, 180))
    pygame.draw.line(s, MADEIRA_ESC, (0, 140), (LARG, 140), 2)


def _intro(ctx, titulo, linhas):
    t = 0.0
    while True:
        dt = ctx.tick()
        t += dt
        espaco, sair = ctx.eventos()
        if sair:
            return False
        if espaco and t > 0.25:
            return True
        _fundo(ctx)
        pygame.draw.rect(ctx.surf, (20, 22, 36), (12, 30, 296, 112))
        pygame.draw.rect(ctx.surf, OURO, (12, 30, 296, 112), 2)
        ctx.texto(titulo, LARG // 2, 46, OURO, True)
        for i, linha in enumerate(linhas):
            ctx.texto(linha, LARG // 2, 72 + i * 16)
        if int(t * 2) % 2 == 0:
            ctx.texto("ESPAÇO para começar  |  ESC sai", LARG // 2, 130, VERDE)
        ctx.mostrar()


def _flash(ctx, desenhar, msg, cor, seg=1.1):
    t = 0.0
    while t < seg:
        t += ctx.tick()
        ctx.eventos()
        desenhar()
        ctx.texto(msg, LARG // 2, 90, cor, True)
        ctx.mostrar()


def _garrafa(surf, x, y, nivel):
    x = int(x)
    pygame.draw.rect(surf, VIDRO, (x - 5, y - 18, 10, 18))
    pygame.draw.rect(surf, VIDRO, (x - 2, y - 26, 4, 9))
    if nivel > 0:
        h = int(16 * nivel)
        pygame.draw.rect(surf, CERVEJA, (x - 4, y - 1 - h, 8, h))
        if nivel >= 0.8:
            pygame.draw.rect(surf, ESPUMA, (x - 4, y - 1 - h, 8, 2))
    pygame.draw.rect(surf, BRANCO, (x - 5, y - 18, 10, 18), 1)
    pygame.draw.rect(surf, OURO, (x - 3, y - 28, 6, 3))


# ---------------------------------------------------------------- etapa 1
def _etapa_moer(ctx):
    if not _intro(ctx, "1. MOER O MALTE", [
        "Gire a manivela bem rápido!",
        "Aperte ESPAÇO (ou clique) várias vezes",
        "e encha a barra antes do tempo acabar.",
    ]):
        return None

    TEMPO = 7.0
    s = {"prog": 0.0, "tempo": TEMPO, "ang": 0.0, "graos": [], "pisca": 0.0}

    def desenhar():
        _fundo(ctx)
        sf = ctx.surf
        ctx.texto("MOENDO O MALTE!", LARG // 2, 14, OURO, True)
        pygame.draw.rect(sf, CINZA, (50, 26, 180, 10))
        pygame.draw.rect(sf, VERDE, (50, 26, int(180 * min(s["prog"], 100) / 100), 10))
        pygame.draw.rect(sf, BRANCO, (50, 26, 180, 10), 1)
        ctx.texto(f"{max(s['tempo'], 0):.0f}s", LARG // 2, 46)
        # moinho
        pygame.draw.polygon(sf, MADEIRA, [(135, 70), (185, 70), (172, 102), (148, 102)])
        pygame.draw.rect(sf, CERVEJA, (142, 72, 36, 6))
        pygame.draw.rect(sf, MADEIRA_ESC, (146, 102, 28, 22))
        pygame.draw.rect(sf, CINZA, (156, 124, 8, 8))
        # manivela
        cx, cy = 204, 112
        pygame.draw.line(sf, CINZA, (174, 112), (cx, cy), 3)
        pygame.draw.circle(sf, CINZA, (cx, cy), 14, 2)
        hx = cx + math.cos(s["ang"]) * 14
        hy = cy + math.sin(s["ang"]) * 14
        pygame.draw.line(sf, MADEIRA_ESC, (cx, cy), (hx, hy), 2)
        pygame.draw.circle(sf, OURO, (int(hx), int(hy)), 3)
        # graos caindo
        for g in s["graos"]:
            pygame.draw.rect(sf, OURO, (int(g[0]), int(g[1]), 2, 2))
        # saco enchendo
        pygame.draw.rect(sf, (150, 120, 80), (140, 138, 40, 34))
        alt = int(30 * min(s["prog"], 100) / 100)
        pygame.draw.rect(sf, (230, 190, 100), (142, 170 - alt, 36, alt))
        pygame.draw.rect(sf, MADEIRA_ESC, (140, 138, 40, 34), 2)
        if int(s["pisca"] * 4) % 2 == 0:
            ctx.texto("ESPAÇO!", 70, 160, OURO, True)

    while True:
        dt = ctx.tick()
        espaco, sair = ctx.eventos()
        if sair:
            return None
        s["tempo"] -= dt
        s["pisca"] += dt
        if espaco:
            s["prog"] += 6.0
            s["ang"] += 1.1
            for _ in range(4):
                s["graos"].append([random.uniform(157, 163), 132,
                                   random.uniform(-12, 12), random.uniform(0, 20)])
        s["prog"] = max(0.0, s["prog"] - 14 * dt)
        for g in s["graos"]:
            g[3] += 300 * dt
            g[0] += g[2] * dt
            g[1] += g[3] * dt
        s["graos"] = [g for g in s["graos"] if g[1] < 140]

        desenhar()
        ctx.mostrar()

        if s["prog"] >= 100:
            nota = 60 + 40 * max(s["tempo"], 0) / TEMPO
            _flash(ctx, desenhar, "MOÍDO!", OURO)
            return nota
        if s["tempo"] <= 0:
            _flash(ctx, desenhar, "Devagar demais...", VERMELHO)
            return s["prog"] * 0.6


# ---------------------------------------------------------------- etapa 2
def _etapa_ferver(ctx):
    if not _intro(ctx, "2. FERVER A CERVEJA", [
        "SEGURE o ESPAÇO para esquentar,",
        "SOLTE para esfriar.",
        "Mantenha o marcador na faixa verde!",
    ]):
        return None

    DUR = 10.0
    s = {"temp": 15.0, "t": 0.0, "dentro": 0.0, "agora": False, "bolhas": []}

    def centro():
        return 55 + 18 * math.sin(s["t"] * 0.8) + 8 * math.sin(s["t"] * 2.1)

    def desenhar():
        _fundo(ctx)
        sf = ctx.surf
        ctx.texto("FERVENDO A CERVEJA!", LARG // 2, 14, OURO, True)
        # caldeirao
        pygame.draw.ellipse(sf, (50, 50, 62), (120, 76, 100, 50))
        pygame.draw.ellipse(sf, CERVEJA, (126, 78, 88, 14))
        pygame.draw.ellipse(sf, CINZA, (126, 78, 88, 14), 2)
        # fogo
        for i in range(5):
            x = 132 + i * 16
            h = 10 + 0.15 * s["temp"] + 5 * math.sin(s["t"] * 12 + i * 2)
            pygame.draw.polygon(sf, FOGO1, [(x - 7, 140), (x + 7, 140), (x, 140 - h)])
            pygame.draw.polygon(sf, FOGO2, [(x - 3, 140), (x + 3, 140), (x, 140 - h * 0.6)])
        # bolhas
        cor_b = VERMELHO if s["temp"] > 92 else ESPUMA
        for b in s["bolhas"]:
            pygame.draw.circle(sf, cor_b, (int(b[0]), int(b[1])), 2, 1)
        # termometro
        pygame.draw.rect(sf, CINZA, (40, 40, 16, 100))
        c = centro()
        topo = int(140 - (c + 11))
        pygame.draw.rect(sf, VERDE, (40, topo, 16, 22))
        pygame.draw.rect(sf, BRANCO, (40, 40, 16, 100), 1)
        y = int(140 - s["temp"])
        pygame.draw.line(sf, VERMELHO, (38, y), (58, y), 2)
        pygame.draw.polygon(sf, OURO, [(58, y), (68, y - 4), (68, y + 4)])
        ctx.texto("TEMP", 48, 32)
        # avisos
        if s["agora"]:
            ctx.texto("NO PONTO!", 160, 50, VERDE, True)
        elif s["temp"] > 92:
            ctx.texto("QUENTE DEMAIS!", 160, 50, VERMELHO, True)
        # tempo restante
        frac = max(0.0, 1 - s["t"] / DUR)
        pygame.draw.rect(sf, CINZA, (50, 152, 220, 6))
        pygame.draw.rect(sf, OURO, (50, 152, int(220 * frac), 6))
        ctx.texto("SEGURE ESPAÇO = esquenta | solte = esfria", LARG // 2, 168)

    while True:
        dt = ctx.tick()
        _, sair = ctx.eventos()
        if sair:
            return None
        s["t"] += dt
        s["temp"] += (45 if ctx.segurando() else -30) * dt
        s["temp"] = max(0.0, min(100.0, s["temp"]))
        s["agora"] = abs(s["temp"] - centro()) <= 11
        if s["agora"]:
            s["dentro"] += dt

        if random.random() < (s["temp"] / 100) * 18 * dt:
            s["bolhas"].append([random.uniform(132, 208), 84, -random.uniform(15, 35)])
        for b in s["bolhas"]:
            b[1] += b[2] * dt
        s["bolhas"] = [b for b in s["bolhas"] if b[1] > 58]

        desenhar()
        ctx.mostrar()

        if s["t"] >= DUR:
            nota = 100 * s["dentro"] / DUR
            if nota >= 70:
                _flash(ctx, desenhar, "PONTO PERFEITO!", OURO)
            elif nota >= 40:
                _flash(ctx, desenhar, "Ficou boa!", VERDE)
            else:
                _flash(ctx, desenhar, "Meio sem graça...", VERMELHO)
            return nota


# ---------------------------------------------------------------- etapa 3
def _etapa_engarrafar(ctx):
    if not _intro(ctx, "3. ENCHER AS GARRAFAS", [
        "As garrafas passam na esteira.",
        "Aperte ESPAÇO quando a garrafa",
        "estiver bem embaixo da torneira!",
    ]):
        return None

    TOTAL = 5
    TORNEIRA = 160
    s = {"garrafas": [], "criadas": 0, "jato": 0.0, "faixa": 0.0,
         "msg": "", "msg_t": 0.0, "msg_cor": BRANCO}

    def nova():
        i = s["criadas"]
        s["garrafas"].append({"x": -12.0, "v": 85 + 24 * i,
                              "estado": "andando", "nota": 0, "nivel": 0.0})
        s["criadas"] += 1

    def desenhar():
        _fundo(ctx)
        sf = ctx.surf
        ctx.texto("ENCHENDO AS GARRAFAS!", LARG // 2, 14, OURO, True)
        n_ok = sum(1 for g in s["garrafas"] if g["estado"] != "andando")
        ctx.texto(f"Garrafas: {n_ok}/{TOTAL}", 60, 34)
        # barril + torneira
        pygame.draw.rect(sf, MADEIRA, (140, 40, 40, 50))
        pygame.draw.rect(sf, MADEIRA_ESC, (140, 40, 40, 50), 2)
        pygame.draw.line(sf, MADEIRA_ESC, (140, 54), (180, 54), 2)
        pygame.draw.line(sf, MADEIRA_ESC, (140, 76), (180, 76), 2)
        pygame.draw.rect(sf, CINZA, (156, 90, 8, 6))
        pygame.draw.rect(sf, CINZA, (158, 96, 4, 5))
        if s["jato"] > 0:
            pygame.draw.rect(sf, CERVEJA, (159, 101, 2, 29))
        # esteira
        pygame.draw.rect(sf, (60, 62, 76), (0, 130, LARG, 8))
        for x in range(-8, LARG + 8, 8):
            xx = x + int(s["faixa"])
            pygame.draw.line(sf, (90, 94, 110), (xx, 130), (xx, 137))
        # garrafas
        for g in s["garrafas"]:
            if g["estado"] != "andando" and g["nivel"] < 0.2:
                pygame.draw.ellipse(sf, CERVEJA, (int(g["x"]) - 9, 130, 18, 5))
            _garrafa(sf, g["x"], 130, g["nivel"])
        if s["msg_t"] > 0:
            ctx.texto(s["msg"], 80, 70, s["msg_cor"], True)
        ctx.texto("ESPAÇO: encher quando estiver embaixo!", LARG // 2, 168)

    nova()
    while True:
        dt = ctx.tick()
        espaco, sair = ctx.eventos()
        if sair:
            return None
        s["faixa"] = (s["faixa"] + 40 * dt) % 8
        s["jato"] = max(0.0, s["jato"] - dt)
        s["msg_t"] -= dt

        ativa = next((g for g in s["garrafas"] if g["estado"] == "andando"), None)
        if espaco:
            s["jato"] = 0.15
            if ativa and ativa["x"] > TORNEIRA - 45:
                d = abs(ativa["x"] - TORNEIRA)
                if d <= 6:
                    nota, msg, cor, nivel = 100, "PERFEITO!", OURO, 1.0
                    ctx.tremor = 0.2
                elif d <= 14:
                    nota, msg, cor, nivel = 65, "BOM!", VERDE, 0.8
                elif d <= 28:
                    nota, msg, cor, nivel = 30, "QUASE...", BRANCO, 0.5
                else:
                    nota, msg, cor, nivel = 0, "DERRAMOU!", VERMELHO, 0.15
                ativa.update(estado="cheia", nota=nota, nivel=nivel)
                s["msg"], s["msg_cor"], s["msg_t"] = msg, cor, 0.7

        for g in s["garrafas"]:
            g["x"] += g["v"] * dt
        if ativa and ativa["estado"] == "andando" and ativa["x"] > TORNEIRA + 40:
            ativa["estado"] = "perdeu"
            s["msg"], s["msg_cor"], s["msg_t"] = "PASSOU!", VERMELHO, 0.7

        if not any(g["estado"] == "andando" for g in s["garrafas"]) and s["criadas"] < TOTAL:
            nova()

        desenhar()
        ctx.mostrar()

        if s["criadas"] == TOTAL and all(
                g["estado"] != "andando" and g["x"] > 340 for g in s["garrafas"]):
            return sum(g["nota"] for g in s["garrafas"]) / TOTAL


# ---------------------------------------------------------------- final
def _tela_final(ctx, nota):
    if nota >= 80:
        qual, n, cor = "excelente", 3, OURO
        frases = ["Essa ficou digna de um capitão!",
                  "Até os fantasmas vão querer um gole!"]
    elif nota >= 50:
        qual, n, cor = "boa", 2, VERDE
        frases = ["Nada mal para um faroleiro.",
                  "Dá pra servir sem vergonha."]
    else:
        qual, n, cor = "fraca", 1, VERMELHO
        frases = ["Hmm... tem gosto de maré baixa.",
                  "Da próxima eu acerto, prometo."]
    frase = random.choice(frases)

    t = 0.0
    while True:
        dt = ctx.tick()
        t += dt
        espaco, _ = ctx.eventos()
        if espaco and t > 0.6:
            return {"garrafas": n, "qualidade": qual, "nota": int(nota)}
        _fundo(ctx)
        sf = ctx.surf
        pygame.draw.rect(sf, (20, 22, 36), (12, 24, 296, 124))
        pygame.draw.rect(sf, OURO, (12, 24, 296, 124), 2)
        ctx.texto("CERVEJA PRONTA!", LARG // 2, 40, OURO, True)
        ctx.texto(f"Qualidade: {qual.upper()}", LARG // 2, 60, cor)
        for i in range(n):
            x = LARG // 2 + (i - (n - 1) / 2) * 30
            salto = abs(math.sin(t * 4 + i)) * 5
            _garrafa(sf, x, 105 - salto, 1.0)
        ctx.texto(f"Nota: {int(nota)}/100", LARG // 2, 116)
        ctx.texto(f'Faroleiro: "{frase}"', LARG // 2, 132)
        if int(t * 2) % 2 == 0:
            ctx.texto("ESPAÇO para continuar", LARG // 2, 160, VERDE)
        ctx.mostrar()


# ---------------------------------------------------------------- principal
def _rodar_cerveja(tela, relogio=None):
    ctx = _Contexto(tela, relogio)
    notas = []
    for etapa in (_etapa_moer, _etapa_ferver, _etapa_engarrafar):
        nota = etapa(ctx)
        if nota is None:
            return None
        notas.append(nota)
    return _tela_final(ctx, sum(notas) / len(notas))


def executar_cerveja(tela, relogio=None):
    """
    Roda o minigame. Retorna um dict com o resultado, ou None se desistiu.
    A musica da cervejaria toca do comeco ao fim e para ao sair
    (terminando, desistindo com ESC ou fechando a janela).
    """
    audio.iniciar_musica_cervejaria()
    try:
        return _rodar_cerveja(tela, relogio)
    finally:
        audio.parar_musica_cervejaria()


if __name__ == "__main__":
    pygame.init()
    janela = pygame.display.set_mode((960, 540))
    pygame.display.set_caption("Minigame da cerveja")
    print(executar_cerveja(janela))
    pygame.quit()