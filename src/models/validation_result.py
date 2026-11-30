

from dataclasses import dataclass

@dataclass
class ValidationResult:
    is_validated_without_errors: bool = False
    error_file_name: str = ""
    is_blocking: bool = False