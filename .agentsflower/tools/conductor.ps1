<#
.SYNOPSIS
  Keep the project moving while no Orchestrator session is live: mechanical ticks, and a background Orchestrator
  session on the first tool that is not limited when a step needs judgment.

.EXAMPLE
  .agentsflower\tools\conductor.ps1                 # every 3 minutes until stopped (a hidden console unless you run it in your own terminal)
  .agentsflower\tools\conductor.ps1 -Once -DryRun   # one look: what would it do now? changes nothing
  .agentsflower\tools\conductor.ps1 -IntervalMinutes 5 -CooldownMinutes 90
  .agentsflower\tools\conductor-panel.ps1           # status window; autostart at logon, desktop shortcut

.DESCRIPTION
  Rules: .agentsflower/docs/ai-handoff-protocol.md, section "Autonomous orchestration". The human starts the conductor;
  it starts background Orchestrator sessions with full access, as a Developer worker has.
  Each round:
   1. python .agentsflower/tools/run_task.py --watchdog - stops non-manual workers past their recorded
      deadline (the launcher's wall clock, enforced from outside; also while an Orchestrator is live).
   2. A background Orchestrator session started earlier is still running: wait for it.
   3. python .agentsflower/tools/tick.py run - accepts and launches what needs no judgment (report only while an
      Orchestrator heartbeat is fresh: the human's session or a background one owns the project then).
   4. tick.json lists needs and no Orchestrator is live: start a background Orchestrator session in a hidden
      console process (no window, taskbar entry or focus theft; its stdin is closed so a prompt could never
      hang it), on the first tool of AGENTFLOW_ORCHESTRATORS (default claude,codex,devin,agy) that tick.py does
      not know as limited. The same needs are not handed over again before -CooldownMinutes, unless the last
      session hit a limit.
   5. A Windows notification for: acceptances and launches, a background session started or finished, every tool
      limited, a change in .agentsflower/state/questions.md.
  Tool command lines are the developer ones of run-task.ps1 (the Orchestrator merges and writes memory). Machine
  settings: AGENTFLOW_<TOOL> (executable), AGENTFLOW_ORCHESTRATOR_<TOOL>_ARGS (arguments for an Orchestrator session;
  default AGENTFLOW_<TOOL>_ARGS), AGENTFLOW_ORCHESTRATORS, AGENTFLOW_PYTHON.
  State: tasks\.runtime\conductor.json; session logs tasks\.runtime\orchestrator.<n>.log.
  Background Orchestrator sessions share machine_capacity.py tool slots with workers from every updated project.
#>
param(
  [double]$IntervalMinutes = 3,
  [double]$CooldownMinutes = 60,
  [switch]$Once,
  [switch]$DryRun,
  [switch]$NoNotify,
  [ValidateSet('', 'codex', 'claude', 'agy', 'devin')][string]$Orchestrate,   # internal: inside the hidden session process
  [string]$Handover = ''                                                    # internal: DPAPI-encrypted environment
)
$ErrorActionPreference = 'Stop'
try { [Security.Cryptography.ProtectedData] | Out-Null } catch { Add-Type -AssemblyName System.Security }  # WinPS 5.1
$flowRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$root = (Resolve-Path (Join-Path $flowRoot '..')).Path
$flowName = Split-Path $flowRoot -Leaf   # .agentsflower (canonical) or .agentflow (legacy install)
$rtDir = Join-Path $flowRoot 'tasks\.runtime'
$machine = Join-Path $PSScriptRoot 'machine_capacity.py'
$detector = Join-Path $PSScriptRoot 'limit_detection.py'
$groups = Join-Path $PSScriptRoot 'quota_groups.py'
$stateFile = Join-Path $rtDir 'conductor.json'
$questions = Join-Path $flowRoot 'state\questions.md'
# Keep the configured tool order intact. Account-level access failures use the
# same temporary-unavailability path as quotas, so the next tool takes over now
# and the preferred tool is retried after the recorded reset/backoff time.
# Whether log wording is a real provider limit: limit_detection.py, shared with
# run_task.py and tick.py.
if (-not $DryRun) { New-Item -ItemType Directory -Force $rtDir | Out-Null }   # a dry run only looks
$env:PYTHONUTF8 = '1'
[Console]::OutputEncoding = $OutputEncoding = [Text.UTF8Encoding]::new($false)   # tick.py prints UTF-8

if ($Orchestrate -and $Handover) {   # environment handed over by the conductor: DPAPI CurrentUser, in memory only
  try {                            # (a Store-packaged pwsh does not inherit it in a new window; nothing hits disk)
    $handed = [Text.Encoding]::UTF8.GetString([Security.Cryptography.ProtectedData]::Unprotect(
      [Convert]::FromBase64String($Handover), $null, 'CurrentUser')) | ConvertFrom-Json
    foreach ($p in $handed.PSObject.Properties) { Set-Item "env:$($p.Name)" $p.Value }
  } catch { Write-Warning "conductor environment handover unreadable: $($_.Exception.Message)" }
}

function Resolve-Exe([string]$name, [string]$override) {   # same rules as run-task.ps1
  if (-not $override) { return $name }
  $m = Get-Item $override -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
  if ($m) { $m.FullName } else { $override }
}
$python = @(if ($env:AGENTFLOW_PYTHON) { Resolve-Exe 'python' $env:AGENTFLOW_PYTHON }
  elseif (($c = Get-Command python -ErrorAction SilentlyContinue) -and $c.Source -notmatch '\\WindowsApps\\') { 'python' }
  elseif (Get-Command py -ErrorAction SilentlyContinue) { 'py'; '-3' }
  else { 'python' })
function Invoke-Tick([string[]]$a) {
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  & $py @pyArgs (Join-Path $flowRoot 'tools\tick.py') @a
}
function Invoke-Launcher([string[]]$a) {
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  & $py @pyArgs (Join-Path $flowRoot 'tools\run_task.py') @a
}
function Invoke-Machine([string[]]$argv) {
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  $reply = & $py @pyArgs $machine @argv 2>&1
  return [pscustomobject]@{ code = $LASTEXITCODE; text = (@($reply) -join "`n").Trim() }
}
function Get-DefaultGroup([string]$tool) {   # the quota group of the tool's own default model ('' = tool-wide only)
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  return (@(& $py @pyArgs $groups $tool 2>$null) -join '').Trim()
}
function Test-LimitLog([string]$log, [int]$exitCode) {   # shared detector: the tool's own provider limit?
  if (-not (Test-Path $log)) { return $false }
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  & $py @pyArgs $detector $log '--exit-code' "$exitCode" | Out-Null
  return ($LASTEXITCODE -eq 0)
}
function Invoke-Upstream([string[]]$argv) {
  $py = $python[0]; $pyArgs = @($python | Select-Object -Skip 1)
  & $py @pyArgs (Join-Path $flowRoot 'tools\upstream.py') @argv
}
function Now { [DateTime]::UtcNow.ToString('s') + 'Z' }
function Get-Utc($t) {   # pwsh 7 ConvertFrom-Json already turns "...Z" into a DateTime; re-parsing its text shifts the zone
  if ($t -is [DateTime]) { return $t.ToUniversalTime() }
  return [DateTime]::Parse([string]$t, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::RoundtripKind).ToUniversalTime()
}
function Read-State { if (Test-Path $stateFile) { Get-Content $stateFile -Raw -Encoding utf8 | ConvertFrom-Json } else { [pscustomobject]@{} } }
function Write-State($s) {
  $tmp = "$stateFile.tmp"
  [IO.File]::WriteAllText($tmp, ($s | ConvertTo-Json -Depth 6), [Text.UTF8Encoding]::new($false))
  Move-Item -Force $tmp $stateFile
}
function Set-Prop($o, [string]$name, $value) { $o | Add-Member -NotePropertyName $name -NotePropertyValue $value -Force }
function Test-Alive($s) {
  if (-not $s -or -not $s.pid -or $s.finishedAt) { return $false }
  $p = Get-Process -Id $s.pid -ErrorAction SilentlyContinue
  return [bool]($p -and [long]$p.StartTime.ToUniversalTime().Ticks -eq [long]$s.pidStart)   # pid reuse guard
}
function Get-Hash([string]$text) {
  $b = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($text))
  return ([BitConverter]::ToString($b) -replace '-', '').Substring(0, 16)
}

function Send-Notice([string]$title, [string]$text) {   # Windows notification; never stops the conductor
  Write-Host "[$((Get-Date).ToString('HH:mm'))] $title - $text"
  if ($NoNotify -or $DryRun) { return }
  try {
    $t = $title.Replace("'", "''"); $x = $text.Replace("'", "''")
    if ($x.Length -gt 250) { $x = $x.Substring(0, 247) + '...' }
    $script = "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; `$n = New-Object System.Windows.Forms.NotifyIcon; " +
      "`$n.Icon = [System.Drawing.SystemIcons]::Information; `$n.Visible = `$true; `$n.ShowBalloonTip(10000, '$t', '$x', 'Info'); " +
      "Start-Sleep -Seconds 12; `$n.Dispose()"
    $enc = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
    Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-EncodedCommand', $enc | Out-Null
  } catch {
    try { msg $env:USERNAME /TIME:60 "$title - $text" } catch { Write-Warning "notification failed: $($_.Exception.Message)" }
  }
}

function Get-OrchestratorArgv([string]$tool, [string]$prompt) {   # developer command lines of run-task.ps1
  $own = [Environment]::GetEnvironmentVariable("AGENTFLOW_ORCHESTRATOR_$($tool.ToUpper())_ARGS")
  $common = [Environment]::GetEnvironmentVariable("AGENTFLOW_$($tool.ToUpper())_ARGS")
  $extra = @(if ($own) { $own.Trim() -split '\s+' } elseif ($common) { $common.Trim() -split '\s+' })
  switch ($tool) {
    'codex' { return @('exec') + $extra + @('--sandbox', 'danger-full-access', $prompt) }
    'claude' { return @('-p', $prompt, '--dangerously-skip-permissions') + $extra }
    'agy' { return @('-p', $prompt, '--dangerously-skip-permissions', '--output-format', 'stream-json') + $extra }
    'devin' { return @('-p', $prompt, '--permission-mode', 'dangerous', '--respect-workspace-trust', 'false') + $extra }
  }
}

# --- -Orchestrate: one background Orchestrator session, inside its own headless console ------------------------------
if ($Orchestrate) {
  [Console]::InputEncoding = [Text.UTF8Encoding]::new($false)
  $s = Read-State; $log = $s.session.log
  try {   # QuickEdit off: a click in the console would pause the session (same as run-task.ps1)
    Add-Type -Namespace AgentFlow -Name Console -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern System.IntPtr GetStdHandle(int h);
[DllImport("kernel32.dll")] public static extern bool GetConsoleMode(System.IntPtr h, out uint m);
[DllImport("kernel32.dll")] public static extern bool SetConsoleMode(System.IntPtr h, uint m);
[DllImport("kernel32.dll")] public static extern bool SetStdHandle(int h, System.IntPtr v);
'@
    $hIn = [AgentFlow.Console]::GetStdHandle(-10); $mode = 0
    if ([AgentFlow.Console]::GetConsoleMode($hIn, [ref]$mode)) { [void][AgentFlow.Console]::SetConsoleMode($hIn, ($mode -band (-bnot 0x40)) -bor 0x80) }
    # stdin -> an inheritable anonymous pipe already at EOF: every tool this session launches reads
    # end-of-input at once, so an interactive prompt can never hang the unattended session silently.
    $stdinPipe = [IO.Pipes.AnonymousPipeServerStream]::new([IO.Pipes.PipeDirection]::In, [IO.HandleInheritability]::Inheritable)
    [IO.Pipes.AnonymousPipeClientStream]::new([IO.Pipes.PipeDirection]::Out, $stdinPipe.ClientSafePipeHandle).Dispose()
    [void][AgentFlow.Console]::SetStdHandle(-10, $stdinPipe.SafePipeHandle.DangerousGetHandle())
  } catch { if ($log) { "console setup skipped: $($_.Exception.Message)" | Out-File -FilePath $log -Append -Encoding utf8 } }
  $ErrorActionPreference = 'Continue'   # native stderr must not abort the session
  $holder = "$Orchestrate-background"
  $prompt = "You are the Orchestrator in background mode, holder name '$holder'. Your role: $flowName/roles/orchestrator.md. " +
    "First read $flowName/docs/ai-handoff-protocol.md, section 'Autonomous orchestration': its limits override everything else. " +
    "The conductor started you because no Orchestrator was live; the open needs are in $flowName/tasks/.runtime/tick.json."
  $code = 1
  try {
    if ($s.session.machineLease) {
      $started = [long](Get-Process -Id $PID).StartTime.ToUniversalTime().Ticks
      $activation = Invoke-Machine @('activate', $s.session.machineLease, "$PID", '--pid-start', "$started")
      if ($activation.code) { throw "machine capacity activation failed: $($activation.text)" }
    }
    Set-Location -LiteralPath $root
    $exe = Resolve-Exe $Orchestrate ([Environment]::GetEnvironmentVariable("AGENTFLOW_$($Orchestrate.ToUpper())"))
    $argv = Get-OrchestratorArgv $Orchestrate $prompt
    & $exe @argv 2>&1 | Tee-Object -FilePath $log -Append
    $code = $LASTEXITCODE
  } catch { "launch error: $_" | Tee-Object -FilePath $log -Append }
  $tail = if (Test-Path $log) { (Get-Content $log -Tail 50) -join "`n" } else { '' }
  $limit = Test-LimitLog $log $code
  if ($limit) { Invoke-Tick @('limit', $Orchestrate, $tail) | Out-Null }
  Invoke-Tick @('release', '--holder', $holder) | Out-Null
  $s = Read-State
  Set-Prop $s.session 'exitCode' $code; Set-Prop $s.session 'limitHit' $limit; Set-Prop $s.session 'finishedAt' (Now)
  Write-State $s
  if ($s.session.machineLease) { [void](Invoke-Machine @('release', $s.session.machineLease)) }
  Write-Host "`nbackground Orchestrator ($Orchestrate) finished, exit $code$(if ($limit) { ', usage limit' })."
  return   # the hidden session process exits here
}

function Start-Orchestrator([string]$tool, $state, [string]$why) {
  $launcherStart = [long](Get-Process -Id $PID).StartTime.ToUniversalTime().Ticks
  $claimArgs = @('claim', $tool, $root, 'orchestrator', '--pid', "$PID", '--pid-start', "$launcherStart")
  $group = Get-DefaultGroup $tool
  if ($group) { $claimArgs += @('--group', $group) }   # a hold on one quota group must not hold the whole tool
  $claim = Invoke-Machine $claimArgs
  if ($claim.code -eq 4) { Write-Host "  waiting for shared machine capacity: $($claim.text)"; return $null }
  if ($claim.code) { throw "machine capacity failed: $($claim.text)" }
  $leaseToken = $claim.text
  try {
  $n = [int]($state.sessions) + 1
  $handover = [ordered]@{ PATH = $env:PATH }
  Get-ChildItem env: | Where-Object { $_.Name -like 'AGENTFLOW_*' } | ForEach-Object { $handover[$_.Name] = $_.Value }
  # In-memory handover: DPAPI CurrentUser protects it on the command line; raw AGENTFLOW_* never reaches a file.
  $blob = [Convert]::ToBase64String([Security.Cryptography.ProtectedData]::Protect(
    [Text.Encoding]::UTF8.GetBytes(($handover | ConvertTo-Json -Compress)), $null, 'CurrentUser'))
  Remove-Item -Force (Join-Path $rtDir 'conductor.env.json') -ErrorAction SilentlyContinue   # legacy plaintext handover
  $session = [pscustomobject][ordered]@{ n = $n; tool = $tool; pid = $null; pidStart = $null; startedAt = (Now)
    finishedAt = $null; exitCode = $null; limitHit = $false; log = (Join-Path $rtDir "orchestrator.$n.log")
    machineLease = $leaseToken; why = $why }
  Set-Prop $state 'session' $session; Set-Prop $state 'sessions' $n
  Write-State $state
  $ps = if (Get-Command pwsh -ErrorAction SilentlyContinue) { 'pwsh' } else { 'powershell' }
  # -WindowStyle Hidden: the session's console is created hidden (wShowWindow at creation) - no window flash,
  # taskbar button or focus theft. A console app has no other "start hidden" switch; the session itself moves
  # its own stdin to an EOF'd pipe (see the -Orchestrate block) so a prompt can never hang it.
  $p = Start-Process $ps -PassThru -WindowStyle Hidden -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Orchestrate', $tool, '-Handover', $blob
  $wp = Get-Process -Id $p.Id -ErrorAction SilentlyContinue
  $state = Read-State
  if ($wp -and -not $state.session.finishedAt) {
    Set-Prop $state.session 'pid' $p.Id; Set-Prop $state.session 'pidStart' ([long]$wp.StartTime.ToUniversalTime().Ticks)
    Write-State $state
  }
  return $state
  } catch {
    [void](Invoke-Machine @('release', $leaseToken))
    throw
  }
}

# --- one conductor per project: a second one (the logon task, another start) exits at once. The name is shared with
# conductor-panel.ps1, which reads it to tell whether the conductor runs. A dry run only looks and needs no lock.
if (-not $DryRun) {
  $mutex = [Threading.Mutex]::new($false, "Local\AgentFlow-Conductor-$(Get-Hash $root.ToLowerInvariant())")
  try { $own = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $own = $true }   # the last one crashed
  if (-not $own) { Write-Host "conductor for $root is already running: this one exits."; return }
  $me = Get-Process -Id $PID
  $state = Read-State
  Set-Prop $state 'conductor' ([pscustomobject][ordered]@{ pid = $PID; pidStart = [long]$me.StartTime.ToUniversalTime().Ticks
    startedAt = (Now); lastRound = $null; intervalMinutes = $IntervalMinutes })
  Write-State $state
}

# --- the loop --------------------------------------------------------------------------------------------------------
Write-Host "conductor: $root, every $IntervalMinutes min$(if ($DryRun) { ', dry run' }). Stop it from the panel (or close this console if you see one)."
while ($true) {
  try {
    if (-not $DryRun -and (Test-Path (Join-Path $flowRoot 'tools\run_task.py'))) {
      # the worker-deadline watchdog runs every round, also while an Orchestrator is live
      Invoke-Launcher @('--watchdog') 2>&1 | ForEach-Object { Write-Host "  watchdog: $_" }
    }
    $state = Read-State
    $s = $state.session
    if ($s -and $s.finishedAt -and $state.reportedFinish -ne $s.n) {
      Send-Notice 'AgentFlow' ("Background Orchestrator ($($s.tool)) finished" + $(if ($s.limitHit) { ': usage limit, the next tool takes over' } else { " (exit $($s.exitCode))" }))
      # a dry run shows the notice but keeps it unreported: the next real tick reports it for real
      if (-not $DryRun) { Set-Prop $state 'reportedFinish' $s.n; Write-State $state }
    }
    if (Test-Alive $s) {
      Write-Host "[$((Get-Date).ToString('HH:mm'))] background Orchestrator $($s.tool) is working (pid $($s.pid))"
    } else {
      if ($s -and -not $s.finishedAt -and -not $DryRun) {   # window closed without a final state
        Set-Prop $s 'finishedAt' (Now); Set-Prop $s 'exitCode' -1; Set-Prop $state 'reportedFinish' $s.n; Write-State $state
        if ($s.machineLease) { [void](Invoke-Machine @('release', $s.machineLease)) }
        Invoke-Tick @('release', '--holder', "$($s.tool)-background") | Out-Null
      }
      $tickArgs = @('run', '--json') + $(if ($DryRun) { @('--dry-run') } else { @() })
      $rep = (Invoke-Tick $tickArgs) -join "`n" | ConvertFrom-Json
      if ($rep.skipped) { Write-Host "tick skipped: $($rep.skipped)" }
      else {
        $acted = @($rep.acted | ForEach-Object { "$($_.action) $($_.task)" })
        if ($acted.Count) { Send-Notice 'AgentFlow' ($acted -join ', ') }
        foreach ($w in @($rep.would)) { Write-Host "  would $($w.action) $($w.task): $($w.detail)" }
        foreach ($w in @($rep.waits)) { Write-Host "  wait $($w.task): $($w.detail)" }
        $needs = @($rep.needs)
        foreach ($x in $needs) { Write-Host "  need $($x.task): $($x.detail)" }
        foreach ($p in @($rep.quotaPolicy)) {   # declared quota expectations; 'ok' stays silent
          if ($p.state -ne 'ok') { Write-Host "  quota policy $($p.key): $($p.state) ($($p.action)) - $($p.detail)" }
        }
        if ($rep.live) { Write-Host "  Orchestrator $($rep.live.holder) is live (heartbeat $($rep.live.at))" }
        elseif ($needs.Count) {
          $key = Get-Hash (($needs | ForEach-Object { "$($_.task)|$($_.detail)" } | Sort-Object) -join "`n")
          $since = if ($s -and $s.startedAt) { ([DateTime]::UtcNow - (Get-Utc $s.startedAt)).TotalMinutes } else { [double]::MaxValue }
          $fresh = $key -ne $state.needsKey -or $since -ge $CooldownMinutes -or ($s -and $s.limitHit)
          $tool = ((Invoke-Tick @('next-orchestrator')) -join '').Trim()
          if (-not $fresh) {
            Write-Host "  the same needs were handed over $([int]$since) min ago: waiting (cooldown $CooldownMinutes min; see questions.md)"
          } elseif (-not $tool) {
            if ($state.allLimitedKey -ne $key) {
              $lim = @($rep.limited.PSObject.Properties | ForEach-Object { "$($_.Name) until $($_.Value)" }) -join ', '
              $pol = @($rep.quotaPolicy | Where-Object { $_.state -eq 'below' -and $_.action -ne 'report' } |
                       ForEach-Object { "$($_.key) ($($_.detail))" }) -join ', '
              $reason = if ($lim -or $pol) { "No Orchestrator tool is free. $(@($lim, $pol) -ne '' -join '; ')" } else { 'Orchestrator tools are busy in other AgentFlow projects; retry next round' }
              Send-Notice 'AgentFlow: all tools limited' $reason
              if (-not $DryRun) { Set-Prop $state 'allLimitedKey' $key; Write-State $state }
            }
          } elseif ($DryRun) {
            Write-Host "  would start a background Orchestrator on $tool for $($needs.Count) need(s)"
          } else {
            $why = ($needs | Select-Object -First 3 | ForEach-Object { "$($_.task): $($_.detail)" }) -join '; '
            $tried = @()
            while ($tool -and $tried.Count -lt 4 -and $tool -notin $tried) {
              $started = Start-Orchestrator $tool $state $why
              if ($started) {
                $state = $started
                Set-Prop $state 'needsKey' $key; Write-State $state
                Send-Notice 'AgentFlow: Orchestrator handed over' "$tool took over $($needs.Count) step(s): $why"
                break
              }
              $tried += $tool
              $tool = ((Invoke-Tick @('next-orchestrator', '--skip', ($tried -join ','))) -join '').Trim()
            }
          }
        }
      }
    }
    if ((Test-Path $questions) -and -not $DryRun) {
      $qh = Get-Hash (Get-Content $questions -Raw -Encoding utf8)
      $state = Read-State
      if ($state.questionsHash -and $state.questionsHash -ne $qh) {
        Send-Notice 'AgentFlow: a question for you' "New entry in $flowName/state/questions.md"
      }
      if ($state.questionsHash -ne $qh) { Set-Prop $state 'questionsHash' $qh; Write-State $state }
    }
    if (-not $DryRun) {   # once a day: does this project drift from its recorded template?
      $today = [DateTime]::UtcNow.ToString('yyyy-MM-dd')
      $state = Read-State
      if ($state.upstreamCheck -ne $today -and (Test-Path (Join-Path $flowRoot 'template-source.json')) -and
          (Test-Path (Join-Path $flowRoot 'tools\upstream.py'))) {
        Set-Prop $state 'upstreamCheck' $today; Write-State $state
        Invoke-Upstream @('--check', '--project', $root) | Out-Null
        if ($LASTEXITCODE -eq 1) {
          Send-Notice 'AgentFlow: template drift' "This project differs from its AgentFlow template; run $flowName\tools\upstream.py for the report"
        }
      }
    }
    if (-not $DryRun) {   # the panel shows when the conductor last looked
      $state = Read-State
      if ($state.conductor) { Set-Prop $state.conductor 'lastRound' (Now); Write-State $state }
    }
  } catch {
    Write-Warning "conductor round failed: $($_.Exception.Message)"
  }
  if ($Once) { break }
  Start-Sleep -Seconds ([int]($IntervalMinutes * 60))
}
