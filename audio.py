import pygame
import os


# CAMINHOS DAS MÚSICAS

CAMINHO_MUSICA_MENU = r"C:\Users\maria\Downloads\som_mar.mp3"
CAMINHO_MUSICA_CUTSCENE = r"C:\Users\maria\Downloads\cutscene_abertura (2).mp3"
CAMINHO_MUSICA_PESCARIA = r"C:\Users\maria\Downloads\som_pescaria.mp3"
CAMINHO_MUSICA_CERVEJARIA = r"C:\Users\maria\Downloads\som_cervejaria.mp3"

# nome -> (caminho, volume, repetir?)
MUSICAS = {
    "menu": (CAMINHO_MUSICA_MENU, 0.4, True),
    "cutscene": (CAMINHO_MUSICA_CUTSCENE, 0.6, False),
    "pescaria": (CAMINHO_MUSICA_PESCARIA, 0.5, True),
    "cervejaria": (CAMINHO_MUSICA_CERVEJARIA, 0.5, True),
}


# CONTROLE DO ÁUDIO

musica_atual = None  # nome da música tocando agora (ou None)


# CARREGAR OS ÁUDIOS (só confere se os arquivos existem)

def carregar_audios():

    if pygame.mixer.get_init() is None:
        pygame.mixer.init()

    for nome, (caminho, _volume, _repetir) in MUSICAS.items():

        if not os.path.exists(caminho):
            print(f"Erro ao carregar música '{nome}': arquivo não encontrado: {caminho}")


# TOCAR UMA MÚSICA PELO NOME

def tocar_musica(nome):

    global musica_atual

    # já está tocando essa música: não reinicia
    if musica_atual == nome and pygame.mixer.music.get_busy():
        return

    if nome not in MUSICAS:
        print(f"Música desconhecida: {nome}")
        return

    caminho, volume, repetir = MUSICAS[nome]

    if pygame.mixer.get_init() is None:
        pygame.mixer.init()

    try:

        if not os.path.exists(caminho):
            raise FileNotFoundError(caminho)

        pygame.mixer.music.load(caminho)

        pygame.mixer.music.set_volume(volume)

        pygame.mixer.music.play(-1 if repetir else 0)

        musica_atual = nome

    except (pygame.error, FileNotFoundError) as erro:

        print(f"Erro ao tocar música '{nome}': {erro}")

        musica_atual = None


# PARAR A MÚSICA ATUAL

def parar_musica():

    global musica_atual

    if pygame.mixer.get_init() is not None:
        pygame.mixer.music.stop()

    musica_atual = None


# MENU

def iniciar_musica_menu():
    tocar_musica("menu")


def parar_musica_menu():
    if musica_atual == "menu":
        parar_musica()


# CUTSCENE

def iniciar_musica_cutscene():
    tocar_musica("cutscene")


def parar_musica_cutscene():
    if musica_atual == "cutscene":
        parar_musica()


# MINIGAME DA PESCARIA

def iniciar_musica_pescaria():
    tocar_musica("pescaria")


def parar_musica_pescaria():
    if musica_atual == "pescaria":
        parar_musica()


# MINIGAME DA CERVEJA

def iniciar_musica_cervejaria():
    tocar_musica("cervejaria")


def parar_musica_cervejaria():
    if musica_atual == "cervejaria":
        parar_musica()


# ATUALIZAR ÁUDIO CONFORME A TELA

def atualizar_audio(menu_aberto):

    if menu_aberto:

        iniciar_musica_menu()

    else:

        parar_musica_menu()


# ENCERRAR ÁUDIO

def finalizar_audio():

    global musica_atual

    if pygame.mixer.get_init() is not None:

        pygame.mixer.music.stop()

        pygame.mixer.music.unload()

    musica_atual = None