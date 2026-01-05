import os
import boto3
import tempfile
from urllib.parse import unquote_plus
import subprocess
from pathlib import Path

s3 = boto3.client('s3', region_name='us-east-2')
BUCKET_NAME = 'amzn-ai'
INPUT_PREFIX = 'input-pdfs/'
OUTPUT_PREFIX = 'dify-kb-md/'

def lambda_handler(event, context):
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = unquote_plus(record['s3']['object']['key'])
        
        if not key.startswith(INPUT_PREFIX) or not key.lower().endswith('.pdf'):
            continue
        
        print(f"Processing: {key}")
        with tempfile.TemporaryDirectory() as tmpdir:
            pdf_path = Path(tmpdir) / "input.pdf"
            output_dir = Path(tmpdir) / "output"
            
            s3.download_file(bucket, key, str(pdf_path))
            
            cmd = [
                'marker',
                str(pdf_path),
                str(output_dir),
                '--max_pages', '50',
                '--langs', 'Chinese+English'
            ]
            subprocess.run(cmd, check=True)
            
            for root, _, files in os.walk(output_dir):
                for file in files:
                    local_path = Path(root) / file
                    rel_path = local_path.relative_to(output_dir)
                    s3_key = OUTPUT_PREFIX + str(rel_path).replace('\\', '/')
                    
                    extra_args = {'ContentType': 'text/markdown'} if s3_key.endswith('.md') else {}
                    s3.upload_file(str(local_path), bucket, s3_key, ExtraArgs=extra_args)
                    print(f"Uploaded: {s3_key}")
    
    return {'statusCode': 200}
