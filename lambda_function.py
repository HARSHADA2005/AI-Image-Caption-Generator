import json
import boto3
import base64
import uuid
import os

# Initialize AWS clients
s3_client = boto3.client('s3')
rekognition_client = boto3.client('rekognition', region_name='us-east-1')

# Read bucket name
BUCKET_NAME = os.environ.get('S3_BUCKET_NAME', 'bucket-name-placeholder')

# CORS headers
cors_headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': '*',
    'Access-Control-Allow-Methods': '*'
}

def lambda_handler(event, context):

    # Handle OPTIONS (CORS preflight)
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({'message': 'CORS OK'})
        }

    try:
        # Parse request body
        body = event.get('body', '{}')

        if isinstance(body, str):
            body = json.loads(body)

        image_b64 = body.get('image')
        filename = body.get('filename', 'upload.jpg')

        if not image_b64:
            return error_response(400, 'No image provided')

        # Remove base64 prefix
        if ',' in image_b64:
            image_b64 = image_b64.split(',')[1]

        image_bytes = base64.b64decode(image_b64)

        # Upload to S3 (optional, for storage only)
        key = f"uploads/{uuid.uuid4().hex}_{filename}"

        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=key,
            Body=image_bytes,
            ContentType=detect_content_type(filename)
        )

        # ✅ FIX: Use image bytes (NOT S3)
        labels_res = rekognition_client.detect_labels(
            Image={'Bytes': image_bytes},
            MaxLabels=10,
            MinConfidence=60
        )

        text_res = rekognition_client.detect_text(
            Image={'Bytes': image_bytes}
        )

        # Process labels
        labels = [
            {
                'name': l['Name'],
                'confidence': round(l['Confidence'], 1)
            }
            for l in labels_res.get('Labels', [])
        ]

        # Process text
        texts = [
            {
                'text': t['DetectedText'],
                'confidence': round(t['Confidence'], 1)
            }
            for t in text_res.get('TextDetections', [])
            if t['Type'] == 'LINE' and t['Confidence'] > 70
        ]

        caption = generate_caption([l['name'] for l in labels[:5]])

        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({
                'success': True,
                'caption': caption,
                'labels': labels,
                'texts': texts,
                's3_key': key
            })
        }

    except Exception as e:
        print("ERROR:", str(e))
        return {
            'statusCode': 500,
            'headers': cors_headers,
            'body': json.dumps({
                'success': False,
                'error': str(e)
            })
        }


def generate_caption(labels):
    if not labels:
        return "No objects detected."
    if len(labels) == 1:
        return f"Image contains {labels[0]}"
    return "Image contains " + ", ".join(labels)


def detect_content_type(filename):
    ext = filename.lower().split('.')[-1]
    return {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'webp': 'image/webp'
    }.get(ext, 'image/jpeg')


def error_response(code, msg):
    return {
        'statusCode': code,
        'headers': cors_headers,
        'body': json.dumps({'success': False, 'error': msg})
    }