import io
from flask import Flask, render_template, send_file, abort
from datetime import timedelta
import pandas as pd
import time
from openpyxl import load_workbook
from config import redmine

app = Flask(__name__)

cache = {"data": pd.DataFrame(), "last_update": 0}

def carregar_dados_redmine():
    # Cache de 5 minutos
    if time.time() - cache["last_update"] < 300 and not cache["data"].empty:
        return cache["data"]
        
    try:
        # Importante: incluir 'journals' e 'attachments' para os dados extras
        issues = redmine.issue.filter(status_id='*', include='journals,attachments', limit=500)
        data = []
        for issue in issues:
            # Cálculos de datas com segurança
            dt_alt = issue.updated_on - timedelta(hours=3) if hasattr(issue, 'updated_on') else None
            dt_cri = issue.created_on - timedelta(hours=3) if hasattr(issue, 'created_on') else None
            
            # Busca do autor da última atualização no histórico (journals)
            journals = list(issue.journals) if hasattr(issue, 'journals') else []
            ultima_att = journals[-1].user.name if journals else (issue.author.name if hasattr(issue, 'author') else 'N/A')
            
            # Arquivos anexados
            arquivos = ", ".join([a.filename for a in issue.attachments]) if hasattr(issue, 'attachments') else "Nenhum"

            data.append({
                'id': issue.id,
                'projeto': issue.project.name if hasattr(issue, 'project') else 'Sem Projeto',
                'assunto': issue.subject or 'Sem Assunto',
                'status': issue.status.name if hasattr(issue, 'status') else 'Sem Status',
                'prioridade': issue.priority.name if hasattr(issue, 'priority') else 'Normal',
                'responsavel': issue.assigned_to.name if hasattr(issue, 'assigned_to') else 'Sem Responsável',
                'data_alt': dt_alt.strftime('%d/%m/%Y') if dt_alt else 'N/A',
                'hora_alt': dt_alt.strftime('%H:%M') if dt_alt else 'N/A',
                'estimado': getattr(issue, 'estimated_hours', 0) or 0,
                'gasto': issue.spent_hours if hasattr(issue, 'spent_hours') else 0,
                'tipo': issue.tracker.name if hasattr(issue, 'tracker') else 'Tarefa',
                'titulo': issue.subject or 'Sem Título',
                'atribuido_para': issue.assigned_to.name if hasattr(issue, 'assigned_to') else 'Ninguém',
                'alterado_em': dt_alt.strftime('%d/%m/%Y %H:%M') if dt_alt else 'N/A',
                'autor': issue.author.name if hasattr(issue, 'author') else 'Desconhecido',
                'categoria': issue.category.name if hasattr(issue, 'category') else 'Sem Categoria',
                'criado_em': dt_cri.strftime('%d/%m/%Y %H:%M') if dt_cri else 'N/A',
                'ultima_att_por': ultima_att,
                'arquivos': arquivos
              })
            
        df = pd.DataFrame(data)
        cache["data"] = df
        cache["last_update"] = time.time()
        return df
    except Exception as e:
        print(f"Erro no Redmine: {e}")
        return pd.DataFrame()

@app.route('/')
def index():
    df = carregar_dados_redmine()
    issues = df.to_dict('records')
    return render_template('index.html', issues=issues)

@app.route('/exportar-dashboard')
def exportar_dashboard():
    try:
        # 1. Carrega os dados atuais da aplicação
        df = carregar_dados_redmine()
        if df.empty:
            return "Nenhum dado disponível para exportar.", 404

        # 2. Cria o arquivo em memória
        output = io.BytesIO()
        writer = pd.ExcelWriter(output, engine='xlsxwriter')
        
        # 3. Exporta para a aba 'Dados'
        df.to_excel(writer, sheet_name='Dados', index=False)
        
        # 4. Finaliza o arquivo
        writer.close()
        output.seek(0)
        
        return send_file(
            output, 
            download_name="Dashboard_Tickets.xlsx", 
            as_attachment=True,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        print(f"Erro na exportação: {e}")
        return "Erro interno ao gerar o arquivo.", 500

if __name__ == '__main__':
    app.run(debug=True)