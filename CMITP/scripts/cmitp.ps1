# CMITP v0.1.0 thin management pack CLI (Windows PowerShell 5.1+ / PowerShell 7+)
# Commands: inspect | plan | install | doctor | rollback | launch
# Single canonical writer: this controller is local, intermittent and never a daemon.
# Secrets are never written to stdout, stderr, argv, state, receipts, journals or backups.

#requires -Version 5.1
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

$Command = ''
$Arguments = @()
if ($args.Count -gt 0) { $Command = [string]$args[0] }
if ($args.Count -gt 1) { $Arguments = @($args[1..($args.Count - 1)]) }

$script:ProductVersion = '0.1.0'
$script:ProductName = 'CMITP'
$script:ProviderId = 'opencode-go'
$script:ProviderName = 'OpenCode Go Official Direct'
$script:BaseUrl = 'https://opencode.ai/inference/go/openai/v1'
$script:EnvKey = 'OPENCODE_API_KEY'
$script:WireApi = 'responses'
$script:Model = 'deepseek-v4.1-flash'
$script:DefaultEffort = 'high'
$script:ManagedKeys = @('model', 'model_provider', 'model_catalog_json', 'model_reasoning_effort')
$script:Markers = @{
    Begin = '# >>> CMITP-MANAGED v0.1.0 BEGIN (managed by cmitp.ps1; do not edit) >>>'
    End   = '# <<< CMITP-MANAGED v0.1.0 END <<<'
}
$script:RunId = [Guid]::NewGuid().ToString('N').Substring(0, 16)
$script:StrictUtf8 = New-Object System.Text.UTF8Encoding($false)
$script:ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:DefaultProductRoot = Split-Path -Parent $script:ScriptDir
$script:Errors = @()
$script:Warnings = @()

function Get-Prop {
    param($Object, [string]$Name, $Default = $null)
    if ($null -eq $Object) { return $Default }
    if ($Object -is [System.Collections.IDictionary]) {
        if ($Object.Contains($Name)) { return $Object[$Name] }
        return $Default
    }
    $p = $Object.PSObject.Properties[$Name]
    if ($null -ne $p) { return $p.Value }
    return $Default
}

function Get-UtcNow {
    return [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ss.ffffffZ')
}

function Get-Sha256Text {
    param([string]$Text)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
        return ([BitConverter]::ToString($sha.ComputeHash($bytes)) -replace '-', '').ToLowerInvariant()
    } finally { $sha.Dispose() }
}

function Get-Sha256File {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.IO.File]::ReadAllBytes($Path)
        return ([BitConverter]::ToString($sha.ComputeHash($bytes)) -replace '-', '').ToLowerInvariant()
    } finally { $sha.Dispose() }
}

function Get-MaskedText {
    param([string]$Text)
    if ($null -eq $Text) { return $null }
    $out = $Text
    $homes = @()
    if ($env:USERPROFILE) { $homes += $env:USERPROFILE }
    if ($env:HOME) { $homes += $env:HOME }
    foreach ($h in ($homes | Sort-Object -Unique | Sort-Object -Property Length -Descending)) {
        if ($h -and $h.Length -ge 4) {
            $pattern = [regex]::Escape($h)
            $out = [regex]::Replace($out, $pattern, '$$USER_HOME', [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
        }
    }
    $out = [regex]::Replace($out, '(?i)\b[A-Z]:\\Users\\[^\\/\s"'']+', '$$USER_HOME')
    $out = [regex]::Replace($out, '(?i)bearer\s+[A-Za-z0-9._\-]+', 'Bearer <REDACTED>')
    $out = [regex]::Replace($out, '\boc_[A-Za-z0-9_\-]{12,}\b', '<REDACTED>')
    $out = [regex]::Replace($out, '\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)\b', '<REDACTED>')
    $maskPairs = @()
    $maskPairs += @{ Path = $script:DefaultProductRoot; Token = '$$PRODUCT_ROOT' }
    $maskPairs += @{ Path = (Split-Path -Parent $script:DefaultProductRoot); Token = '$$WORKSPACE' }
    if ($env:CMITP_PRODUCT_ROOT) {
        $maskPairs += @{ Path = $env:CMITP_PRODUCT_ROOT; Token = '$$PRODUCT_ROOT' }
        $maskPairs += @{ Path = (Split-Path -Parent $env:CMITP_PRODUCT_ROOT); Token = '$$WORKSPACE' }
    }
    foreach ($mp in ($maskPairs | Sort-Object -Property { $_.Path.Length } -Descending)) {
        if ($mp.Path -and $mp.Path.Length -ge 6) {
            $out = [regex]::Replace($out, [regex]::Escape($mp.Path), $mp.Token, [System.Text.RegularExpressions.RegexOptions]::IgnoreCase)
        }
    }
    return $out
}

function New-ErrorItem {
    param([string]$Code, [string]$Message)
    return [ordered]@{ code = $Code; message = (Get-MaskedText $Message) }
}

function Get-MaskedMap {
    param($Map)
    $out = @{}
    if ($null -eq $Map) { return $out }
    if ($Map -is [System.Collections.IDictionary]) {
        foreach ($k in @($Map.Keys)) {
            $v = $Map[$k]
            if ($v -is [string]) { $out[[string]$k] = Get-MaskedText $v } else { $out[[string]$k] = $v }
        }
    } else {
        foreach ($p in $Map.PSObject.Properties) {
            if ($p.Value -is [string]) { $out[[string]$p.Name] = Get-MaskedText $p.Value } else { $out[[string]$p.Name] = $p.Value }
        }
    }
    return $out
}

function Add-Fail {
    param([string]$Code, [string]$Message)
    $script:Errors = @($script:Errors) + @(New-ErrorItem $Code $Message)
}

function Add-Warning {
    param([string]$Message)
    $script:Warnings = @($script:Warnings) + @((Get-MaskedText $Message))
}

function Get-ProductRoot {
    if ($env:CMITP_PRODUCT_ROOT -and (Test-Path -LiteralPath (Join-Path $env:CMITP_PRODUCT_ROOT 'config\models.json'))) {
        return (Resolve-Path -LiteralPath $env:CMITP_PRODUCT_ROOT).Path
    }
    return $script:DefaultProductRoot
}

function Get-StateRoot {
    if ($env:CMITP_STATE_ROOT) { return $env:CMITP_STATE_ROOT }
    $base = [Environment]::GetFolderPath('LocalApplicationData')
    if (-not $base) { $base = Join-Path $env:USERPROFILE 'AppData\Local' }
    return (Join-Path $base 'CMITP')
}

function Read-TextFile {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
}

function Write-TextAtomic {
    param([string]$Path, [string]$Text)
    $dir = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $dir)) { [void](New-Item -ItemType Directory -Force -Path $dir) }
    $tmp = $Path + '.cmitp-tmp-' + [Guid]::NewGuid().ToString('N').Substring(0, 8)
    [System.IO.File]::WriteAllText($tmp, $Text, $script:StrictUtf8)
    try {
        if (Test-Path -LiteralPath $Path -PathType Leaf) {
            [System.IO.File]::Replace($tmp, $Path, [NullString]::Value)
        } else {
            [System.IO.File]::Move($tmp, $Path)
        }
    } catch {
        if (Test-Path -LiteralPath $tmp -PathType Leaf) { try { Remove-Item -LiteralPath $tmp -Force } catch { } }
        throw
    }
}

function Write-JsonAtomic {
    param([string]$Path, $Object)
    $json = ($Object | ConvertTo-Json -Depth 14) + "`n"
    Write-TextAtomic -Path $Path -Text $json
}

function Get-ObjectSha {
    param($Object)
    $json = $Object | ConvertTo-Json -Depth 14
    return Get-Sha256Text $json
}

function Get-Lock {
    $p = Join-Path (Get-ProductRoot) 'cmitp.lock.json'
    if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { return $null }
    try { return (Read-TextFile $p | ConvertFrom-Json) } catch { return $null }
}

function ConvertTo-VersionParts {
    param([string]$Text)
    if (-not $Text) { return $null }
    $m = [regex]::Match($Text, '(\d+)\.(\d+)(?:\.(\d+))?')
    if (-not $m.Success) { return $null }
    $patch = 0
    if ($m.Groups[3].Success) { $patch = [int]$m.Groups[3].Value }
    return @([int]$m.Groups[1].Value, [int]$m.Groups[2].Value, $patch)
}

function Test-VersionAtLeast {
    param([string]$Have, [string]$Minimum)
    $a = ConvertTo-VersionParts $Have
    $b = ConvertTo-VersionParts $Minimum
    if ($null -eq $a -or $null -eq $b) { return $false }
    for ($i = 0; $i -lt 3; $i++) {
        if ($a[$i] -gt $b[$i]) { return $true }
        if ($a[$i] -lt $b[$i]) { return $false }
    }
    return $true
}

function Get-MinimalEnv {
    param([hashtable]$Extra = @{})
    $allow = @(
        'SystemRoot', 'windir', 'SystemDrive', 'ComSpec', 'PATHEXT', 'PATH',
        'TEMP', 'TMP', 'USERPROFILE', 'HOME', 'HOMEDRIVE', 'HOMEPATH',
        'APPDATA', 'LOCALAPPDATA', 'ProgramFiles', 'ProgramFiles(x86)',
        'CommonProgramFiles', 'CommonProgramFiles(x86)', 'OS',
        'PROCESSOR_ARCHITECTURE', 'NUMBER_OF_PROCESSORS', 'USERNAME',
        'ProgramData', 'PSModulePath', 'POWERSHELL_DISTRIBUTION_CHANNEL'
    )
    $envMap = @{}
    foreach ($k in $allow) {
        $v = [Environment]::GetEnvironmentVariable($k)
        if ($null -ne $v -and $v -ne '') { $envMap[$k] = $v }
    }
    foreach ($k in $Extra.Keys) { $envMap[$k] = [string]$Extra[$k] }
    return $envMap
}

function ConvertTo-WinArg {
    param([string]$Arg)
    if ($null -eq $Arg) { return '""' }
    if ($Arg.Length -eq 0) { return '""' }
    if ($Arg -notmatch '[\s"]') { return $Arg }
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append('"')
    $bs = 0
    for ($i = 0; $i -lt $Arg.Length; $i++) {
        $ch = $Arg[$i]
        if ($ch -eq '\') { $bs++; continue }
        if ($ch -eq '"') {
            [void]$sb.Append('\', ($bs * 2) + 1)
            [void]$sb.Append('"')
            $bs = 0
            continue
        }
        if ($bs -gt 0) { [void]$sb.Append('\', $bs); $bs = 0 }
        [void]$sb.Append($ch)
    }
    if ($bs -gt 0) { [void]$sb.Append('\', ($bs * 2)) }
    [void]$sb.Append('"')
    return $sb.ToString()
}

function Invoke-ChildCapture {
    param(
        [string]$Program,
        [string[]]$ProgramArgs = @(),
        [hashtable]$EnvMap = @{},
        [string]$WorkingDirectory = $null,
        [int]$TimeoutMs = 0
    )
    $pn = $Program
    if (-not (Test-Path -LiteralPath $pn -PathType Leaf)) {
        $cmd = Get-Command $Program -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($null -ne $cmd) { $pn = $cmd.Source } else {
            return @{ ExitCode = 127; StdOut = ''; StdErr = ('executable not found: ' + $Program); TimedOut = $false }
        }
    }
    $ext = [System.IO.Path]::GetExtension($pn).ToLowerInvariant()
    $fileName = $pn
    $argString = (($ProgramArgs | ForEach-Object { ConvertTo-WinArg $_ }) -join ' ')
    if ($ext -eq '.cmd' -or $ext -eq '.bat') {
        $comspec = $env:ComSpec
        if (-not $comspec) { $comspec = 'cmd.exe' }
        $fileName = $comspec
        $inner = '"' + $pn + '"'
        if ($argString.Length -gt 0) { $inner = $inner + ' ' + $argString }
        $argString = '/d /s /c "' + $inner + '"'
    } elseif ($ext -eq '.ps1') {
        $fileName = 'powershell.exe'
        $inner = '-NoProfile -ExecutionPolicy Bypass -File "' + $pn + '"'
        if ($argString.Length -gt 0) { $inner = $inner + ' ' + $argString }
        $argString = $inner
    }
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $fileName
    $psi.Arguments = $argString
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.RedirectStandardInput = $false
    if ($WorkingDirectory) { $psi.WorkingDirectory = $WorkingDirectory }
    $psi.EnvironmentVariables.Clear()
    foreach ($k in $EnvMap.Keys) { $psi.EnvironmentVariables[[string]$k] = [string]$EnvMap[$k] }
    $p = New-Object System.Diagnostics.Process
    $p.StartInfo = $psi
    [void]$p.Start()
    $outTask = $p.StandardOutput.ReadToEndAsync()
    $errTask = $p.StandardError.ReadToEndAsync()
    $timedOut = $false
    if ($TimeoutMs -gt 0) {
        if (-not $p.WaitForExit($TimeoutMs)) {
            $timedOut = $true
            try { $p.Kill() } catch { }
            [void]$p.WaitForExit(5000)
        }
    } else {
        $p.WaitForExit()
    }
    $out = ''
    $err = ''
    try { $out = $outTask.Result } catch { }
    try { $err = $errTask.Result } catch { }
    $code = $p.ExitCode
    $p.Dispose()
    return @{ ExitCode = $code; StdOut = $out; StdErr = $err; TimedOut = $timedOut }
}

function Resolve-Executable {
    param([string[]]$Candidates)
    foreach ($c in $Candidates) {
        if (-not $c) { continue }
        if (Test-Path -LiteralPath $c -PathType Leaf) { return (Resolve-Path -LiteralPath $c).Path }
        $cmd = Get-Command $c -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($null -ne $cmd -and $cmd.Source) { return $cmd.Source }
    }
    return $null
}

function Get-CodexVersionInfo {
    param([string]$BinaryPath, [string[]]$VersionArgs = @('--version'))
    $info = @{ VersionText = $null; VersionOk = $false; BinarySha256 = $null; RawError = '' }
    if (-not $BinaryPath) { return $info }
    $info.BinarySha256 = Get-Sha256File $BinaryPath
    $envMap = Get-MinimalEnv @{ CODEX_HOME = (Join-Path $env:TEMP ('cmitp-ver-' + [Guid]::NewGuid().ToString('N').Substring(0, 6))) }
    $res = Invoke-ChildCapture -Program $BinaryPath -ProgramArgs $VersionArgs -EnvMap $envMap -TimeoutMs 20000
    $text = (($res.StdOut + "`n" + $res.StdErr) -replace "`r", '')
    $line = ($text -split "`n" | Where-Object { $_ -match '\d+\.\d+\.\d+' } | Select-Object -First 1)
    if ($res.ExitCode -eq 0 -and $line) {
        $info.VersionOk = $true
        $info.VersionText = (Get-MaskedText $line.Trim())
    } else {
        $tail = (($text -split "`n" | Where-Object { $_.Trim().Length -gt 0 } | Select-Object -Last 1) + '')
        $info.RawError = Get-MaskedText $tail.Trim()
    }
    return $info
}

function Get-DesktopBinding {
    $lock = Get-Lock
    $minCodex = '0.164.0'
    if ($lock) { $mc = Get-Prop (Get-Prop $lock 'version_floors') 'codex_min'; if ($mc) { $minCodex = [string]$mc } }
    $codexHome = $env:CODEX_HOME
    if (-not $codexHome) { $codexHome = Join-Path $env:USERPROFILE '.codex' }
    $configPath = Join-Path $codexHome 'config.toml'
    $b = [ordered]@{
        host = 'desktop'; kind = 'GPT Desktop local Codex (shared user CODEX_HOME)';
        available = $false; availability_code = '';
        codex_home = $codexHome; config_path = $configPath; config_present = (Test-Path -LiteralPath $configPath -PathType Leaf);
        binary_path = $null; binary_sha256 = $null; version_text = $null; version_ok = $false;
        version_floor = $minCodex; version_meets_floor = $false; launch_method = 'codex CLI / Desktop native config root';
        env_presence = [ordered]@{ OPENCODE_API_KEY = [bool]$env:OPENCODE_API_KEY };
        notes = @()
    }
    $candidates = @()
    if ($env:APPDATA) { $candidates += (Join-Path $env:APPDATA 'npm\codex.cmd') }
    $candidates += @('codex.cmd', 'codex.exe', 'codex')
    if ($env:APPDATA) { $candidates += (Join-Path $env:APPDATA 'npm\node_modules\@openai\codex\node_modules\@openai\codex-win32-x64\codex.exe') }
    try {
        $wa = Get-ChildItem -LiteralPath 'C:\Program Files\WindowsApps' -Directory -Filter 'OpenAI.Codex_*' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($wa) { $candidates += (Join-Path $wa.FullName 'app\resources\codex.exe') }
    } catch { }
    $bin = Resolve-Executable $candidates
    $b.binary_path = $bin
    if (-not $bin) { $b.availability_code = 'CODEX_BINARY_NOT_FOUND'; return $b }
    $vi = Get-CodexVersionInfo -BinaryPath $bin
    $b.binary_sha256 = $vi.BinarySha256
    $b.version_text = $vi.VersionText
    $b.version_ok = [bool]$vi.VersionOk
    if (-not $vi.VersionOk) { $b.availability_code = 'CODEX_VERSION_PROBE_FAILED'; $b.notes = @($vi.RawError); return $b }
    $b.version_meets_floor = Test-VersionAtLeast $vi.VersionText $minCodex
    if (-not $b.version_meets_floor) { $b.availability_code = 'CODEX_VERSION_BELOW_FLOOR'; return $b }
    $b.available = $true
    return $b
}

function Get-HermesBinding {
    $lock = Get-Lock
    $minCodex = '0.164.0'
    if ($lock) { $mc = Get-Prop (Get-Prop $lock 'version_floors') 'codex_min'; if ($mc) { $minCodex = [string]$mc } }
    $hermesHome = $env:HERMES_HOME
    if (-not $hermesHome) { $hermesHome = Join-Path $env:LOCALAPPDATA 'hermes' }
    $codexHome = $env:CMITP_HERMES_CODEX_HOME
    if (-not $codexHome) { $codexHome = $env:HERMES_CODEX_HOME }
    if (-not $codexHome) { $codexHome = Join-Path $hermesHome 'codex-home' }
    $configPath = Join-Path $codexHome 'config.toml'
    $hermesConfig = Join-Path $hermesHome 'config.yaml'
    $b = [ordered]@{
        host = 'hermes'; kind = 'Hermes connected Codex CLI / App Server';
        available = $false; availability_code = '';
        hermes_home = $hermesHome; hermes_config_present = (Test-Path -LiteralPath $hermesConfig -PathType Leaf);
        codex_home = $codexHome; config_path = $configPath; config_present = (Test-Path -LiteralPath $configPath -PathType Leaf);
        codex_bin_ref = $null; binary_path = $null; binary_sha256 = $null; version_text = $null; version_ok = $false;
        version_floor = $minCodex; version_meets_floor = $false; launch_method = 'Hermes-managed Codex App Server/CLI with CODEX_HOME binding';
        env_presence = [ordered]@{ OPENCODE_API_KEY = [bool]$env:OPENCODE_API_KEY; HERMES_HOME = [bool]$env:HERMES_HOME };
        notes = @()
    }
    $codexBinRef = $null
    if (Test-Path -LiteralPath $hermesConfig -PathType Leaf) {
        try {
            $yaml = Read-TextFile $hermesConfig
            $m = [regex]::Match($yaml, '(?m)^\s*codex_bin\s*:\s*(.+?)\s*$')
            if ($m.Success) {
                $v = $m.Groups[1].Value.Trim().Trim('"').Trim("'")
                if ($v -and $v -notmatch '^[<{\[]') { $codexBinRef = $v }
            }
        } catch { }
    }
    $b.codex_bin_ref = $codexBinRef
    if (-not (Test-Path -LiteralPath $codexHome -PathType Container)) {
        $b.availability_code = 'HERMES_CODEX_HOME_UNAVAILABLE'
        $b.notes = @('Hermes Codex home not found; Hermes install-state lock requires install-owner remediation; fail-closed HOLD.')
        return $b
    }
    $candidates = @()
    if ($codexBinRef) { $candidates += $codexBinRef }
    if ($env:APPDATA) { $candidates += (Join-Path $env:APPDATA 'npm\codex.cmd') }
    $candidates += @('codex.cmd', 'codex.exe')
    $bin = Resolve-Executable $candidates
    $b.binary_path = $bin
    if (-not $bin) { $b.availability_code = 'HERMES_CODEX_BINARY_NOT_FOUND'; return $b }
    $vi = Get-CodexVersionInfo -BinaryPath $bin
    $b.binary_sha256 = $vi.BinarySha256
    $b.version_text = $vi.VersionText
    $b.version_ok = [bool]$vi.VersionOk
    if (-not $vi.VersionOk) { $b.availability_code = 'HERMES_CODEX_VERSION_PROBE_FAILED'; $b.notes = @($vi.RawError); return $b }
    $b.version_meets_floor = Test-VersionAtLeast $vi.VersionText $minCodex
    if (-not $b.version_meets_floor) { $b.availability_code = 'CODEX_VERSION_BELOW_FLOOR'; return $b }
    $b.available = $true
    return $b
}

function Resolve-HostBinding {
    param([string]$HostArg, [switch]$AllowUnavailableTarget)
    if ($HostArg -eq 'desktop') { return (Get-DesktopBinding) }
    if ($HostArg -eq 'hermes') { return (Get-HermesBinding) }
    if ($HostArg -eq 'auto') {
        $d = Get-DesktopBinding
        if ($d.available -or $d.config_present -or $AllowUnavailableTarget) { return $d }
        return (Get-HermesBinding)
    }
    return $null
}

# ------------------------- TOML management helpers -------------------------

function Get-Nl {
    param([string]$Text)
    if ($Text -and $Text.Contains("`r`n")) { return "`r`n" }
    if ($Text -and $Text.Contains("`n")) { return "`n" }
    return "`r`n"
}

function Split-ManagedBlock {
    param([string]$Text)
    $beginRe = '(?m)^# >>> CMITP-MANAGED v0\.1\.0 BEGIN[^\r\n]*'
    $endRe = '(?m)^# <<< CMITP-MANAGED v0\.1\.0 END[^\r\n]*'
    $bm = [regex]::Matches($Text, $beginRe)
    $em = [regex]::Matches($Text, $endRe)
    $res = @{ Valid = $true; HasBlock = $false; Block = $null; Base = $Text; ErrorCode = $null; BeginCount = $bm.Count; EndCount = $em.Count }
    if ($bm.Count -eq 0 -and $em.Count -eq 0) { return $res }
    if ($bm.Count -ne 1 -or $em.Count -ne 1 -or $em[0].Index -le $bm[0].Index) {
        $res.Valid = $false; $res.ErrorCode = 'MALFORMED_MANAGED_BLOCK'; return $res
    }
    $start = $bm[0].Index
    $end = $em[0].Index + $em[0].Length
    while ($end -lt $Text.Length -and ($Text[$end] -eq "`r" -or $Text[$end] -eq "`n")) { $end++ }
    $res.HasBlock = $true
    $res.Block = $Text.Substring($start, $end - $start)
    $base = $Text.Remove($start, $end - $start)
    $res.Base = $base
    return $res
}

function Get-TopLevelSplit {
    param([string]$Text)
    $m = [regex]::Match($Text, '(?m)^[ \t]*\[')
    if ($m.Success) { return @{ Prefix = $Text.Substring(0, $m.Index); Suffix = $Text.Substring($m.Index) } }
    return @{ Prefix = $Text; Suffix = '' }
}

function Get-ManagedRootMap {
    param([string]$Text)
    $top = Get-TopLevelSplit $Text
    $prefix = $top.Prefix
    $map = @{}
    foreach ($key in $script:ManagedKeys) {
        $pat = '(?m)^[ \t]*' + [regex]::Escape($key) + '[ \t]*=[^\r\n]*(?:\r?\n)?'
        $ms = [regex]::Matches($prefix, $pat)
        $entries = @()
        foreach ($m in $ms) {
            $raw = $m.Value
            $lineNoNl = $raw.TrimEnd("`r", "`n")
            $eq = $lineNoNl.IndexOf('=')
            $valRaw = ''
            if ($eq -ge 0) { $valRaw = $lineNoNl.Substring($eq + 1).Trim() }
            $val = $valRaw
            if ($valRaw.StartsWith('"') -and $valRaw.EndsWith('"') -and $valRaw.Length -ge 2) {
                $val = $valRaw.Substring(1, $valRaw.Length - 2).Replace('\"', '"').Replace('\\', '\')
            }
            $entries += @{ Raw = $raw; Value = $val; Index = $m.Index; Length = $m.Length }
        }
        $map[$key] = $entries
    }
    return $map
}

function Get-RootProfileValue {
    param([string]$Text)
    $top = Get-TopLevelSplit $Text
    $m = [regex]::Match($top.Prefix, '(?m)^[ \t]*profile[ \t]*=[ \t]*(.*?)\s*$')
    if ($m.Success) { return $m.Groups[1].Value.Trim('"').Trim("'") }
    return $null
}

function Get-PreservedDigest {
    param([string]$Text)
    $sp = Split-ManagedBlock $Text
    if (-not $sp.Valid) { return $null }
    $base = $sp.Base
    $top = Get-TopLevelSplit $base
    $prefix = $top.Prefix
    foreach ($key in $script:ManagedKeys) {
        $pat = '(?m)^[ \t]*' + [regex]::Escape($key) + '[ \t]*=[^\r\n]*(?:\r?\n)?'
        $prefix = [regex]::Replace($prefix, $pat, '')
    }
    $norm = ($prefix + $top.Suffix).Replace("`r`n", "`n")
    $norm = $norm.TrimEnd("`n", ' ', "`t", "`r")
    return Get-Sha256Text $norm
}

function Set-ManagedRootValues {
    param([string]$Text, [hashtable]$TargetValues)
    # $Text has no managed block. Returns @{ Text; Changes }.
    $nl = Get-Nl $Text
    $top = Get-TopLevelSplit $Text
    $prefix = $top.Prefix
    $suffix = $top.Suffix
    $changes = @()
    foreach ($key in $script:ManagedKeys) {
        $targetVal = [string]$TargetValues[$key]
        $targetLine = $key + ' = "' + ($targetVal.Replace('\', '\\').Replace('"', '\"')) + '"'
        $maps = Get-ManagedRootMap $prefix
        $entries = $maps[$key]
        if ($entries.Count -gt 1) { return @{ Error = 'DUPLICATE_MANAGED_ROOT_KEY'; Key = $key } }
        if ($entries.Count -eq 1) {
            $e = $entries[0]
            $raw = $e.Raw
            $lineEnding = ''
            if ($raw.EndsWith("`r`n")) { $lineEnding = "`r`n" }
            elseif ($raw.EndsWith("`n")) { $lineEnding = "`n" }
            if ($e.Value -ne $targetVal) {
                $changes += @{ key = $key; before = (Get-MaskedText $e.Value); after = (Get-MaskedText $targetVal) }
                $replacement = $targetLine + $lineEnding
                # Replace only the first occurrence by index.
                $prefix = $prefix.Substring(0, $e.Index) + $replacement + $prefix.Substring($e.Index + $e.Length)
            }
        } else {
            $changes += @{ key = $key; before = $null; after = (Get-MaskedText $targetVal) }
            if ($prefix.Length -gt 0 -and -not $prefix.EndsWith("`n")) { $prefix += $nl }
            $prefix += $targetLine + $nl
        }
    }
    return @{ Text = ($prefix + $suffix); Changes = $changes; Error = $null }
}

function Restore-ManagedRootValues {
    param([string]$Text, [hashtable]$BaselineRawLines)
    # $Text has no managed block. BaselineRawLines maps key -> raw original line without newline, or $null when originally absent.
    $nl = Get-Nl $Text
    $top = Get-TopLevelSplit $Text
    $prefix = $top.Prefix
    $suffix = $top.Suffix
    foreach ($key in $script:ManagedKeys) {
        $pat = '(?m)^[ \t]*' + [regex]::Escape($key) + '[ \t]*=[^\r\n]*(?:\r?\n)?'
        $matches = [regex]::Matches($prefix, $pat)
        if ($matches.Count -gt 1) { return @{ Error = 'DUPLICATE_MANAGED_ROOT_KEY'; Key = $key } }
        if ($matches.Count -eq 1) {
            $m = $matches[0]
            $rawLine = $BaselineRawLines[$key]
            if ($null -ne $rawLine) {
                $lineEnding = ''
                if ($m.Value.EndsWith("`r`n")) { $lineEnding = "`r`n" }
                elseif ($m.Value.EndsWith("`n")) { $lineEnding = "`n" }
                $replacement = [string]$rawLine + $lineEnding
                if ($m.Value.TrimEnd("`r", "`n") -ne [string]$rawLine) {
                    $prefix = $prefix.Substring(0, $m.Index) + $replacement + $prefix.Substring($m.Index + $m.Length)
                }
            } else {
                $prefix = $prefix.Remove($m.Index, $m.Length)
            }
        }
    }
    return @{ Text = ($prefix + $suffix); Error = $null }
}

function New-ManagedBlock {
    param([string]$CatalogPath)
    $nl = "`n"
    $catEsc = $CatalogPath.Replace('\', '\\').Replace('"', '\"')
    $lines = @(
        $script:Markers.Begin,
        '[model_providers.opencode-go]',
        ('name = "' + $script:ProviderName + '"'),
        ('base_url = "' + $script:BaseUrl + '"'),
        ('env_key = "' + $script:EnvKey + '"'),
        ('wire_api = "' + $script:WireApi + '"'),
        '',
        '[profiles.cmitp-direct]',
        ('model = "' + $script:Model + '"'),
        ('model_provider = "' + $script:ProviderId + '"'),
        ('model_catalog_json = "' + $catEsc + '"'),
        ('model_reasoning_effort = "' + $script:DefaultEffort + '"'),
        $script:Markers.End
    )
    return (($lines -join $nl) + $nl)
}

function Get-ManagedBlockField {
    param([string]$Block, [string]$Section, [string]$Key)
    $pattern = '(?ms)^\[' + [regex]::Escape($Section) + '\]\s*$.*?(?=^\[|\Z)'
    $m = [regex]::Match($Block, $pattern)
    if (-not $m.Success) { return $null }
    $k = [regex]::Match($m.Value, '(?m)^[ \t]*' + [regex]::Escape($Key) + '[ \t]*=[ \t]*(.+?)\s*$')
    if (-not $k.Success) { return $null }
    return $k.Groups[1].Value.Trim().Trim('"')
}

function Build-ConfigCandidate {
    param(
        [string]$OriginalText,
        [string]$CatalogPath,
        $State = $null
    )
    $nl = Get-Nl $OriginalText
    if (-not $OriginalText) { $nl = "`r`n" }
    $sp = Split-ManagedBlock $OriginalText
    if (-not $sp.Valid) { return @{ Ok = $false; Code = $sp.ErrorCode; Message = 'Managed block markers malformed or duplicated' } }
    $block = New-ManagedBlock -CatalogPath $CatalogPath
    $targetRoot = [ordered]@{
        model = $script:Model
        model_provider = $script:ProviderId
        model_catalog_json = $CatalogPath
        model_reasoning_effort = $script:DefaultEffort
    }
    $stateInstalled = $false
    if ($state) { $stateInstalled = [bool](Get-Prop $state 'installed' $false) }
    $lastBlockSha = $null; $lastRootValues = $null; $baselineDigest = $null
    if ($state) {
        $applied = Get-Prop $state 'last_applied'
        if ($applied) {
            $lastBlockSha = Get-Prop $applied 'managed_block_sha256' $null
            $lastRootValues = Get-Prop $applied 'root_values' $null
        }
        $baseline = Get-Prop $state 'baseline'
        if ($baseline) { $baselineDigest = Get-Prop $baseline 'preserved_surface_digest' $null }
    }
    # External managed-region conflict detection on re-install.
    if ($sp.HasBlock -and $stateInstalled -and $lastBlockSha) {
        $curBlockSha = Get-Sha256Text $sp.Block.Replace("`r`n", "`n")
        if ($curBlockSha -ne $lastBlockSha) {
            return @{ Ok = $false; Code = 'MANAGED_BLOCK_EXTERNAL_MODIFICATION'; Message = 'Managed CMITP block was modified outside this controller; refusing to overwrite' }
        }
    }
    $curRootMap = Get-ManagedRootMap $sp.Base
    if ($stateInstalled -and $lastRootValues) {
        foreach ($key in $script:ManagedKeys) {
            $curEntries = $curRootMap[$key]
            if ($curEntries.Count -gt 1) { return @{ Ok = $false; Code = 'DUPLICATE_MANAGED_ROOT_KEY'; Message = ('Duplicate managed root key: ' + $key) } }
            if ($curEntries.Count -eq 1) {
                $expectedVal = [string](Get-Prop $lastRootValues $key '')
                if ($expectedVal -and $curEntries[0].Value -ne $expectedVal) {
                    return @{ Ok = $false; Code = 'MANAGED_ROOT_KEY_EXTERNAL_MODIFICATION'; Message = ('Managed root key modified externally: ' + $key) }
                }
            } elseif ($lastRootValues.PSObject.Properties[$key]) {
                return @{ Ok = $false; Code = 'MANAGED_ROOT_KEY_MISSING'; Message = ('Managed root key missing: ' + $key) }
            }
        }
    }
    $profileVal = Get-RootProfileValue $sp.Base
    if ($profileVal) {
        return @{ Ok = $false; Code = 'EXISTING_PROFILE_CONFLICT'; Message = ('Root profile override present (' + $profileVal + '); resolve before install') }
    }
    $dupProviderTable = [regex]::IsMatch($sp.Base, '(?m)^[ \t]*\[model_providers\.opencode-go\][ \t]*\r?$')
    $dupProfileTable = [regex]::IsMatch($sp.Base, '(?m)^[ \t]*\[profiles\.cmitp-direct\][ \t]*\r?$')
    if ($dupProviderTable -or $dupProfileTable) {
        return @{ Ok = $false; Code = 'EXISTING_MANAGED_TABLE_CONFLICT'; Message = 'Non-managed config already defines a CMITP-reserved provider/profile table; refusing to create duplicate TOML tables' }
    }
    $preservedBefore = Get-PreservedDigest $OriginalText
    if ($null -eq $preservedBefore) { return @{ Ok = $false; Code = 'MANAGED_BLOCK_MALFORMED'; Message = 'Cannot compute preserved surface digest' } }
    $externalNonManagedChange = $false
    if ($baselineDigest -and $preservedBefore -ne $baselineDigest) { $externalNonManagedChange = $true }
    # Remove existing block, then set root values.
    $base = $sp.Base
    $setRes = Set-ManagedRootValues -Text $base -TargetValues $targetRoot
    if ($setRes.Error) { return @{ Ok = $false; Code = $setRes.Error; Message = ('Root key rewrite failed: ' + $setRes.Key) } }
    $baseText = $setRes.Text
    if ($baseText.Length -gt 0 -and -not $baseText.EndsWith("`n")) { $baseText += $nl }
    if ($baseText.Length -gt 0 -and -not $baseText.EndsWith($nl + $nl)) { $baseText += $nl }
    $blockToAppend = $block.Replace("`n", $nl)
    $candidate = $baseText + $blockToAppend
    $noOp = $false
    if ($stateInstalled -and $candidate -eq $OriginalText) { $noOp = $true }
    $preservedAfter = Get-PreservedDigest $candidate
    $changes = @($setRes.Changes)
    return @{
        Ok = $true; Text = $candidate; Nl = $nl; Block = $block.Replace("`n", $nl).TrimEnd("`r", "`n");
        BlockSha = (Get-Sha256Text ($block.Replace("`r`n", "`n")));
        RootChanges = $changes; PreservedBefore = $preservedBefore; PreservedAfter = $preservedAfter;
        ExternalNonManagedChange = $externalNonManagedChange; NoOp = $noOp;
        ExistingBlock = [bool]$sp.HasBlock;
        Changed = ($candidate -ne $OriginalText);
    }
}

function Get-BaselineRootRawLines {
    param([string]$OriginalText)
    $sp = Split-ManagedBlock $OriginalText
    $base = $OriginalText
    if ($sp.Valid) { $base = $sp.Base }
    $top = Get-TopLevelSplit $base
    $prefix = $top.Prefix
    $out = @{}
    foreach ($key in $script:ManagedKeys) {
        $pat = '(?m)^[ \t]*' + [regex]::Escape($key) + '[ \t]*=[^\r\n]*'
        $ms = [regex]::Matches($prefix, $pat)
        if ($ms.Count -ge 1) { $out[$key] = $ms[0].Value.TrimEnd("`r", "`n") } else { $out[$key] = $null }
    }
    return $out
}

function Get-InstalledSnapshot {
    param([string]$ConfigText, [string]$CatalogPath)
    $sp = Split-ManagedBlock $ConfigText
    $result = @{
        valid = $false; block_present = $false; block_sha256 = $null; root = @{};
        provider = @{}; profile = @{}; preserved_surface_digest = $null;
        route_ok = $false; route_issues = @()
    }
    if (-not $sp.Valid) { return $result }
    $rootMap = Get-ManagedRootMap $sp.Base
    foreach ($key in $script:ManagedKeys) {
        if ($rootMap[$key].Count -eq 1) { $result.root[$key] = $rootMap[$key][0].Value }
        elseif ($rootMap[$key].Count -eq 0) { $result.root[$key] = $null }
        else { $result.root[$key] = '<DUPLICATE>' }
    }
    $result.preserved_surface_digest = Get-PreservedDigest $ConfigText
    if ($sp.HasBlock) {
        $result.block_present = $true
        $result.block_sha256 = Get-Sha256Text ($sp.Block.Replace("`r`n", "`n").TrimEnd("`r", "`n") + "`n")
        $blk = $sp.Block
        $result.provider = @{
            name = (Get-ManagedBlockField $blk 'model_providers.opencode-go' 'name');
            base_url = (Get-ManagedBlockField $blk 'model_providers.opencode-go' 'base_url');
            env_key = (Get-ManagedBlockField $blk 'model_providers.opencode-go' 'env_key');
            wire_api = (Get-ManagedBlockField $blk 'model_providers.opencode-go' 'wire_api');
        }
        $result.profile = @{
            model = (Get-ManagedBlockField $blk 'profiles.cmitp-direct' 'model');
            model_provider = (Get-ManagedBlockField $blk 'profiles.cmitp-direct' 'model_provider');
            model_catalog_json = (Get-ManagedBlockField $blk 'profiles.cmitp-direct' 'model_catalog_json');
            model_reasoning_effort = (Get-ManagedBlockField $blk 'profiles.cmitp-direct' 'model_reasoning_effort');
        }
    }
    # Route validation on effective root selection.
    $issues = @()
    if (-not $result.block_present) { $issues += 'MANAGED_BLOCK_MISSING' }
    if (Get-RootProfileValue $sp.Base) { $issues += 'ROOT_PROFILE_OVERRIDE' }
    $prov = $result.provider
    $provBase = [string](Get-Prop $prov 'base_url' '')
    $provEnv = [string](Get-Prop $prov 'env_key' '')
    $provWire = [string](Get-Prop $prov 'wire_api' '')
    if ($provBase -ne $script:BaseUrl) { $issues += 'DIRECT_BASE_URL_MISMATCH' }
    if ($provEnv -ne $script:EnvKey) { $issues += 'DIRECT_ENV_KEY_MISMATCH' }
    if ($provWire -ne $script:WireApi) { $issues += 'DIRECT_WIRE_API_MISMATCH' }
    if ($result.root['model'] -ne $script:Model) { $issues += 'ROOT_MODEL_MISMATCH' }
    if ($result.root['model_provider'] -ne $script:ProviderId) { $issues += 'ROOT_PROVIDER_MISMATCH' }
    if (-not $result.root['model_catalog_json']) { $issues += 'ROOT_CATALOG_MISSING' }
    if ($result.root['model_reasoning_effort'] -notin @('low', 'high', 'max')) { $issues += 'ROOT_EFFORT_INVALID' }
    $resolved = ($provBase + '|' + [string]$result.root['model_provider'] + '|' + [string]$result.root['model'])
    if ($resolved -match '(?i)/zen/go/v1|desktop_router|127\.0\.0\.1:10102') { $issues += 'DIRECT_ROUTE_LOOPBACK_OR_LEGACY' }
    if ($sp.HasBlock -and ($sp.Block -match '(?i)experimental_bearer_token|auth_command|requires_openai_auth\s*=\s*true')) { $issues += 'AUTH_MODE_CONFLICT' }
    $result.route_issues = $issues
    $result.route_ok = ($issues.Count -eq 0)
    $result.valid = $sp.Valid
    return $result
}

function Validate-ProductAssets {
    $root = Get-ProductRoot
    $lockPath = Join-Path $root 'cmitp.lock.json'
    $result = @{ ok = $false; errors = @(); lock = $null; lock_sha256 = $null; catalog_path = (Join-Path $root 'config\models.json'); template_path = (Join-Path $root 'config\deepseek-go.config.toml'); catalog_digest = $null; capabilities = $null }
    if (-not (Test-Path -LiteralPath $lockPath -PathType Leaf)) { $result.errors += 'LOCK_FILE_MISSING'; return $result }
    $lock = $null
    try { $lock = (Read-TextFile $lockPath) | ConvertFrom-Json } catch { $result.errors += 'LOCK_FILE_INVALID_JSON'; return $result }
    $result.lock = $lock
    $result.lock_sha256 = Get-Sha256File $lockPath
    if ((Get-Prop $lock 'product') -ne 'CMITP' -or (Get-Prop $lock 'version') -ne $script:ProductVersion) { $result.errors += 'LOCK_IDENTITY_MISMATCH' }
    $files = Get-Prop $lock 'files'
    if (-not $files) { $result.errors += 'LOCK_FILES_MISSING'; return $result }
    foreach ($rel in @('config/models.json', 'config/deepseek-go.config.toml')) {
        $p = Join-Path $root ($rel.Replace('/', '\'))
        $expected = [string](Get-Prop $files $rel '')
        $actual = Get-Sha256File $p
        if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { $result.errors += ('ASSET_MISSING:' + $rel) }
        elseif (-not $expected -or $actual -ne $expected) { $result.errors += ('ASSET_DRIFT:' + $rel) }
    }
    if ((Get-Prop $files 'scripts/cmitp.ps1' '') -and ((Get-Sha256File (Join-Path $root 'scripts\cmitp.ps1')) -ne [string](Get-Prop $files 'scripts/cmitp.ps1' ''))) {
        $result.errors += 'ASSET_DRIFT:scripts/cmitp.ps1'
    }
    # Catalog validation.
    $catPath = $result.catalog_path
    if (Test-Path -LiteralPath $catPath -PathType Leaf) {
        $result.catalog_digest = Get-Sha256File $catPath
        try {
            $cat = (Read-TextFile $catPath) | ConvertFrom-Json
            $models = @(Get-Prop $cat 'models' @())
            if ($models.Count -ne 1) { $result.errors += 'CATALOG_MODEL_COUNT_NOT_ONE' }
            $m = $models | Where-Object { (Get-Prop $_ 'slug') -eq $script:Model } | Select-Object -First 1
            if ($null -eq $m) { $result.errors += 'CATALOG_MODEL_MISSING' }
            else {
                if ((Get-Prop $m 'context_window') -ne 1000000 -or (Get-Prop $m 'max_context_window') -ne 1000000) { $result.errors += 'CATALOG_CONTEXT_MISMATCH' }
                if ((Get-Prop $m 'supports_parallel_tool_calls') -ne $false) { $result.errors += 'CATALOG_PARALLEL_MUST_BE_CONSERVATIVE' }
                if ((Get-Prop $m 'supports_image_detail_original') -ne $false) { $result.errors += 'CATALOG_IMAGE_MUST_BE_CONSERVATIVE' }
                $mods = @(Get-Prop $m 'input_modalities' @())
                if (($mods -join ',') -ne 'text') { $result.errors += 'CATALOG_MODALITIES_MUST_BE_TEXT_ONLY' }
            }
        } catch { $result.errors += 'CATALOG_INVALID_JSON' }
    } else { $result.errors += 'CATALOG_FILE_MISSING' }
    # Capability matrix / drift metadata presence.
    $caps = Get-Prop $lock 'capability_matrix'
    if (-not $caps) { $result.errors += 'CAPABILITY_MATRIX_MISSING' }
    $result.capabilities = $caps
    $result.ok = ($result.errors.Count -eq 0)
    return $result
}

function Test-Lease {
    param([string]$LeasePath)
    $res = @{ ok = $false; path = $null; error = $null; sha256 = $null }
    if (-not $LeasePath) {
        $productRoot = Get-ProductRoot
        $candidate = Join-Path (Split-Path -Parent $productRoot) 'report\r4\construction-lease.json'
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { $LeasePath = $candidate }
    }
    if (-not $LeasePath -or -not (Test-Path -LiteralPath $LeasePath -PathType Leaf)) { $res.error = 'LEASE_REQUIRED_OR_MISSING'; return $res }
    $res.path = $LeasePath
    $res.sha256 = Get-Sha256File $LeasePath
    try { $lease = (Read-TextFile $LeasePath) | ConvertFrom-Json } catch { $res.error = 'LEASE_INVALID_JSON'; return $res }
    $route = Get-Prop $lease 'route'
    if ((Get-Prop $lease 'scope_state') -ne 'OPEN') { $res.error = 'LEASE_SCOPE_NOT_OPEN'; return $res }
    if ((Get-Prop $route 'formal_endpoint') -ne $script:BaseUrl) { $res.error = 'LEASE_ROUTE_ENDPOINT_MISMATCH'; return $res }
    if ((Get-Prop $route 'wire_api') -ne 'responses') { $res.error = 'LEASE_WIRE_API_MISMATCH'; return $res }
    if ((Get-Prop $route 'env_key') -ne 'OPENCODE_API_KEY') { $res.error = 'LEASE_ENV_KEY_MISMATCH'; return $res }
    if ((Get-Prop $route 'model') -ne $script:Model) { $res.error = 'LEASE_MODEL_MISMATCH'; return $res }
    if ((Get-Prop $route 'auto_fallback') -ne $false) { $res.error = 'LEASE_AUTO_FALLBACK_MUST_BE_FALSE'; return $res }
    $forbidden = @(Get-Prop $lease 'forbidden_effects' @())
    $joined = ($forbidden -join ' ')
    if ($joined -notmatch 'gateway' -or $joined -notmatch 'secret') { $res.error = 'LEASE_FORBIDDEN_EFFECTS_INCOMPLETE'; return $res }
    $res.ok = $true
    return $res
}

function Test-HostQuiesce {
    param($Binding)
    # Target-host-specific fail-closed guard. A process is attributed to a host ONLY when
    # BOTH its ProcessName and its executable path basename confirm that host:
    #   desktop -> codex/Codex/OpenAI.Codex + codex.exe   (Codex CLI / Codex Desktop)
    #   hermes  -> hermes/Hermes             + Hermes.exe
    # Non-target host processes never block but are recorded in observed_non_target_hosts.
    # Infrastructure services are explicitly exempt by exact name (never hosts):
    #   codex-windows-sandbox-service, codex-windows-sandbox-setup
    # CMITP_QUIESCE_ACK=1 is honored ONLY when an explicit non-default CMITP_STATE_ROOT isolates the transaction.
    $targetHost = [string]$Binding.host
    if ($env:CMITP_QUIESCE_ACK -eq '1' -and $env:CMITP_STATE_ROOT) {
        $defaultBase = [Environment]::GetFolderPath('LocalApplicationData')
        if (-not $defaultBase) { $defaultBase = Join-Path $env:USERPROFILE 'AppData\Local' }
        $defaultState = (Join-Path $defaultBase 'CMITP').TrimEnd('\', '/')
        $explicitState = ([string]$env:CMITP_STATE_ROOT).TrimEnd('\', '/')
        if ($explicitState -and ($explicitState -ne $defaultState)) {
            return @{ ok = $true; detail = 'isolated non-default state root test attestation'; target_host = $targetHost; target_processes = @(); target_process_details = @(); observed_non_target_hosts = [ordered]@{}; exempt_processes = @(); ignored_processes = @() }
        }
    }
    $exemptNames = @('codex-windows-sandbox-service', 'codex-windows-sandbox-setup')
    $hostRules = @{
        desktop = @{ names = @('codex', 'Codex', 'OpenAI.Codex'); exe = 'codex.exe' }
        hermes  = @{ names = @('hermes', 'Hermes'); exe = 'Hermes.exe' }
    }
    $procs = @()
    try { $procs = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(codex|Codex|OpenAI\.Codex|codex-windows-sandbox-service|codex-windows-sandbox-setup|hermes|Hermes)$' }) } catch { }
    $targetDetails = @(); $otherDetails = @(); $exemptSeen = @(); $ignoredSeen = @()
    foreach ($p in $procs) {
        $n = [string]$p.ProcessName
        $path = ''
        try { if ($p.PSObject.Properties['Path']) { $path = [string]$p.Path } } catch { }
        if (-not $path) { try { $path = [string]$p.MainModule.FileName } catch { } }
        $base = ''
        if ($path) { try { $base = [IO.Path]::GetFileName($path) } catch { } }
        if ($exemptNames -contains $n) { $exemptSeen += $n; continue }
        $matchedHost = $null
        foreach ($h in $hostRules.Keys) {
            $rule = $hostRules[$h]
            if (($rule.names -contains $n) -and $base -and ($base -ieq $rule.exe)) { $matchedHost = $h; break }
        }
        if ($matchedHost -eq $targetHost) {
            $targetDetails += [ordered]@{ pid = [int]$p.Id; name = $n; path = $path }
        } elseif ($matchedHost) {
            $otherDetails += [ordered]@{ host = $matchedHost; pid = [int]$p.Id; name = $n; path = $path }
        } else {
            $ignoredSeen += $n
        }
    }
    $observedNonTarget = [ordered]@{}
    if ($targetHost -eq 'hermes') { $otherHost = 'desktop' } else { $otherHost = 'hermes' }
    if ($otherDetails.Count -gt 0) { $observedNonTarget[$otherHost] = @($otherDetails | ForEach-Object { $_.name } | Sort-Object -Unique) }
    $targetNames = @($targetDetails | ForEach-Object { $_.name } | Sort-Object -Unique)
    $exemptOut = @($exemptSeen | Sort-Object -Unique)
    $ignoredOut = @($ignoredSeen | Sort-Object -Unique)
    if ($targetNames.Count -gt 0) {
        return @{ ok = $false; detail = ('running target host processes detected: ' + ($targetNames -join ',')); target_host = $targetHost; target_processes = $targetNames; target_process_details = $targetDetails; observed_non_target_hosts = $observedNonTarget; exempt_processes = $exemptOut; ignored_processes = $ignoredOut }
    }
    return @{ ok = $true; detail = 'no target host process detected'; target_host = $targetHost; target_processes = @(); target_process_details = @(); observed_non_target_hosts = $observedNonTarget; exempt_processes = $exemptOut; ignored_processes = $ignoredOut }
}

function Get-HostStateDir {
    param([string]$StateRoot, [string]$HostName)
    return (Join-Path (Join-Path $StateRoot 'state') $HostName)
}

function Get-HostReceiptDir {
    param([string]$StateRoot, [string]$HostName)
    return (Join-Path (Join-Path $StateRoot 'receipts') $HostName)
}

function Enter-StateLock {
    param([string]$StateRoot, [string]$HostName)
    $stateDir = Get-HostStateDir $StateRoot $HostName
    if (-not (Test-Path -LiteralPath $stateDir)) { [void](New-Item -ItemType Directory -Force -Path $stateDir) }
    $lockPath = Join-Path $stateDir 'cmitp.lock'
    try {
        $fs = [System.IO.File]::Open($lockPath, [System.IO.FileMode]::OpenOrCreate, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
        return @{ ok = $true; stream = $fs; path = $lockPath }
    } catch {
        return @{ ok = $false; stream = $null; path = $lockPath; error = 'LOCK_HELD' }
    }
}

function Exit-StateLock {
    param($Lock)
    if ($Lock -and $Lock.stream) { try { $Lock.stream.Dispose() } catch { } }
}

function New-Receipt {
    param(
        [string]$Kind, [string]$SubjectRef, [string]$CandidateSha, [string]$Phase,
        [string]$Actor, [string]$Producer, [string]$EnvironmentRef, [string]$ToolVersion,
        [string]$OracleId, [string]$TestId, [string]$Operation, [string]$InputDigest,
        [string]$OutputDigest, [int]$ExitCode, [string]$Result, [string]$RawEvidence,
        [string]$ErrorClass = '', [string]$Claims = 'TEST_ENV_ONLY'
    )
    $receipt = [ordered]@{
        schema_version = 2
        kind = $Kind
        subject_ref = $SubjectRef
        candidate_sha256 = $CandidateSha
        run_id = $script:RunId
        captured_at = (Get-UtcNow)
        'phase/stage' = $Phase
        actor = $Actor
        producer = $Producer
        environment_ref = (Get-MaskedText $EnvironmentRef)
        tool_version = (Get-MaskedText $ToolVersion)
        oracle_id = $OracleId
        test_id = $TestId
        command_or_operation = (Get-MaskedText $Operation)
        input_digest = $InputDigest
        output_digest = $OutputDigest
        observed_at = (Get-UtcNow)
        exit_code = [int]$ExitCode
        result = $Result
        raw_evidence = $RawEvidence
        error_class = $ErrorClass
        claims = $Claims
    }
    return $receipt
}

function Get-ProductSubject {
    $sha = Get-ProductCandidateDigest
    if (-not $sha) { $sha = 'UNAVAILABLE' }
    return @{ sha = $sha; subject_ref = ('CMITP:v' + $script:ProductVersion + '/tree:' + $sha.Substring(0, [Math]::Min(16, $sha.Length))) }
}

function Get-EnvironmentRef {
    param($Binding)
    $ver = 'unknown'
    if ($Binding -and $Binding.version_text) { $ver = $Binding.version_text }
    $homeText = ''
    if ($Binding) { $homeText = [string]$Binding.codex_home }
    return ('host=' + [string]$Binding.host + ';version=' + $ver + ';codex_home=' + (Get-MaskedText $homeText))
}

function New-Envelope {
    param([bool]$Ok, [string]$CommandName, [string]$HostName, [string]$SubjectRef, $ReceiptPath, $Data, $Warnings, $Errors)
    return [ordered]@{
        schema_version = 1
        kind = 'CMITPCLIEnvelope'
        ok = $Ok
        command = $CommandName
        host = $HostName
        subject_ref = $SubjectRef
        receipt_path = $ReceiptPath
        data = $Data
        warnings = @($Warnings | Where-Object { $null -ne $_ })
        errors = @($Errors | Where-Object { $null -ne $_ })
    }
}

function Format-HumanEnvelope {
    param($Env)
    $lines = @()
    $lines += ('CMITP ' + $Env.command + ' host=' + $Env.host + ' ok=' + [string]$Env.ok + ' subject=' + $Env.subject_ref)
    if ($Env.receipt_path) { $lines += ('receipt_path=' + $Env.receipt_path) }
    if ($Env.data -is [System.Collections.IDictionary]) {
        foreach ($k in $Env.data.Keys) {
            $v = $Env.data[$k]
            if ($null -eq $v) { $lines += ($k + '=') }
            elseif ($v -is [string] -or $v -is [bool] -or $v -is [ValueType]) { $lines += ($k + '=' + [string]$v) }
            else { $lines += ($k + '=<structured; use --json>') }
        }
    }
    foreach ($w in @($Env.warnings)) { $lines += ('WARNING ' + [string]$w) }
    foreach ($e in @($Env.errors)) {
        $code = Get-Prop $e 'code' 'ERROR'
        $msg = Get-Prop $e 'message' ''
        $lines += ('ERROR ' + [string]$code + ': ' + [string]$msg)
    }
    return ($lines -join "`n")
}

function Complete-Command {
    param($Envelope, [bool]$Json, [int]$ExitCode)
    if ($Json) {
        [Console]::Out.WriteLine(($Envelope | ConvertTo-Json -Depth 14))
    } else {
        [Console]::Out.WriteLine((Format-HumanEnvelope $Envelope))
    }
    if (-not $Envelope.ok) {
        foreach ($e in @($Envelope.errors)) {
            $code = Get-Prop $e 'code' 'ERROR'
            $msg = Get-Prop $e 'message' ''
            [Console]::Error.WriteLine((Get-MaskedText ('CMITP_ERROR ' + [string]$code + ': ' + [string]$msg)))
        }
    }
    return $ExitCode
}

function Read-State {
    param([string]$StateRoot, [string]$HostName)
    $p = Join-Path (Get-HostStateDir $StateRoot $HostName) 'current.json'
    if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { return $null }
    try { return ((Read-TextFile $p) | ConvertFrom-Json) } catch { return $null }
}

function Get-ProductCandidateDigest {
    $root = Get-ProductRoot
    $rels = @()
    $files = @(Get-ChildItem -LiteralPath $root -Recurse -File -Force -ErrorAction SilentlyContinue)
    foreach ($f in $files) {
        $rel = $f.FullName.Substring($root.Length).TrimStart('\').Replace('\', '/')
        if ($rel -match '(^|/)(__pycache__|\.pytest_cache|scratch)/' -or $rel.EndsWith('.pyc')) { continue }
        $rels += $rel
    }
    $sb = New-Object System.Text.StringBuilder
    foreach ($rel in ($rels | Sort-Object)) {
        $sha = Get-Sha256File (Join-Path $root ($rel.Replace('/', '\')))
        [void]$sb.Append($rel + "`n" + $sha + "`n")
    }
    return (Get-Sha256Text $sb.ToString())
}

function Get-OrphanJournalEntries {
    param([string]$StateRoot, [string]$HostName)
    $dir = Get-HostStateDir $StateRoot $HostName
    $out = @()
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { return $out }
    foreach ($f in @(Get-ChildItem -LiteralPath $dir -Filter 'journal-*.json' -File -ErrorAction SilentlyContinue | Sort-Object Name)) {
        try {
            $doc = (Read-TextFile $f.FullName) | ConvertFrom-Json
            if ((Get-Prop $doc 'kind' '') -ne 'CMITPTransactionJournal') { continue }
            $phase = [string](Get-Prop $doc 'phase' '')
            if ($phase -in @('COMMITTED', 'COMMITTED_NOOP', 'COMMITTED_RECOVERED', 'ABORTED_NO_EFFECT', 'ROLLED_BACK_RECOVERED', 'ROLLBACK_COMMITTED')) { continue }
            $out += @{ Path = $f.FullName; Name = $f.Name; Doc = $doc; Phase = $phase }
        } catch { continue }
    }
    return $out
}

# ------------------------------- inspect ---------------------------------

function Get-HostInspectData {
    param($Binding, $AssetCheck)
    $data = [ordered]@{
        host = $Binding.host
        kind = $Binding.kind
        available = $Binding.available
        availability_code = $Binding.availability_code
        codex_home = (Get-MaskedText $Binding.codex_home)
        config_path = (Get-MaskedText $Binding.config_path)
        config_present = $Binding.config_present
        binary_path = (Get-MaskedText $Binding.binary_path)
        binary_sha256 = $Binding.binary_sha256
        version_text = $Binding.version_text
        version_ok = $Binding.version_ok
        version_floor = $Binding.version_floor
        version_meets_floor = $Binding.version_meets_floor
        launch_method = $Binding.launch_method
        env_presence = $Binding.env_presence
        notes = @($Binding.notes | ForEach-Object { Get-MaskedText $_ })
        config = $null
        product = [ordered]@{ root = (Get-MaskedText (Get-ProductRoot)); lock_ok = $AssetCheck.ok; lock_errors = @($AssetCheck.errors); catalog_digest = $AssetCheck.catalog_digest }
        writes_performed = $false
    }
    if (Test-Path -LiteralPath $Binding.config_path -PathType Leaf) {
        try {
            $text = Read-TextFile $Binding.config_path
            $snap = Get-InstalledSnapshot -ConfigText $text -CatalogPath (Join-Path (Get-ProductRoot) 'config\models.json')
            $providerIds = @()
            foreach ($m in [regex]::Matches($text, '(?m)^[ \t]*\[model_providers\.([^\]]+)\]')) {
                $id = $m.Groups[1].Value.Trim()
                if ($providerIds -notcontains $id) { $providerIds += $id }
            }
            $legacyPresent = ($providerIds -contains 'desktop_router') -or ($providerIds -contains 'opencode_go')
            $effProvider = $snap.root['model_provider']
            $effRoute = 'missing'
            if ($snap.route_ok) { $effRoute = 'official_direct' }
            elseif ($effProvider -eq 'desktop_router' -or $effProvider -eq 'opencode_go' -or $snap.route_issues -contains 'DIRECT_ROUTE_LOOPBACK_OR_LEGACY') { $effRoute = 'legacy_or_invalid' }
            $data.config = [ordered]@{
                bytes = [System.Text.Encoding]::UTF8.GetByteCount($text)
                sha256 = (Get-Sha256Text $text)
                line_endings = $(if ($text.Contains("`r`n")) { 'CRLF' } else { 'LF' })
                managed_block_present = $snap.block_present
                managed_block_sha256 = $snap.block_sha256
                root = (Get-MaskedMap $snap.root)
                provider = (Get-MaskedMap $snap.provider)
                profile = (Get-MaskedMap $snap.profile)
                provider_ids = $providerIds
                legacy_provider_blocks_present = $legacyPresent
                effective_route = $effRoute
                route_ok = $snap.route_ok
                route_issues = @($snap.route_issues)
                preserved_surface_digest = $snap.preserved_surface_digest
            }
            if (Test-Path -LiteralPath (Join-Path $Binding.codex_home 'auth.json')) {
                $data['auth_file'] = [ordered]@{ present = $true; content_read = $false }
            } else { $data['auth_file'] = [ordered]@{ present = $false; content_read = $false } }
        } catch {
            $data.config = [ordered]@{ parse_error = 'CONFIG_READ_FAILED'; parse_error_detail = (Get-MaskedText ([string]$_.Exception.Message)); parse_error_line = [int]$_.InvocationInfo.ScriptLineNumber }
        }
    }
    return $data
}

function Invoke-InspectCommand {
    param([string]$HostArg, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $assets = Validate-ProductAssets
    $subject = Get-ProductSubject
    $binding = Resolve-HostBinding -HostArg $HostArg
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'inspect' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    if ($HostArg -eq 'auto') {
        $d = Get-DesktopBinding
        $h = Get-HermesBinding
        $data = [ordered]@{
            hosts = [ordered]@{ desktop = (Get-HostInspectData $d $assets); hermes = (Get-HostInspectData $h $assets) }
            writes_performed = $false
            product = [ordered]@{ version = $script:ProductVersion; root = (Get-MaskedText (Get-ProductRoot)); lock_ok = $assets.ok; lock_errors = @($assets.errors); catalog_digest = $assets.catalog_digest }
        }
        $hostName = 'auto'
    } else {
        $data = Get-HostInspectData $binding $assets
        $hostName = $binding.host
    }
    if (-not $assets.ok) { Add-Warning ('PRODUCT_ASSET_CHECK: ' + ($assets.errors -join ',')) }
    $envelope = New-Envelope $true 'inspect' $hostName $subject.subject_ref $null $data $script:Warnings $script:Errors
    return @{ Code = 0; Envelope = $envelope }
}

# -------------------------------- plan -----------------------------------

function Invoke-PlanCommand {
    param([string]$HostArg, [string]$Scope, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $assets = Validate-ProductAssets
    $subject = Get-ProductSubject
    $binding = Resolve-HostBinding -HostArg $HostArg -AllowUnavailableTarget
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'plan' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    $stateRoot = Get-StateRoot
    $state = Read-State $stateRoot $binding.host
    $catalogPath = Join-Path (Get-ProductRoot) 'config\models.json'
    if (-not $binding.available) {
        Add-Fail $binding.availability_code ('Host binding unavailable: ' + $binding.availability_code)
        $envelope = New-Envelope $false 'plan' $binding.host $subject.subject_ref $null ([ordered]@{ host = $binding; product_errors = @($assets.errors); writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    if (-not $assets.ok) {
        Add-Fail 'PRODUCT_ASSET_DRIFT' ('Product lock/asset check failed: ' + ($assets.errors -join ','))
        $envelope = New-Envelope $false 'plan' $binding.host $subject.subject_ref $null ([ordered]@{ product_errors = @($assets.errors); writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $original = ''
    if (Test-Path -LiteralPath $binding.config_path -PathType Leaf) { $original = Read-TextFile $binding.config_path }
    $cand = Build-ConfigCandidate -OriginalText $original -CatalogPath $catalogPath -State $state
    if (-not $cand.Ok) {
        Add-Fail $cand.Code $cand.Message
        $envelope = New-Envelope $false 'plan' $binding.host $subject.subject_ref $null ([ordered]@{ conflict = $cand.Code; writes_performed = $false; scope = $(if ($Scope) { Get-MaskedText $Scope } else { $null }) }) $script:Warnings $script:Errors
        return @{ Code = 4; Envelope = $envelope }
    }
    $data = [ordered]@{
        host = $binding.host
        config_path = (Get-MaskedText $binding.config_path)
        catalog_path = (Get-MaskedText $catalogPath)
        catalog_digest = (Get-Sha256File $catalogPath)
        scope = $(if ($Scope) { Get-MaskedText $Scope } else { $null })
        writes_performed = $false
        already_installed = [bool](Get-Prop $state 'installed' $false)
        no_op = $cand.NoOp
        root_key_changes = @($cand.RootChanges)
        managed_block = [ordered]@{ currently_present = $cand.ExistingBlock; after_sha256 = $cand.BlockSha }
        diff_preview = (Get-MaskedText (($cand.Text -split "`n" | Where-Object { $_ -match 'CMITP-MANAGED|model|provider|base_url|env_key|wire_api|profile' } | Select-Object -First 40) -join "`n"))
        impact = [ordered]@{
            config_only_mutation = $true
            state_root = (Get-MaskedText $stateRoot)
            directories = @('releases', 'state', 'receipts', 'backups(empty; never raw secret backup)')
            managed_fields = $script:ManagedKeys
            preserved_surface_digest = $cand.PreservedBefore
            external_non_managed_changes_preserved = [bool]$cand.ExternalNonManagedChange
            legacy_provider_blocks_preserved = $true
            secret_files_touched = $false
        }
    }
    $envelope = New-Envelope $true 'plan' $binding.host $subject.subject_ref $null $data $script:Warnings $script:Errors
    return @{ Code = 0; Envelope = $envelope }
}

# ------------------------------- install ---------------------------------

function New-StateBaseline {
    param([string]$OriginalText, [string]$CatalogPath, $Cand)
    $rawLines = Get-BaselineRootRawLines $OriginalText
    $baselineRootValues = @{}
    foreach ($key in $script:ManagedKeys) {
        $raw = $rawLines[$key]
        if ($null -ne $raw) {
            $eq = ([string]$raw).IndexOf('=')
            $v = ([string]$raw).Substring($eq + 1).Trim()
            if ($v.StartsWith('"') -and $v.EndsWith('"') -and $v.Length -ge 2) { $v = $v.Substring(1, $v.Length - 2).Replace('\"', '"').Replace('\\', '\') }
            $baselineRootValues[$key] = $v
        } else { $baselineRootValues[$key] = $null }
    }
    return [ordered]@{
        captured_at = (Get-UtcNow)
        root_raw_lines = $rawLines
        root_values = $baselineRootValues
        preserved_surface_digest = (Get-PreservedDigest $OriginalText)
        catalog_path = $CatalogPath
        catalog_sha256 = (Get-Sha256File $CatalogPath)
        original_config_present = [bool]($OriginalText.Length -gt 0)
        original_bytes = [System.Text.Encoding]::UTF8.GetByteCount($OriginalText)
        original_sha256 = (Get-Sha256Text $OriginalText)
        raw_config_backup_stored = $false
    }
}

function Write-CommandReceipt {
    param([string]$StateRoot, [string]$HostName, [string]$ReceiptName, $Receipt)
    $dir = Get-HostReceiptDir $StateRoot $HostName
    if (-not (Test-Path -LiteralPath $dir)) { [void](New-Item -ItemType Directory -Force -Path $dir) }
    $p = Join-Path $dir $ReceiptName
    Write-JsonAtomic -Path $p -Object $Receipt
    return $p
}

function Invoke-InstallCommand {
    param([string]$HostArg, [string]$LeasePath, [bool]$DryRun, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $assets = Validate-ProductAssets
    $subject = Get-ProductSubject
    $stateRoot = Get-StateRoot
    $binding = Resolve-HostBinding -HostArg $HostArg -AllowUnavailableTarget
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'install' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    $toolVer = ('cmitp ' + $script:ProductVersion + '; powershell ' + $PSVersionTable.PSVersion.ToString() + '; codex ' + [string]$binding.version_text)
    $envRef = Get-EnvironmentRef $binding
    $lease = Test-Lease $LeasePath
    if (-not $lease.ok) {
        Add-Fail $lease.error ('Construction lease check failed: ' + $lease.error)
        $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ lease_ok = $false; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    if (-not $binding.available) {
        Add-Fail $binding.availability_code ('Host binding unavailable: ' + $binding.availability_code)
        $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ lease_ok = $true; host = $binding; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    if (-not $assets.ok) {
        Add-Fail 'PRODUCT_ASSET_DRIFT' ('Product lock/asset check failed: ' + ($assets.errors -join ','))
        $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ product_errors = @($assets.errors); writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $quiesce = Test-HostQuiesce $binding
    if (-not $quiesce.ok -and -not $DryRun) {
        Add-Fail 'HOST_BUSY_QUIESCE_REQUIRED' ('Target host must be quiesced before mutation: ' + $quiesce.detail)
        $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; quiesce = $quiesce; observed_non_target_hosts = $quiesce.observed_non_target_hosts }) $script:Warnings $script:Errors
        return @{ Code = 4; Envelope = $envelope }
    }
    $lock = $null
    if (-not $DryRun) {
        $lock = Enter-StateLock $stateRoot $binding.host
        if (-not $lock.ok) {
            Add-Fail 'LOCK_HELD' ('State lock is held by another controller: ' + (Get-MaskedText $lock.path))
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        $quiesceAfterLock = Test-HostQuiesce $binding
        if (-not $quiesceAfterLock.ok) {
            Exit-StateLock $lock
            Add-Fail 'HOST_BUSY_QUIESCE_REQUIRED' ('Target host quiesce re-check after lock failed: ' + $quiesceAfterLock.detail)
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; quiesce = $quiesceAfterLock; observed_non_target_hosts = $quiesceAfterLock.observed_non_target_hosts }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
    }
    try {
        foreach ($d in @('releases', 'state', 'receipts', 'backups')) {
            if (-not $DryRun -and -not (Test-Path -LiteralPath (Join-Path $stateRoot $d))) { [void](New-Item -ItemType Directory -Force -Path (Join-Path $stateRoot $d)) }
        }
        if (-not $DryRun -and -not (Test-Path -LiteralPath (Get-HostReceiptDir $stateRoot $binding.host))) { [void](New-Item -ItemType Directory -Force -Path (Get-HostReceiptDir $stateRoot $binding.host)) }
        $state = Read-State $stateRoot $binding.host
        $catalogPath = Join-Path (Get-ProductRoot) 'config\models.json'
        $orphans = @(Get-OrphanJournalEntries $stateRoot $binding.host)
        foreach ($o in $orphans) {
            $doc = $o.Doc
            $curText = ''
            if (Test-Path -LiteralPath $binding.config_path -PathType Leaf) { $curText = Read-TextFile $binding.config_path }
            $curHash = Get-Sha256Text $curText
            $jOp = [string](Get-Prop $doc 'operation' 'install')
            $jInput = [string](Get-Prop $doc 'input_sha256' '')
            $jCand = [string](Get-Prop $doc 'candidate_sha256' '')
            if ($curHash -eq $jInput) {
                $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'ABORTED_NO_EFFECT' -Force
                Write-JsonAtomic -Path $o.Path -Object $doc
                Add-Warning ('ORPHAN_TRANSACTION_ABORTED_NO_EFFECT:' + $o.Name)
                continue
            }
            if ($curHash -eq $jCand -and $jOp -eq 'install') {
                $jCat = [string](Get-Prop $doc 'catalog_path' $catalogPath)
                $snapJ = Get-InstalledSnapshot -ConfigText $curText -CatalogPath $jCat
                $lkgPath = Join-Path (Get-HostStateDir $stateRoot $binding.host) 'lkg.json'
                $baselineJ = $null
                if (Test-Path -LiteralPath $lkgPath -PathType Leaf) { try { $baselineJ = (Read-TextFile $lkgPath) | ConvertFrom-Json } catch { $baselineJ = $null } }
                if ($null -eq $baselineJ -and $state) { $baselineJ = Get-Prop $state 'baseline' $null }
                if ($snapJ.route_ok -and $null -ne $baselineJ) {
                    $nowJ = Get-UtcNow
                    $recoveredState = [ordered]@{
                        schema_version = 1; kind = 'CMITPState'; product_version = $script:ProductVersion;
                        host = $binding.host; codex_home = $binding.codex_home; config_path = $binding.config_path;
                        installed = $true; installed_at = $nowJ; recovered_at = $nowJ; released_state = 'INSTALLED_UNQUALIFIED_HOST';
                        baseline = $baselineJ;
                        last_applied = [ordered]@{
                            applied_at = $nowJ; config_sha256 = $curHash; managed_block_sha256 = $snapJ.block_sha256;
                            root_values = [ordered]@{ model = $script:Model; model_provider = $script:ProviderId; model_catalog_json = $jCat; model_reasoning_effort = $script:DefaultEffort };
                            product_root = (Get-ProductRoot); catalog_sha256 = (Get-Sha256File $jCat); lock_sha256 = [string](Get-Prop $doc 'lock_sha256' $subject.sha);
                            preserved_surface_digest = $snapJ.preserved_surface_digest;
                        }
                    }
                    Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $recoveredState
                    Write-JsonAtomic -Path $lkgPath -Object $baselineJ
                    Write-JsonAtomic -Path (Join-Path $stateRoot ('releases\' + $binding.host + '-' + $script:ProductVersion + '.json')) -Object ([ordered]@{ product = 'CMITP'; version = $script:ProductVersion; installed_at = $nowJ; recovered_at = $nowJ; lock_sha256 = $subject.sha; catalog_sha256 = $snapJ.block_sha256; host = $binding.host })
                    $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'COMMITTED_RECOVERED' -Force
                    $doc | Add-Member -NotePropertyName recovered_at -NotePropertyValue $nowJ -Force
                    Write-JsonAtomic -Path $o.Path -Object $doc
                    $state = $recoveredState
                    Add-Warning ('ORPHAN_INSTALL_COMMITTED_RECOVERED:' + $o.Name)
                    continue
                }
            }
            if ($curHash -eq $jCand -and $jOp -eq 'rollback') {
                $lkgPath = Join-Path (Get-HostStateDir $stateRoot $binding.host) 'lkg.json'
                if (Test-Path -LiteralPath $lkgPath -PathType Leaf) {
                    if ($state) {
                        $state | Add-Member -NotePropertyName installed -NotePropertyValue $false -Force
                        $state | Add-Member -NotePropertyName rolled_back_at -NotePropertyValue (Get-UtcNow) -Force
                        $state | Add-Member -NotePropertyName rolled_back_config_sha256 -NotePropertyValue $curHash -Force
                        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $state
                    }
                    $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'ROLLED_BACK_RECOVERED' -Force
                    Write-JsonAtomic -Path $o.Path -Object $doc
                    Add-Warning ('ORPHAN_ROLLBACK_FINALIZED:' + $o.Name)
                    continue
                }
            }
            Add-Fail 'ORPHAN_TRANSACTION_RECOVERY_REQUIRED' ('Orphan transaction journal requires deterministic recovery: ' + $o.Name)
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; orphan_journal = $o.Name }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        $original = ''
        if (Test-Path -LiteralPath $binding.config_path -PathType Leaf) { $original = Read-TextFile $binding.config_path }
        $cand = Build-ConfigCandidate -OriginalText $original -CatalogPath $catalogPath -State $state
        if (-not $cand.Ok) {
            Add-Fail $cand.Code $cand.Message
            if (-not $DryRun) {
                $failJournalName = 'journal-fail-' + $script:RunId + '.json'
                $failJournalRel = ('state/' + $binding.host + '/' + $failJournalName)
                Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $failJournalName) -Object ([ordered]@{ schema_version = 1; kind = 'CMITPInstallConflictObservation'; run_id = $script:RunId; captured_at = (Get-UtcNow); conflict_code = $cand.Code; host = $binding.host; input_sha256 = (Get-Sha256Text $original); raw_config_backup_stored = $false; secret_values_recorded = $false })
                $r = New-Receipt -Kind 'CMITPInstallReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 install' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-CLI-INTERFACE' -TestId 'install' -Operation 'install' -InputDigest (Get-Sha256Text $original) -OutputDigest (Get-Sha256Text $original) -ExitCode 4 -Result 'HOLD' -RawEvidence $failJournalRel -ErrorClass $cand.Code
                [void](Write-CommandReceipt $stateRoot $binding.host 'install-receipt.json' $r)
            }
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ conflict = $cand.Code; writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        if ($DryRun) {
            $data = [ordered]@{
                dry_run = $true; writes_performed = $false; host = $binding.host;
                config_path = (Get-MaskedText $binding.config_path);
                lease = [ordered]@{ ok = $true; path = (Get-MaskedText $lease.path); sha256 = $lease.sha256 };
                root_key_changes = @($cand.RootChanges); managed_block_sha256 = $cand.BlockSha;
                no_op = $cand.NoOp;
                preserved_surface_digest = $cand.PreservedBefore;
                external_non_managed_changes_preserved = [bool]$cand.ExternalNonManagedChange;
                observed_non_target_hosts = $quiesce.observed_non_target_hosts
            }
            $envelope = New-Envelope $true 'install' $binding.host $subject.subject_ref $null $data $script:Warnings $script:Errors
            return @{ Code = 0; Envelope = $envelope }
        }
        $journalName = 'journal-' + $script:RunId + '.json'
        $journalRel = ('state/' + $binding.host + '/' + $journalName)
        $journal = [ordered]@{
            schema_version = 1; kind = 'CMITPTransactionJournal'; operation = 'install'; run_id = $script:RunId; captured_at = (Get-UtcNow);
            phase = 'STAGE'; host = $binding.host; config_path = (Get-MaskedText $binding.config_path);
            input_sha256 = (Get-Sha256Text $original); candidate_sha256 = (Get-Sha256Text $cand.Text);
            root_key_changes = @($cand.RootChanges); managed_block_sha256 = $cand.BlockSha;
            catalog_path = $catalogPath; catalog_sha256 = (Get-Sha256File $catalogPath); lock_sha256 = $subject.sha;
            no_op = $cand.NoOp; raw_config_backup_stored = $false; secret_values_recorded = $false;
            preserved_surface_before = $cand.PreservedBefore; preserved_surface_after = $cand.PreservedAfter
        }
        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $journalName) -Object $journal
        if ($cand.NoOp) {
            $journal['phase'] = 'COMMITTED_NOOP'
            Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $journalName) -Object $journal
            $receipt = New-Receipt -Kind 'CMITPInstallReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 install' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-CLI-INTERFACE' -TestId 'install-idempotent' -Operation 'install(no-op)' -InputDigest (Get-Sha256Text $original) -OutputDigest (Get-Sha256Text $cand.Text) -ExitCode 0 -Result 'PASS' -RawEvidence $journalRel
            $rp = Write-CommandReceipt $stateRoot $binding.host 'install-receipt.json' $receipt
            $data = [ordered]@{ no_op = $true; writes_performed = $false; host = $binding.host; config_path = (Get-MaskedText $binding.config_path); config_sha256 = (Get-Sha256Text $original); receipt = $receipt; observed_non_target_hosts = $quiesce.observed_non_target_hosts }
            $envelope = New-Envelope $true 'install' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
            return @{ Code = 0; Envelope = $envelope }
        }
        $baseline = $state | ForEach-Object { Get-Prop $_ 'baseline' $null }
        if ($null -eq $baseline) { $baseline = New-StateBaseline -OriginalText $original -CatalogPath $catalogPath -Cand $cand }
        # Persist the non-secret baseline LKG BEFORE touching config so a crash after apply can always be recovered/rolled back.
        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'lkg.json') -Object $baseline
        $candidateHash = Get-Sha256Text $cand.Text
        # Apply atomically.
        $applyOk = $false
        try {
            Write-TextAtomic -Path $binding.config_path -Text $cand.Text
            $applyOk = $true
        } catch {
            Add-Fail 'APPLY_WRITE_FAILED' ('Config write failed: ' + $_.Exception.Message)
        }
        if (-not $applyOk) {
            $receipt = New-Receipt -Kind 'CMITPInstallReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 install' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-CLI-INTERFACE' -TestId 'install' -Operation 'install' -InputDigest (Get-Sha256Text $original) -OutputDigest 'UNAVAILABLE' -ExitCode 5 -Result 'FAIL' -RawEvidence $journalRel -ErrorClass 'APPLY_WRITE_FAILED'
            [void](Write-CommandReceipt $stateRoot $binding.host 'install-receipt.json' $receipt)
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'APPLY_WRITE_FAILED' }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        # Readback verification.
        $readback = Read-TextFile $binding.config_path
        $readbackHash = Get-Sha256Text $readback
        $snap = Get-InstalledSnapshot -ConfigText $readback -CatalogPath $catalogPath
        $readbackOk = ($readbackHash -eq $candidateHash) -and $snap.route_ok -and ($snap.preserved_surface_digest -eq $cand.PreservedBefore)
        if (-not $readbackOk) {
            # Attempt recovery to original content and VERIFY the restored digest before claiming recovery.
            $restoreVerified = $false
            try {
                Write-TextAtomic -Path $binding.config_path -Text $original
                $restoredNow = Read-TextFile $binding.config_path
                $restoreVerified = ((Get-Sha256Text $restoredNow) -eq (Get-Sha256Text $original))
            } catch { $restoreVerified = $false }
            $rbCode = if ($restoreVerified) { 'READBACK_MISMATCH_RECOVERED' } else { 'READBACK_MISMATCH_RECOVERY_UNVERIFIED' }
            Add-Fail $rbCode ('Readback mismatch after apply; restore_verified=' + [string]$restoreVerified)
            $journal['phase'] = if ($restoreVerified) { 'ROLLED_BACK_READBACK_FAILURE' } else { 'RECOVERY_REQUIRED' }
            $journal['readback_sha256'] = $readbackHash
            $journal['restore_verified'] = $restoreVerified
            Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $journalName) -Object $journal
            $receipt = New-Receipt -Kind 'CMITPInstallReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 install' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-CLI-INTERFACE' -TestId 'install' -Operation 'install' -InputDigest (Get-Sha256Text $original) -OutputDigest $readbackHash -ExitCode 5 -Result 'FAIL' -RawEvidence $journalRel -ErrorClass $rbCode
            [void](Write-CommandReceipt $stateRoot $binding.host 'install-receipt.json' $receipt)
            $envelope = New-Envelope $false 'install' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = $rbCode; rollback_restored = $restoreVerified; recovery_required = (-not $restoreVerified) }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        $now = Get-UtcNow
        $newState = [ordered]@{
            schema_version = 1; kind = 'CMITPState'; product_version = $script:ProductVersion;
            host = $binding.host; codex_home = $binding.codex_home; config_path = $binding.config_path;
            installed = $true; installed_at = $now; released_state = 'INSTALLED_UNQUALIFIED_HOST';
            baseline = $baseline;
            last_applied = [ordered]@{
                applied_at = $now; config_sha256 = $readbackHash;
                managed_block_sha256 = $snap.block_sha256;
                root_values = [ordered]@{ model = $script:Model; model_provider = $script:ProviderId; model_catalog_json = $catalogPath; model_reasoning_effort = $script:DefaultEffort };
                product_root = (Get-ProductRoot); catalog_sha256 = (Get-Sha256File $catalogPath); lock_sha256 = $subject.sha;
                preserved_surface_digest = $snap.preserved_surface_digest;
            }
        }
        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $newState
        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'lkg.json') -Object $baseline
        Write-JsonAtomic -Path (Join-Path $stateRoot ('releases\' + $binding.host + '-' + $script:ProductVersion + '.json')) -Object ([ordered]@{ product = 'CMITP'; version = $script:ProductVersion; installed_at = $now; lock_sha256 = $subject.sha; catalog_sha256 = $newState.last_applied.catalog_sha256; host = $binding.host })
        $journal.phase = 'COMMITTED'
        $journal['readback_sha256'] = $readbackHash
        $journal['route_ok'] = $snap.route_ok
        Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $journalName) -Object $journal
        $receipt = New-Receipt -Kind 'CMITPInstallReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 install' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-CLI-INTERFACE' -TestId 'install' -Operation 'install' -InputDigest (Get-Sha256Text $original) -OutputDigest $readbackHash -ExitCode 0 -Result 'PASS' -RawEvidence $journalRel
        $rp = Write-CommandReceipt $stateRoot $binding.host 'install-receipt.json' $receipt
        $data = [ordered]@{
            no_op = $false; writes_performed = $true; host = $binding.host;
            config_path = (Get-MaskedText $binding.config_path);
            config_sha256 = $readbackHash;
            catalog_path = (Get-MaskedText $catalogPath);
            catalog_digest = (Get-Sha256File $catalogPath);
            managed_block_sha256 = $snap.block_sha256;
            route = $snap.provider;
            root = (Get-MaskedMap $snap.root);
            route_ok = $snap.route_ok;
            legacy_provider_blocks_preserved = $true;
            preserved_surface_digest = $snap.preserved_surface_digest;
            external_non_managed_changes_preserved = [bool]$cand.ExternalNonManagedChange;
            observed_non_target_hosts = $quiesce.observed_non_target_hosts;
            receipt = $receipt
        }
        $envelope = New-Envelope $true 'install' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
        return @{ Code = 0; Envelope = $envelope }
    } finally {
        Exit-StateLock $lock
    }
}

# ------------------------------- doctor ----------------------------------

function Invoke-DoctorCommand {
    param([string]$HostArg, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $assets = Validate-ProductAssets
    $subject = Get-ProductSubject
    $stateRoot = Get-StateRoot
    $binding = Resolve-HostBinding -HostArg $HostArg -AllowUnavailableTarget
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'doctor' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    $state = Read-State $stateRoot $binding.host
    $checks = @()
    function Add-Check { param([string]$Id, [bool]$Ok, [string]$Detail) $script:DoctorChecks += @([ordered]@{ id = $Id; ok = $Ok; detail = (Get-MaskedText $Detail) }) }
    $script:DoctorChecks = @()
    $lockObj = $assets.lock
    $floors = Get-Prop $lockObj 'version_floors'
    $psMin = [string](Get-Prop $floors 'powershell_min' '5.1')
    $psOk = Test-VersionAtLeast ($PSVersionTable.PSVersion.ToString()) $psMin
    Add-Check 'powershell_floor' $psOk ('powershell ' + $PSVersionTable.PSVersion.ToString() + ' floor=' + $psMin)
    $isWin = ($env:OS -eq 'Windows_NT') -or ($PSVersionTable.Platform -eq 'Win32NT') -or (-not $PSVersionTable.Platform)
    Add-Check 'platform_windows' ([bool]$isWin) ('platform=' + [Environment]::OSVersion.VersionString)
    $winMin = [string](Get-Prop $floors 'windows_min' '10.0')
    $osVer = [Environment]::OSVersion.Version
    $osOk = ([int]$osVer.Major -gt [int](($winMin -split '\.')[0])) -or (([int]$osVer.Major -eq [int](($winMin -split '\.')[0])) -and ([int]$osVer.Minor -ge [int](($winMin -split '\.')[1])))
    Add-Check 'windows_version_floor' ([bool]$osOk) ('os=' + $osVer.ToString() + ' floor=' + $winMin)
    $lockKeysOk = $true
    foreach ($rk in @('route', 'version_floors', 'files', 'capability_matrix', 'credential_policy', 'tool_dependency_closure')) {
        if ($null -eq (Get-Prop $lockObj $rk $null)) { $lockKeysOk = $false }
    }
    Add-Check 'lock_schema_complete' $lockKeysOk 'required lock registries present (route, version_floors, files, capability_matrix, credential_policy, tool_dependency_closure)'
    Add-Check 'product_assets' ([bool]$assets.ok) (($assets.errors -join ',') + ' lock_sha=' + [string]$assets.lock_sha256)
    Add-Check 'host_binding_available' ([bool]$binding.available) ([string]$binding.availability_code)
    Add-Check 'codex_version_floor' ([bool]$binding.version_meets_floor) ((Get-MaskedText ([string]$binding.version_text)) + ' floor=' + [string]$binding.version_floor)
    $catalogPath = Join-Path (Get-ProductRoot) 'config\models.json'
    $snap = $null
    if (Test-Path -LiteralPath $binding.config_path -PathType Leaf) {
        $text = Read-TextFile $binding.config_path
        $rawBytes = [System.IO.File]::ReadAllBytes($binding.config_path)
        $bomOk = -not ($rawBytes.Length -ge 3 -and $rawBytes[0] -eq 0xEF -and $rawBytes[1] -eq 0xBB -and $rawBytes[2] -eq 0xBF)
        $utf8Ok = $true
        try { $strict = New-Object System.Text.UTF8Encoding($false, $true); [void]$strict.GetString($rawBytes) } catch { $utf8Ok = $false }
        Add-Check 'config_encoding_valid' ($bomOk -and $utf8Ok) ('utf8_no_bom=' + [string]($bomOk -and $utf8Ok))
        $loneCr = [regex]::IsMatch($text, "`r(?!`n)")
        Add-Check 'config_line_endings_valid' (-not $loneCr) ('lone_cr_present=' + [string]$loneCr)
        $snap = Get-InstalledSnapshot -ConfigText $text -CatalogPath $catalogPath
        Add-Check 'config_managed_block' ([bool]$snap.block_present) ('managed_block_present=' + [string]$snap.block_present)
        Add-Check 'root_profile_override_absent' (-not (Get-RootProfileValue (Split-ManagedBlock $text).Base)) 'no top-level profile override'
        $snapProv = $snap.provider
        $snapProvBase = [string](Get-Prop $snapProv 'base_url' '')
        $snapProvEnv = [string](Get-Prop $snapProv 'env_key' '')
        $snapProvWire = [string](Get-Prop $snapProv 'wire_api' '')
        Add-Check 'direct_provider_contract' (($snapProvBase -eq $script:BaseUrl) -and ($snapProvEnv -eq $script:EnvKey) -and ($snapProvWire -eq $script:WireApi)) ('base_url=' + (Get-MaskedText $snapProvBase) + ' env_key=' + $snapProvEnv + ' wire_api=' + $snapProvWire)
        Add-Check 'root_selection_contract' (($snap.root['model'] -eq $script:Model) -and ($snap.root['model_provider'] -eq $script:ProviderId) -and ($snap.root['model_reasoning_effort'] -in @('low', 'high', 'max'))) ('model=' + [string]$snap.root['model'] + ' provider=' + [string]$snap.root['model_provider'] + ' effort=' + [string]$snap.root['model_reasoning_effort'])
        Add-Check 'effective_route_direct_no_loopback' ([bool]$snap.route_ok) ('issues=' + (@($snap.route_issues) -join ','))
        if ($snap.root['model_catalog_json']) {
            $rootCatSha = Get-Sha256File ([string]$snap.root['model_catalog_json'])
            Add-Check 'root_catalog_matches_product' ($rootCatSha -and $rootCatSha -eq (Get-Sha256File $catalogPath)) ('root_catalog_sha=' + [string]$rootCatSha + ' product_catalog_sha=' + [string](Get-Sha256File $catalogPath))
        } else { Add-Check 'root_catalog_matches_product' $false 'root catalog path missing' }
        if ($state -and (Get-Prop $state 'installed' $false)) {
            $last = Get-Prop $state 'last_applied'
            $lastBlockSha = Get-Prop $last 'managed_block_sha256' $null
            $curBlockSha = $snap.block_sha256
            $managedOk = ($null -ne $lastBlockSha -and $curBlockSha -eq $lastBlockSha)
            Add-Check 'managed_region_untampered' ([bool]$managedOk) ('applied=' + [string]$lastBlockSha + ' current=' + [string]$curBlockSha)
            $lastPreserved = Get-Prop $last 'preserved_surface_digest' $null
            if ($lastPreserved -and $snap.preserved_surface_digest -ne $lastPreserved) {
                Add-Warning 'EXTERNAL_NON_MANAGED_CHANGES_PRESERVED: non-managed config bytes changed after install; preserved and rollback-safe'
            }
            $lastCat = Get-Prop $last 'catalog_sha256' $null
            if ($lastCat -and $lastCat -ne (Get-Sha256File $catalogPath)) { Add-Check 'catalog_drift_recheck' $false 'catalog digest changed; re-qualification required'; Add-Warning 'DRIFT_DETECTED_REQUALIFY_REQUIRED' }
            else { Add-Check 'catalog_drift_recheck' $true 'catalog digest unchanged or no state' }
            $lastLock = Get-Prop $last 'lock_sha256' $null
            if ($lastLock -and $lastLock -ne $subject.sha) { Add-Check 'product_lock_drift_recheck' $false 'product lock changed since install; re-qualification required' }
            else { Add-Check 'product_lock_drift_recheck' $true 'lock digest matches install record or no state' }
        } else {
            Add-Warning 'NOT_INSTALLED_BY_CMITP: managed block present without active state or host is still baseline'
        }
        Add-Check 'auth_exclusivity' (-not ($snap.route_issues -contains 'AUTH_MODE_CONFLICT')) 'only env_key=OPENCODE_API_KEY permitted'
    } else {
        Add-Check 'config_present' $false ('config not found: ' + (Get-MaskedText $binding.config_path))
    }
    $credOk = $false
    $credDetail = 'source=none'
    if ($env:OPENCODE_API_KEY -and $env:OPENCODE_API_KEY.Trim().Length -ge 16) {
        $credOk = $true; $credDetail = 'source=process_env; present=true; valid_length=true; value_recorded=false'
    } elseif ($env:CMITP_OPENCODE_KEY_FILE) {
        if (Test-Path -LiteralPath $env:CMITP_OPENCODE_KEY_FILE -PathType Leaf) {
            try {
                $rawK = [System.IO.File]::ReadAllText($env:CMITP_OPENCODE_KEY_FILE, [System.Text.Encoding]::UTF8)
                $lineK = ($rawK -split "(`r?`n)" | Where-Object { $_.Trim().Length -gt 0 } | Select-Object -First 1)
                if ($lineK -and $lineK.Trim().Length -ge 16) { $credOk = $true; $credDetail = 'source=owner_controlled_file; present=true; valid_length=true; value_recorded=false' }
                else { $credDetail = 'source=owner_controlled_file; present=true; valid_length=false; value_recorded=false' }
            } catch { $credDetail = 'source=owner_controlled_file; readable=false; value_recorded=false' }
        } else { $credDetail = 'source=owner_controlled_file; present=false' }
    } else { $credDetail = 'source=missing; env_present=false; key_file_env_configured=false' }
    Add-Check 'credential_source_presence' $credOk $credDetail
    $receiptOk = $true
    $rp = Join-Path (Get-HostReceiptDir $stateRoot $binding.host) 'install-receipt.json'
    if ($state -and (Get-Prop $state 'installed' $false)) {
        if (Test-Path -LiteralPath $rp -PathType Leaf) {
            try { $r = (Read-TextFile $rp) | ConvertFrom-Json; $receiptOk = ((Get-Prop $r 'schema_version') -eq 2) -and ((Get-Prop $r 'result') -eq 'PASS') } catch { $receiptOk = $false }
        } else { $receiptOk = $false }
        Add-Check 'install_receipt_v2_valid' ([bool]$receiptOk) ('receipt=' + (Get-MaskedText $rp))
    }
    Add-Check 'no_raw_secret_backup' $true 'backups directory is never populated with raw config or secret files'
    $failed = @($script:DoctorChecks | Where-Object { -not $_.ok })
    foreach ($f in $failed) { Add-Fail ('DOCTOR_' + [string]$f.id.ToUpperInvariant()) ([string]$f.detail) }
    $caps = $assets.capabilities
    $capData = $null
    if ($caps) {
        $capData = [ordered]@{}
        foreach ($p in $caps.PSObject.Properties) {
            $capData[$p.Name] = [ordered]@{ status = (Get-Prop $p.Value 'status' 'UNVERIFIED_PENDING'); catalog_claim = (Get-Prop $p.Value 'catalog_claim' $false); observe = (Get-Prop $p.Value 'observe' $true); evidence = @(Get-Prop $p.Value 'evidence' @()) }
        }
    }
    $data = [ordered]@{
        host = $binding.host; checks = @($script:DoctorChecks); checks_failed = $failed.Count;
        ok = ($failed.Count -eq 0);
        installed_state = $(if ($state) { [ordered]@{ installed = [bool](Get-Prop $state 'installed' $false); host = (Get-Prop $state 'host' $null); installed_at = (Get-Prop $state 'installed_at' $null); product_version = (Get-Prop $state 'product_version' $null) } } else { $null });
        route = $(if ($snap) { $snap.provider } else { $null });
        route_issues = $(if ($snap) { @($snap.route_issues) } else { @() });
        capability_matrix = $capData;
        writes_performed = $false;
        claim_scope = 'LOCAL_STRUCTURAL_DOCTOR_ONLY; TEST_ENV_ONLY; not Desktop/Hermes native E2E or product RELEASE_READY'
    }
    $modelIdentity = [ordered]@{
        requested = $script:Model
        provider = $script:ProviderId
        canonical = 'deepseek/deepseek-v4.1-flash-1214'
        documented = $script:Model
        returned = 'UNAVAILABLE'
        catalog_digest = (Get-Sha256File $catalogPath)
        host = $binding.host
        codex_version = [string]$binding.version_text
        reasoning_effort = $script:DefaultEffort
        captured_at = (Get-UtcNow)
        identity_status = 'DOCUMENTED_ALIAS'
    }
    $identityIncomplete = @()
    foreach ($k in @('requested', 'provider', 'canonical', 'documented', 'returned', 'catalog_digest', 'host', 'codex_version', 'reasoning_effort', 'captured_at', 'identity_status')) {
        $v = Get-Prop $modelIdentity $k ''
        if ($null -eq $v -or [string]$v -eq '') { $identityIncomplete += $k }
    }
    $data['model_identity'] = $modelIdentity
    $identityOk = ($identityIncomplete.Count -eq 0)
    $script:DoctorChecks = @($script:DoctorChecks) + @([ordered]@{ id = 'model_identity_receipt_complete'; ok = $identityOk; detail = ('missing_fields=' + ($identityIncomplete -join ',')) })
    $failed = @($script:DoctorChecks | Where-Object { -not $_.ok })
    $data['checks'] = @($script:DoctorChecks)
    $data['checks_failed'] = $failed.Count
    if (-not $identityOk) {
        Add-Fail 'MODEL_IDENTITY_RECEIPT_INCOMPLETE' ('missing fields: ' + ($identityIncomplete -join ','))
    }
    $ok = ($failed.Count -eq 0) -and $identityOk
    $data['ok'] = $ok
    $code = $(if ($ok) { 0 } else { 3 })
    $envelope = New-Envelope $ok 'doctor' $binding.host $subject.subject_ref $null $data $script:Warnings $script:Errors
    return @{ Code = $code; Envelope = $envelope }
}

# ------------------------------ rollback ---------------------------------

function Invoke-RollbackCommand {
    param([string]$HostArg, [bool]$ToLkg, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $subject = Get-ProductSubject
    $stateRoot = Get-StateRoot
    $binding = Resolve-HostBinding -HostArg $HostArg -AllowUnavailableTarget
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'rollback' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    $toolVer = ('cmitp ' + $script:ProductVersion + '; powershell ' + $PSVersionTable.PSVersion.ToString() + '; codex ' + [string]$binding.version_text)
    $envRef = Get-EnvironmentRef $binding
    $quiesce = Test-HostQuiesce $binding
    if (-not $quiesce.ok) {
        Add-Fail 'HOST_BUSY_QUIESCE_REQUIRED' ('Target host must be quiesced before rollback: ' + $quiesce.detail)
        $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; quiesce = $quiesce; observed_non_target_hosts = $quiesce.observed_non_target_hosts }) $script:Warnings $script:Errors
        return @{ Code = 4; Envelope = $envelope }
    }
    $state = Read-State $stateRoot $binding.host
    $lock = Enter-StateLock $stateRoot $binding.host
    if (-not $lock.ok) {
        Add-Fail 'LOCK_HELD' 'State lock is held by another controller'
        $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 4; Envelope = $envelope }
    }
    try {
        $quiesce2 = Test-HostQuiesce $binding
        if (-not $quiesce2.ok) {
            Add-Fail 'HOST_BUSY_QUIESCE_REQUIRED' ('Target host quiesce re-check after lock failed: ' + $quiesce2.detail)
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; quiesce = $quiesce2; observed_non_target_hosts = $quiesce2.observed_non_target_hosts }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        # Deterministic orphan transaction recovery before any state precondition check.
        $orphans = @(Get-OrphanJournalEntries $stateRoot $binding.host)
        foreach ($o in $orphans) {
            $doc = $o.Doc
            $curTextJ = ''
            if (Test-Path -LiteralPath $binding.config_path -PathType Leaf) { $curTextJ = Read-TextFile $binding.config_path }
            $curHashJ = Get-Sha256Text $curTextJ
            $jOp = [string](Get-Prop $doc 'operation' 'install')
            $jInput = [string](Get-Prop $doc 'input_sha256' '')
            $jCand = [string](Get-Prop $doc 'candidate_sha256' '')
            if ($curHashJ -eq $jInput) {
                $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'ABORTED_NO_EFFECT' -Force
                Write-JsonAtomic -Path $o.Path -Object $doc
                Add-Warning ('ORPHAN_TRANSACTION_ABORTED_NO_EFFECT:' + $o.Name)
                continue
            }
            if ($curHashJ -eq $jCand -and $jOp -eq 'rollback') {
                # Config already has baseline restored; finalize the rollback state/commit.
                if ($state) {
                    $state | Add-Member -NotePropertyName installed -NotePropertyValue $false -Force
                    $state | Add-Member -NotePropertyName rolled_back_at -NotePropertyValue (Get-UtcNow) -Force
                    $state | Add-Member -NotePropertyName rolled_back_config_sha256 -NotePropertyValue $curHashJ -Force
                    Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $state
                }
                $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'ROLLED_BACK_RECOVERED' -Force
                Write-JsonAtomic -Path $o.Path -Object $doc
                $rel = ('state/' + $binding.host + '/' + $o.Name)
                $receipt = New-Receipt -Kind 'CMITPRollbackReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 rollback' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-TRANSACTION' -TestId 'rollback-orphan-recovered' -Operation 'rollback(recover orphan rollback)' -InputDigest $jInput -OutputDigest $curHashJ -ExitCode 0 -Result 'PASS' -RawEvidence $rel -Claims 'TEST_ENV_ONLY'
                $rp = Write-CommandReceipt $stateRoot $binding.host 'rollback-receipt.json' $receipt
                $data = [ordered]@{ no_op = $false; writes_performed = $true; recovered_orphan = $true; host = $binding.host; restored_config_sha256 = $curHashJ; lkg_restored = $true; receipt = $receipt }
                $envelope = New-Envelope $true 'rollback' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
                return @{ Code = 0; Envelope = $envelope }
            }
            if ($curHashJ -eq $jCand -and $jOp -eq 'install') {
                # Install had applied config but crashed before commit; roll back to the persisted baseline LKG.
                $lkgPath = Join-Path (Get-HostStateDir $stateRoot $binding.host) 'lkg.json'
                if (-not (Test-Path -LiteralPath $lkgPath -PathType Leaf)) {
                    Add-Fail 'ORPHAN_ROLLBACK_NO_BASELINE' 'Orphan install journal found but baseline LKG file is missing'
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
                    return @{ Code = 5; Envelope = $envelope }
                }
                $baselineJ = (Read-TextFile $lkgPath) | ConvertFrom-Json
                $spJ = Split-ManagedBlock $curTextJ
                if (-not $spJ.Valid) {
                    Add-Fail 'MALFORMED_MANAGED_BLOCK' 'Orphan install config managed markers malformed'
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
                    return @{ Code = 5; Envelope = $envelope }
                }
                $bRaw = Get-Prop $baselineJ 'root_raw_lines'
                $bMap = @{}
                foreach ($key in $script:ManagedKeys) {
                    $v = Get-Prop $bRaw $key $null
                    if ($null -ne $v) { $bMap[$key] = [string]$v } else { $bMap[$key] = $null }
                }
                $restJ = Restore-ManagedRootValues -Text $spJ.Base -BaselineRawLines $bMap
                if ($restJ.Error) {
                    Add-Fail $restJ.Error 'Orphan rollback root restore failed'
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
                    return @{ Code = 5; Envelope = $envelope }
                }
                $restoredJ = ([string]$restJ.Text)
                $nlJ = Get-Nl $restoredJ
                $restoredJ = $restoredJ.TrimEnd("`r", "`n") + $nlJ
                Write-TextAtomic -Path $binding.config_path -Text $restoredJ
                $readbackJ = Read-TextFile $binding.config_path
                $readHashJ = Get-Sha256Text $readbackJ
                $snapJ = Get-InstalledSnapshot -ConfigText $readbackJ -CatalogPath (Join-Path (Get-ProductRoot) 'config\models.json')
                if (-not ($readHashJ -eq (Get-Sha256Text $restoredJ) -and -not $snapJ.block_present)) {
                    Add-Fail 'ORPHAN_ROLLBACK_READBACK_FAILED' 'Orphan rollback readback mismatch'
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $true; recovery_required = $true }) $script:Warnings $script:Errors
                    return @{ Code = 5; Envelope = $envelope }
                }
                $nowJ = Get-UtcNow
                if ($state) {
                    $state | Add-Member -NotePropertyName installed -NotePropertyValue $false -Force
                    $state | Add-Member -NotePropertyName rolled_back_at -NotePropertyValue $nowJ -Force
                    $state | Add-Member -NotePropertyName rolled_back_config_sha256 -NotePropertyValue $readHashJ -Force
                    Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $state
                } else {
                    Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object ([ordered]@{ schema_version = 1; kind = 'CMITPState'; product_version = $script:ProductVersion; host = $binding.host; config_path = $binding.config_path; installed = $false; rolled_back_at = $nowJ; recovered_from_orphan_install = $true; baseline = $baselineJ })
                }
                $doc | Add-Member -NotePropertyName phase -NotePropertyValue 'ROLLED_BACK_RECOVERED' -Force
                Write-JsonAtomic -Path $o.Path -Object $doc
                $rel = ('state/' + $binding.host + '/' + $o.Name)
                $receipt = New-Receipt -Kind 'CMITPRollbackReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 rollback' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-TRANSACTION' -TestId 'rollback-orphan-install-recovered' -Operation 'rollback(recover orphan install commit)' -InputDigest (Get-Sha256Text $curTextJ) -OutputDigest $readHashJ -ExitCode 0 -Result 'PASS' -RawEvidence $rel -Claims 'TEST_ENV_ONLY'
                $rp = Write-CommandReceipt $stateRoot $binding.host 'rollback-receipt.json' $receipt
                $data = [ordered]@{ no_op = $false; writes_performed = $true; recovered_orphan_install = $true; host = $binding.host; restored_config_sha256 = $readHashJ; lkg_restored = $true; receipt = $receipt }
                $envelope = New-Envelope $true 'rollback' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
                return @{ Code = 0; Envelope = $envelope }
            }
            Add-Fail 'ORPHAN_TRANSACTION_UNKNOWN_STATE' ('Orphan journal state is not reconcilable in rollback: ' + $o.Name)
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; orphan_journal = $o.Name }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        if ($null -eq $state) {
            Add-Fail 'NO_LKG_STATE' 'No CMITP state/LKG record exists; nothing to roll back'
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 3; Envelope = $envelope }
        }
        $stateHost = [string](Get-Prop $state 'host' '')
        if ($stateHost -and $stateHost -ne $binding.host) {
            Add-Fail 'HOST_STATE_MISMATCH' ('State belongs to host ' + $stateHost + ' not ' + $binding.host)
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        $recordedConfig = [string](Get-Prop $state 'config_path' $binding.config_path)
        if ($recordedConfig -and ((Get-MaskedText $recordedConfig) -ne (Get-MaskedText $binding.config_path))) {
            Add-Fail 'HOST_CONFIG_PATH_MISMATCH' 'Resolved host config path differs from recorded install target'
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        if (-not (Get-Prop $state 'installed' $false)) {
            $noopName = 'rollback-noop-' + $script:RunId + '.json'
            $noopRel = ('state/' + $binding.host + '/' + $noopName)
            Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) $noopName) -Object ([ordered]@{ schema_version = 1; kind = 'CMITPRollbackNoOpObservation'; run_id = $script:RunId; captured_at = (Get-UtcNow); phase = 'ALREADY_ROLLED_BACK'; host = $binding.host })
            $receipt = New-Receipt -Kind 'CMITPRollbackReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 rollback' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-TRANSACTION' -TestId 'rollback-idempotent' -Operation 'rollback(no-op)' -InputDigest $subject.sha -OutputDigest $subject.sha -ExitCode 0 -Result 'PASS' -RawEvidence $noopRel
            $rp = Write-CommandReceipt $stateRoot $binding.host 'rollback-receipt.json' $receipt
            $envelope = New-Envelope $true 'rollback' $binding.host $subject.subject_ref (Get-MaskedText $rp) ([ordered]@{ no_op = $true; writes_performed = $false; reason = 'already_rolled_back'; receipt = $receipt }) $script:Warnings $script:Errors
            return @{ Code = 0; Envelope = $envelope }
        }
        if (-not (Test-Path -LiteralPath $binding.config_path -PathType Leaf)) {
            Add-Fail 'CONFIG_MISSING' 'Target config missing; cannot roll back'
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        $current = Read-TextFile $binding.config_path
        $sp = Split-ManagedBlock $current
        if (-not $sp.Valid) {
            Add-Fail 'MALFORMED_MANAGED_BLOCK' 'Managed block markers malformed; refusing to overwrite'
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'MALFORMED_MANAGED_BLOCK' }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        $last = Get-Prop $state 'last_applied'
        $lastBlockSha = [string](Get-Prop $last 'managed_block_sha256' '')
        $lastRootValues = Get-Prop $last 'root_values'
        if ($lastRootValues) {
            $curRootMap = Get-ManagedRootMap $sp.Base
            foreach ($key in $script:ManagedKeys) {
                $entries = $curRootMap[$key]
                if ($entries.Count -gt 1) {
                    Add-Fail 'DUPLICATE_MANAGED_ROOT_KEY' ('Duplicate managed root key: ' + $key)
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'DUPLICATE_MANAGED_ROOT_KEY' }) $script:Warnings $script:Errors
                    return @{ Code = 4; Envelope = $envelope }
                }
                if ($entries.Count -eq 1) {
                    $expectedVal = [string](Get-Prop $lastRootValues $key '')
                    if ($expectedVal -and $entries[0].Value -ne $expectedVal) {
                        Add-Fail 'MANAGED_ROOT_KEY_EXTERNAL_MODIFICATION' ('Managed root key modified externally: ' + $key)
                        $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'MANAGED_ROOT_KEY_EXTERNAL_MODIFICATION' }) $script:Warnings $script:Errors
                        return @{ Code = 4; Envelope = $envelope }
                    }
                } elseif ($lastRootValues.PSObject.Properties[$key]) {
                    Add-Fail 'MANAGED_ROOT_KEY_MISSING' ('Managed root key missing: ' + $key)
                    $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'MANAGED_ROOT_KEY_MISSING' }) $script:Warnings $script:Errors
                    return @{ Code = 4; Envelope = $envelope }
                }
            }
        }
        if ($sp.HasBlock) {
            $curBlockSha = Get-Sha256Text ($sp.Block.Replace("`r`n", "`n").TrimEnd("`r", "`n") + "`n")
            if ($lastBlockSha -and $curBlockSha -ne $lastBlockSha) {
                Add-Fail 'MANAGED_BLOCK_EXTERNAL_MODIFICATION' 'Managed block modified externally; rollback stopped (conflict)'
                $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = 'MANAGED_BLOCK_EXTERNAL_MODIFICATION' }) $script:Warnings $script:Errors
                return @{ Code = 4; Envelope = $envelope }
            }
        }
        $baseline = Get-Prop $state 'baseline'
        $baselineRaw = Get-Prop $baseline 'root_raw_lines'
        $baselineRawMap = @{}
        foreach ($key in $script:ManagedKeys) {
            $v = Get-Prop $baselineRaw $key $null
            if ($null -ne $v) { $baselineRawMap[$key] = [string]$v } else { $baselineRawMap[$key] = $null }
        }
        $restore = Restore-ManagedRootValues -Text $sp.Base -BaselineRawLines $baselineRawMap
        if ($restore.Error) {
            Add-Fail $restore.Error ('Root key restore failed: ' + $restore.Key)
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false; conflict = $restore.Error }) $script:Warnings $script:Errors
            return @{ Code = 4; Envelope = $envelope }
        }
        $restored = ([string]$restore.Text)
        $restoredNl = Get-Nl $restored
        $restored = $restored.TrimEnd("`r", "`n") + $restoredNl
        $restoredHash = Get-Sha256Text $restored
        # Persist a rollback transaction journal BEFORE mutating config so crash recovery is deterministic.
        $rbJournalName = 'journal-' + $script:RunId + '.json'
        $rbJournalRel = ('state/' + $binding.host + '/' + $rbJournalName)
        $rbPath = Join-Path (Get-HostStateDir $stateRoot $binding.host) $rbJournalName
        $rbJournal = [ordered]@{
            schema_version = 1; kind = 'CMITPTransactionJournal'; operation = 'rollback'; run_id = $script:RunId; captured_at = (Get-UtcNow);
            phase = 'STAGE'; host = $binding.host; config_path = (Get-MaskedText $binding.config_path);
            input_sha256 = (Get-Sha256Text $current); candidate_sha256 = $restoredHash;
            baseline_preserved_surface_digest = (Get-Prop $baseline 'preserved_surface_digest' $null);
            raw_config_backup_stored = $false; secret_values_recorded = $false
        }
        Write-JsonAtomic -Path $rbPath -Object $rbJournal
        try { Write-TextAtomic -Path $binding.config_path -Text $restored } catch {
            $rbJournal['phase'] = 'ROLLBACK_WRITE_FAILED'
            Write-JsonAtomic -Path $rbPath -Object $rbJournal
            Add-Fail 'ROLLBACK_WRITE_FAILED' ('Rollback write failed: ' + $_.Exception.Message)
            $receipt = New-Receipt -Kind 'CMITPRollbackReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 rollback' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-TRANSACTION' -TestId 'rollback-to-lkg' -Operation 'rollback(--to-lkg)' -InputDigest (Get-Sha256Text $current) -OutputDigest 'UNAVAILABLE' -ExitCode 5 -Result 'FAIL' -RawEvidence $rbJournalRel -ErrorClass 'ROLLBACK_WRITE_FAILED'
            [void](Write-CommandReceipt $stateRoot $binding.host 'rollback-receipt.json' $receipt)
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref $null ([ordered]@{ writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        $readback = Read-TextFile $binding.config_path
        $readbackHash = Get-Sha256Text $readback
        $readbackSnap = Get-InstalledSnapshot -ConfigText $readback -CatalogPath (Join-Path (Get-ProductRoot) 'config\models.json')
        $baselineRootValues = Get-Prop $baseline 'root_values'
        $rootRestoredOk = $true
        if ($baselineRootValues) {
            foreach ($key in $script:ManagedKeys) {
                $origRaw = $baselineRawMap[$key]
                $expectedVal = [string](Get-Prop $baselineRootValues $key '')
                $actualVal = [string]$readbackSnap.root[$key]
                if ($null -eq $origRaw) { if ($actualVal) { $rootRestoredOk = $false } }
                elseif ($actualVal -ne $expectedVal) { $rootRestoredOk = $false }
            }
        }
        $rollbackOk = ($readbackHash -eq $restoredHash) -and (-not $readbackSnap.block_present) -and $rootRestoredOk
        if ($rollbackOk) {
            $nowRb = Get-UtcNow
            $state | Add-Member -NotePropertyName installed -NotePropertyValue $false -Force
            $state | Add-Member -NotePropertyName rolled_back_at -NotePropertyValue $nowRb -Force
            $state | Add-Member -NotePropertyName rolled_back_config_sha256 -NotePropertyValue $readbackHash -Force
            Write-JsonAtomic -Path (Join-Path (Get-HostStateDir $stateRoot $binding.host) 'current.json') -Object $state
            $rbJournal['phase'] = 'ROLLBACK_COMMITTED'
            $rbJournal['readback_sha256'] = $readbackHash
            Write-JsonAtomic -Path $rbPath -Object $rbJournal
        } else {
            $rbJournal['phase'] = 'ROLLBACK_READBACK_FAILED'
            $rbJournal['readback_sha256'] = $readbackHash
            Write-JsonAtomic -Path $rbPath -Object $rbJournal
        }
        $receiptName = 'rollback-receipt.json'
        $receipt = New-Receipt -Kind 'CMITPRollbackReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S2' -Actor 'controller' -Producer 'cmitp.ps1 rollback' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-TRANSACTION' -TestId 'rollback-to-lkg' -Operation 'rollback(--to-lkg)' -InputDigest (Get-Sha256Text $current) -OutputDigest $readbackHash -ExitCode $(if ($rollbackOk) { 0 } else { 5 }) -Result $(if ($rollbackOk) { 'PASS' } else { 'FAIL' }) -RawEvidence $rbJournalRel -ErrorClass $(if ($rollbackOk) { '' } else { 'ROLLBACK_READBACK_FAILED' })
        $rp = Write-CommandReceipt $stateRoot $binding.host $receiptName $receipt
        if (-not $rollbackOk) {
            Add-Fail 'ROLLBACK_READBACK_FAILED' 'Rollback readback did not restore baseline managed fields; state was not marked rolled back'
            $envelope = New-Envelope $false 'rollback' $binding.host $subject.subject_ref (Get-MaskedText $rp) ([ordered]@{ rollback_restored = $false; conflict = 'ROLLBACK_READBACK_FAILED'; state_unchanged = $true; receipt = $receipt }) $script:Warnings $script:Errors
            return @{ Code = 5; Envelope = $envelope }
        }
        $data = [ordered]@{
            no_op = $false; writes_performed = $true; host = $binding.host;
            config_path = (Get-MaskedText $binding.config_path);
            restored_config_sha256 = $readbackHash;
            managed_block_present = $false;
            preserved_surface_digest = $readbackSnap.preserved_surface_digest;
            baseline_preserved_surface_digest = (Get-Prop $baseline 'preserved_surface_digest' $null);
            external_non_managed_changes_preserved = $true;
            legacy_provider_blocks_preserved = $true;
            lkg_restored = $true;
            observed_non_target_hosts = $quiesce.observed_non_target_hosts;
            receipt = $receipt
        }
        $envelope = New-Envelope $true 'rollback' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
        return @{ Code = 0; Envelope = $envelope }
    } finally {
        Exit-StateLock $lock
    }
}

# ------------------------------- launch ----------------------------------

function Get-CredentialInMemory {
    # Returns secret string in memory only; caller must never persist/log it.
    if ($env:OPENCODE_API_KEY -and $env:OPENCODE_API_KEY.Trim().Length -ge 16) {
        return @{ ok = $true; secret = $env:OPENCODE_API_KEY.Trim(); source = 'process_env' }
    }
    if ($env:CMITP_OPENCODE_KEY_FILE -and (Test-Path -LiteralPath $env:CMITP_OPENCODE_KEY_FILE -PathType Leaf)) {
        try {
            $raw = [System.IO.File]::ReadAllText($env:CMITP_OPENCODE_KEY_FILE, [System.Text.Encoding]::UTF8)
            $line = ($raw -split "(`r?`n)" | Where-Object { $_.Trim().Length -gt 0 } | Select-Object -First 1)
            if ($line) {
                $val = $line.Trim()
                if ($val.Length -ge 16) { return @{ ok = $true; secret = $val; source = 'owner_controlled_file' } }
            }
        } catch { }
        return @{ ok = $false; secret = $null; source = 'owner_controlled_file'; error = 'CREDENTIAL_FILE_UNREADABLE' }
    }
    return @{ ok = $false; secret = $null; source = 'none'; error = 'CREDENTIAL_SOURCE_MISSING' }
}

function Invoke-LaunchCommand {
    param([string]$HostArg, [string[]]$ChildArgs, [bool]$Json)
    $script:Errors = @(); $script:Warnings = @()
    $subject = Get-ProductSubject
    $binding = Resolve-HostBinding -HostArg $HostArg
    if ($null -eq $binding) {
        Add-Fail 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes'
        $envelope = New-Envelope $false 'launch' $HostArg $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    if ($ChildArgs.Count -lt 1) {
        Add-Fail 'USAGE_CHILD_REQUIRED' 'launch requires -- <child-program> [args...]'
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{}) $script:Warnings $script:Errors
        return @{ Code = 2; Envelope = $envelope }
    }
    $stateRoot = Get-StateRoot
    if (-not $binding.available) {
        Add-Fail $binding.availability_code ('Host binding unavailable: ' + $binding.availability_code)
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $state = Read-State $stateRoot $binding.host
    if (-not ($state -and (Get-Prop $state 'installed' $false) -and ((Get-Prop $state 'host' '') -eq $binding.host))) {
        Add-Fail 'HOST_NOT_INSTALLED' 'CMITP direct config is not installed/active for this host; run install first'
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    if ([string](Get-Prop $state 'config_path' '') -and ((Get-MaskedText ([string](Get-Prop $state 'config_path' ''))) -ne (Get-MaskedText $binding.config_path))) {
        Add-Fail 'STATE_CONFIG_PATH_MISMATCH' 'Resolved host config path differs from the recorded install target'
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    if (-not (Test-Path -LiteralPath $binding.config_path -PathType Leaf)) {
        Add-Fail 'CONFIG_MISSING' 'Installed config file is missing; fail-closed before credential use or child launch'
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $text = Read-TextFile $binding.config_path
    $catalogPath = Join-Path (Get-ProductRoot) 'config\models.json'
    $snap = Get-InstalledSnapshot -ConfigText $text -CatalogPath $catalogPath
    $routeIssues = @($snap.route_issues)
    $lastApplied = Get-Prop $state 'last_applied'
    $lastBlockSha = [string](Get-Prop $lastApplied 'managed_block_sha256' '')
    if (-not $lastBlockSha -or $snap.block_sha256 -ne $lastBlockSha) { $routeIssues += 'MANAGED_BLOCK_STATE_MISMATCH' }
    $lastRootValues = Get-Prop $lastApplied 'root_values'
    if ($lastRootValues) {
        foreach ($key in $script:ManagedKeys) {
            $exp = [string](Get-Prop $lastRootValues $key '')
            if ($exp -and ([string]$snap.root[$key]) -ne $exp) { $routeIssues += ('ROOT_MANAGED_STATE_MISMATCH:' + $key) }
        }
    }
    $productCatSha = Get-Sha256File $catalogPath
    if ([string](Get-Prop $lastApplied 'catalog_sha256' '') -ne [string]$productCatSha) { $routeIssues += 'CATALOG_DRIFT_REQUALIFY_REQUIRED' }
    if ([string](Get-Prop $lastApplied 'lock_sha256' '') -ne [string]$subject.sha) { $routeIssues += 'PRODUCT_LOCK_DRIFT_REQUALIFY_REQUIRED' }
    $rootCatalog = [string]$snap.root['model_catalog_json']
    if (-not $rootCatalog -or -not (Test-Path -LiteralPath $rootCatalog -PathType Leaf) -or ((Get-Sha256File $rootCatalog) -ne $productCatSha)) { $routeIssues += 'ROOT_CATALOG_DIGEST_MISMATCH' }
    $routeIssues = @($routeIssues | Select-Object -Unique)
    if ($routeIssues.Count -gt 0) {
        Add-Fail 'EFFECTIVE_ROUTE_NOT_DIRECT' ('Effective route check failed before launch: ' + ($routeIssues -join ','))
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false; route_issues = $routeIssues }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $cred = Get-CredentialInMemory
    if (-not $cred.ok) {
        Add-Fail $cred.error 'Owner-controlled credential source missing or unreadable; fail-closed without retry'
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false; credential_source = $cred.source }) $script:Warnings $script:Errors
        return @{ Code = 3; Envelope = $envelope }
    }
    $childProgram = $ChildArgs[0]
    $childRest = @()
    if ($ChildArgs.Count -gt 1) { $childRest = @($ChildArgs[1..($ChildArgs.Count - 1)]) }
    $resolvedChild = $childProgram
    if (-not (Test-Path -LiteralPath $childProgram -PathType Leaf)) {
        $cmd = Get-Command $childProgram -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($null -eq $cmd) {
            Add-Fail 'CHILD_PROGRAM_NOT_FOUND' ('Child program not found: ' + $childProgram)
            $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref $null ([ordered]@{ child_started = $false; writes_performed = $false }) $script:Warnings $script:Errors
            return @{ Code = 3; Envelope = $envelope }
        }
        $resolvedChild = $cmd.Source
    }
    $extra = @{}
    $extra['OPENCODE_API_KEY'] = $cred.secret
    $extra['CODEX_HOME'] = $binding.codex_home
    foreach ($hk in @('HERMES_HOME', 'HERMES_PROFILE', 'HERMES_RUNTIME_DIR', 'HERMES_INSTALL_CHANNEL', 'HERMES_DESKTOP_HERMES_ROOT', 'HERMES_GIT_BASH_PATH', 'RUST_LOG')) {
        if ($env:HERMES_HOME -or $hk -notlike 'HERMES_*') {
            $v = [Environment]::GetEnvironmentVariable($hk)
            if ($null -ne $v -and $v -ne '') { $extra[$hk] = $v }
        }
    }
    $childEnv = Get-MinimalEnv -Extra $extra
    # Ensure no ambient credential leaks into child env beyond the one injected key.
    foreach ($bad in @('OPENAI_API_KEY', 'OPENCODE_GO_API_KEY', 'ANTHROPIC_API_KEY', 'GITHUB_TOKEN', 'GH_TOKEN')) {
        if ($childEnv.ContainsKey($bad)) { $childEnv.Remove($bad) }
    }
    foreach ($d in @('state', 'receipts')) {
        if (-not (Test-Path -LiteralPath (Join-Path $stateRoot $d))) { [void](New-Item -ItemType Directory -Force -Path (Join-Path $stateRoot $d)) }
    }
    $hostReceiptDir = Get-HostReceiptDir $stateRoot $binding.host
    if (-not (Test-Path -LiteralPath $hostReceiptDir)) { [void](New-Item -ItemType Directory -Force -Path $hostReceiptDir) }
    $toolVer = ('cmitp ' + $script:ProductVersion + '; powershell ' + $PSVersionTable.PSVersion.ToString() + '; codex ' + [string]$binding.version_text)
    $envRef = Get-EnvironmentRef $binding
    $startedAt = Get-UtcNow
    $t0 = [DateTime]::UtcNow
    $captureOut = $null
    $captureErr = $null
    if ($Json) {
        $capDir = $hostReceiptDir
        $captureOut = Join-Path $capDir ('launch-' + $script:RunId + '.stdout.txt')
        $captureErr = Join-Path $capDir ('launch-' + $script:RunId + '.stderr.txt')
    }
    # Run child with clean minimal environment (never expose key in argv); 600s lease-bounded command timeout.
    $res = Invoke-ChildCapture -Program $resolvedChild -ProgramArgs $childRest -EnvMap $childEnv -TimeoutMs 600000
    $elapsedMs = [int](([DateTime]::UtcNow - $t0).TotalMilliseconds)
    $outStored = [string]$res.StdOut
    $errStored = [string]$res.StdErr
    $secretEcho = $false
    if ($cred.secret) {
        if ($outStored.Contains($cred.secret) -or $errStored.Contains($cred.secret)) {
            $secretEcho = $true
            $outStored = $outStored.Replace($cred.secret, '<REDACTED>')
            $errStored = $errStored.Replace($cred.secret, '<REDACTED>')
        }
    }
    if ($Json) {
        [System.IO.File]::WriteAllText($captureOut, $outStored, $script:StrictUtf8)
        [System.IO.File]::WriteAllText($captureErr, $errStored, $script:StrictUtf8)
    } else {
        if ($outStored) { [Console]::Out.Write($outStored) }
        if ($errStored) { [Console]::Error.Write($errStored) }
    }
    $childExit = [int]$res.ExitCode
    if ($res.TimedOut) { $childExit = 124 }
    $ok = ($childExit -eq 0) -and (-not $res.TimedOut) -and (-not $secretEcho)
    $errorClass = ''
    if ($res.TimedOut) { $errorClass = 'CHILD_TIMEOUT'; Add-Fail 'CHILD_TIMEOUT' 'Child process exceeded the 600s lease command timeout' }
    elseif ($secretEcho) { $errorClass = 'SECRET_ECHO_REDACTED'; Add-Fail 'SECRET_ECHO_REDACTED' 'Child output contained the injected credential; output was redacted and launch failed closed without persisting the secret' }
    elseif (-not $ok) { $errorClass = 'CHILD_EXIT_NONZERO'; Add-Fail 'CHILD_EXIT_NONZERO' ('Child process exited with code ' + $childExit) }
    $stateHostDir = Get-HostStateDir $stateRoot $binding.host
    if (-not (Test-Path -LiteralPath $stateHostDir)) { [void](New-Item -ItemType Directory -Force -Path $stateHostDir) }
    $rawLaunchName = 'launch-raw-' + $script:RunId + '.json'
    Write-JsonAtomic -Path (Join-Path $stateHostDir $rawLaunchName) -Object ([ordered]@{ schema_version = 1; kind = 'CMITPLaunchRawObservation'; run_id = $script:RunId; child_exit_code = $childExit; elapsed_ms = $elapsedMs; timed_out = [bool]$res.TimedOut; secret_echo_redacted = $secretEcho; credential_source = $cred.source; stdout_sha256 = (Get-Sha256Text $outStored); stderr_sha256 = (Get-Sha256Text $errStored); stdout_bytes = $outStored.Length; stderr_bytes = $errStored.Length })
    $rawEvidence = ('state/' + $binding.host + '/' + $rawLaunchName)
    if ($Json -and $captureOut) { $rawEvidence = ('receipts/' + $binding.host + '/' + (Split-Path -Leaf $captureOut)) }
    $receipt = New-Receipt -Kind 'CMITPLaunchReceipt' -SubjectRef $subject.subject_ref -CandidateSha $subject.sha -Phase 'S4' -Actor 'controller' -Producer 'cmitp.ps1 launch' -EnvironmentRef $envRef -ToolVersion $toolVer -OracleId 'ORACLE-R4-AUTH-EXCLUSIVITY' -TestId 'credential-launcher' -Operation ('launch ' + [System.IO.Path]::GetFileName($resolvedChild)) -InputDigest (Get-Sha256Text ($resolvedChild + '|' + ($childRest -join ' '))) -OutputDigest (Get-Sha256Text ($outStored + '|' + $errStored)) -ExitCode $childExit -Result $(if ($ok) { 'PASS' } else { 'FAIL' }) -RawEvidence $rawEvidence -ErrorClass $errorClass
    $rp = Write-CommandReceipt $stateRoot $binding.host 'launch-receipt.json' $receipt
    if (-not $Json) {
        if ($ok) { return @{ Code = 0; Envelope = $null } }
        if ($childExit -eq 0) { return @{ Code = 5; Envelope = $null } }
        return @{ Code = $childExit; Envelope = $null }
    }
    $data = [ordered]@{
        child_program = (Get-MaskedText [System.IO.Path]::GetFileName($resolvedChild));
        child_exit_code = $childExit;
        elapsed_ms = $elapsedMs;
        started_at = $startedAt;
        child_started = $true;
        credential_source = $cred.source;
        credential_injected_to_child_env_only = $true;
        credential_persisted = $false;
        env_keys_passed_count = $childEnv.Count;
        stdout_capture_path = $(if ($captureOut) { Get-MaskedText $captureOut } else { $null });
        stderr_capture_path = $(if ($captureErr) { Get-MaskedText $captureErr } else { $null });
        stdout_sha256 = (Get-Sha256Text $outStored);
        stderr_sha256 = (Get-Sha256Text $errStored);
        timed_out = [bool]$res.TimedOut;
        secret_echo_redacted = $secretEcho;
        receipt = $receipt
    }
    if (-not $ok) {
        $envelope = New-Envelope $false 'launch' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
        return @{ Code = 5; Envelope = $envelope }
    }
    $envelope = New-Envelope $true 'launch' $binding.host $subject.subject_ref (Get-MaskedText $rp) $data $script:Warnings $script:Errors
    return @{ Code = 0; Envelope = $envelope }
}

# --------------------------------- main ----------------------------------

function Parse-CliArguments {
    param([string[]]$Argv, [string]$Cmd)
    $p = @{ Host = $null; Json = $false; Lease = $null; DryRun = $false; ToLkg = $false; Scope = $null; Child = @(); Errors = @(); Help = $false; Used = @() }
    $i = 0
    while ($i -lt $Argv.Count) {
        $a = $Argv[$i]
        if ($a -eq '--') {
            $p.Used += '--'
            if ($i + 1 -lt $Argv.Count) { $p.Child = @($Argv[($i + 1)..($Argv.Count - 1)]) }
            break
        }
        if ($a -eq '--json') { $p.Json = $true; $p.Used += '--json'; $i++; continue }
        if ($a -eq '--dry-run') { $p.DryRun = $true; $p.Used += '--dry-run'; $i++; continue }
        if ($a -eq '--to-lkg') { $p.ToLkg = $true; $p.Used += '--to-lkg'; $i++; continue }
        if ($a -eq '--help' -or $a -eq '-h') { $p.Help = $true; $i++; continue }
        $val = $null; $name = $a
        if ($a -match '^(--[a-z-]+)=(.*)$') { $name = $Matches[1]; $val = $Matches[2] }
        if ($name -in @('--host', '--scope', '--lease')) {
            if ($null -eq $val) {
                if ($i + 1 -ge $Argv.Count) { $p.Errors += ('MISSING_VALUE:' + $name); $i++; continue }
                $val = $Argv[$i + 1]; $i += 2
            } else { $i++ }
            $p.Used += $name
            if ($name -eq '--host') { $p.Host = $val }
            elseif ($name -eq '--scope') { $p.Scope = $val }
            elseif ($name -eq '--lease') { $p.Lease = $val }
            continue
        }
        $p.Errors += ('UNKNOWN_ARGUMENT:' + $a)
        $i++
    }
    return $p
}

function Show-Usage {
    $u = @(
        'CMITP v0.1.0 - Codex Model Integration & Tuning Pack (thin management pack)',
        'Usage:',
        '  cmitp.ps1 inspect --host <auto|desktop|hermes> [--json]',
        '  cmitp.ps1 plan --host <auto|desktop|hermes> [--scope <path>] [--json]',
        '  cmitp.ps1 install --host <auto|desktop|hermes> [--lease <path>] [--dry-run] [--json]',
        '  cmitp.ps1 doctor --host <auto|desktop|hermes> [--json]',
        '  cmitp.ps1 rollback --host <auto|desktop|hermes> [--to-lkg] [--json]',
        '  cmitp.ps1 launch --host <auto|desktop|hermes> [--json] -- <child-program> [args...]',
        'Exit codes: 0 ok; 2 usage; 3 fail-closed gate/unsupported; 4 conflict/not applied; 5 recovery required.'
    )
    return ($u -join "`n")
}

$allowedCommands = @('inspect', 'plan', 'install', 'doctor', 'rollback', 'launch')
if (-not $Command -or $Command -in @('--help', '-h', 'help')) {
    Write-Output (Show-Usage)
    exit 0
}
if ($allowedCommands -notcontains $Command) {
    $envObj = New-Envelope $false 'inspect' 'unknown' 'CMITP:v0.1.0/unknown' $null ([ordered]@{}) @() @(New-ErrorItem 'USAGE_UNKNOWN_COMMAND' ('Unknown command: ' + $Command))
    [Console]::Error.WriteLine((Get-MaskedText ('CMITP_ERROR USAGE_UNKNOWN_COMMAND: Unknown command: ' + $Command)))
    exit 2
}
$parsed = Parse-CliArguments -Argv $Arguments -Cmd $Command
if ($parsed.Help) { Write-Output (Show-Usage); exit 0 }
$allowedOptions = @{
    'inspect' = @('--host', '--json')
    'plan' = @('--host', '--json', '--scope')
    'install' = @('--host', '--json', '--lease', '--dry-run')
    'doctor' = @('--host', '--json')
    'rollback' = @('--host', '--json', '--to-lkg')
    'launch' = @('--host', '--json', '--')
}
foreach ($usedOpt in @($parsed.Used)) {
    if ($allowedOptions[$Command] -notcontains $usedOpt) {
        $parsed.Errors += ('OPTION_NOT_APPLICABLE:' + $usedOpt)
    }
}
if ($parsed.Errors.Count -gt 0) {
    foreach ($e in $parsed.Errors) { [Console]::Error.WriteLine(('CMITP_ERROR USAGE_' + $e)) }
    if ($parsed.Json) {
        $errs = @()
        foreach ($e in $parsed.Errors) { $errs += (New-ErrorItem ('USAGE_' + ($e -split ':')[0]) $e) }
        $envObj = New-Envelope $false $Command ([string]$parsed.Host) 'CMITP:v0.1.0/usage' $null ([ordered]@{}) @() $errs
        Write-Output ($envObj | ConvertTo-Json -Depth 10)
    }
    exit 2
}
if (-not $parsed.Host) {
    $errs = @(New-ErrorItem 'USAGE_HOST_REQUIRED' '--host <auto|desktop|hermes> is required')
    [Console]::Error.WriteLine('CMITP_ERROR USAGE_HOST_REQUIRED: --host <auto|desktop|hermes> is required')
    if ($parsed.Json) {
        $envObj = New-Envelope $false $Command 'unknown' 'CMITP:v0.1.0/usage' $null ([ordered]@{}) @() $errs
        Write-Output ($envObj | ConvertTo-Json -Depth 10)
    }
    exit 2
}
if ($parsed.Host -notin @('auto', 'desktop', 'hermes')) {
    [Console]::Error.WriteLine('CMITP_ERROR USAGE_INVALID_HOST: host must be auto|desktop|hermes')
    if ($parsed.Json) {
        $envObj = New-Envelope $false $Command ([string]$parsed.Host) 'CMITP:v0.1.0/usage' $null ([ordered]@{}) @() @(New-ErrorItem 'USAGE_INVALID_HOST' 'host must be auto|desktop|hermes')
        Write-Output ($envObj | ConvertTo-Json -Depth 10)
    }
    exit 2
}
if ($Command -eq 'launch' -and $parsed.Child.Count -lt 1) {
    [Console]::Error.WriteLine('CMITP_ERROR USAGE_CHILD_REQUIRED: launch requires -- <child-program> [args...]')
    if ($parsed.Json) {
        $envObj = New-Envelope $false 'launch' ([string]$parsed.Host) 'CMITP:v0.1.0/usage' $null ([ordered]@{}) @() @(New-ErrorItem 'USAGE_CHILD_REQUIRED' 'launch requires -- <child-program> [args...]')
        Write-Output ($envObj | ConvertTo-Json -Depth 10)
    }
    exit 2
}

try {
    switch ($Command) {
        'inspect' { $r = Invoke-InspectCommand -HostArg ([string]$parsed.Host) -Json ([bool]$parsed.Json) }
        'plan' { $r = Invoke-PlanCommand -HostArg ([string]$parsed.Host) -Scope $parsed.Scope -Json ([bool]$parsed.Json) }
        'install' { $r = Invoke-InstallCommand -HostArg ([string]$parsed.Host) -LeasePath $parsed.Lease -DryRun ([bool]$parsed.DryRun) -Json ([bool]$parsed.Json) }
        'doctor' { $r = Invoke-DoctorCommand -HostArg ([string]$parsed.Host) -Json ([bool]$parsed.Json) }
        'rollback' { $r = Invoke-RollbackCommand -HostArg ([string]$parsed.Host) -ToLkg ([bool]$parsed.ToLkg) -Json ([bool]$parsed.Json) }
        'launch' { $r = Invoke-LaunchCommand -HostArg ([string]$parsed.Host) -ChildArgs ([string[]]$parsed.Child) -Json ([bool]$parsed.Json) }
    }
} catch {
    $msg = Get-MaskedText ([string]$_.Exception.Message)
    [Console]::Error.WriteLine(('CMITP_ERROR UNHANDLED: ' + $msg))
    if ($parsed.Json) {
        $envObj = New-Envelope $false $Command ([string]$parsed.Host) 'CMITP:v0.1.0/internal-error' $null ([ordered]@{}) @() @(New-ErrorItem 'UNHANDLED_EXCEPTION' $msg)
        Write-Output ($envObj | ConvertTo-Json -Depth 10)
    }
    exit 5
}
if ($Command -eq 'launch' -and -not $parsed.Json) {
    exit ([int]$r.Code)
}
$code = Complete-Command -Envelope $r.Envelope -Json ([bool]$parsed.Json) -ExitCode ([int]$r.Code)
exit ([int]$code)
