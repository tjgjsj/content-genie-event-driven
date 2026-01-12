# ContentGenie: Event-Driven AI Content Pipeline ⚡📄

![AWS](https://img.shields.io/badge/AWS-S3_Lambda_SNS-orange)
![Architecture](https://img.shields.io/badge/Architecture-Event--Driven-blue)
![AI](https://img.shields.io/badge/Bedrock-Claude_3-green)

## Project Overview
**ContentGenie** is a serverless, event-driven application that automates document processing. It demonstrates the **Asynchronous Event Pattern**: users simply upload a raw text file to an S3 bucket, which automatically triggers a background AI workflow to summarize the content and draft a social media post, notifying the user via email when complete.

## Architecture
**The "Fire and Forget" Workflow:**
1.  **Ingest:** User uploads a `.txt` file to Amazon S3 (Object Storage).
2.  **Trigger:** S3 Event Notifications invoke AWS Lambda asynchronously.
3.  **Process:** Lambda reads the file and prompts **Amazon Bedrock (Claude 3 Sonnet)**.
4.  **Notify:** The AI's analysis is published to **Amazon SNS**.
5.  **Deliver:** User receives an email report instantly.

## Technical Stack
* **Trigger:** Amazon S3 (Event Notifications)
* **Compute:** AWS Lambda (Python 3.12)
* **GenAI:** Anthropic Claude 3 Sonnet (via Amazon Bedrock)
* **Integration:** Amazon SNS (Simple Notification Service)
* **Security:** IAM Roles with Least Privilege

## How it Works (Code Snippet)
The system uses the `boto3` library to orchestrate the services. Here is the core logic for the Bedrock invocation:

```python
# Constructing the payload for Claude 3
payload = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 1000,
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": prompt
                }
            ]
        }
    ]
}