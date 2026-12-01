# Who-s_here-atualizado-com-melhorias
Versão atualizada com adicionais de minigames de pesca, cervejaria e cutscene
[read_me (1).txt](https://github.com/user-attachments/files/35653032/read_me.1.txt)
WHO IS HERE  
Jogo RPG de terror e mistério em pixel art pelo Python 

==================================================

1. NOMES COMPLETOS DAS INTEGRANTES
==================================================

- Lívia Maria Freitas Amaral
- Maria Clara Cabral e Silva


2. DESCRIÇÃO DO PROJETO
==================================================

Who Is Here é um jogo de terror e sobrevivência desenvolvido na linguagem Python usando a biblioteca do pygame e execultado e formulado dentro do VScode, com estética em pixel art e ambientação em um antigo farol.

O jogador assume o papel de um faroleiro responsável por permanecer no local durante a noite. Ao longo da experiência, acontecimentos estranhos começam a ocorrer e a presença de fantasmas passa a fazer parte da rotina do personagem.

O jogo combina exploração limitada, gerenciamento de recursos, minigames tomada de decisões e elementos narrativos. O jogador precisa observar o ambiente, administrar seus recursos e tomar decisões para descobrir o que está acontecendo no farol e sobreviver aos acontecimentos sobrenaturais.


3. INSTRUÇÕES DE EXECUÇÃO
==================================================

Para executar o jogo, siga os passos abaixo:

1. Certifique-se de que o Python esteja instalado no computador.

2. Abra o projeto no Visual Studio Code (VS Code).

3. Certifique-se de que todos os arquivos e pastas do projeto estejam mantidos em suas localizações originais.

4. Abra o terminal integrado do VS Code.

5. Verifique se o Python está instalado utilizando:

   python --version

6. Instale a biblioteca Pygame, caso ainda não esteja instalada:

   pip install pygame

7. Após a instalação, execute o arquivo principal do jogo:

   python main.py

8. A janela do jogo será aberta e o jogo poderá ser iniciado.

O jogo foi desenvolvido e executado utilizando o Visual Studio Code (VS Code).


4. BIBLIOTECA UTILIZADA
==================================================

- Pygame — biblioteca utilizada para o desenvolvimento do jogo, incluindo criação da janela, renderização dos elementos gráficos, imagens, sons, eventos e interação com o jogador.

O projeto foi desenvolvido utilizando a linguagem Python e a biblioteca Pygame.


5. DIVISÃO DAS RESPONSABILIDADES
==================================================

Lívia Maria Freitas Amaral

Participação na criação, escrita e organização do código.

Participação na construção da lógica e das mecânicas do jogo.

Identificação, investigação e correção de bugs.

Participação na criação e desenvolvimento da história.

Participação na criação e definição dos elementos visuais do jogo.

Testes, ajustes e aprimoramentos realizados ao longo do desenvolvimento.

Colaboração na tomada de decisões sobre o funcionamento e a experiência do jogo.

Maria Clara Cabral e Silva

Participação na criação, escrita e organização do código.

Participação na construção da lógica e das mecânicas do jogo.

Identificação e relato de bugs e problemas encontrados durante os testes.

Participação na criação e desenvolvimento da história.

Participação na criação e definição dos elementos visuais do jogo.

Testes, ajustes e aprimoramentos realizados ao longo do desenvolvimento.

Colaboração na tomada de decisões sobre o funcionamento e a experiência do jogo.

==================================================

O projeto foi desenvolvido de forma colaborativa durante todas as suas etapas. Não houve uma divisão em que cada integrante realizasse uma parte do trabalho de maneira isolada. A gente se reunia diariamente para construir, testar, corrigir e aprimorar o jogo em conjunto.

O principal computador utilizado para o desenvolvimento foi o notebook de Maria Clara. Durante os encontros, as duas integrantes trabalhavam simultaneamente no projeto, discutindo as decisões, escrevendo e revisando o código, testando funcionalidades e corrigindo problemas.

Como o projeto também foi execultado de maneira on-line, durante a programação do jogo, ambas estavam juntas por ligação via meet, e como Lívia já possui um técnico na área de desenvolvimento de sistemas, ela sempre estava presente para auxiliar e ensinar Clara quando surgiam dúvidas. 

Além da programação, a criação da identidade visual, dos elementos gráficos, da ambientação e da história de Who Is Here também foi realizada de maneira conjunta, com participação das duas integrantes nas decisões e na construção do projeto.

6. ESTRUTURA DO PROJETO
==================================================

O projeto é composto pelos seguintes arquivos e pastas:

- __pycache__ — pasta utilizada pelo Python para armazenar arquivos temporários relacionados à execução dos módulos.
- audio.py — responsável pelo gerenciamento dos áudios do jogo.
- ben.py — arquivo relacionado aos elementos e funcionalidades do personagem Ben.
- config.py — contém as configurações gerais do jogo.
- controle.py — responsável pelos controles e interações do jogador.
- dados_diario.py — armazena os dados e informações utilizados pelo diário.
- dados_fantasmas.py — armazena informações relacionadas aos fantasmas do jogo.
- dialogos.py — contém os diálogos utilizados durante a história.
- diario.py — responsável pelo funcionamento e exibição do diário.
- erro_diario.txt — arquivo utilizado para registrar informações relacionadas a erros do diário.
- eventos.py — responsável pelo gerenciamento dos eventos que acontecem durante o jogo.
- fantasmas.py — responsável pelo funcionamento e comportamento dos fantasmas.
- indicadores_status.py — responsável pela exibição e gerenciamento dos indicadores de status.
- inventario.py — responsável pelo sistema de inventário do jogador.
- jogo.py — contém a estrutura e funcionamento principal da lógica do jogo.
- main.py — arquivo responsável por iniciar a execução do jogo.
- mecanicas.py — contém as mecânicas e sistemas de interação do jogo.
- menu.py — responsável pelo menu e suas funcionalidades.
- minigame_farol.py — contém o funcionamento do minigame relacionado ao farol.
- notificacoes.py — responsável pelas notificações exibidas ao jogador.
- progresso.json — arquivo utilizado para armazenar dados de progresso.
- progresso_json.py — responsável pelo gerenciamento dos dados de progresso em formato JSON.
- radio.py — responsável pelo funcionamento do rádio e suas interações.
- recursos.py — responsável pelo carregamento e gerenciamento dos recursos utilizados no jogo.
- save.py — arquivo usado apenas como salvamento (não interfere no código)
- sons — pasta que contém os arquivos de som utilizados no jogo.
- status.py — responsável pelo sistema de status do jogador.
- telas.py — responsável pela criação e gerenciamento das telas e elementos visuais do jogo.


7. REQUISITOS
==================================================

- Python 3.15 (64-bit)
- Biblioteca Pygame
- Visual Studio Code (VS Code), utilizado para desenvolvimento e execução do projeto.
- Computador compatível com a execução de aplicações Python.

9. OBJETIVO DO JOGO
==================================================

O objetivo de Who Is Here é proporcionar uma experiência de terror baseada em investigação.

O jogador deve observar os acontecimentos no farol, administrar seus recursos e compreender os fenômenos sobrenaturais que ocorrem no local.

A experiência busca criar tensão por meio da atmosfera, da narrativa e da dúvida constante sobre o que realmente está acontecendo.


10. OBSERVAÇÃO
==================================================

Para o funcionamento correto do jogo, recomenda-se não alterar os nomes ou a localização dos arquivos e pastas do projeto, pois determinados recursos podem depender desses caminhos.

O nome da pasta principal que o jogo foi armazenado é Vondergeist.

O projeto foi desenvolvido em Python utilizando a biblioteca Pygame e teve seu desenvolvimento e execução realizados no Visual Studio Code (VS Code).
