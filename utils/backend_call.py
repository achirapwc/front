import requests
import os
from flask import current_app

### HISOTRIFY :

def trigger_process(endpoint):
    """
    Calls the /run-historify-endpoint endpoint and reacts based on the status code.

    """
    base_url: str = os.getenv("BACKEND_API_URL","") 
    url = f"{base_url}/{endpoint}"
    current_app.logger.info(f"Fetching orchestrator endpoint {url}")

    try:
        response = requests.post(url)
        status = response.status_code

        try:
            current_app.logger.info(f"Response from endpoint {url} received")
            resp_json = response.json()
        except ValueError:
            resp_json = {"message": response.text}

        # --- 200 OK: EXECUTION IS BEING PERFORMED ---
        if status == 200:
            current_app.logger.info(f"{endpoint} started successfully.")

            return {"success": True, "status": status, "msg": resp_json.get("message", resp_json)}

        # --- 403 USER NOT ALLLOWED TO RUN IT: DB FLAG IS BLOCKING THE CALL ---
        elif status == 403:
            current_app.logger.info(f"{endpoint} is disabled (flag is_historify_enabled != FALSE).")
            return {"success": False, "status": status, "msg": resp_json.get("message", resp_json)}

        # --- 409 USER NOT ALLOWED TO CALL IT AGAIN ---
        elif status == 409:
            current_app.logger.info(f"{endpoint} is already running (is_historify_executing != TRUE).")
            return {"success": False, "status": status, "msg": resp_json.get("message", resp_json)}

        # --- 500 ERROR RUNNING A QUERY (CHECK THIS ERROR IF RAISES, WOULD BE AN UNEXPECTED BUG) ---
        elif status == 500:
            current_app.logger.info(f"Server error while executing {endpoint}")
            return {"success": False, "status": status, "msg":resp_json.get("message", resp_json)}

        # --- UNEXPCTED CODE ---
        else:
            current_app.logger.info(f"Unexpected status code received: {status}")
            return {"success": False, "status": status, "msg": response.text}

    except requests.exceptions.RequestException as e:
        current_app.logger.error("FALLO EN LA PETICIÓN AL BACK:", e)
        raise e
    
     