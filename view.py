import tkinter as tk
from tkinter import ttk, font as tkfont
from tkcalendar import Calendar
import datetime
import os

class EnvioView:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller

        # Janela inicial - tamanho fixo
        self.root.title("Envio de Boletos via Digisac")
        self.root.geometry("900x600")
        self.root.resizable(False, False)
        self.root.minsize(900, 600)
        self.root.maxsize(900, 600)

        # Ícone da janela (.ico na mesma pasta)
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "icone.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
            else:
                print(f"[Aviso] Ícone não encontrado: {icon_path}")
        except Exception as e:
            print(f"[Erro] Não foi possível carregar o ícone: {e}")

        self.editar_indice = None
        self.agendamento_popup = None

        self.setup_ui()

    def setup_ui(self):
        # Frame principal (horizontal dividido)
        self.main_container = tk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Lado esquerdo (controles principais)
        self.left_frame = tk.Frame(self.main_container)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Lado direito (agendamento) - largura fixa
        self.right_frame = tk.Frame(self.main_container, relief=tk.GROOVE, borderwidth=1, width=300)
        self.right_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        self.right_frame.pack_propagate(False)  # Mantém a largura fixa

        # Título
        title_font = tkfont.Font(family='Helvetica', size=14, weight='bold')
        self.title_label = tk.Label(self.left_frame, text="ENVIO DE BOLETOS VIA DIGISAC", font=title_font, fg='#003366', pady=10)
        self.title_label.pack()

        ttk.Separator(self.left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)

        # Seção CSV
        self.csv_frame = tk.LabelFrame(self.left_frame, text="Arquivo CSV")
        self.csv_frame.pack(fill=tk.X, pady=5)
        tk.Label(self.csv_frame, text="Selecione o arquivo .CSV:").pack(pady=(5, 0))
        tk.Button(self.csv_frame, text="Escolher arquivo .CSV", command=self.controller.selecionar_csv).pack()
        self.label_csv_path = tk.Label(self.csv_frame, text="", wraplength=450, anchor="w", justify="left")
        self.label_csv_path.pack(pady=(0, 5), fill=tk.X)

        # Pasta PDFs
        self.pdf_frame = tk.LabelFrame(self.left_frame, text="Pasta dos Boletos")
        self.pdf_frame.pack(fill=tk.X, pady=5)
        tk.Label(self.pdf_frame, text="Selecione a pasta dos Boletos:").pack(pady=(5, 0))
        tk.Button(self.pdf_frame, text="Escolher Pasta", command=self.controller.selecionar_pasta).pack()
        self.label_pasta_path = tk.Label(self.pdf_frame, text="", wraplength=450, anchor="w", justify="left")
        self.label_pasta_path.pack(pady=(0, 5), fill=tk.X)

        # Controle
        self.control_frame = tk.LabelFrame(self.left_frame, text="Controle")
        self.control_frame.pack(fill=tk.X, pady=5)
        tk.Button(self.control_frame, text="Iniciar Envios", command=self.controller.processar_envios).pack(pady=5)
        self.progresso_bar = ttk.Progressbar(self.control_frame, length=400)
        self.progresso_bar.pack(pady=5)
        self.botao_abrir_pasta = tk.Button(self.control_frame, text="Abrir Pasta de Relatórios", command=self.controller.abrir_pasta_relatorios, state=tk.DISABLED)
        self.botao_abrir_pasta.pack(pady=5)

        # Status
        self.status_frame = tk.LabelFrame(self.left_frame, text="Status")
        self.status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.label_status = tk.Label(self.status_frame, text="", wraplength=450, justify=tk.LEFT, anchor="nw")
        self.label_status.pack(pady=10, padx=5, fill=tk.BOTH, expand=True)

        # --------------------
        # AGENDAMENTO - Right
        # --------------------
        self.btn_adicionar_agendamento = tk.Button(self.right_frame, text="+ Adicionar Agendamento", command=self.controller.mostrar_agendamento)
        self.btn_adicionar_agendamento.pack(pady=10, padx=8, anchor="n", fill=tk.X)

        # Frame com scroll para lista
        self.frame_lista = tk.Frame(self.right_frame)
        self.frame_lista.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0,10))

        # Canvas + Scrollbar
        self.canvas = tk.Canvas(self.frame_lista, highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.frame_lista, orient="vertical", command=self.canvas.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Frame interno para os itens
        self.lista_agendamentos_frame = tk.Frame(self.canvas)
        self.window_id = self.canvas.create_window((0,0), window=self.lista_agendamentos_frame, anchor="nw")

        # Ajustes de tamanho/scroll
        def _on_frame_configure(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.lista_agendamentos_frame.bind("<Configure>", _on_frame_configure)

        def _on_canvas_configure(event):
            self.canvas.itemconfig(self.window_id, width=event.width)
        self.canvas.bind("<Configure>", _on_canvas_configure)

        # Suporte ao scroll do mouse
        def _on_mousewheel(event):
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Win/Mac
        self.canvas.bind_all("<Button-4>", _on_mousewheel)    # Linux up
        self.canvas.bind_all("<Button-5>", _on_mousewheel)    # Linux down

        self.agendamento_widgets = []

    # --------------------------
    # Métodos públicos para controller
    # --------------------------
    def atualizar_status(self, mensagem, cor="black"):
        self.label_status.config(text=mensagem, fg=cor)

    def atualizar_progresso(self, valor, maximo=None):
        if maximo:
            self.progresso_bar["maximum"] = maximo
        self.progresso_bar["value"] = valor
        self.root.update_idletasks()

    def habilitar_botao_relatorio(self, habilitar=True):
        self.botao_abrir_pasta.config(state=tk.NORMAL if habilitar else tk.DISABLED)

    def atualizar_caminho_csv(self, caminho):
        self.label_csv_path.config(text=caminho)

    def atualizar_caminho_pasta(self, caminho):
        self.label_pasta_path.config(text=caminho)

    def atualizar_lista_agendamentos(self, agendamentos):
        for widget in self.agendamento_widgets:
            widget.destroy()
        self.agendamento_widgets.clear()

        for i, texto in enumerate(agendamentos):
            frame = tk.Frame(self.lista_agendamentos_frame, relief=tk.GROOVE, borderwidth=1, pady=4, padx=6)
            frame.pack(fill=tk.X, pady=4, padx=4)

            # Data/hora à esquerda
            label = tk.Label(frame, text=texto, anchor="w")
            label.pack(side=tk.LEFT, fill=tk.X, expand=True)

            # Botões à direita
            btn_frame = tk.Frame(frame)
            btn_frame.pack(side=tk.RIGHT, anchor="e")

            btn_editar = tk.Button(btn_frame, text="Editar", width=6, command=lambda idx=i: self.controller.editar_agendamento(idx))
            btn_editar.pack(side=tk.LEFT, padx=(0,4))

            btn_excluir = tk.Button(btn_frame, text="Excluir", width=6, command=lambda idx=i: self.controller.excluir_agendamento(idx))
            btn_excluir.pack(side=tk.LEFT)

            self.agendamento_widgets.append(frame)

        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    # --------------------------
    # POPUP de agendamento
    # --------------------------
    def abrir_popup_agendamento(self, data_inicial=None, hora_inicial="08:00", editar_indice=None):
        if self.agendamento_popup and tk.Toplevel.winfo_exists(self.agendamento_popup):
            try:
                self.agendamento_popup.focus()
            except:
                pass
            return

        popup = tk.Toplevel(self.root)
        self.agendamento_popup = popup
        popup.title("Agendar Envio")
        popup.transient(self.root)
        popup.grab_set()
        popup.resizable(False, False)

        # Centraliza
        w, h = 340, 360
        root_x = self.root.winfo_rootx()
        root_y = self.root.winfo_rooty()
        root_w = self.root.winfo_width()
        root_h = self.root.winfo_height()
        pos_x = root_x + (root_w - w) // 2
        pos_y = root_y + (root_h - h) // 2
        popup.geometry(f"{w}x{h}+{pos_x}+{pos_y}")

        frm = tk.Frame(popup, padx=10, pady=10)
        frm.pack(fill=tk.BOTH, expand=True)

        cal = Calendar(frm, selectmode="day", date_pattern="dd/mm/yyyy")
        cal.pack(pady=(0,8), fill=tk.X)

        if data_inicial:
            try:
                cal.selection_set(data_inicial)
            except Exception:
                pass

        tk.Label(frm, text="Digite o horário (HH:MM):").pack(anchor="w")
        horario_entry = tk.Entry(frm)
        horario_entry.insert(0, hora_inicial if hora_inicial else "08:00")
        horario_entry.pack(pady=(2,8), fill=tk.X)

        confirm_cancel_frame = tk.Frame(frm)
        confirm_cancel_frame.pack(pady=6)

        def confirmar():
            data_str = cal.get_date()
            hora_str = horario_entry.get()
            try:
                self.controller.confirmar_agendamento_popup(data_str, hora_str, editar_indice)
            finally:
                try:
                    popup.grab_release()
                except:
                    pass
                popup.destroy()
                self.agendamento_popup = None

        def cancelar():
            try:
                popup.grab_release()
            except:
                pass
            popup.destroy()
            self.agendamento_popup = None

        tk.Button(confirm_cancel_frame, text="Confirmar", command=confirmar).pack(side=tk.LEFT, padx=6)
        tk.Button(confirm_cancel_frame, text="Cancelar", command=cancelar).pack(side=tk.LEFT, padx=6)

    # Compatibilidade com chamadas antigas
    def mostrar_widgets_agendamento(self):
        self.abrir_popup_agendamento()

    def ocultar_widgets_agendamento(self):
        if self.agendamento_popup and tk.Toplevel.winfo_exists(self.agendamento_popup):
            try:
                self.agendamento_popup.destroy()
            except:
                pass
            self.agendamento_popup = None
        self.editar_indice = None
