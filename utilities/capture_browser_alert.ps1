$AlertMessage = $env:BNTYY_ALERT_MESSAGE

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class BrowserAlertWindow {
    [StructLayout(LayoutKind.Sequential)]
    public struct Bounds { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window, out uint processId);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Bounds bounds);
}
"@

$window = [BrowserAlertWindow]::GetForegroundWindow()
[uint32]$browserProcessId = 0
[void][BrowserAlertWindow]::GetWindowThreadProcessId($window, [ref]$browserProcessId)
if ((Get-Process -Id $browserProcessId).ProcessName -notin @('chrome', 'msedge', 'firefox', 'Playwright')) {
    throw 'A headed browser must be in the foreground to capture its alert.'
}

$root = [System.Windows.Automation.AutomationElement]::FromHandle($window)
$condition = [System.Windows.Automation.PropertyCondition]::new(
    [System.Windows.Automation.AutomationElement]::NameProperty, $AlertMessage
)
$deadline = [DateTime]::UtcNow.AddSeconds(5)
do {
    $alert = $root.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $condition)
    if ($alert -and -not $alert.Current.IsOffscreen) { break }
    Start-Sleep -Milliseconds 100
} while ([DateTime]::UtcNow -lt $deadline)
if (-not $alert -or $alert.Current.IsOffscreen) {
    throw 'The alert message was not visible in the browser window.'
}

$bounds = New-Object BrowserAlertWindow+Bounds
if ($window -ne [BrowserAlertWindow]::GetForegroundWindow() -or
    -not [BrowserAlertWindow]::GetWindowRect($window, [ref]$bounds)) {
    throw 'The browser window changed before capture.'
}

$width = $bounds.Right - $bounds.Left
$height = $bounds.Bottom - $bounds.Top
$bitmap = [System.Drawing.Bitmap]::new($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$stream = [System.IO.MemoryStream]::new()
try {
    $graphics.CopyFromScreen($bounds.Left, $bounds.Top, 0, 0, $bitmap.Size)
    $bitmap.Save($stream, [System.Drawing.Imaging.ImageFormat]::Png)
    [Console]::WriteLine([Convert]::ToBase64String($stream.ToArray()))
} finally {
    $stream.Dispose()
    $graphics.Dispose()
    $bitmap.Dispose()
}
