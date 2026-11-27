$ErrorActionPreference = "Stop"
$ppt = New-Object -ComObject PowerPoint.Application
$paths = @(
    "C:\Users\Akif Khan\Downloads\LeaseGuard_Capstone_Phase1_Presentation.pptx",
    "C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_Capstone_Phase1_Presentation.pptx",
    "C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\LeaseGuard_Capstone_Phase1_Presentation.pptx"
)

foreach ($p in $paths) {
    try {
        $pres = $ppt.Presentations.Open($p, 1, 0, 0)
        Write-Host "SUCCESS: Opened" $p "with" $pres.Slides.Count "slides."
        $pres.Close()
    } catch {
        Write-Host "FAILED for" $p ":" $_.Exception.Message
    }
}
$ppt.Quit()
