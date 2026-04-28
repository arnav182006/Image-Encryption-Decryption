import os
from datetime import datetime

def generate_report(results: list, report_path: str = "encryption_report.txt"):
    """
    results: list of dicts: [{'file': str, 'status': str, 'error': str}]
    """
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("==================================================\n")
        f.write(f"Encryption / Decryption Batch Report\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("==================================================\n\n")
        
        success_count = sum(1 for r in results if r['status'] == 'Success')
        fail_count = len(results) - success_count
        
        f.write(f"Total Files Processed: {len(results)}\n")
        f.write(f"Successful: {success_count}\n")
        f.write(f"Failed:     {fail_count}\n\n")
        f.write("Detailed File Status:\n")
        f.write("--------------------------------------------------\n")
        
        for r in results:
            f.write(f"File: {os.path.basename(r['file'])}\n")
            f.write(f"Status: {r['status']}\n")
            if r.get('error'):
                f.write(f"Error: {r['error']}\n")
            f.write("\n")
