import os
import dash
import dash_bootstrap_components as dbc

from src.assets.startup_banner import show_banner
from src.extensions import db 
from src.layout import get_initial_layout
from src.config import Config
from src.services.auth_service import configure_server_auth
from src.utils.logger import setup_logging
from flask import Response 
 
#=====================================================
# ================= APP DEFINITION ===================
#=====================================================

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css",
    ],
    suppress_callback_exceptions=True,
    use_pages=True,
    pages_folder=os.path.join(os.path.dirname(__file__), "src", "pages"),
    assets_folder= os.path.join(os.path.dirname(__file__), "src", "assets"),
) 
server = app.server



@server.get("/keepalive")
def keepalive():
    return Response(status=204)

app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>SGR · PwC</title>
        {%favicon%}
        {%css%}

        <!-- Tableau module load -->
        <script type="module"
            src="https://10ay.online.tableau.com/javascripts/api/tableau.embedding.3.latest.min.js">
        </script>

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
"""
  
#=====================================================
# ============ LOGGER CONFIGURATION ==================
#=====================================================
 
try:
    setup_logging(server)
    server.logger.info("Log configuration has been set for Dash/Flask app")
except Exception: 
    import logging
    logging.getLogger().exception("Error al configurar el logger")


#=====================================================
# ============ INITIAL BASE CONFIG ===================
#=====================================================
 
try: 
    server.logger.info("Setting configuration for this Dash app")
    server.config.from_object(Config) 
    db.init_app(server)
    Config.set_additional_bd_config(server)
    server.logger.info("Config has been set")
except Exception: 
    server.logger.exception("Error al configurar la base de datos / config")  
  

#=====================================================
# ============ INITIAL LAYOUT CONFIG =================
#=====================================================

try:
    server.logger.info("Defining Base Layout in Dash app")
    get_initial_layout(app)
    server.logger.info("Base Layout in Dash app defined successfully")
except Exception: 
    server.logger.exception("Base Layout in Dash app failed")
    raise

app.clientside_callback(
    """
    async function(n) {
        try {
            await fetch('/keepalive', { credentials: 'include' });
        } catch(e) {}
        return '';
    }
    """,
    dash.Output("keepalive-dummy", "children"),
    dash.Input("keepalive-interval", "n_intervals"),
    prevent_initial_call=True
)

#=====================================================
# ==================== SSO CONFIG ====================
#=====================================================
 
try:
    server.logger.info("Setting auth using Azure AD")
    configure_server_auth(server, app)
    server.logger.info("Auth process set correctly")
except Exception as e:
    server.logger.exception("Auth process failed!")


#=====================================================
# ==============  CALLBACK REGISTRY ==================
#=====================================================

def register_callbacks(server, app):
    """Carga en memoria de callbacks fuera de pages"""
    try:
        from src.pages.gestion.contratos.gestion_contrato import callbacks_main_tabs
        from src.pages.gestion.contratos.seleccion_contrato import callback_contratos
        import src.services.audit_events

        server.logger.info("Callbacks de contratos registrados")

    except ImportError:
        server.logger.exception("Error registrando callbacks (ImportError)")
        raise

    except Exception:
        server.logger.exception("Error registrando callbacks")
        raise
    except Exception as e:
        server.logger.error(f"Error registrando callbacks: {e}")
        raise e
    

#=====================================================
# ==============  PROCESS STARTUP ====================
#=====================================================

if __name__ == "__main__":
    server.logger.info("Iniciando la aplicación Dash.")
 
    try:
        show_banner(app)
    except Exception:
        server.logger.exception("Fallo mostrando el banner de arranque")
 
    try:
        from src.controller.health import startup_health_check
        startup_health_check(server)

    except Exception:
        server.logger.exception("Error en el chequeo de inicio de la aplicación")
  
    server.logger.info("Registrando callbacks...")
    register_callbacks(server, app)
    server.logger.info("Callbacks registrados correctamente ")

    app.run(debug=False,host='0.0.0.0',port=8050) 
