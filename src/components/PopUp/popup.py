import dash
from dash import html, dcc, Input, Output, State, ctx, page_registry
import dash_bootstrap_components as dbc
from datetime import datetime
from dash.dependencies import ALL
import uuid
from typing import List
from datetime import datetime
import pandas as pd
from typing import Literal



def get_popup(text:str,id:str,type:Literal["success", "fail", "neutral"], is_open = False ):
    
    classname = "upload upload-success" if type == "success" else "upload upload-failed" if type == "fail" else "upload upload-neutral"
    icon = "fas fa-check-circle"  if type == "success" else "fa fa-exclamation-circle" if type == "fail" else "fa fa-info-circle"
    icon_color = 'var(--success)' if type == "success" else 'var(--danger)' if type == "fail" else "var(--text-2)"
    aler_color = "success" if type == "success" else 'danger' if type == "fail" else "warning"
    # primary, secondary, success, info, warning,danger
    result =   dbc.Alert(
                    children = [
                        html.Div(
                            
                            [
                                html.Div(
                                    
                                    [
                                        html.I(className=icon, style={'color': icon_color, 'font-size': '24px'}),
                                    ],
                                    className="icon-container",
                                    style={'flex': '0 0 auto', 'display': 'flex', 'align-items': 'center'}
                                ),
                                html.P(text, className="success-message", style={'flex': '1', 'align-self': 'center', "margin": "0", "margin-left": "20px"})
                            ],  
                            style= {"width":"100%",  "display": "flex","flex-direction": "row", "align-items": "center" },
                            className=classname 
                        )
                    ],
                    id=id,
                    dismissable=True,
                    is_open=is_open,
                    color= aler_color,
                    style= {"margin-top":"30px"}
                ), 
    
    return result
    