import customtkinter as ctk
import threading
import sys
import time
import random
import json
import os

# ============================================================================
# PARTE 1: A INTERFACE GRÁFICA (MANTIDA IGUAL)
# ============================================================================

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

class ConsoleApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Brasilia em colapso - APC EDITION")
        self.geometry("900x600")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.textbox = ctk.CTkTextbox(self, font=("Consolas", 16), text_color="#00FF00", fg_color="black")
        self.textbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.textbox.configure(state="disabled")

        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Digite aqui...", font=("Arial", 14))
        self.entry.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        self.entry.bind("<Return>", self.enviar_input_enter)

        self.btn_enviar = ctk.CTkButton(self.input_frame, text="Entra", command=self.enviar_input)
        self.btn_enviar.pack(side="right", padx=10)

        self.btn_nao = ctk.CTkButton(self.input_frame, text="rejeitar proposta (N)", width=80, fg_color="#c0392b", command=lambda: self.set_input_text("n"))
        self.btn_nao.pack(side="right", padx=5)

        self.btn_sim = ctk.CTkButton(self.input_frame, text="Aprovar proposta (S)", width=80, fg_color="#27ae60", command=lambda: self.set_input_text("s"))
        self.btn_sim.pack(side="right", padx=5)
        
     

        self.input_event = threading.Event()
        self.input_value = None

    def write(self, text):
        self.textbox.configure(state="normal")
        self.textbox.insert("end", text)
        self.textbox.see("end")
        self.textbox.configure(state="disabled")

    def flush(self):
        pass

    def custom_input(self, prompt=""):
        self.write(prompt)
        self.input_event.clear()
        self.input_event.wait()
        return self.input_value

    def set_input_text(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.enviar_input()

    def enviar_input_enter(self, event):
        self.enviar_input()

    def enviar_input(self):
        texto = self.entry.get()
        self.input_value = texto
        self.write(f"{texto}\n")
        self.entry.delete(0, "end")
        self.input_event.set()

app = None

# ============================================================================
# PARTE 2: REDIRECIONAMENTO DE IO
# ============================================================================

def print(*args, **kwargs):
    text = " ".join(map(str, args)) + kwargs.get("end", "\n")
    if app:
        app.write(text)
    else:
        sys.__stdout__.write(text)

def input(prompt=""):
    if app:
        return app.custom_input(prompt)
    else:
        return sys.__stdin__.readline().strip()

# ============================================================================
# PARTE 3: LÓGICA DO JOGO (ATUALIZADA PARA JSON)
# ============================================================================

# Funções de Game Over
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

# --- NOVA FUNÇÃO: CARREGAR O JSON ---
def carregar_eventos_do_arquivo():
    nome_arquivo = "eventos_500_narrativos.json"
    
    if not os.path.exists(nome_arquivo):
        print(f"ERRO CRÍTICO: O arquivo '{nome_arquivo}' não foi encontrado na pasta!")
        print("Certifique-se de que o arquivo .json está junto com este script.")
        return []
    
    try:
        with open(nome_arquivo, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            print(f"Sucesso! {len(dados)} eventos carregados.")
            return dados
    except Exception as e:
        print(f"Erro ao ler o JSON: {e}")
        return []

# --- NOVA FUNÇÃO: EXECUTAR UM EVENTO DO JSON ---
def rodar_evento_json(stats, evento_dict):
    pop, eco, meio, tec = stats
    
    global seca, crise_hidro

    # Exibe Título e Texto
    titulo = evento_dict.get("titulo", "Evento Sem Título")
    texto = evento_dict.get("texto", "...")
    
    print("="*50)
    print(f"{titulo.upper()}")
    print("="*50)
    print(f"{texto}\n")

    # Exibe prévia dos efeitos (Opcional, se quiser esconder, comente essas linhas)
    # print("Efeitos Estimados:")
    # print(f"SIM -> {evento_dict['sim']}")
    # print(f"NÃO -> {evento_dict['nao']}")

    decisao = input('Digite "Aprovar proposta" (Sim) ou "Rejeitar proposta" (Não): ').lower()
    while decisao not in 'sn':
        print('Entrada inválida.')
        decisao = input('Digite s ou n: ').lower()
    
    # Seleciona o dicionário de consequências
    consequencia = evento_dict['sim'] if decisao == 's' else evento_dict['nao']
    
    # Aplica mudanças nos status
    pop += consequencia.get('pop', 0)
    eco += consequencia.get('eco', 0)
    meio += consequencia.get('meio', 0)
    tec += consequencia.get('tec', 0)
    
    # Mostra mensagem de resultado se houver
    if 'msg' in consequencia:
        print(f"\n>> {consequencia['msg']}\n")
        time.sleep(1.5) # Pausa dramática
    
    # Verifica efeitos especiais (Se o JSON tiver essa chave)
    if 'efeito_especial' in consequencia:
        efeito = consequencia['efeito_especial']
        if efeito == 'seca':
            seca += 4
            print("ALERT: Período de Seca iniciado!")
        elif efeito == 'crise_hidrica':
            crise_hidro += 3
            print("ALERT: Crise Hídrica iniciada!")

    return pop, eco, meio, tec

# --- LÓGICA DE GAME OVER ---
def checar_game_over(pop, eco, meio, tec):
    morreu = False
    
    if pop <= 0: minPop(); morreu = True
    elif pop >= 100: maxPop(); morreu = True
    
    if eco <= 0: minEco(); morreu = True
    elif eco >= 100: maxEco(); morreu = True
    
    if meio <= 0: minMeio(); morreu = True
    elif meio >= 100: maxMeio(); morreu = True
    
    if tec <= 0: minTec(); morreu = True
    elif tec >= 100: maxTec(); morreu = True
    
    if morreu:
        print("\n--- FIM DE JOGO ---")
        print("Reinicie o programa para tentar novamente.")
        while True:
            time.sleep(1)

# --- LOOP PRINCIPAL ---
def rodada():
    pop = eco = meio = tec = 50
    
    global seca, crise_hidro
    tempo_seca = 0
    seca = 0
    tempo_hidro = 0
    crise_hidro = 0
    
    # CARREGA OS EVENTOS DO ARQUIVO AQUI
    lista_de_eventos = carregar_eventos_do_arquivo()
    
    if not lista_de_eventos:
        print("Não é possível iniciar o jogo sem eventos.")
        return

    while True:
        # HUD
        print(f'\n[ POP: {pop} | ECO: {eco} | TEC: {tec} | AMB: {meio} ]')
        
        # Efeitos de Clima
        if tempo_seca == 4:
            input('>>> Chuva! A seca finalmente acabou! (Enter)\n')
            tempo_seca -= 4
            
        if tempo_hidro == 3:
            input('>>> O reservatório encheu! Fim do racionamento! (Enter)\n')
            tempo_hidro -= 3

        checar_game_over(pop, eco, meio, tec)
        
        # Sorteia um evento do JSON carregado
        evento_escolhido = random.choice(lista_de_eventos)
        
        # Executa a função genérica
        pop, eco, meio, tec = rodar_evento_json((pop, eco, meio, tec), evento_escolhido)
        
        # Aplica penalidades globais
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

def iniciar_jogo_thread():
    print('BEM-VINDO BSB em colapso\n')
    print('Carregando banco de dados de eventos...\n')
    time.sleep(1)
    
    input('Você é o gestor de Brasília. Aperte Enter para continuar.')

    print('\nSeu trabalho é equilibrar as 4 forças:\n Economia | População | Tecnologia | Meio Ambiente')
    input('Aperte Enter para iniciar o mandato.\n')

    rodada()

# ============================================================================
# PARTE 4: INICIALIZAÇÃO
# ============================================================================

if __name__ == "__main__":
    app = ConsoleApp()
    
    t = threading.Thread(target=iniciar_jogo_thread)
    t.daemon = True 
    t.start()
    
    app.mainloop()