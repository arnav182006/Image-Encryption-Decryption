import os
from .crypto import encrypt_data, decrypt_data, DecryptionError
from .files import compress_file_data, decompress_file_data
from src.utils.logger import logger

def process_single_file(file_path: str, output_path: str, password: str, action: str, algorithm: str = 'AES-GCM') -> dict:
    """Action can be 'encrypt' or 'decrypt'"""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            
        if action == 'encrypt':
            logger.info(f"Compressing {file_path}")
            compressed_data = compress_file_data(data)
            logger.info(f"Encrypting {file_path} with {algorithm}")
            result_data = encrypt_data(compressed_data, password, algorithm)
            
        elif action == 'decrypt':
            logger.info(f"Decrypting {file_path}")
            decrypted_data = decrypt_data(data, password)
            logger.info(f"Decompressing {file_path}")
            result_data = decompress_file_data(decrypted_data)
        else:
            raise ValueError("Action must be 'encrypt' or 'decrypt'")
            
        with open(output_path, "wb") as f:
            f.write(result_data)
            
        logger.info(f"Successfully {action}ed {file_path} to {output_path}")
        return {'file': file_path, 'status': 'Success'}
        
    except DecryptionError as e:
        logger.error(f"Integrity error on {file_path}: {e}")
        return {'file': file_path, 'status': 'Failed', 'error': str(e)}
    except Exception as e:
        logger.error(f"Error {action}ing {file_path}: {e}")
        return {'file': file_path, 'status': 'Failed', 'error': str(e)}

def process_batch(file_paths: list, output_dir: str, password: str, action: str, algorithm: str = 'AES-GCM'):
    results = []
    for fp in file_paths:
        base_name = os.path.basename(fp)
        if action == 'encrypt':
            out_name = f"{base_name}.enc"
        else:
            out_name = base_name.replace(".enc", "") if base_name.endswith(".enc") else f"dec_{base_name}"
            
        out_path = os.path.join(output_dir, out_name)
        res = process_single_file(fp, out_path, password, action, algorithm)
        results.append(res)
    return results
