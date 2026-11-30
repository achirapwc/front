import pandas as pd
import numpy as np 
from typing import List, Tuple, Optional
import io
from utils.s3client import S3Client
from datetime import datetime, date
from flask import current_app


### CONSTANTS

CONS_FOLDER_OUTPUT_EXTERNAL_GUARANTEES = "IN/PWC"

FINAL_TARGET_COLS = ['Contrato de préstamo', 'Id cliente', 'Tipo de colateral',
        'Cuenta de valores externa', 'ISIN pignorado',
        'Descripción ISIN pignorado', 'Títulos pignorados', 
        'Valoración EUR', 'Fecha de valoración']



class ErrorValidacionGarantiasExternas(Exception):
    """Exception raised for custom error in the application."""

    def __init__(self, message):
        self.message = message
        super().__init__(message)

def validate_garantias_externas(df, filetype):
    check_columnas_garantias_externas(df)
    check_non_empty_garantias_file(df)



def check_columnas_garantias_externas(df, filetype):
    columnas = df.columns
    columnas = set(columnas)
    columnas_objetivo = set(["reference_date","reference_index","value_of_interest_rate","timestamp"])

    if not columnas == columnas_objetivo:
        raise ErrorValidacionGarantiasExternas("ERROR: Columnas incorrectas")
    
    return True


def check_non_empty_garantias_file(df, filename):
    df = df.shape[0]
    if df == 0:
        raise ErrorValidacionGarantiasExternas(f"ERROR: Fichero {filename} vacio")


def load_dfs_from_master(io_file:io.BytesIO ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    df_externals = pd.read_excel(io_file, sheet_name= 'garantias_externas')
    df_externals = df_externals.dropna(how="all")
    df_externals = df_externals.astype({"ISIN pignorado":"string",
        'Contrato de préstamo':"int64", 
        'Id cliente':"int64", 
        'Tipo de colateral':"string",
        'Cuenta de valores externa': "string", 
        'Descripción ISIN pignorado': "string", 
        'Títulos pignorados':"float64", 
        'Precio':"float64",
        'Valoración EUR': "float64", 
        'Fecha de valoración':"datetime64[ns]"
    })
    
    df_externals = df_externals.apply(lambda s: s.str.strip() if s.dtype == "string" else s)

    df_mapping_ficticias = pd.read_excel(io_file, sheet_name= 'Diccionario_ficticias')
    df_mapping_ficticias = df_mapping_ficticias.dropna(how="all")
    df_mapping_ficticias = df_mapping_ficticias.loc[~df_mapping_ficticias["Descripción"].isna(),:]
    df_mapping_ficticias = df_mapping_ficticias.astype({"Descripción":"string",
                                                        "ISIN":"string"})
    
    df_mapping_ficticias = df_mapping_ficticias.apply(lambda s: s.str.strip() if  s.dtype == "string" else s)
    df_mapping_ficticias[["Descripción", "ISIN"]] = (
        df_mapping_ficticias[["Descripción", "ISIN"]]
        .apply(lambda col: col.str.upper())
    )

    df_relacion_portfolio = pd.read_excel(io_file, sheet_name= 'Relacion_cartera')
    df_relacion_portfolio = df_relacion_portfolio.dropna(how="all")
    df_relacion_portfolio = df_relacion_portfolio.astype({"Descripción":"string",
                                                        "Portfolio":"string",
                                                        'Prestamo':"int64", 
                                                        'Cliente':"int64", 
                                                        'Cuenta':"string",
                                                        'Porcentaje': "float"
                                                        })
    df_relacion_portfolio = df_relacion_portfolio.apply(lambda s: s.str.strip() if  s.dtype == "string" else s)

    # Additional postprocessing 
    df_relacion_portfolio["Portfolio"] = df_relacion_portfolio["Portfolio"].str.strip().str.upper()

    return df_externals ,df_mapping_ficticias, df_relacion_portfolio


def preprocess_external_guarantee_file(df_master:pd.DataFrame, df_externals:pd.DataFrame, df_mapping_ficticias: pd.DataFrame, df_relacion_portfolio: pd.DataFrame) -> Tuple[str, Optional[pd.DataFrame]]:

    # EXTERNAL GUARANTEEE PREPROCESSING
    tc_usd_eur = df_externals[(df_externals['Portfolio'] == 'K0164202')&(df_externals['Description'] == 'CURRENT ACCOUNT IN USD')]['Price\r\n(QC)']
 
    df_total_USD = df_externals[df_externals['Valuation + accr.\r\ninterest (USD) '].notna()]
    df_total_EUR = df_externals[df_externals['Valuation + accr.\r\ninterest (USD) '].isna()]
    df_total_USD['Valuation + accr.\r\ninterest (EUR) '] = df_total_USD['Valuation + accr.\r\ninterest (USD) '].apply(lambda x : x / tc_usd_eur)

    df_total_Currency = pd.concat([df_total_EUR, df_total_USD],  ignore_index = True)

    df_total_Currency['ISIN code'] = df_total_Currency['ISIN code'].fillna('_')

    dddd = df_total_Currency.groupby(['Portfolio','ISIN code', 'Description','Fecha de valoración']).agg('sum').reset_index()

    dddd_split = pd.merge(dddd, df_relacion_portfolio, left_on = 'Portfolio', right_on = 'Portfolio', how = 'left')
    dddd_split['Balance_adj'] =  dddd_split['Balance'] * dddd_split['Porcentaje']
    dddd_split['Valuation (EUR)_adj'] =  dddd_split['Valuation + accr.\r\ninterest (EUR) '] * dddd_split['Porcentaje']
    dddd_split['Valuation + accr.\r\ninterest (USD) _adj'] =  dddd_split['Valuation + accr.\r\ninterest (USD) '] * dddd_split['Porcentaje']
    dddd_split = dddd_split[['Portfolio', 'Prestamo', 'Porcentaje','Cliente', 'Cuenta', 'ISIN code', 'Description', 'Price\r\n(QC)',
                'Balance_adj', 'Valuation (EUR)_adj','Fecha de valoración']]
    
    df_isin     = dddd_split[dddd_split['ISIN code'] != '_']
    df_isin_not = dddd_split[dddd_split['ISIN code'] == '_']

    df_mapping_ficticias = df_mapping_ficticias.loc[:,["ISIN","Descripción"]]

    if("Cliente" in df_mapping_ficticias.columns):
        df_mapping_ficticias.drop(columns= ["Cliente"], inplace = True)

    df_isin_ok = df_isin_not.merge(df_mapping_ficticias, left_on = ['Description'], right_on = ['Descripción'], how = 'left')[['Portfolio','Cliente', 'Prestamo', 'Porcentaje', 'Cuenta', 'ISIN', 'Description', 'Price\r\n(QC)', 
                'Balance_adj', 'Valuation (EUR)_adj','Fecha de valoración']]
    
    df_isin_ok['ISIN code'] = df_isin_ok['ISIN']
    missing_descriptions = df_isin_ok.loc[df_isin_ok["ISIN"].isna(), "Description"].unique()

    if(len(missing_descriptions)>0):
        return "Error: faltan en el excel maestro las descripciones:\n- " + "\n- ".join(missing_descriptions), None


    df_total_lux = pd.concat([df_isin,df_isin_ok])[['Portfolio', 'Prestamo', 'Porcentaje', 'Cliente', 'Cuenta', 'ISIN code', 'Description', 'Price\r\n(QC)','Balance_adj', 'Valuation (EUR)_adj','Fecha de valoración']]
    # df_total_lux['Fecha de valoración'] = date.today().strftime('%Y/%m/%d')
    df_total_lux['Tipo de colateral'] = 'Valor Externo'
    df_total_lux = df_total_lux[['Prestamo', 'Cliente','Tipo de colateral', 'Cuenta', 'ISIN code',
        'Description', 'Balance_adj', 'Price\r\n(QC)','Valuation (EUR)_adj', 'Fecha de valoración']]
    df_total_lux.columns = ['Contrato de préstamo', 'Id cliente', 'Tipo de colateral',
        'Cuenta de valores externa', 'ISIN pignorado',
        'Descripción ISIN pignorado', 'Títulos pignorados', 'Precio',
        'Valoración EUR', 'Fecha de valoración']

    # MASTER FILE PREPROCESSING
    df_master = df_master.groupby(['Contrato de préstamo','Cuenta de valores externa','ISIN pignorado']).aggregate({'Id cliente':'first',
                                                                                                            'Tipo de colateral':'first',
                                                                                                            'Descripción ISIN pignorado':'first',
                                                                                                            'Títulos pignorados':'sum',
                                                                                                            'Precio':'first',
                                                                                                            'Valoración EUR':'sum',
                                                                                                            'Fecha de valoración':'first'}).reset_index()
    
    # DATA JOIN
    garantias_ext_total = pd.concat([df_master, df_total_lux], ignore_index=True)

    # RESULTS PREPROCESSING

    garantias_ext_total['Contrato de préstamo'] = garantias_ext_total['Contrato de préstamo'].astype('Int64')
    garantias_ext_total['Id cliente'] = garantias_ext_total['Id cliente'].astype('Int64')
    garantias_ext_total['Fecha de valoración'] = garantias_ext_total['Fecha de valoración'].apply(lambda x : str(x).replace('-','/').split(' ')[0]).apply(lambda x : x.split('/')[2]+'/'+ x.split('/')[1] +'/'+ x.split('/')[0])

    garantias_ext_total['ISIN pignorado'] = garantias_ext_total['ISIN pignorado'].str.strip()
    garantias_ext_total['Cuenta de valores externa'] = garantias_ext_total['Cuenta de valores externa'].str.strip()
    garantias_ext_total = garantias_ext_total[FINAL_TARGET_COLS]
    garantias_ext_total.drop_duplicates()

    return "", garantias_ext_total


def store_external_guarantee_csv(df_guarantees: pd.DataFrame):

    try:
        s3_Client = S3Client()

        target_folder = CONS_FOLDER_OUTPUT_EXTERNAL_GUARANTEES
        current_date = datetime.now().strftime("%Y%m%d")

        filename = str(current_date) + "_GE.csv"
        kwargs = {}
        key = s3_Client.store_df_as_csv_with_params(folder_name= target_folder, file_name = filename, df = df_guarantees , **kwargs)
 

        return key

    except Exception as e:
        current_app.logger.error(f"Error during external collateral file saving procedure: {e}")
        return None