param(
  [Parameter(Mandatory=$true)][string]$UrlsFile,
  [Parameter(Mandatory=$true)][string]$OutDir,
  [int]$TimeoutSec = 25
)

$ErrorActionPreference = "Continue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$results = @()
$us = [System.Text.UTF8Encoding]::new($false)

foreach ($line in Get-Content -LiteralPath $UrlsFile -Encoding UTF8) {
  $url = $line.Trim()
  if (-not $url -or $url.StartsWith("#")) { continue }
  $slug = ($url -replace "^https?://", "" -replace "[^A-Za-z0-9._-]+", "_").Trim("_")
  if ($slug.Length -gt 110) { $slug = $slug.Substring(0, 110) }
  $bodyPath = Join-Path $OutDir "$slug.body"
  $metaPath = Join-Path $OutDir "$slug.meta.json"
  $sw = [Diagnostics.Stopwatch]::StartNew()
  try {
    $r = Invoke-WebRequest -Uri $url -TimeoutSec $TimeoutSec -UseBasicParsing -MaximumRedirection 5 -Headers @{
      "User-Agent" = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CMITP-Research/0.1 public-no-auth"
      "Accept" = "text/html,application/xhtml+xml,application/json,application/atom+xml,text/plain,*/*;q=0.8"
    }
    [IO.File]::WriteAllText($bodyPath, [string]$r.Content, $us)
    $contentBytes = $us.GetBytes([string]$r.Content)
    $shaObj = [Security.Cryptography.SHA256]::Create()
    try { $shaBytes = $shaObj.ComputeHash($contentBytes) } finally { $shaObj.Dispose() }
    $sha = (($shaBytes | ForEach-Object { $_.ToString("x2") }) -join "")
    $final = $r.BaseResponse.RequestMessage.RequestUri.AbsoluteUri
    $meta = [ordered]@{
      url = $url; final_url = $final; status = [int]$r.StatusCode; ok = $true
      content_type = [string]$r.Headers["Content-Type"]; bytes = $contentBytes.Length
      sha256 = $sha; body = (Split-Path $bodyPath -Leaf); fetched_at = (Get-Date).ToString("o")
      elapsed_ms = $sw.ElapsedMilliseconds; error = $null
    }
  } catch {
    $meta = [ordered]@{
      url = $url; final_url = $null; status = $null; ok = $false
      content_type = $null; bytes = 0; sha256 = $null; body = $null
      fetched_at = (Get-Date).ToString("o"); elapsed_ms = $sw.ElapsedMilliseconds
      error = $_.Exception.Message
    }
  }
  $meta | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $metaPath -Encoding UTF8
  $results += [pscustomobject]$meta
  Write-Output ("{0} | {1} | bytes={2} | ms={3} | {4}" -f $meta.ok, $meta.status, $meta.bytes, $meta.elapsed_ms, $url)
}
$results | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $OutDir "fetch-summary.json") -Encoding UTF8
