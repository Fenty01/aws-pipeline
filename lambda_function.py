import json
import boto3
import csv
import io
import uuid
from datetime import datetime

s3 = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ProcessedData')

PROCESSED_BUCKET = 'iyanu-processed-data-bucket-2026'

def lambda_handler(event, context):
    # 1. Get the uploaded file info from the S3 trigger event
    bucket_name = event['Records'][0]['s3']['bucket']['name']
    object_key = event['Records'][0]['s3']['object']['key']
    
    print(f"Processing file: {object_key} from bucket: {bucket_name}")
    
    # 2. Read the raw file from S3
    response = s3.get_object(Bucket=bucket_name, Key=object_key)
    raw_data = response['Body'].read().decode('utf-8')
    
    # 3. Transform the data (filter rows where amount > 100)
    reader = csv.DictReader(io.StringIO(raw_data))
    processed_records = []
    
    for row in reader:
        # FILTER: Only keep rows where amount > 100
        if float(row.get('amount', 0)) > 100:
            # FORMAT: Add a processed timestamp and unique ID
            row['processed_at'] = datetime.utcnow().isoformat()
            row['id'] = str(uuid.uuid4())
            processed_records.append(row)
    
    # 4a. Store processed data back to S3
    output_key = f"processed/{object_key}"
    output_csv = convert_to_csv(processed_records)
    
    s3.put_object(
        Bucket=PROCESSED_BUCKET,
        Key=output_key,
        Body=output_csv
    )
    
    # 4b. Also store each record to DynamoDB
    for record in processed_records:
        table.put_item(Item=record)
    
    print(f"Done! {len(processed_records)} records processed.")
    return {
        'statusCode': 200,
        'body': json.dumps(f'{len(processed_records)} records saved')
    }


def convert_to_csv(records):
    if not records:
        return ""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue()