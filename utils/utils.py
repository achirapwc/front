from urllib.parse import urlencode, urlparse, parse_qs, urlunparse
from dotenv import load_dotenv
import os

import base64 
import logging 
import paramiko
from flask import current_app

CONS_DIR_ENV = r".env"
load_dotenv()



def get_db_path():
    dir_bd = os.getenv('DIR_BD')
    return dir_bd

def get_logger_path():
    dir_bd = os.getenv('LOG_FILE')
    return dir_bd
    

def validate_login_status(login_status):
    
    if not login_status or not login_status.get("authenticated"):
        current_app.logger.error("ERROR: user not logged in")
        return False  # Si no está autenticado, mostrar login
    
    return True

# delete & create new params when redirecting to new url
def update_params(url:str,old_params:str):
    
    
    # Parse url params to be passed when redirecting
    query_params = parse_qs(old_params[1:]) if old_params else {}
    
    if("alertas" in url):
        query_params["nombre"] = "ruben"
    
    # Drop unnecessary params / add new ones
    
    current_params = "?" + urlencode(query_params, doseq=True)
    
    
    return current_params


def get_url_params(search):
    params = parse_qs(search.lstrip('?'))
    return params


def generate_url_params(params:dict):
    
    return "?" + urlencode(params)


def modify_href(original_href, new_pathname, new_params, drop = False):
    parsed_url = urlparse(original_href)

    query_params = parse_qs(parsed_url.query)
    
    if(drop == True):
        query_params = {}
    
    query_params.update(new_params)

    new_query = urlencode(query_params, doseq=True)

    new_url = urlunparse((
        parsed_url.scheme,
        parsed_url.netloc,
        new_pathname,  
        parsed_url.params,
        new_query,
        parsed_url.fragment
    )) 

    return new_url


########## SFTP TRANSFER PROTOCOL #############
def upload_file_sftp(contents, filename, user, password) -> bool:
    
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    temp_path = f"/tmp/{filename}"
    with open(temp_path, 'wb') as f:
        f.write(decoded)
    
    hostname = os.getenv('SFTP_HOSTNAME')
    remote_path = os.getenv('SFTP_OUTPUT_PATH')
    
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        ssh.connect(hostname, username=user, password=password)
        
        sftp = ssh.open_sftp()
        
        sftp.put(temp_path, remote_path)
        
        sftp.close()
        ssh.close()
        
        os.remove(temp_path)
        
        return True
    except Exception as e:
        
        current_app.logger.error("Error in SFTP", e)
        return False