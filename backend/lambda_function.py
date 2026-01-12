import json
import boto3
import os

# Initialize Clients
s3 = boto3.client('s3')
bedrock = boto3.client('bedrock-runtime')
sns = boto3.client('sns')

# --- CONFIGURATION ---
# PASTE YOUR SNS ARN HERE
SNS_TOPIC_ARN = "arn:aws:sns:us-paste your topic_ARN here" 
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"

def lambda_handler(event, context):
    try:
        # 1. Parse the S3 Event to get bucket name and file key
        # The event comes as a list of records. We take the first one.
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        file_key = record['s3']['object']['key']
        
        print(f"New file detected: {file_key} in bucket {bucket_name}")
        
        # 2. Read the file content from S3
        response = s3.get_object(Bucket=bucket_name, Key=file_key)
        file_content = response['Body'].read().decode('utf-8')
        
        # 3. Construct the prompt for Bedrock
        prompt = f"""
        Here is a document:
        <document>
        {file_content}
        </document>
        
        Please do three things:
        1. Summarize the document in 3 bullet points.
        2. Identify the sentiment (Positive, Neutral, Negative).
        3. Write a catchy LinkedIn post based on this content using emojis.
        
        Format the output clearly.
        """
        
        # 4. Call Bedrock
        payload = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",  # <--- THIS IS THE MISSING FIELD
                            "text": prompt
                        }
                    ]
                }
            ]
        }
        
        bedrock_response = bedrock.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps(payload)
        )
        
        # Parse the JSON response
        result = json.loads(bedrock_response['body'].read())
        ai_output = result['content'][0]['text']
        
        # 5. Format the Email Subject and Body
        email_subject = f"Genie Report: {file_key}"
        email_body = f"Here is your analysis for the file '{file_key}':\n\n{ai_output}"
        
        # 6. Send Email via SNS
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=email_subject,
            Message=email_body
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps('Processing Complete')
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps(f"Error: {str(e)}")
        }