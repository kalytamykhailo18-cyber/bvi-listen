# BVI Social Listening - Windows Task Scheduler Setup
# This script creates all automated tasks

$DashboardPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$PipelineScript = Join-Path $DashboardPath "run_pipeline.bat"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "BVI Social Listening - Task Scheduler Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[ERROR] This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    pause
    exit 1
}

# Delete existing tasks if they exist
Write-Host "[INFO] Removing existing tasks..." -ForegroundColor Yellow
Get-ScheduledTask -TaskName "bvi-*" -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false

# Create task for pipeline at :32, :32+6h, :32+12h, :32+18h
Write-Host "[INFO] Creating automated pipeline task..." -ForegroundColor Yellow

$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$PipelineScript`""

# Create 4 triggers for every 6 hours starting at :32
$trigger1 = New-ScheduledTaskTrigger -Daily -At "00:32"
$trigger2 = New-ScheduledTaskTrigger -Daily -At "06:32"
$trigger3 = New-ScheduledTaskTrigger -Daily -At "12:32"
$trigger4 = New-ScheduledTaskTrigger -Daily -At "18:32"

$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest

$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "bvi-data-pipeline" `
    -Action $action `
    -Trigger $trigger1,$trigger2,$trigger3,$trigger4 `
    -Principal $principal `
    -Settings $settings `
    -Description "BVI Social Listening - Automated data pipeline (runs every 6 hours)"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Task Scheduler Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Scheduled Task Created:" -ForegroundColor Cyan
Write-Host "  Name: bvi-data-pipeline" -ForegroundColor White
Write-Host "  Schedule: Every 6 hours at :32" -ForegroundColor White
Write-Host "  Times: 00:32, 06:32, 12:32, 18:32" -ForegroundColor White
Write-Host ""
Write-Host "The pipeline will:" -ForegroundColor Cyan
Write-Host "  1. Download data from Apify" -ForegroundColor White
Write-Host "  2. Transform to clean format" -ForegroundColor White
Write-Host "  3. Analyze sentiment" -ForegroundColor White
Write-Host "  4. Assign topics" -ForegroundColor White
Write-Host ""
Write-Host "To view tasks: taskschd.msc" -ForegroundColor Yellow
Write-Host "To test now: run_pipeline.bat" -ForegroundColor Yellow
Write-Host ""
pause
