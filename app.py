"""
Interface Web Futuriste - Assistant Juridique IA
Chatbot élégant avec détails complets des documents sources
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
from datetime import datetime
from loguru import logger
import sys
import json

# Supprimer les logs console pour interface propre
logger.remove()
logger.add(sys.stderr, level="ERROR")

from graph_rag import GraphRAGSystem

# Initialiser le système
rag_system = GraphRAGSystem()

# Initialiser l'app Dash avec thème futuriste
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True
)

app.title = "Assistant Juridique IA · Graph-RAG"

# CSS futuriste personnalisé avec animations
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                background: #0a0e27;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                color: #e2e8f0;
                overflow-x: hidden;
                overflow-y: auto;
            }

            /* SUPPRIMER LA BARRE PLOTLY */
            ._dash-undo-redo,
            .dash-debug-menu,
            .dash-callback-error,
            div[data-dash-is-loading],
            ._dash-loading-callback {
                display: none !important;
            }

            /* Masquer barre d'outils dev */
            #_dash-app-content > div:first-child {
                display: none !important;
            }

            /* Animated background gradient */
            body::before {
                content: '';
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background:
                    radial-gradient(circle at 20% 50%, rgba(56, 189, 248, 0.08) 0%, transparent 50%),
                    radial-gradient(circle at 80% 80%, rgba(139, 92, 246, 0.08) 0%, transparent 50%);
                animation: breathe 10s ease-in-out infinite;
                pointer-events: none;
                z-index: 0;
            }

            @keyframes breathe {
                0%, 100% { opacity: 0.4; }
                50% { opacity: 0.7; }
            }

            #react-entry-point {
                position: relative;
                z-index: 1;
            }

            /* Header compact et élégant */
            .header {
                text-align: center;
                padding: 1.5rem 0 1rem 0;
                background: linear-gradient(180deg, rgba(56, 189, 248, 0.03) 0%, transparent 100%);
                border-bottom: 1px solid rgba(56, 189, 248, 0.1);
                margin-bottom: 1rem;
                position: sticky;
                top: 0;
                backdrop-filter: blur(10px);
                z-index: 100;
            }

            .header h1 {
                font-size: 1.8rem;
                font-weight: 400;
                background: linear-gradient(135deg, #38bdf8 0%, #8b5cf6 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.25rem;
                letter-spacing: 0.5px;
            }

            .header p {
                color: #64748b;
                font-size: 0.85rem;
                font-weight: 300;
            }

            /* Chat container optimisé */
            .chat-container {
                max-width: 900px;
                margin: 0 auto;
                padding: 0 1.5rem 1.5rem 1.5rem;
                min-height: calc(100vh - 250px);
            }

            #chat-history {
                background: transparent;
                border: none;
                padding: 0.5rem 0;
                margin-bottom: 1rem;
            }

            /* Message bubbles */
            .message-user {
                background: linear-gradient(135deg, rgba(56, 189, 248, 0.12), rgba(56, 189, 248, 0.06));
                border: 1px solid rgba(56, 189, 248, 0.25);
                border-radius: 18px;
                padding: 1rem 1.25rem;
                margin-bottom: 0.75rem;
                animation: slideInRight 0.25s ease-out;
            }

            .message-ai {
                background: linear-gradient(135deg, rgba(139, 92, 246, 0.1), rgba(139, 92, 246, 0.04));
                border: 1px solid rgba(139, 92, 246, 0.2);
                border-radius: 18px;
                padding: 1.25rem;
                margin-bottom: 1.5rem;
                animation: slideInLeft 0.25s ease-out;
            }

            @keyframes slideInRight {
                from {
                    opacity: 0;
                    transform: translateX(15px);
                }
                to {
                    opacity: 1;
                    transform: translateX(0);
                }
            }

            @keyframes slideInLeft {
                from {
                    opacity: 0;
                    transform: translateX(-15px);
                }
                to {
                    opacity: 1;
                    transform: translateX(0);
                }
            }

            .message-header {
                display: flex;
                align-items: center;
                gap: 0.6rem;
                margin-bottom: 0.6rem;
                font-weight: 500;
                font-size: 0.9rem;
            }

            .message-content {
                color: #cbd5e1;
                line-height: 1.65;
                font-size: 0.95rem;
            }

            .confidence-badge {
                display: inline-block;
                padding: 0.2rem 0.65rem;
                border-radius: 10px;
                font-size: 0.7rem;
                font-weight: 600;
                margin-left: auto;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }

            .confidence-high {
                background: rgba(16, 185, 129, 0.18);
                color: #10b981;
                border: 1px solid rgba(16, 185, 129, 0.3);
            }

            .confidence-medium {
                background: rgba(251, 191, 36, 0.18);
                color: #fbbf24;
                border: 1px solid rgba(251, 191, 36, 0.3);
            }

            .confidence-low {
                background: rgba(239, 68, 68, 0.18);
                color: #ef4444;
                border: 1px solid rgba(239, 68, 68, 0.3);
            }

            /* Source documents */
            .sources-section {
                margin-top: 1.25rem;
                padding-top: 1.25rem;
                border-top: 1px solid rgba(139, 92, 246, 0.15);
            }

            .sources-header {
                color: #8b5cf6;
                font-size: 0.8rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 1.2px;
                margin-bottom: 0.85rem;
                display: flex;
                align-items: center;
                gap: 0.45rem;
            }

            .document-card {
                background: rgba(15, 23, 42, 0.5);
                border: 1px solid rgba(56, 189, 248, 0.15);
                border-radius: 10px;
                padding: 0.9rem;
                margin-bottom: 0.65rem;
                transition: all 0.2s ease;
            }

            .document-card:hover {
                border-color: rgba(56, 189, 248, 0.4);
                transform: translateY(-1px);
                box-shadow: 0 6px 20px rgba(56, 189, 248, 0.12);
            }

            .document-header {
                display: flex;
                justify-content: space-between;
                align-items: start;
                margin-bottom: 0.45rem;
            }

            .document-title {
                color: #38bdf8;
                font-weight: 500;
                font-size: 0.85rem;
                flex: 1;
            }

            .document-celex {
                color: #8b5cf6;
                font-family: 'Courier New', monospace;
                font-size: 0.7rem;
                background: rgba(139, 92, 246, 0.08);
                padding: 0.2rem 0.45rem;
                border-radius: 5px;
                margin-left: 0.85rem;
            }

            .document-preview {
                color: #94a3b8;
                font-size: 0.8rem;
                line-height: 1.5;
                margin-top: 0.45rem;
                padding-left: 0.65rem;
                border-left: 2px solid rgba(56, 189, 248, 0.25);
            }

            .document-meta {
                display: flex;
                gap: 0.85rem;
                margin-top: 0.65rem;
                font-size: 0.7rem;
                color: #64748b;
            }

            .meta-item {
                display: flex;
                align-items: center;
                gap: 0.3rem;
            }

            /* Input area - sticky au bas */
            .input-container {
                position: sticky;
                bottom: 0;
                background: linear-gradient(180deg, transparent 0%, rgba(10, 14, 39, 0.95) 15%, #0a0e27 100%);
                padding: 1.5rem 0 0.75rem 0;
                max-width: 900px;
                margin: 0 auto;
                backdrop-filter: blur(15px);
                border-top: 1px solid rgba(56, 189, 248, 0.08);
            }

            .form-control-lg {
                background: rgba(15, 23, 42, 0.85) !important;
                border: 1px solid rgba(56, 189, 248, 0.25) !important;
                color: #e2e8f0 !important;
                border-radius: 14px !important;
                padding: 0.9rem 1.25rem !important;
                font-size: 0.95rem !important;
                backdrop-filter: blur(10px);
                transition: all 0.3s ease !important;
            }

            .form-control-lg:focus {
                border-color: #38bdf8 !important;
                box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.08) !important;
                background: rgba(15, 23, 42, 0.95) !important;
            }

            .form-control-lg::placeholder {
                color: #64748b !important;
            }

            .btn-send {
                background: linear-gradient(135deg, #38bdf8, #8b5cf6) !important;
                border: none !important;
                border-radius: 14px !important;
                padding: 0 1.75rem !important;
                font-weight: 600 !important;
                font-size: 0.9rem !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 14px rgba(56, 189, 248, 0.25);
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }

            .btn-send:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(56, 189, 248, 0.4);
            }

            .btn-send:active {
                transform: translateY(0);
            }

            /* Empty state */
            .empty-state {
                text-align: center;
                padding: 3rem 1.5rem;
                color: #64748b;
            }

            .empty-state i {
                font-size: 3.5rem;
                margin-bottom: 1.25rem;
                opacity: 0.25;
                background: linear-gradient(135deg, #38bdf8, #8b5cf6);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            }

            .empty-state h3 {
                color: #94a3b8;
                font-weight: 400;
                font-size: 1.1rem;
                margin-bottom: 0.4rem;
            }

            .empty-state p {
                font-size: 0.85rem;
                color: #64748b;
            }

            /* Loading spinner */
            .loading {
                text-align: center;
                padding: 0.75rem;
                color: #38bdf8;
            }

            /* Scrollbar */
            ::-webkit-scrollbar {
                width: 6px;
            }

            ::-webkit-scrollbar-track {
                background: rgba(15, 23, 42, 0.2);
            }

            ::-webkit-scrollbar-thumb {
                background: rgba(56, 189, 248, 0.25);
                border-radius: 3px;
            }

            ::-webkit-scrollbar-thumb:hover {
                background: rgba(56, 189, 248, 0.4);
            }

            /* Responsive */
            @media (max-width: 768px) {
                .header h1 {
                    font-size: 1.4rem;
                }

                .chat-container {
                    padding: 0 1rem 1rem 1rem;
                }

                .document-card {
                    padding: 0.75rem;
                }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# ============================================================================
# LAYOUT
# ============================================================================

app.layout = html.Div([
    # Header compact
    html.Div([
        html.H1([
            html.I(className="fas fa-brain me-2"),
            "Assistant Juridique IA"
        ]),
        html.P("Système Graph-RAG · Documents juridiques UE")
    ], className="header"),

    # Chat container
    html.Div([
        # Historique de conversation
        html.Div(
            id="chat-history",
            style={"minHeight": "200px"},
            children=[
                html.Div([
                    html.I(className="fas fa-sparkles"),
                    html.H3("Posez vos questions juridiques"),
                    html.P("Propulsé par Graph-RAG et modèles NLP avancés")
                ], className="empty-state")
            ]
        ),

        # Zone de saisie - sticky
        html.Div([
            dbc.InputGroup([
                dbc.Input(
                    id="user-input",
                    placeholder="Posez une question sur les documents juridiques UE...",
                    type="text",
                    className="form-control-lg",
                    n_submit=0
                ),
                dbc.Button(
                    [html.I(className="fas fa-paper-plane me-2"), "Envoyer"],
                    id="send-button",
                    className="btn-send",
                    n_clicks=0
                ),
            ], style={"marginBottom": "0.5rem"}),

            # Indicateur de chargement
            dbc.Spinner(
                html.Div(id="loading-output"),
                color="primary",
                type="border",
                size="sm"
            )
        ], className="input-container")
    ], className="chat-container"),

    # Store caché pour la conversation
    dcc.Store(id='conversation-store', data=[])
], style={"minHeight": "100vh"})

# ============================================================================
# CALLBACKS
# ============================================================================

@app.callback(
    [Output("chat-history", "children"),
     Output("user-input", "value"),
     Output("loading-output", "children"),
     Output("conversation-store", "data")],
    [Input("send-button", "n_clicks"),
     Input("user-input", "n_submit")],
    [State("user-input", "value"),
     State("conversation-store", "data")],
    prevent_initial_call=True
)
def handle_question(send_clicks, input_submit, user_input, conversation):
    """Gérer les questions de l'utilisateur et générer les réponses avec détails des sources"""

    if not user_input or not user_input.strip():
        return dash.no_update, "", "", conversation

    # Obtenir réponse du système RAG
    try:
        response = rag_system.answer_question(user_input)

        # Mettre à jour la conversation
        conversation.append({
            "timestamp": datetime.now().isoformat(),
            "question": user_input,
            "answer": response["answer"],
            "confidence": response["confidence"],
            "sources": response.get("sources", [])
        })

        # Construire l'interface de chat avec détails complets
        chat_elements = []

        for item in conversation:
            # Bulle question utilisateur
            chat_elements.append(
                html.Div([
                    html.Div([
                        html.I(className="fas fa-user-circle", style={"color": "#38bdf8", "fontSize": "1.1rem"}),
                        html.Span("Vous", style={"color": "#38bdf8", "fontWeight": "500"})
                    ], className="message-header"),
                    html.Div(item["question"], className="message-content")
                ], className="message-user")
            )

            # Bulle réponse IA avec confiance
            confidence = item["confidence"]
            if confidence > 0.6:
                confidence_class = "confidence-high"
                confidence_label = "Haute confiance"
            elif confidence > 0.3:
                confidence_class = "confidence-medium"
                confidence_label = "Confiance moyenne"
            else:
                confidence_class = "confidence-low"
                confidence_label = "Faible confiance"

            # Section des documents sources
            sources = item.get("sources", [])
            sources_section = None

            if sources:
                document_cards = []
                for idx, source in enumerate(sources, 1):
                    # Extraire infos du document
                    celex = source.get("celex", "N/A")
                    title = source.get("title", "Document sans titre")
                    text_preview = source.get("text", "")[:250] + "..." if len(source.get("text", "")) > 250 else source.get("text", "")
                    relevance = source.get("relevance_score", 0.0)
                    word_count = len(source.get("text", "").split())

                    document_cards.append(
                        html.Div([
                            html.Div([
                                html.Div(f"📄 {title}", className="document-title"),
                                html.Div(celex, className="document-celex")
                            ], className="document-header"),

                            html.Div(text_preview, className="document-preview"),

                            html.Div([
                                html.Div([
                                    html.I(className="fas fa-chart-line"),
                                    html.Span(f"Pertinence : {relevance:.0%}")
                                ], className="meta-item"),
                                html.Div([
                                    html.I(className="fas fa-file-alt"),
                                    html.Span(f"{word_count:,} mots")
                                ], className="meta-item"),
                                html.Div([
                                    html.I(className="fas fa-hashtag"),
                                    html.Span(f"Source {idx}/{len(sources)}")
                                ], className="meta-item")
                            ], className="document-meta")
                        ], className="document-card")
                    )

                sources_section = html.Div([
                    html.Div([
                        html.I(className="fas fa-folder-open me-2"),
                        f"Documents Sources ({len(sources)})"
                    ], className="sources-header"),
                    html.Div(document_cards)
                ], className="sources-section")

            # Combiner réponse avec sources
            ai_response = html.Div([
                html.Div([
                    html.I(className="fas fa-robot", style={"color": "#8b5cf6", "fontSize": "1.1rem"}),
                    html.Span("Assistant Juridique", style={"color": "#8b5cf6", "fontWeight": "500"}),
                    html.Span(
                        f"{confidence:.0%} · {confidence_label}",
                        className=f"confidence-badge {confidence_class}"
                    )
                ], className="message-header"),

                html.Div(item["answer"], className="message-content"),

                sources_section if sources_section else None
            ], className="message-ai")

            chat_elements.append(ai_response)

        return chat_elements, "", "", conversation

    except Exception as e:
        error_bubble = html.Div([
            html.Div([
                html.I(className="fas fa-exclamation-triangle", style={"color": "#ef4444", "fontSize": "1.1rem"}),
                html.Span("Erreur", style={"color": "#ef4444", "fontWeight": "500"})
            ], className="message-header"),
            html.Div(f"Une erreur s'est produite : {str(e)}", className="message-content", style={"color": "#ef4444"})
        ], className="message-ai", style={"borderColor": "rgba(239, 68, 68, 0.25)"})

        return [error_bubble], "", "", conversation

# ============================================================================
# LANCEMENT DE L'APP
# ============================================================================

if __name__ == '__main__':
    from pathlib import Path

    print("\n" + "="*80)
    print("🚀 Assistant Juridique IA · Système Graph-RAG")
    print("="*80)

    # Vérifier si les données existent
    data_dir = Path("data")
    has_raw = len(list((data_dir / "raw").glob("*.json"))) > 0 if (data_dir / "raw").exists() else False
    has_processed = len(list((data_dir / "processed").glob("*.json"))) > 0 if (data_dir / "processed").exists() else False

    if not has_raw or not has_processed:
        print("\n⚠️  Aucune donnée trouvée ! Veuillez d'abord exécuter le pipeline :")
        print("\n   python main.py --full --max-docs 10")
        print("\n   Cela va télécharger et traiter les documents EUR-Lex.")
        print("="*80 + "\n")
        exit(1)

    num_docs = len(rag_system.documents) if rag_system.documents else 0
    print(f"\n✓ Système Graph-RAG initialisé")
    print(f"✓ {num_docs} documents chargés")
    print(f"\n🌐 Interface web démarrée sur : http://localhost:8050")
    print("="*80 + "\n")

    app.run(debug=False, host='0.0.0.0', port=8050)
