$ErrorActionPreference = "Stop"

if (Test-Path ".env") {
    Get-Content ".env" | ForEach-Object {
        if ($_ -match "^GEMINI_API_KEY=(.+)$") {
            $env:TF_VAR_gemini_api_key = $Matches[1].Trim()
        }
    }
}

Write-Host "Creating src/agents.zip..."
if (Test-Path "src/agents.zip") {
    Remove-Item "src/agents.zip" -Force
}

Compress-Archive -Path @(
    "src/ingestion",
    "src/coverage",
    "src/payout",
    "src/decision",
    "src/trigger",
    "src/api"
) -DestinationPath "src/agents.zip" -Force

Write-Host "Running Terraform init, validate, and apply..."
Push-Location "infra/tenants/appicenter/dev"
try {
    terraform init
    terraform validate
    terraform apply -auto-approve
}
finally {
    Pop-Location
}
