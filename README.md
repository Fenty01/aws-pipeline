# Automated Data Processing Pipeline on AWS

A serverless data processing pipeline built with AWS Lambda, S3, and DynamoDB.

## Architecture
## Technologies Used
- **Python 3.11** - Lambda function logic
- **AWS Lambda** - Serverless compute
- **Amazon S3** - Raw and processed data storage
- **Amazon DynamoDB** - NoSQL database for processed records
- **boto3** - AWS SDK for Python
- **AWS CLI** - Infrastructure deployment

## Project Structure
## How It Works
1. A CSV file is uploaded to the **raw S3 bucket**
2. The upload **automatically triggers** the Lambda function
3. Lambda **reads and transforms** the data:
   - Filters rows where `amount > 100`
   - Adds a unique ID and timestamp to each record
4. Processed data is saved to the **processed S3 bucket**
5. Each record is also stored in **DynamoDB**

## Setup & Deployment

### Prerequisites
- AWS Account
- AWS CLI installed and configured
- Python 3.11+
- boto3

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/aws-pipeline.git
cd aws-pipeline
```

### 2. Create S3 Buckets
```bash
aws s3 mb s3://your-raw-data-bucket
aws s3 mb s3://your-processed-data-bucket
```

### 3. Create DynamoDB Table
```bash
aws dynamodb create-table \
  --table-name ProcessedData \
  --attribute-definitions AttributeName=id,AttributeType=S \
  --key-schema AttributeName=id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```

### 4. Deploy Lambda Function
```bash
zip function.zip lambda_function.py

aws lambda create-function \
  --function-name DataProcessingPipeline \
  --runtime python3.11 \
  --role arn:aws:iam::YOUR_ACCOUNT_ID:role/LambdaPipelineRole \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://function.zip \
  --timeout 60 \
  --memory-size 256
```

### 5. Test the Pipeline
```bash
aws s3 cp test_data/test.csv s3://your-raw-data-bucket/
```

### 6. Check Results
```bash
# Check processed S3 bucket
aws s3 ls s3://your-processed-data-bucket/processed/

# Check DynamoDB
aws dynamodb scan --table-name ProcessedData

# Check Lambda logs
aws logs tail /aws/lambda/DataProcessingPipeline
```

## Test Data Format
```csv
name,amount,category
Alice,250,sales
Bob,80,support
Carol,500,sales
```
> Only records with `amount > 100` will be processed.

## Results
- ✅ Pipeline runs in ~371ms
- ✅ Filters and transforms CSV data automatically
- ✅ Stores processed data in both S3 and DynamoDB
- ✅ Fully serverless — no servers to manage

## Author
Iyanuoluwa