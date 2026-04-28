import argparse
import sys
import os
from src.core.batch import process_batch
from src.utils.report import generate_report

def main():
    parser = argparse.ArgumentParser(description="Image Encryption CLI")
    parser.add_argument("action", choices=["encrypt", "decrypt"], help="Action to perform")
    parser.add_argument("files", nargs="+", help="One or more files to process")
    parser.add_argument("--password", required=True, help="Password for encryption/decryption")
    parser.add_argument("--algo", choices=["AES-GCM", "ChaCha20"], default="AES-GCM", help="Encryption algorithm")
    parser.add_argument("--outdir", default=".", help="Output directory")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.outdir):
        os.makedirs(args.outdir)
        
    print(f"Starting batch {args.action}ion...")
    results = process_batch(args.files, args.outdir, args.password, args.action, args.algo)
    
    report_file = os.path.join(args.outdir, f"{args.action}_report.txt")
    generate_report(results, report_path=report_file)
    print(f"Completed! Generated report at: {report_file}")

if __name__ == "__main__":
    main()
