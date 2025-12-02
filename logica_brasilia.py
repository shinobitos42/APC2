# ============================================================================
# IDENTIFICAÇÃO E AUTORIA
# ============================================================================
# Equipe: nº. 07 - Brasília em Colapso 
# Integrantes: Gabriel Peres de Oliveira, Gusthavo de Oliveira Silva, Marco Antonio Lopes de Medeiros, Pedro Vitor de Mendonça Furtado.
# Tutor/Monitor: Danilo Hermano Calegario de Oliveira
#
# ============================================================================
# IMPORTAÇÃO DE BIBLIOTECAS
# ============================================================================
# # Bibliotecas são pacotes de códigos prontos que ajudam a gente a não ter que reinventar a roda.

import customtkinter as ctk  # Biblioteca visual (cria a janela, botões, cores).
import threading             # Permite rodar o jogo e a janela ao mesmo tempo sem travar.
import sys                   # Acessa funções do sistema (usado para controlar o texto que entra e sai).
import time                  # Controla o tempo (pausas para leitura).
import random                # Gera coisas aleatórias (sorteio dos eventos).
import json                  # Lê arquivos de texto formatados (o banco de dados das histórias).
import os                    # Mexe com arquivos do computador (checa se eles existem).

# ============================================================================
# PARTE 1: A INTERFACE GRÁFICA (O VISUAL)
# ============================================================================

# Configura o visual do CustomTkinter para ser escuro com detalhes em verde.
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

class ConsoleApp(ctk.CTk):
    """
    Essa classe cria a janela do aplicativo.
    Tudo que é visual (botões, textos, caixas) é configurado aqui.
    """
    def __init__(self):
        super().__init__() # Inicia a construção da janela padrão.
        
        # Define o título e o tamanho inicial da janela (900x600 pixels).
        self.title("Brasilia em colapso - APC EDITION")
        self.geometry("900x600")

        # Configura a grade (grid) para que a janela se ajuste se for esticada.
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- A TELA DE TEXTO (MONITOR) ---
        # Cria a caixa grande onde as histórias aparecem.
        # Ela começa bloqueada (disabled) para o usuário não apagar o texto.
        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 16), text_color="#00FF00", fg_color="black")
        self.textbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.textbox.configure(state="disabled")

        # --- A ÁREA DE COMANDOS (EMBAIXO) ---
        # Cria um container para guardar a caixa de digitação e os botões.
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

        # Cria a caixa onde o usuário digita.
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Digite aqui...", font=("Arial", 14))
        self.entry.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        
        # Faz com que apertar a tecla "Enter" funcione igual clicar no botão enviar.
        self.entry.bind("<Return>", self.enviar_input_enter)

        # --- BOTÕES ---
        # Botão padrão de enviar
        self.btn_enviar = ctk.CTkButton(self.input_frame, text="Entra", command=self.enviar_input)
        self.btn_enviar.pack(side="right", padx=10)

        # Botão de atalho para "Não" (Vermelho)
        # Ao clicar, ele preenche "n" automaticamente.
        self.btn_nao = ctk.CTkButton(self.input_frame, text="rejeitar proposta (N)", width=80, fg_color="#c0392b", command=lambda: self.set_input_text("n"))
        self.btn_nao.pack(side="right", padx=5)

        # Botão de atalho para "Sim" (Verde)
        # Ao clicar, ele preenche "s" automaticamente.
        self.btn_sim = ctk.CTkButton(self.input_frame, text="Aprovar proposta (S)", width=80, fg_color="#27ae60", command=lambda: self.set_input_text("s"))
        self.btn_sim.pack(side="right", padx=5)
        
        # --- CONTROLE DE FLUXO ---
        # Cria um evento de thread. Isso serve para PAUSAR o jogo enquanto
        # o usuário não digita nada. É como um semáforo.
        self.input_event = threading.Event()
        self.input_value = None

    # Função para escrever texto na tela grande
    def write(self, text):
        self.textbox.configure(state="normal") # Destrava a tela
        self.textbox.insert("end", text)       # Escreve o texto no fim
        self.textbox.see("end")                # Rola a tela para baixo
        self.textbox.configure(state="disabled") # Trava a tela de novo

    # Função necessária para compatibilidade (não faz nada, mas precisa existir)
    def flush(self):
        pass

    # Função personalizada que substitui o 'input' do Python
    def custom_input(self, prompt=""):
        self.write(prompt)              # Escreve a pergunta
        self.input_event.clear()        # Sinal Vermelho: O jogo para aqui
        self.input_event.wait()         # Espera até o usuário clicar enviar
        return self.input_value         # Retorna o que foi digitado

    # Função usada pelos botões coloridos para preencher texto rápido
    def set_input_text(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.enviar_input()

    # Função gatilho para a tecla Enter
    def enviar_input_enter(self, event):
        self.enviar_input()

    # Função principal que processa o envio do texto
    def enviar_input(self):
        texto = self.entry.get()        # Pega o texto digitado
        self.input_value = texto        # Salva na variável
        self.write(f"{texto}\n")        # Mostra na tela o que foi digitado
        self.entry.delete(0, "end")     # Limpa a caixa de entrada
        self.input_event.set()          # Sinal Verde: O jogo pode continuar

app = None # Variável global para guardar a janela do aplicativo

# ============================================================================
# PARTE 2: REDIRECIONAMENTO (O TRUQUE TÉCNICO)
# Aqui desviamos os comandos print() e input() para usar a nossa janela gráfica
# em vez do terminal preto do computador.
# ============================================================================

def print(*args, **kwargs):
    # Junta todo o texto a ser impresso
    text = " ".join(map(str, args)) + kwargs.get("end", "\n")
    if app:
        app.write(text) # Se a janela existe, escreve nela
    else:
        sys.__stdout__.write(text) # Se não, escreve no terminal normal

def input(prompt=""):
    if app:
        return app.custom_input(prompt) # Usa nossa função especial gráfica
    else:
        return sys.__stdin__.readline().strip() # Usa o input normal

# ============================================================================
# PARTE 3: LÓGICA DO JOGO (AS REGRAS)
# Aqui fica toda a matemática, as histórias e as decisões.
# ============================================================================

# --- Funções de Game Over (Fim de Jogo) ---
# Cada função imprime uma mensagem diferente dependendo de como você perdeu.
def maxTec():
    print('\nAs BigTecs se enraizaram em Brasília e tomaram o controle da cidade\n')
    print('Game Over')

def minTec():
    print('\nBrasília é considerada a cidade mais mal desenvolvida do Brasil\n')
    print('Game Over')
    
def maxPop():
    print('\nA cidade colapsou com superpopulação.\n')
    print('Game Over')
    
def minPop():
    print('\nA população está revoltada, as ruas estão lotadas e o povo pede por um novo gestor\n')
    print('Game Over')
    
def maxMeio():
    print('\nAs capivaras tomaram o poder. A cidade virou uma floresta.\n')
    print('Game Over')
    
def minMeio():
    print('\nBrasília está em chamas e o ar é irrespirável.\n')
    print('Game Over')
    
def maxEco():
    print('\nHiperinflação e corrupção extrema.\n')
    print('Game Over')
    
def minEco():
    print('\nBrasília faliu. É a cidade mais pobre do Brasil.\n')
    print('Game Over')

# --- Função para Carregar o Arquivo JSON ---
def carregar_eventos_do_arquivo():
    nome_arquivo = "eventos.json" # Define o nome do arquivo a ser lido
    
    # Verifica se o arquivo existe na pasta
    if not os.path.exists(nome_arquivo):
        print(f"ERRO CRÍTICO: O arquivo '{nome_arquivo}' não foi encontrado na pasta!")
        print("Certifique-se de que o arquivo .json está junto com este script.")
        return []
    
    # Tenta ler o arquivo
    try:
        with open(nome_arquivo, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo) # Converte o texto do arquivo em dados do Python
            print(f"Sucesso! {len(dados)} eventos carregados.")
            return dados
    except Exception as e:
        print(f"Erro ao ler o JSON: {e}")
        return []

# --- Função Principal de Execução de Evento ---
def rodar_evento_json(stats, evento_dict):
    # Desempacota os status atuais
    pop, eco, meio, tec = stats
    
    # Pega as variáveis globais de clima
    global seca, crise_hidro

    # Pega Título e Texto do evento atual
    titulo = evento_dict.get("titulo", "Evento Sem Título")
    texto = evento_dict.get("texto", "...")
    
    # Imprime bonito na tela
    print("="*50)
    print(f"{titulo.upper()}")
    print("="*50)
    print(f"{texto}\n")

    # [Código comentado original mantido: Exibe prévia dos efeitos]
    # print("Efeitos Estimados:")
    # print(f"SIM -> {evento_dict['sim']}")
    # print(f"NÃO -> {evento_dict['nao']}")

    # Pergunta a decisão do usuário
    decisao = input('Digite "Aprovar proposta" (Sim) ou "Rejeitar proposta" (Não): ').lower()
    
    # Validação simples: Obriga a digitar algo que contenha 's' ou 'n' 
    # (Nota: Esta é a lógica original fornecida, mais restrita que o startswith)
    while decisao not in 'sn':
        print('Entrada inválida.')
        decisao = input('Digite s ou n: ').lower()
    
    # Seleciona as consequências baseadas na escolha
    consequencia = evento_dict['sim'] if decisao == 's' else evento_dict['nao']
    
    # Aplica a matemática (soma ou subtrai pontos)
    pop += consequencia.get('pop', 0)
    eco += consequencia.get('eco', 0)
    meio += consequencia.get('meio', 0)
    tec += consequencia.get('tec', 0)
    
    # Se tiver mensagem de resultado na história, exibe
    if 'msg' in consequencia:
        print(f"\n>> {consequencia['msg']}\n")
        time.sleep(1.5) # Pausa dramática para leitura
    
    # Verifica se o evento ativa efeitos especiais (Seca ou Crise Hídrica)
    if 'efeito_especial' in consequencia:
        efeito = consequencia['efeito_especial']
        if efeito == 'seca':
            seca += 4
            print("ALERT: Período de Seca iniciado!")
        elif efeito == 'crise_hidrica':
            crise_hidro += 3
            print("ALERT: Crise Hídrica iniciada!")

    # Retorna os novos valores calculados
    return pop, eco, meio, tec

# --- Lógica que Checa se Perdeu (Game Over) ---
def checar_game_over(pop, eco, meio, tec):
    # Alterei o sys.exit() para um loop infinito para não fechar a janela
    # O "Game Over" aparecerá na tela, e o jogo para de responder eventos
    
    morreu = False
    
    # Verifica todos os limites (0 ou 100) para cada status
    if pop <= 0: minPop(); morreu = True
    elif pop >= 100: maxPop(); morreu = True
    
    if eco <= 0: minEco(); morreu = True
    elif eco >= 100: maxEco(); morreu = True
    
    if meio <= 0: minMeio(); morreu = True
    elif meio >= 100: maxMeio(); morreu = True
    
    if tec <= 0: minTec(); morreu = True
    elif tec >= 100: maxTec(); morreu = True
    
    # Se morreu, trava o jogo aqui para ler a mensagem final
    if morreu:
        print("\n--- FIM DE JOGO ---")
        print("Reinicie o programa para tentar novamente.")
        while True:
            time.sleep(1)

# --- LOOP PRINCIPAL DO JOGO (A RODADA) ---
def rodada():
    # Define valores iniciais
    pop = eco = meio = tec = 50
    
    global seca, crise_hidro
    tempo_seca = 0
    seca = 0
    tempo_hidro = 0
    crise_hidro = 0
    
    # Carrega a lista de histórias do arquivo JSON
    lista_de_eventos = carregar_eventos_do_arquivo()
    
    # Se não conseguir ler o arquivo, encerra a função
    if not lista_de_eventos:
        print("Não é possível iniciar o jogo sem eventos.")
        return

    # Loop infinito que mantém o jogo rodando
    while True:
        # Mostra o placar (HUD)
        print(f'\n[ POP: {pop} | ECO: {eco} | TEC: {tec} | AMB: {meio} ]')
        
        # Verifica se a seca acabou (contador chegou a 4)
        if tempo_seca == 4:
            input('>>> Chuva! A seca finalmente acabou! (Enter)\n')
            tempo_seca -= 4
            
        # Verifica se a crise hídrica acabou (contador chegou a 3)
        if tempo_hidro == 3:
            input('>>> O reservatório encheu! Fim do racionamento! (Enter)\n')
            tempo_hidro -= 3

        # Verifica se o jogador perdeu
        checar_game_over(pop, eco, meio, tec)
        
        # Sorteia um evento aleatório da lista carregada
        evento_escolhido = random.choice(lista_de_eventos)
        
        # Executa a função que roda o evento e atualiza os pontos
        pop, eco, meio, tec = rodar_evento_json((pop, eco, meio, tec), evento_escolhido)
        
        # Aplica penalidades se houver seca ou crise ativa
        if seca != 0:
            print("! A SECA castiga o Meio Ambiente (-10) !")
            meio -= 10
            seca -= 1
            tempo_seca += 1
            
        if crise_hidro != 0:
            print("! A CRISE HÍDRICA irrita a População (-10) !")
            pop -= 10
            crise_hidro -= 1
            tempo_hidro += 1

# --- FUNÇÃO DE INTRODUÇÃO (THREAD) ---
def iniciar_jogo_thread():
    # Mensagens iniciais de boas-vindas
    print('BEM-VINDO BSB em colapso\n')
    print('Carregando banco de dados de eventos...\n')
    time.sleep(1) # Finge que está carregando
    
    input('Você é o gestor de Brasília. Aperte Enter para continuar.')

    print('\nSeu trabalho é equilibrar as 4 forças:\n Economia | População | Tecnologia | Meio Ambiente')
    input('Aperte Enter para iniciar o mandato.\n')

    # Inicia o jogo de verdade
    rodada()

# ============================================================================
# PARTE 4: INICIALIZAÇÃO (Onde tudo começa)
# ============================================================================

if __name__ == "__main__":
    app = ConsoleApp() # Cria a janela do aplicativo
    
    # Cria uma "Thread" (processo paralelo) para rodar o jogo sem travar a janela
    t = threading.Thread(target=iniciar_jogo_thread)
    t.daemon = True # Garante que o jogo feche se a janela fechar
    t.start() # Inicia o jogo
    
    app.mainloop() # Mantém a janela aberta desenhando na tela
