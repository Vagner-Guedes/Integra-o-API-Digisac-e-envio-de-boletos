from tkinter import filedialog
import os
import datetime

class EnvioController:
    def __init__(self, root):
        from model import EnvioModel
        from view import EnvioView

        self.root = root
        self.model = EnvioModel()
        self.view = EnvioView(root, self)

        # Preenche a interface com caminhos salvos
        if self.model.csv_path:
            self.view.atualizar_caminho_csv(self.model.csv_path)
        if self.model.pasta_pdfs:
            self.view.atualizar_caminho_pasta(self.model.pasta_pdfs)

        self.atualizar_lista_agendamentos()
        self.checar_agendamentos()

    def selecionar_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if path:
            self.model.csv_path = path
            self.view.atualizar_caminho_csv(path)
            self.model.salvar_config()

    def selecionar_pasta(self):
        path = filedialog.askdirectory()
        if path:
            self.model.pasta_pdfs = path
            self.view.atualizar_caminho_pasta(path)
            self.model.salvar_config()

    def processar_envios(self):
        total, mensagem = self.model.processar_envios()

        if total is None:
            self.view.atualizar_status(mensagem, "red")
            return

        self.view.atualizar_progresso(0, total)
        self.view.atualizar_status("Processando envios...", "black")
        self.view.atualizar_progresso(total)
        self.view.atualizar_status(mensagem, "green")
        self.view.habilitar_botao_relatorio(True)
        self.model.salvar_config()

    def abrir_pasta_relatorios(self):
        caminho = self.model.pasta_relatorios
        if os.path.exists(caminho):
            try:
                os.startfile(caminho)  # Windows
            except AttributeError:
                # macOS / Linux
                if os.name == "posix":
                    try:
                        import subprocess
                        if "darwin" in os.uname().sysname.lower():
                            subprocess.call(["open", caminho])
                        else:
                            subprocess.call(["xdg-open", caminho])
                    except Exception:
                        pass

    # -------- Agendamento (Popup) --------
    def mostrar_agendamento(self):
        self.view.abrir_popup_agendamento()

    def confirmar_agendamento_popup(self, data_str, hora_str, editar_indice=None):
        try:
            data = datetime.datetime.strptime(data_str + " " + hora_str, "%d/%m/%Y %H:%M")
            if data < datetime.datetime.now():
                self.view.atualizar_status("Agendamento no passado não é permitido.", "red")
                return

            if editar_indice is not None:
                self.model.agendamentos[editar_indice] = data
            else:
                self.model.agendamentos.append(data)

            self.model.agendamentos.sort()
            self.model.salvar_config()
            self.atualizar_lista_agendamentos()
            self.view.atualizar_status("Agendamento salvo.", "green")
        except ValueError:
            self.view.atualizar_status("Formato de data/hora inválido.", "red")

    def atualizar_lista_agendamentos(self):
        lista_formatada = [dt.strftime("%d/%m/%Y %H:%M") for dt in self.model.agendamentos]
        self.view.atualizar_lista_agendamentos(lista_formatada)

    def checar_agendamentos(self):
        agora = datetime.datetime.now()
        enviados = []

        for agendamento in list(self.model.agendamentos):
            if agendamento <= agora:
                self.processar_envios()
                enviados.append(agendamento)

        # Remove agendamentos processados
        for ag in enviados:
            if ag in self.model.agendamentos:
                self.model.agendamentos.remove(ag)

        self.model.salvar_config()
        self.atualizar_lista_agendamentos()
        self.root.after(60000, self.checar_agendamentos)

    def editar_agendamento(self, index):
        if 0 <= index < len(self.model.agendamentos):
            dt = self.model.agendamentos[index]
            self.view.abrir_popup_agendamento(dt.date(), dt.strftime("%H:%M"), editar_indice=index)

    def excluir_agendamento(self, index):
        if 0 <= index < len(self.model.agendamentos):
            del self.model.agendamentos[index]
            self.model.salvar_config()
            self.atualizar_lista_agendamentos()
            self.view.atualizar_status("Agendamento excluído.", "green")

 