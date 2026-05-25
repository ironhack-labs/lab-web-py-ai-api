from typing import Dict, List

# Almacenamiento en memoria
usuarios_db: Dict[str, dict] = {}      # email -> usuario
notas_db: Dict[str, dict] = {}         # nota_id -> nota
chat_sessions: Dict[str, dict] = {}    # session_id -> session data
