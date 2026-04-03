# AI Image Caption Generator — Complete Setup Guide

---

## What You'll Build

A serverless web app where users upload an image → it goes through
API Gateway → Lambda → S3 → Rekognition → returns AI labels to the browser.

## Files in This Project

```
project/
├── index.html          ← Frontend web page (open this in browser)
├── lambda_function.py  ← AWS Lambda backend code
└── SETUP_GUIDE.md      ← This guide
```

---

## PART 1 — AWS Setup (Do this once)

### Prerequisites
- Free AWS account → https://aws.amazon.com/free
- All services used are within the AWS Free Tier

---

### STEP 1 — Create an S3 Bucket

1. Go to **AWS Console** → search "S3" → click **Create bucket**
2. Settings:
   - **Bucket name**: `ai-image-caption-yourname` (must be globally unique)
   - **Region**: `us-east-1` (or your preferred region)
   - **Block all public access**: KEEP this ON (images are accessed by Lambda, not public)
3. Click **Create bucket**
4. 📝 Note your bucket name — you'll need it in Step 3

---

### STEP 2 — Create an IAM Role for Lambda

Lambda needs permission to use S3 and Rekognition.

1. Go to **IAM** → **Roles** → **Create role**
2. Select **AWS service** → Choose **Lambda** → Next
3. Attach these policies (search and check each):
   - `AmazonS3FullAccess`
   - `AmazonRekognitionFullAccess`
   - `AWSLambdaBasicExecutionRole`
4. Role name: `lambda-image-caption-role`
5. Click **Create role**

---

### STEP 3 — Create the Lambda Function

1. Go to **Lambda** → **Create function**
2. Settings:
   - **Function name**: `imageCaption`
   - **Runtime**: `Python 3.12`
   - **Architecture**: `x86_64`
   - **Permissions**: Choose existing role → select `lambda-image-caption-role`
3. Click **Create function**

4. **Upload the code**:
   - Scroll to **Code source** panel
   - Delete all existing code in `lambda_function.py`
   - Copy-paste the ENTIRE contents of `lambda_function.py` from this project
   - Click **Deploy** (orange button)

5. **Set environment variable**:
   - Click **Configuration** tab → **Environment variables** → **Edit**
   - Add variable:
     - Key: `S3_BUCKET_NAME`
     - Value: `ai-image-caption-yourname` (your actual bucket name from Step 1)
   - Click **Save**

6. **Increase timeout** (images take time):
   - **Configuration** → **General configuration** → **Edit**
   - Timeout: `30 seconds`
   - Memory: `256 MB`
   - Click **Save**

---

### STEP 4 — Create API Gateway

1. Go to **API Gateway** → **Create API**
2. Choose **REST API** → **Build**
3. Settings:
   - **API name**: `ImageCaptionAPI`
   - **Endpoint type**: `Regional`
4. Click **Create API**

5. **Create a resource**:
   - Click **Actions** → **Create Resource**
   - Resource name: `analyze`
   - Resource path: `/analyze`
   - ✅ Check **Enable API Gateway CORS**
   - Click **Create Resource**

6. **Create a POST method**:
   - Select `/analyze` → **Actions** → **Create Method** → Choose `POST` → ✓
   - Integration type: **Lambda Function**
   - ✅ Check **Use Lambda Proxy integration**
   - Lambda function: `imageCaption`
   - Click **Save** → OK (grants permission)

7. **Enable CORS properly**:
   - Select `/analyze` → **Actions** → **Enable CORS**
   - Leave defaults → Click **Enable CORS and replace existing CORS headers** → Yes

8. **Deploy the API**:
   - **Actions** → **Deploy API**
   - Deployment stage: **[New Stage]**
   - Stage name: `prod`
   - Click **Deploy**

9. **Copy your Invoke URL** — it looks like:
   ```
   https://abc123xyz.execute-api.us-east-1.amazonaws.com/prod
   ```
   Your full API endpoint will be:
   ```
   https://abc123xyz.execute-api.us-east-1.amazonaws.com/prod/analyze
   ```
   📝 Copy this — you'll paste it into the frontend!

---

## PART 2 — Run the Frontend

1. Open `index.html` in any web browser (Chrome / Firefox / Edge)
   - Just double-click the file, or right-click → Open with → Chrome

2. Paste your full API Gateway URL into the **Configuration input box**
   ```
   https://abc123xyz.execute-api.us-east-1.amazonaws.com/prod/analyze
   ```

3. Upload any image by:
   - Clicking the upload zone
   - Or drag-and-drop an image onto it

4. Click **ANALYZE IMAGE**

5. Wait ~2 seconds — you'll see:
   - ✅ AI-generated caption
   - ✅ All detected labels with confidence %
   - ✅ Any text found in the image (OCR)

---

## PART 3 — Testing Without AWS (Demo Mode)

If you haven't set up AWS yet, you can still test the UI:

1. Open `index.html` in a browser
2. Click the **DEMO** button in the configuration panel
3. Upload any image → Click Analyze
4. You'll see a simulated AI response to understand how the app works

---

## PART 4 — Testing the Lambda Function Directly

You can test Lambda without the frontend:

1. In Lambda console → **Test** tab
2. Create a new test event with this JSON:

```json
{
  "httpMethod": "POST",
  "body": "{\"image\": \"<paste a base64 image string here>\", \"filename\": \"test.jpg\"}"
}
```

Or use this quick Python script to generate a base64 string:

```python
import base64

with open("your_image.jpg", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
    print(b64[:100])  # prints first 100 chars
```

---

## PART 5 — How the Code Works (Explained Simply)

### lambda_function.py

```
User sends image (base64 encoded)
        ↓
Lambda receives it via API Gateway event
        ↓
Decodes base64 → raw image bytes
        ↓
Uploads image bytes to your S3 bucket
        ↓
Calls Rekognition: "Hey, what's in this S3 image?"
        ↓
Rekognition returns labels + confidence scores
        ↓
Lambda also calls Rekognition for text detection (OCR)
        ↓
Formats everything as JSON → sends back to browser
```

### index.html

```
User selects image → FileReader converts to base64
        ↓
Click Analyze → fetch() sends POST to API Gateway
        ↓
Shows loading steps animation
        ↓
Receives JSON response
        ↓
Renders caption, label cards, OCR text
```

---

## Common Errors & Fixes

| Error | Fix |
|---|---|
| CORS error in browser | Re-enable CORS in API Gateway and redeploy |
| `AccessDeniedException` | Check IAM role has S3 + Rekognition permissions |
| `NoSuchBucket` | Check `S3_BUCKET_NAME` environment variable in Lambda |
| Timeout error | Increase Lambda timeout to 30 seconds |
| 502 Bad Gateway | Check Lambda logs in CloudWatch for Python errors |
| API returns 403 | Make sure the POST method is deployed to `prod` stage |

---

## CloudWatch Logs (for debugging)

1. Go to **Lambda** → your function → **Monitor** tab
2. Click **View CloudWatch logs**
3. Click the latest log stream to see print() output from your Lambda

---

## AWS Free Tier Limits (you're safe!)

| Service | Free Tier |
|---|---|
| Lambda | 1 million requests/month |
| S3 | 5 GB storage, 20,000 GET requests |
| Rekognition | 5,000 images/month (first 12 months) |
| API Gateway | 1 million calls/month (first 12 months) |

---

## Future Improvements (Phase 2+)

- Add face/celebrity detection
- Add content moderation filter
- Process video frame-by-frame
- Export captions as CSV
- Multi-language caption output

---

Good luck! 🚀
