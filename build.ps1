$ErrorActionPreference = "Stop"

Write-Host "Creating src/agents.zip..."
if (Test-Path "src/agents.zip") {
    Remove-Item "src/agents.zip" -Force
}

Compress-Archive -Path @(
    "src/ingestion",
    "src/coverage",
    "src/payout",
    "src/trigger"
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
