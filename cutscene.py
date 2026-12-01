"""
cutscene.py - Cutscene de abertura do jogo (primeiro dia)

Mostra, antes de jogar:
  1. cartela "No começo de tudo..."
  2. imagem do faroleiro lendo a proposta (cutscene_inicio) + pensamentos
  3. cartela "DIA 561"
  4. imagem da chegada ao farol (cutscene_porta) + pensamentos

Controles: ENTER / ESPAÇO / clique / seta direita = avançar
           (se o texto ainda estiver aparecendo, ele completa primeiro)
           ESC = pular a cutscene inteira

As imagens sao procuradas, nesta ordem, na pasta do jogo, em "imagens"
e em Downloads. Se nao achar, mostra uma tela escura (nao quebra).

Para editar a historia, mude a lista CENAS logo abaixo.

A musica da cutscene (cutscene_abertura.mp3) e tocada pelo audio.py:
comeca junto com a cutscene e para quando ela termina, e pulada ou fechada.

Como usar no jogo:

    from cutscene import executar_cutscene_inicio
    ok = executar_cutscene_inicio(janela, relogio, fontes)
    # True  -> terminou (ou foi pulada)
    # False -> a janela foi fechada

Para testar sozinho:  python cutscene.py
"""
import os
import sys
import pygame

import audio
from config import BRANCO, ROXO_CLARO, PRETO

# "caber"     = mostra a imagem inteira (pode ter bordas pretas)
# "preencher" = cobre a tela toda (pode cortar as bordas da imagem)
MODO_IMAGEM = "caber"

VELOCIDADE_TEXTO = 40  # letras por segundo

_PASTA_JOGO = os.path.dirname(os.path.abspath(__file__))
PASTAS_BUSCA = [
    _PASTA_JOGO,
    os.path.join(_PASTA_JOGO, "imagens"),
    r"C:\Users\maria\Downloads",
]

# tipos de fala: (rotulo, cor do texto)
TIPOS_FALA = {
    "carta": ("PROPOSTA DE TRABALHO", (236, 222, 178)),
    "pensamento": ("PENSAMENTO", BRANCO),
    "narracao": ("", (205, 185, 235)),
}

CENAS = [
    {
        "tipo": "cartela",
        "titulo": "No começo de tudo...",
        "subtitulo": "",
    },
    {
        "tipo": "imagem",
        "arquivos": [
            "cutscene_inicio.jpeg", "cutscene_inicio.jpg",
            "cutscene_inicio.png", "cutscene_inicio (2).jpeg",
        ],
        "falas": [
            ("carta", "VAGA: FAROLEIRO\n\nLocal isolado, moradia inclusa. Suprimentos enviados todo mês. Não é necessária experiência."),
            ("carta", "Pedimos apenas que o funcionário cumpra os turnos e mantenha a luz acesa todas as noites. O farol não pode apagar. Nunca."),
            ("carta", "Visitas são raras, mas, se alguém bater à porta, receba com cautela."),
            ("pensamento", "Moradia, comida e um salário fixo... só por cuidar de uma luz?"),
            ("pensamento", "Parece bom demais. Por que ninguém quis essa vaga antes?"),
            ("pensamento", "Disseram que o último funcionário largou tudo e foi embora sem avisar ninguém."),
            ("pensamento", "E que tipo de visita aparece num lugar tão isolado?"),
            ("pensamento", "...Mas eu preciso mesmo de um recomeço. Um tempo longe de tudo e de todos."),
            ("pensamento", "Uma noite de cada vez. O que pode dar errado?"),
            ("narracao", "Ele dobrou a carta, guardou na mala... e aceitou a vaga."),
        ],
    },
    {
        "tipo": "cartela",
        "titulo": "DIA 561",
        "subtitulo": "A chegada",
    },
    {
        "tipo": "imagem",
        "arquivos": [
            "cutscene_porta.jpg", "cutscene_porta.jpeg", "cutscene_porta.png",
        ],
        "falas": [
            ("narracao", "Depois de horas de viagem, o faroleiro finalmente chega ao farol."),
            ("pensamento", "Então é aqui... Bem maior do que eu imaginava."),
            ("pensamento", "Só o vento, o mar e mais nada. Nem uma alma por perto."),
            ("pensamento", "Pelo menos vou ter sossego."),
            ("pensamento", "O antigo funcionário deve ter deixado algumas coisas por aí. Melhor dar uma olhada."),
            ("pensamento", "É só um trabalho. Acender a luz, vigiar o mar, deixar os dias passarem."),
            ("pensamento", "...Então por que sinto que alguém está me observando?"),
            ("narracao", "Ele respirou fundo, abriu a porta e entrou. Começava o primeiro dia."),
        ],
    },
]


# ---------------------------------------------------------------- apoio
def _quebrar(texto, fonte, largura_max):
    linhas = []
    for paragrafo in texto.split("\n"):
        atual = ""
        for palavra in paragrafo.split(" "):
            teste = palavra if not atual else atual + " " + palavra
            if fonte.size(teste)[0] <= largura_max:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = palavra
        linhas.append(atual)
    return linhas


def _parcial(linhas, n):
    saida = []
    restante = n
    for linha in linhas:
        if restante <= 0:
            break
        saida.append(linha[:restante])
        restante -= len(linha) + 1
    return saida


def _total_letras(linhas):
    return max(0, sum(len(l) + 1 for l in linhas) - 1)


class _Cutscene:

    def __init__(self, janela, relogio, fontes, a_cada_quadro=None):
        self.janela = janela
        self.relogio = relogio or pygame.time.Clock()
        self.fontes = fontes
        self.a_cada_quadro = a_cada_quadro
        self.fundo = None
        self.fundo_rect = None
        self._veu = None
        self._degrade = None
        self._tam = None

    # ---- infraestrutura
    def _tick(self):
        dt = min(self.relogio.tick(60) / 1000.0, 0.05)
        if self.a_cada_quadro:
            self.a_cada_quadro()
        return dt

    def _eventos(self):
        """Retorna (avancar, pular, sair)."""
        avancar = pular = sair = False
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                sair = True
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    pular = True
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER,
                               pygame.K_SPACE, pygame.K_RIGHT):
                    avancar = True
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                avancar = True
        return avancar, pular, sair

    def _flip(self):
        pygame.display.flip()

    def _preparar_tamanho(self):
        tam = self.janela.get_size()
        if tam == self._tam:
            return
        self._tam = tam
        largura, altura = tam
        self._veu = pygame.Surface(tam)
        self._veu.fill(PRETO)
        altura_g = 320
        degrade = pygame.Surface((largura, altura_g), pygame.SRCALPHA)
        for y in range(altura_g):
            alpha = int(210 * (y / altura_g) ** 1.6)
            pygame.draw.line(degrade, (0, 0, 0, alpha), (0, y), (largura, y))
        self._degrade = degrade

    def _fonte_pequena(self):
        return self.fontes.get("pequena", self.fontes["normal"])

    # ---- imagens
    def _carregar_fundo(self, arquivos):
        largura, altura = self.janela.get_size()
        caminho = None
        for nome in arquivos:
            for pasta in PASTAS_BUSCA:
                candidato = os.path.join(pasta, nome)
                if os.path.isfile(candidato):
                    caminho = candidato
                    break
            if caminho:
                break

        if caminho is None:
            print(f"[cutscene] imagem nao encontrada: {arquivos[0]}")
            img = pygame.Surface((largura, altura))
            img.fill((25, 15, 35))
            aviso = self._fonte_pequena().render(
                f"(imagem {arquivos[0]} nao encontrada)", True, (160, 150, 175))
            img.blit(aviso, aviso.get_rect(center=(largura // 2, altura // 2)))
        else:
            img = pygame.image.load(caminho).convert()

        iw, ih = img.get_size()
        if MODO_IMAGEM == "preencher":
            esc = max(largura / iw, altura / ih)
        else:
            esc = min(largura / iw, altura / ih)
        img = pygame.transform.smoothscale(
            img, (max(1, int(iw * esc)), max(1, int(ih * esc))))
        self.fundo = img
        self.fundo_rect = img.get_rect(center=(largura // 2, altura // 2))

    # ---- desenho
    def _veu_fade(self, fade):
        if fade < 1.0:
            self._veu.set_alpha(int(255 * (1.0 - max(0.0, fade))))
            self.janela.blit(self._veu, (0, 0))

    def _dica_pular(self):
        largura = self.janela.get_size()[0]
        txt = self._fonte_pequena().render("ESC: pular", True, (190, 185, 205))
        self.janela.blit(txt, txt.get_rect(topright=(largura - 24, 18)))

    def _desenhar_cartela(self, cena, fade):
        self._preparar_tamanho()
        largura, altura = self.janela.get_size()
        self.janela.fill(PRETO)
        titulo = self.fontes["titulo"].render(cena["titulo"], True, BRANCO)
        sobe = 20 if cena.get("subtitulo") else 0
        self.janela.blit(titulo, titulo.get_rect(center=(largura // 2, altura // 2 - sobe)))
        if cena.get("subtitulo"):
            sub = self.fontes["normal"].render(cena["subtitulo"], True, ROXO_CLARO)
            self.janela.blit(sub, sub.get_rect(center=(largura // 2, altura // 2 + 45)))
        self._veu_fade(fade)
        self._dica_pular()

    def _preparar_fala(self, tipo, texto):
        largura, altura = self.janela.get_size()
        rotulo, cor = TIPOS_FALA[tipo]
        fonte = self.fontes["normal"]
        larg_caixa = min(1100, largura - 100)
        pad = 28
        linhas = _quebrar(texto, fonte, larg_caixa - 2 * pad)
        linha_h = fonte.get_linesize() + 6
        altura_rotulo = 34 if rotulo else 0
        alt_caixa = pad * 2 + altura_rotulo + len(linhas) * linha_h + 22
        return {
            "rotulo": rotulo, "cor": cor, "linhas": linhas, "pad": pad,
            "linha_h": linha_h, "altura_rotulo": altura_rotulo,
            "larg": larg_caixa, "alt": alt_caixa,
            "total": _total_letras(linhas),
        }

    def _desenhar_imagem(self, fade, fala=None, n=0, t=0.0):
        self._preparar_tamanho()
        largura, altura = self.janela.get_size()
        tela = self.janela
        tela.fill(PRETO)
        tela.blit(self.fundo, self.fundo_rect)

        if fala is not None:
            tela.blit(self._degrade, (0, altura - self._degrade.get_height()))

            caixa = pygame.Rect(0, 0, fala["larg"], fala["alt"])
            caixa.midbottom = (largura // 2, altura - 40)

            painel = pygame.Surface(caixa.size, pygame.SRCALPHA)
            pygame.draw.rect(painel, (45, 25, 60, 228), painel.get_rect(), border_radius=20)
            tela.blit(painel, caixa.topleft)
            pygame.draw.rect(tela, ROXO_CLARO, caixa, 3, border_radius=20)

            x = caixa.left + fala["pad"]
            y = caixa.top + fala["pad"]

            if fala["rotulo"]:
                r = self._fonte_pequena().render(fala["rotulo"], True, ROXO_CLARO)
                tela.blit(r, (x, y))
                y += fala["altura_rotulo"]

            fonte = self.fontes["normal"]
            for linha in _parcial(fala["linhas"], n):
                if linha:
                    tela.blit(fonte.render(linha, True, fala["cor"]), (x, y))
                y += fala["linha_h"]

            if n >= fala["total"] and int(t * 2) % 2 == 0:
                dica = self._fonte_pequena().render("ENTER para continuar", True, ROXO_CLARO)
                tela.blit(dica, dica.get_rect(bottomright=(caixa.right - 24, caixa.bottom - 14)))

        self._veu_fade(fade)
        self._dica_pular()

    # ---- cenas
    def _rodar_cartela(self, cena):
        ENTRADA, SEGURA, SAIDA = 0.9, 2.2, 0.8
        fase, t = "entrada", 0.0
        while True:
            dt = self._tick()
            avancar, pular, sair = self._eventos()
            if sair:
                return "sair"
            if pular:
                return "pular"
            t += dt
            if fase == "entrada":
                fade = min(1.0, t / ENTRADA)
                if t >= ENTRADA:
                    fase, t = "segura", 0.0
            elif fase == "segura":
                fade = 1.0
                if t >= SEGURA or (avancar and t > 0.4):
                    fase, t = "saida", 0.0
            else:
                fade = max(0.0, 1.0 - t / SAIDA)
                if t >= SAIDA:
                    return "ok"
            self._desenhar_cartela(cena, fade)
            self._flip()

    def _rodar_imagem(self, cena):
        ENTRADA, SAIDA = 1.0, 0.9
        self._carregar_fundo(cena["arquivos"])
        falas = cena["falas"]

        fase, t = "entrada", 0.0
        indice = 0
        fala = None
        t_fala = 0.0

        while True:
            dt = self._tick()
            avancar, pular, sair = self._eventos()
            if sair:
                return "sair"
            if pular:
                return "pular"
            t += dt

            if fase == "entrada":
                fade = min(1.0, t / ENTRADA)
                self._desenhar_imagem(fade)
                if t >= ENTRADA:
                    fase, t_fala = "fala", 0.0
                    fala = self._preparar_fala(*falas[0])

            elif fase == "fala":
                t_fala += dt
                n = int(t_fala * VELOCIDADE_TEXTO)
                if avancar:
                    if n < fala["total"]:
                        t_fala = fala["total"] / VELOCIDADE_TEXTO + 0.01
                        n = fala["total"]
                    else:
                        indice += 1
                        if indice >= len(falas):
                            fase, t = "saida", 0.0
                            fala = None
                            self._desenhar_imagem(1.0)
                            self._flip()
                            continue
                        fala = self._preparar_fala(*falas[indice])
                        t_fala = 0.0
                        n = 0
                self._desenhar_imagem(1.0, fala, n, t_fala)

            else:  # saida
                fade = max(0.0, 1.0 - t / SAIDA)
                self._desenhar_imagem(fade)
                if t >= SAIDA:
                    return "ok"

            self._flip()

    def executar(self):
        for cena in CENAS:
            if cena["tipo"] == "cartela":
                resultado = self._rodar_cartela(cena)
            else:
                resultado = self._rodar_imagem(cena)
            if resultado == "sair":
                return False
            if resultado == "pular":
                return True
        return True


# ---------------------------------------------------------------- principal
def executar_cutscene_inicio(janela, relogio, fontes, a_cada_quadro=None):
    """
    Roda a cutscene de abertura.
    'a_cada_quadro' (opcional) e chamada a cada quadro, util para manter a musica.
    Retorna True se terminou (ou foi pulada) e False se a janela foi fechada.

    A musica da cutscene toca do comeco ao fim e e parada ao sair
    (terminando, pulando com ESC ou fechando a janela).
    """
    audio.iniciar_musica_cutscene()
    try:
        return _Cutscene(janela, relogio, fontes, a_cada_quadro).executar()
    finally:
        audio.parar_musica_cutscene()


if __name__ == "__main__":
    pygame.init()
    tela = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Cutscene de abertura")
    fontes_teste = {
        "titulo": pygame.font.Font(None, 80),
        "normal": pygame.font.Font(None, 34),
        "pequena": pygame.font.Font(None, 24),
    }
    print("terminou:", executar_cutscene_inicio(tela, None, fontes_teste))
    pygame.quit()
    sys.exit()