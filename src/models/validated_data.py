from typing import Any, Optional
from dataclasses import dataclass
from services.validators.validation_error import ValidationError 
from flask import current_app

@dataclass
class ValidatedData:
    error: Optional[ValidationError] = None
    data: Optional[Any] = None

    def __init__(self, *args): 
        try:
            if len(args) == 1:
                if isinstance(args[0], ValidationError):
                    self.error = args[0]
                    self.data = None
                    current_app.logger.warning("Validación fallida: %s", self.error)
                else:
                    self.data = args[0]
                    self.error = None
                    current_app.logger.info("Datos validados correctamente: %s", self.data)
            elif len(args) == 2:
                self.error = args[0]
                self.data = args[1]
                if self.error:
                    current_app.logger.warning("Validación con error: %s, datos: %s", self.error, self.data)
                else:
                    current_app.logger.info("Datos validados correctamente: %s", self.data)
            else:
                self.error = None
                self.data = None
                current_app.logger.debug("Instancia de ValidatedData inicializada sin datos ni errores.")
        except Exception as e:
            current_app.logger.error("Error al inicializar ValidatedData: %s", e)