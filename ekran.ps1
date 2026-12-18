# Hər ekran görüntüsündən əvvəl işlədin: .\ekran.ps1
# Tapşırıq tələbi: ekranda whoami, date və tələbə ID-si görünməlidir.
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"
$id = (Select-String -Path "$PSScriptRoot\src\common.py" -Pattern '^STUDENT_ID = "(.+)"').Matches[0].Groups[1].Value
Write-Host "Tələbə ID: $id" -ForegroundColor Yellow
Write-Host "PS> whoami" -ForegroundColor Cyan; whoami
Write-Host "PS> date" -ForegroundColor Cyan; Get-Date
