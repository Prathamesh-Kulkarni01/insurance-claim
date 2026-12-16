# Insurance Claims Processing Framework (Agentic Flow)

An automated, serverless insurance claims processing pipeline built with **AWS Step Functions**, **AWS Lambda**, **Amazon S3**, **Amazon Textract**, **Amazon Bedrock / Google Gemini**, and **Terraform**.

**Live Demo UI:** https://prathamesh-kulkarni01.github.io/insurance-claim/

---

## Architecture

```mermaid
flowchart LR
    S3["Amazon S3<br/>(Claim, Policy & Receipt PDFs)"] -->|ObjectCreated Event| Trigger["Trigger Lambda"]
    Trigger -->|StartExecution| SFN["AWS Step Functions<br/>(workflow.asl.json)"]
    SFN --> Ingestion["1. Ingestion Lambda<br/>(Amazon Textract)"]
    Ingestion --> Coverage["2. Coverage Lambda<br/>(Gemini / Bedrock)"]
    Coverage --> Payout["3. Payout Lambda<br/>(Gemini / Bedrock)"]
    Payout --> Decision["4. Decision Lambda<br/>(If-Else Rules)"]
```

### Workflow Steps
1. **Trigger (`src/trigger/main.py`)**: Fires on `s3:ObjectCreated:*` events, generates a `job_id`, and starts the Step Functions state machine.
2. **Ingestion (`src/ingestion/main.py`)**: Uses **Amazon Textract** to extract text from:
   - The uploaded claim PDF (`claim.pdf`)
   - The matching policy PDF (`{policy_number}.pdf`)
   - Any receipt PDF in the same S3 folder (`*receipt*`)
3. **Coverage (`src/coverage/main.py`)**: Evaluates the claim against policy rules and policy period dates using **Google Gemini** (`gemini-2.5-flash`) or **Amazon Bedrock** (`us.amazon.nova-lite-v1:0`), returning `covered`, `base_procedure_covered`, `consumables_covered`, `copay_from_insured_percentage`, and `summary`.
4. **Payout (`src/payout/main.py`)**: Extracts `base_procedure_amount_paid`, `consumables_amount_paid`, and `total_amount_paid` from `receipt_text`.
5. **Decision (`src/decision/main.py`)**: Applies deterministic in-house if-else logic on Coverage + Payout outputs to return `pay_from_insurance` (`"yes"`/`"no"`) and `insurance_payout_amount`.

---

## Folder Structure

```text
insurance-claim/
├── build.ps1                          # Packages src/agents.zip and runs Terraform
├── .env                               # Local secrets (GEMINI_API_KEY) - gitignored
├── src/
│   ├── ingestion/main.py              # Textract extraction Lambda
│   ├── coverage/main.py               # Coverage evaluation Lambda
│   ├── payout/main.py                 # Receipt amount extraction Lambda
│   ├── decision/main.py               # Final payout decision Lambda
│   ├── trigger/main.py                # S3 -> Step Functions trigger Lambda
│   └── step_functions/
│       └── workflow.asl.json          # Step Functions ASL definition
└── infra/
    ├── main.tf                        # Root module wiring
    ├── provider.tf                    # AWS provider configuration
    ├── variables.tf                   # Root variables
    ├── modules/
    │   ├── iam/                       # IAM roles & policies
    │   ├── s3/                        # S3 bucket, versioning & S3 notification
    │   ├── lambda/                    # Lambda functions (agents.zip)
    │   └── step-functions/            # Step Functions state machine
    └── tenants/appicenter/dev/
        ├── main.tf                    # Dev environment entrypoint
        └── dev.auto.tfvars            # Dev environment variables
```

---

## Prerequisites

1. **AWS Account** with permissions to create IAM, S3, Lambda, Step Functions, and call Textract/Bedrock.
2. **AWS CLI v2** (`winget install Amazon.AWSCLI`)
3. **Terraform** (`winget install Hashicorp.Terraform`)
4. **Python 3.12+** (with `boto3` for local testing: `python -m pip install boto3`)
5. **Google Gemini API Key** (free tier from [Google AI Studio](https://aistudio.google.com/apikey)) — used when `GEMINI_API_KEY` is set; otherwise falls back to Amazon Bedrock.

---

## Setup & Deployment

### 1. Configure AWS Credentials
```powershell
aws configure
```
Enter your **AWS Access Key ID**, **AWS Secret Access Key**, and set default region to `us-east-1`.

### 2. Configure `.env`
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Deploy with `build.ps1`
Run the build script from the project root:
```powershell
.\build.ps1
```
This script:
1. Reads `GEMINI_API_KEY` from `.env` into `TF_VAR_gemini_api_key`.
2. Zips `src/ingestion`, `src/coverage`, `src/payout`, `src/decision`, and `src/trigger` into `src/agents.zip`.
3. Runs `terraform init`, `terraform validate`, and `terraform apply -auto-approve` in `infra/tenants/appicenter/dev`.

---

## Testing

### Option 1: Live End-to-End Test in AWS
1. Upload the policy PDF, receipt PDF, and claim PDF to S3 (upload `claim.pdf` last):
   ```cmd
   aws s3 cp src/ingestion/POL-123.pdf s3://appicenter-dev-claims-bucket/appicenter/POL-123.pdf --region us-east-1
   aws s3 cp src/ingestion/receipt.pdf s3://appicenter-dev-claims-bucket/appicenter/receipt.pdf --region us-east-1
   aws s3 cp src/ingestion/claim.pdf s3://appicenter-dev-claims-bucket/appicenter/claim.pdf --region us-east-1
   ```
2. Open **AWS Console → Step Functions → `appicenter-dev-claims-workflow`** to view the automatically triggered execution (**Ingestion → Coverage → Payout → Decision**) and inspect `decision_result`.

### Option 2: Local Testing
Run individual agent tests or the full local pipeline:
```cmd
set AWS_DEFAULT_REGION=us-east-1
python test_full_flow.py
```

---

## Cleanup

To destroy all created AWS resources:
```powershell
cd infra/tenants/appicenter/dev
terraform destroy -auto-approve
```
