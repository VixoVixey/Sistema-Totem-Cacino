# -*- coding: utf-8 -*-
"""
Módulo de Criptografía para el Sistema de Casino.

Provee un cifrado de flujo CTR autocontenido basado en SHA256 para proteger
los archivos de configuración (.env) en el disco del cliente sin dependencias externas.
"""
import hashlib

# Clave maestra de cifrado predeterminada para el sistema.
# El Jefe de TI puede cambiar esta frase/clave antes de compilar para mayor seguridad.
MASTER_KEY = "sasa_123"

def cifrar_descifrar(data: bytes, key: str = MASTER_KEY) -> bytes:
    """
    Cifra o descifra un flujo de bytes usando un cifrador de flujo CTR personalizado
    cuya corriente de bytes se deriva mediante SHA256.
    
    Es una operación simétrica (XOR bidireccional).
    """
    key_hash = hashlib.sha256(key.encode('utf-8')).digest()
    result = bytearray()
    block_index = 0
    for i, b in enumerate(data):
        if i % 32 == 0:
            keystream = hashlib.sha256(key_hash + block_index.to_bytes(4, 'big')).digest()
            block_index += 1
        result.append(b ^ keystream[i % 32])
    return bytes(result)
