# Opens the built report in Word, fills the contents and the lists of figures and tables, saves it and exports the PDF.
# Run from the repository root:  powershell -File 1_Report\src\finalize_word.ps1
$ErrorActionPreference = "Stop"
$docx = (Resolve-Path ".\1_Report\FuzzyFactory_Report.docx").Path
$pdf  = $docx -replace '\.docx$', '.pdf'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($docx, $false, $false, $false)
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.UpdatePageNumbers() }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)   # 17 = PDF
    "pages: " + $doc.ComputeStatistics(2)
    $doc.Close(0)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
