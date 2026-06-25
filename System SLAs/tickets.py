from flask import Blueprint, render_template
from config import redmine

tickets_bp = Blueprint('tickets', __name__, url_prefix='/tickets')

@tickets_bp.route('/get_data/<int:ticket_id>')
def get_ticket_data(ticket_id):
    try:
        issue = redmine.issue.get(ticket_id)
        # Montamos o dicionário
        context = {
            "id": issue.id,
            "subject": issue.subject,
            "status": issue.status.name if hasattr(issue, 'status') else "N/A",
            "priority": issue.priority.name if hasattr(issue, 'priority') else "N/A",
            "author": issue.author.name if hasattr(issue, 'author') else "N/A",
            "description": issue.description or "Sem descrição."
        }
        return render_template('ticket_view.html', issue=context)
    except Exception as e:
        return f"<p style='color:red;'>Erro: {str(e)}</p>"