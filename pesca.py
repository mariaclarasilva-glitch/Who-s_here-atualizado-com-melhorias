"""
pesca.py - Minigame de pesca do faroleiro (pygame)

Como funciona:
  1. O peixe demora um pouco para morder.
  2. Quando morde, SEGURE o ESPAÇO (ou o botão do mouse) para a zona verde
     subir e SOLTE para ela descer. Mantenha o peixe dentro da zona
     até a barra de progresso encher.
  3. Peixes mais raros se mexem mais rápido e a zona é menor.

A musica (som_pescaria.mp3) e tocada pelo audio.py durante o minigame.

Como usar no jogo:

    from pesca import executar_pesca, carregar_imagens_peixes

    resultado = executar_pesca(tela, relogio, imagens_dos_itens)
    # None                 -> desistiu (ESC)
    # {"peixe": None}      -> o peixe escapou
    # {"peixe": "Robalo"}  -> pescou!

As imagens (sardinha.png, tainha.png, bacalhau.png, robalo.png) sao
procuradas, nesta ordem, na pasta do jogo, em "imagens" e em Downloads.
Se alguma nao for achada, o jogo usa um desenho reserva (nao quebra).

Para testar sozinho:  python pesca.py
"""
import os
import math
import random
import pygame

import audio
from cerveja import (
    _Contexto, LARG, ALT,
    BRANCO, OURO, VERDE, VERMELHO, CINZA, MADEIRA, MADEIRA_ESC,
)

NOMES_PEIXES = ["Sardinha", "Tainha", "Bacalhau", "Robalo"]

# VIDA RECUPERADA AO COMER CADA PEIXE
VIDA_PEIXES = {
    "Sardinha": 5,
    "Tainha": 15,
    "Bacalhau": 15,
    "Robalo": 20,
}

# chance: quanto maior, mais comum | zona: tamanho da zona verde
# vel: velocidade do peixe | troca: tempo (s) entre mudancas de direcao
PEIXES = {
    "Sardinha": {"chance": 40, "zona": 44, "vel": 45, "troca": (0.9, 1.6),
                 "cor": (190, 210, 225), "artigo": "uma"},
    "Tainha":   {"chance": 25, "zona": 38, "vel": 65, "troca": (0.7, 1.3),
                 "cor": (160, 175, 185), "artigo": "uma"},
    "Bacalhau": {"chance": 20, "zona": 36, "vel": 70, "troca": (0.6, 1.2),
                 "cor": (190, 160, 110), "artigo": "um"},
    "Robalo":   {"chance": 15, "zona": 30, "vel": 95, "troca": (0.5, 1.0),
                 "cor": (120, 150, 170), "artigo": "um"},
}

_PASTA_JOGO = os.path.dirname(os.path.abspath(__file__))
PASTAS_BUSCA = [
    _PASTA_JOGO,
    os.path.join(_PASTA_JOGO, "imagens"),
    r"C:\Users\maria\Downloads",
]


# ---------------------------------------------------------------- imagens
def _achar_arquivo(nome):
    arquivo = nome.lower() + ".png"
    for pasta in PASTAS_BUSCA:
        caminho = os.path.join(pasta, arquivo)
        if os.path.isfile(caminho):
            return caminho
    return None


def _imagem_reserva(nome, tam=(96, 96)):
    surf = pygame.Surface(tam, pygame.SRCALPHA)
    cor = PEIXES[nome]["cor"]
    w, h = tam
    pygame.draw.ellipse(surf, cor, (int(w * 0.1), int(h * 0.3), int(w * 0.65), int(h * 0.4)))
    pygame.draw.polygon(surf, cor, [(int(w * 0.7), int(h * 0.5)),
                                    (int(w * 0.95), int(h * 0.3)),
                                    (int(w * 0.95), int(h * 0.7))])
    pygame.draw.circle(surf, (20, 20, 30), (int(w * 0.25), int(h * 0.45)), max(2, int(w * 0.03)))
    return surf


def _ajustar(img, caixa):
    """Reduz/aumenta a imagem para caber na caixa, mantendo a proporcao."""
    iw, ih = img.get_size()
    esc = min(caixa[0] / iw, caixa[1] / ih)
    return pygame.transform.smoothscale(
        img, (max(1, int(iw * esc)), max(1, int(ih * esc))))


def carregar_imagens_peixes(itens_existentes=None):
    """
    Retorna {"Sardinha": Surface, ...}.
    Se 'itens_existentes' (recursos["itens"]) for passado, as imagens dos peixes
    sao ajustadas para caber no mesmo tamanho dos outros itens do inventario.
    """
    ref = None
    if itens_existentes:
        for img in itens_existentes.values():
            ref = img.get_size()
            break

    imagens = {}
    for nome in NOMES_PEIXES:
        caminho = _achar_arquivo(nome)
        if caminho:
            img = pygame.image.load(caminho).convert_alpha()
        else:
            print(f"[pesca] imagem de {nome} nao encontrada; usando desenho reserva")
            img = _imagem_reserva(nome)
        if ref and ref[0] > 0 and ref[1] > 0:
            img = _ajustar(img, ref)
        imagens[nome] = img
    return imagens


# ---------------------------------------------------------------- cena
def _cena(ctx, t, boia_dy=0, agita=0.0):
    s = ctx.surf
    s.fill((14, 18, 38))
    for i in range(22):
        s.set_at(((i * 53) % LARG, (i * 29) % 62), (190, 195, 220))
    pygame.draw.circle(s, (240, 240, 210), (270, 22), 9)
    pygame.draw.circle(s, (14, 18, 38), (274, 19), 8)

    # mar
    pygame.draw.rect(s, (18, 52, 88), (0, 70, LARG, ALT - 70))
    for fila in range(7):
        y = 78 + fila * 15
        for x in range(-30, LARG + 30, 30):
            xx = x + (fila % 2) * 15 + int(6 * math.sin(t * 1.4 + fila))
            pygame.draw.line(s, (44, 104, 146), (xx, y), (xx + 10, y), 2)

    # pier
    for x in (6, 34, 60):
        pygame.draw.rect(s, MADEIRA_ESC, (x, 66, 6, 60))
    pygame.draw.rect(s, MADEIRA, (0, 58, 72, 10))
    pygame.draw.rect(s, MADEIRA_ESC, (0, 58, 72, 10), 1)

    # faroleiro
    pygame.draw.rect(s, (60, 70, 110), (20, 36, 12, 22))
    pygame.draw.circle(s, (214, 172, 140), (26, 30), 6)
    pygame.draw.rect(s, (230, 190, 60), (19, 22, 14, 4))

    # vara, linha e boia
    ponta = (70, 22)
    pygame.draw.line(s, MADEIRA_ESC, (30, 44), ponta, 2)
    bx = 112 + int(agita * math.sin(t * 40))
    by = 94 + boia_dy + int(2 * math.sin(t * 3))
    pygame.draw.line(s, BRANCO, ponta, (bx, by), 1)
    pygame.draw.circle(s, VERMELHO, (bx, by), 4)
    pygame.draw.rect(s, BRANCO, (bx - 4, by, 8, 2))


def _desenhar_peixinho(surf, x, y, cor):
    pygame.draw.ellipse(surf, cor, (x - 6, y - 3, 11, 7))
    pygame.draw.polygon(surf, cor, [(x + 4, y), (x + 9, y - 4), (x + 9, y + 4)])
    surf.set_at((x - 3, y - 1), (10, 10, 20))


# ---------------------------------------------------------------- etapas
def _intro(ctx):
    t = 0.0
    linhas = [
        "Quando o peixe morder, SEGURE o ESPAÇO",
        "(ou o mouse) para a zona verde subir e",
        "SOLTE para ela descer. Mantenha o peixe",
        "dentro da zona até encher a barra!",
    ]
    while True:
        t += ctx.tick()
        espaco, sair = ctx.eventos()
        if sair:
            return False
        if espaco and t > 0.25:
            return True
        _cena(ctx, t)
        pygame.draw.rect(ctx.surf, (20, 22, 36), (12, 30, 296, 112))
        pygame.draw.rect(ctx.surf, OURO, (12, 30, 296, 112), 2)
        ctx.texto("PESCARIA", LARG // 2, 46, OURO, True)
        for i, linha in enumerate(linhas):
            ctx.texto(linha, LARG // 2, 70 + i * 16)
        if int(t * 2) % 2 == 0:
            ctx.texto("ESPAÇO para começar  |  ESC sai", LARG // 2, 134, VERDE)
        ctx.mostrar()


def _espera(ctx):
    """Espera o peixe morder. Retorna True quando morde, None se desistir."""
    t = 0.0
    espera = random.uniform(1.8, 3.5)
    while t < espera + 0.8:
        t += ctx.tick()
        _, sair = ctx.eventos()
        if sair:
            return None
        mordeu = t >= espera
        if mordeu:
            _cena(ctx, t, boia_dy=8 + int(abs(math.sin(t * 20)) * 4))
            ctx.tremor = 0.1
            ctx.texto("FISGOU!", 160, 40, OURO, True)
        else:
            _cena(ctx, t)
            if int(t * 2) % 2 == 0:
                ctx.texto("Esperando o peixe morder...", 170, 40)
        ctx.mostrar()
    return True


def _puxar(ctx, peixe):
    """Minigame principal. Retorna True (pescou), False (escapou) ou None (desistiu)."""
    cfg = PEIXES[peixe]
    ALTURA = 120.0
    TEMPO_MAX = 30.0
    h = float(cfg["zona"])
    s = {"zc": h / 2, "zv": 0.0, "fy": random.uniform(20, 100),
         "alvo": 60.0, "troca": 0.0, "prog": 30.0, "t": 0.0}

    X0, Y_BAIXO = 236, 146  # medidor: x e linha de baixo (nivel 0)

    def y_de(nivel):
        return int(Y_BAIXO - nivel)

    while True:
        dt = ctx.tick()
        _, sair = ctx.eventos()
        if sair:
            return None
        s["t"] += dt

        # zona verde: sobe segurando, cai soltando
        acel = 340.0 if ctx.segurando() else -300.0
        s["zv"] = max(-150.0, min(150.0, s["zv"] + acel * dt))
        s["zc"] += s["zv"] * dt
        if s["zc"] < h / 2:
            s["zc"] = h / 2
            s["zv"] = 0.0
        if s["zc"] > ALTURA - h / 2:
            s["zc"] = ALTURA - h / 2
            s["zv"] = 0.0

        # peixe: escolhe um alvo e nada ate la
        s["troca"] -= dt
        if s["troca"] <= 0:
            s["alvo"] = random.uniform(8, ALTURA - 8)
            s["troca"] = random.uniform(*cfg["troca"])
        passo = cfg["vel"] * dt
        s["fy"] += max(-passo, min(passo, s["alvo"] - s["fy"]))

        # progresso
        dentro = abs(s["fy"] - s["zc"]) <= h / 2
        s["prog"] += (24.0 if dentro else -16.0) * dt
        s["prog"] = min(100.0, s["prog"])

        # desenho
        _cena(ctx, s["t"], boia_dy=4, agita=2.5 if dentro else 1.0)
        sf = ctx.surf
        ctx.texto("PUXE O PEIXE!", 150, 14, OURO, True)

        pygame.draw.rect(sf, (10, 30, 60), (X0, 26, 24, 120))
        cor_zona = (90, 220, 120) if dentro else (60, 150, 90)
        pygame.draw.rect(sf, cor_zona, (X0 + 1, y_de(s["zc"] + h / 2), 22, int(h)))
        _desenhar_peixinho(sf, X0 + 12, y_de(s["fy"]), cfg["cor"])
        pygame.draw.rect(sf, BRANCO, (X0, 26, 24, 120), 1)

        pygame.draw.rect(sf, CINZA, (268, 26, 10, 120))
        altura_barra = int(120 * max(0.0, s["prog"]) / 100)
        if s["prog"] < 30:
            cor_barra = VERMELHO
        elif s["prog"] < 70:
            cor_barra = OURO
        else:
            cor_barra = VERDE
        pygame.draw.rect(sf, cor_barra, (268, 146 - altura_barra, 10, altura_barra))
        pygame.draw.rect(sf, BRANCO, (268, 26, 10, 120), 1)

        ctx.texto("SEGURE ESPAÇO: sobe | SOLTE: desce", LARG // 2, 168)
        ctx.mostrar()

        if s["prog"] >= 100:
            return True
        if s["prog"] <= 0 or s["t"] >= TEMPO_MAX:
            return False


def _final(ctx, peixe, imagens):
    img = None
    if peixe and imagens and imagens.get(peixe) is not None:
        img = _ajustar(imagens[peixe], (72, 50))

    t = 0.0
    while True:
        t += ctx.tick()
        espaco, _ = ctx.eventos()
        if espaco and t > 0.5:
            return
        _cena(ctx, t)
        sf = ctx.surf
        cor_borda = OURO if peixe else VERMELHO
        pygame.draw.rect(sf, (20, 22, 36), (40, 24, 240, 132))
        pygame.draw.rect(sf, cor_borda, (40, 24, 240, 132), 2)

        if peixe:
            ctx.texto("VOCÊ PESCOU!", LARG // 2, 40, OURO, True)
            salto = int(abs(math.sin(t * 4)) * 4)
            if img is not None:
                sf.blit(img, img.get_rect(center=(LARG // 2, 80 - salto)))
            ctx.texto(f"{PEIXES[peixe]['artigo'].capitalize()} {peixe}!", LARG // 2, 116, BRANCO, True)
            ctx.texto(f"Comer restaura {VIDA_PEIXES[peixe]} de vitalidade", LARG // 2, 132, VERDE)
        else:
            ctx.texto("O PEIXE ESCAPOU...", LARG // 2, 50, VERMELHO, True)
            ctx.texto("A linha ficou frouxa demais.", LARG // 2, 84)
            ctx.texto("Tente de novo!", LARG // 2, 104, OURO)

        if int(t * 2) % 2 == 0:
            ctx.texto("ESPAÇO para continuar", LARG // 2, 146, VERDE)
        ctx.mostrar()


# ---------------------------------------------------------------- principal
def _escolher_peixe():
    nomes = list(PEIXES)
    pesos = [PEIXES[n]["chance"] for n in nomes]
    return random.choices(nomes, weights=pesos, k=1)[0]


def _rodar_pesca(tela, relogio=None, imagens=None):
    ctx = _Contexto(tela, relogio)

    if not _intro(ctx):
        return None

    peixe = _escolher_peixe()

    if _espera(ctx) is None:
        return None

    ganhou = _puxar(ctx, peixe)
    if ganhou is None:
        return None

    nome = peixe if ganhou else None
    _final(ctx, nome, imagens)
    return {"peixe": nome}


def executar_pesca(tela, relogio=None, imagens=None):
    """
    Roda o minigame. Retorna:
      None                -> desistiu (nao conta)
      {"peixe": None}     -> o peixe escapou
      {"peixe": "Robalo"} -> pescou
    'imagens' e um dict nome -> Surface (usado so na tela final).

    A musica da pescaria toca do comeco ao fim e para ao sair
    (terminando, desistindo com ESC ou fechando a janela).
    """
    audio.iniciar_musica_pescaria()
    try:
        return _rodar_pesca(tela, relogio, imagens)
    finally:
        audio.parar_musica_pescaria()


if __name__ == "__main__":
    pygame.init()
    janela = pygame.display.set_mode((960, 540))
    pygame.display.set_caption("Minigame de pesca")
    fotos = carregar_imagens_peixes()
    print(executar_pesca(janela, None, fotos))
    pygame.quit()