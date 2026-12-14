# Kiểm tra máy có đủ công cụ cho đồ án BI-DSS (chỉ đọc, không thay đổi gì).
# Chạy: powershell -ExecutionPolicy Bypass -File .\check_env.ps1
"== Dịch vụ SQL Server / SSAS"
Get-Service | Where-Object { $_.Name -match 'MSSQL|MSOLAP' } | Format-Table Name, Status -AutoSize | Out-String

"== Chế độ SSAS (cần: Multidimensional)"
try {
    [void][Reflection.Assembly]::LoadWithPartialName("Microsoft.AnalysisServices")
    $s = New-Object Microsoft.AnalysisServices.Server; $s.Connect("localhost")
    "ServerMode: $($s.ServerMode)  Version: $($s.Version)"; $s.Disconnect()
} catch { "KHÔNG kết nối được SSAS tại localhost: $($_.Exception.Message)" }

"== Phần mềm"
$keys = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'
Get-ItemProperty $keys -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName -match 'SQL Server 20\d\d \(64|Management Studio|Visual Studio (Community|Professional|Enterprise)|Integration Services Projects|OLE DB Driver|Microsoft 365|Office 16' } |
    Select-Object DisplayName, DisplayVersion | Sort-Object DisplayName -Unique | Format-Table -AutoSize | Out-String
"Power BI (Store): " + ((Get-AppxPackage *PowerBI*).Version -join ', ')
"VS có extension SSAS: " + (@(Get-ChildItem 'C:\Program Files\Microsoft Visual Studio\*\*\Common7\IDE\CommonExtensions\Microsoft\SSAS' -ErrorAction SilentlyContinue).Count -gt 0)
"VS có extension SSIS: " + (@(Get-ChildItem 'C:\Program Files\Microsoft Visual Studio\*\*\Common7\IDE\CommonExtensions\Microsoft\SSIS' -ErrorAction SilentlyContinue).Count -gt 0)

"== Python"
python -c "import sys; print(sys.version.split()[0])"
foreach ($m in 'pandas', 'sklearn', 'statsmodels', 'matplotlib', 'pyodbc') {
    python -c "import $m; print('$m', getattr($m, '__version__', 'ok'))" 2>$null
    if ($LASTEXITCODE -ne 0) { "$m : THIẾU" }
}
