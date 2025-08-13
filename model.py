import os
import sys
import datetime
import base64
import pandas as pd
import requests
import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

class EnvioModel:
    def __init__(self):
        # Define o caminho base (executável ou desenvolvimento)
        self.BASE_DIR = self._get_base_path()
        
        # Configura os caminhos dos arquivos
        self.arquivo_config = os.path.join(self.BASE_DIR, "config.json")
        self.pasta_relatorios = os.path.join(self.BASE_DIR, "Relatorios")
        
        # Garante que a pasta de relatórios existe
        os.makedirs(self.pasta_relatorios, exist_ok=True)
        
        # Configurações da API (mantidas como antes)
        self.API_URL = ""
        self.API_TOKEN = ""
        self.SERVICE_ID = ""
        
        # Inicializa variáveis
        self.csv_path = ""
        self.pasta_pdfs = ""
        self.relatorio_path = ""
        self.agendamentos = []
        
        # Carrega as configurações
        self.carregar_config()

    def _get_base_path(self):
        """Retorna o diretório base do projeto (executável ou desenvolvimento)."""
        if getattr(sys, 'frozen', False):  # Executável empacotado
            return os.path.dirname(sys.executable)
        else:  # Em desenvolvimento
            return os.path.dirname(os.path.abspath(__file__))

    def enviar_pdf_para_cliente(self, numero, nome_arquivo):
        caminho = os.path.join(self.pasta_pdfs, nome_arquivo)
        if not os.path.exists(caminho):
            return "Arquivo não encontrado"

        with open(caminho, "rb") as f:
            base64_pdf = base64.b64encode(f.read()).decode("utf-8")

        payload = {
            "number": numero,
            "serviceId": self.SERVICE_ID,
            "text": "Prezado(a),Segue em anexo o boleto para pagamento referente ao serviço contratado. Solicita-se a gentileza de efetuar o pagamento até a data de vencimento para evitar encargos adicionais. Em caso de dúvidas, favor entrar em contato. Atenciosamente.",
            "dontOpenTicket": True,
            "origin": "bot",
            "file": {
                "base64": base64_pdf,
                "mimetype": "application/pdf",
                "name": nome_arquivo
            }
        }

        headers = {
            "Authorization": f"Bearer {self.API_TOKEN}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(self.API_URL, json=payload, headers=headers)
            if response.status_code == 200:
                return "Enviado com sucesso"
            else:
                return f"Erro: {response.status_code}"
        except Exception as e:
            return f"Falha na requisição: {str(e)}"

    def gerar_relatorio_pdf(self, lista_resultados):
        os.makedirs(self.pasta_relatorios, exist_ok=True)
        agora = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.relatorio_path = os.path.join(self.pasta_relatorios, f"relatorio_envio_{agora}.pdf")
        
        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(self.relatorio_path, pagesize=A4)
        elementos = []

        elementos.append(Paragraph("Relatório de Envio", styles["Heading1"]))
        elementos.append(Spacer(1, 12))

        for linha in lista_resultados:
            elementos.append(Paragraph(linha, styles["Normal"]))
            elementos.append(Spacer(1, 6))

        doc.build(elementos)
        return self.relatorio_path

    def processar_envios(self):
        if not self.csv_path or not self.pasta_pdfs:
            return None, "Por favor, selecione o arquivo .CSV e a pasta dos Boletos."

        df = pd.read_csv(self.csv_path)
        relatorio = []
        
        for _, row in df.iterrows():
            numero = str(row["numero"])
            arquivo = row["arquivo"]
            if not numero.startswith("+"):
                numero = "+55" + numero.lstrip("0")

            status = self.enviar_pdf_para_cliente(numero, arquivo)
            relatorio.append(f"Número: {numero} | Arquivo: {arquivo} | Status: {status}")

        caminho_relatorio = self.gerar_relatorio_pdf(relatorio)
        return len(df), f"Todos os envios foram processados.\nRelatório salvo em: {caminho_relatorio}"

    def salvar_config(self):
        try:
            dados = {
                "csv_path": self.csv_path,
                "pasta_pdfs": self.pasta_pdfs,
                "agendamentos": [dt.isoformat() for dt in self.agendamentos]
            }
            with open(self.arquivo_config, "w") as f:
                json.dump(dados, f)
        except Exception as e:
            print(f"Erro ao salvar configurações: {e}")

    def carregar_config(self):
        if os.path.exists(self.arquivo_config):
            try:
                with open(self.arquivo_config, "r") as f:
                    dados = json.load(f)
                    self.csv_path = dados.get("csv_path", "")
                    self.pasta_pdfs = dados.get("pasta_pdfs", "")
                    self.agendamentos = [
                        datetime.datetime.fromisoformat(s)
                        for s in dados.get("agendamentos", [])
                    ]
                    self.agendamentos.sort()
            except Exception as e:
                print(f"Erro ao carregar configurações: {e}")
                self.agendamentos = []
        else:
            self.agendamentos = []
