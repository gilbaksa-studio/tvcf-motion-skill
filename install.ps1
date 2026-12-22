# install.ps1 — Windows용 TVCF Motion Skill 원클릭 설치·업데이트 스크립트
param(
  [ValidateSet("all", "claude", "codex", "antigravity", "local")]
  [string]$Target = "all"
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$SkillName = "tvcf-motion-skill"
$SrcDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackupStamp = Get-Date -Format "yyyyMMdd-HHmmss"

$SkillItems = @(
  "SKILL.md",
  "README.md",
  "README_EN.md",
  "GUIDE.md",
  "LICENSE",
  "install.sh",
  "install.ps1",
  "render.py",
  "sound.py",
  "music.py",
  "engine",
  "fonts",
  "presets"
)

Write-Host "========================================="
Write-Host "  TVCF Motion Skill 설치를 시작합니다"
Write-Host "========================================="

function Install-To {
  param(
    [string]$Dest,
    [string]$Label
  )
  $TargetDir = Join-Path $Dest $SkillName
  if (-not (Test-Path $Dest)) {
    New-Item -ItemType Directory -Path $Dest -Force | Out-Null
  }

  # 기존 설치 폴더가 있으면 지우지 않고 날짜 붙은 백업 생성
  if (Test-Path $TargetDir) {
    $BackupDir = "${TargetDir}.bak-${BackupStamp}"
    $Suffix = 1
    while (Test-Path $BackupDir) {
      $BackupDir = "${TargetDir}.bak-${BackupStamp}-${Suffix}"
      $Suffix++
    }
    Copy-Item -Path $TargetDir -Destination $BackupDir -Recurse -Force
    Write-Host "[BACKUP] 기존 폴더 백업 완료 → $BackupDir"
    # 이전 버전에서 쓰던 폴더 정리 (위 백업에 그대로 남아 있음)
    foreach ($Old in @("references", "scripts", "templates", "examples", "presets\9_friendly_demo.json")) {
      $OldPath = Join-Path $TargetDir $Old
      if (Test-Path $OldPath) { Remove-Item -Path $OldPath -Recurse -Force }
    }
  } else {
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
  }

  # 사용자가 추가한 파일은 보존하고 스킬 파일만 덮어쓰기
  foreach ($Item in $SkillItems) {
    $SourcePath = Join-Path $SrcDir $Item
    if (Test-Path $SourcePath) {
      $DestPath = Join-Path $TargetDir $Item
      if (Test-Path $SourcePath -PathType Container) {
        if (-not (Test-Path $DestPath)) {
          New-Item -ItemType Directory -Path $DestPath -Force | Out-Null
        }
        Copy-Item -Path (Join-Path $SourcePath "*") -Destination $DestPath -Recurse -Force
      } else {
        Copy-Item -Path $SourcePath -Destination $DestPath -Force
      }
    }
  }

  Write-Host "[OK] $Label 설치 완료 → $TargetDir"
}

switch ($Target) {
  "claude" {
    Install-To (Join-Path $HOME ".claude\skills") "Claude Code"
  }
  "codex" {
    Install-To (Join-Path $HOME ".codex\skills") "OpenAI Codex"
  }
  "antigravity" {
    Install-To (Join-Path $HOME ".gemini\antigravity\skills") "Antigravity"
  }
  "local" {
    Install-To (Join-Path (Get-Location) ".claude\skills") "현재 프로젝트 (.claude\skills)"
  }
  "all" {
    Install-To (Join-Path $HOME ".claude\skills") "Claude Code"
    Install-To (Join-Path $HOME ".codex\skills") "OpenAI Codex"
    Install-To (Join-Path $HOME ".gemini\antigravity\skills") "Antigravity"
  }
}

Write-Host ""
Write-Host "환경 체크:"

$PyCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
  $PyCmd = "python"
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
  $PyCmd = "python3"
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
  $PyCmd = "py"
}

if (-not $PyCmd) {
  Write-Host "  [!] Python 3.9+ 미설치 → winget install Python.Python.3.12"
} else {
  $PyVer = & $PyCmd -c "import sys; print(sys.version.split()[0])" 2>$null
  & $PyCmd -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
  if ($LASTEXITCODE -eq 0) {
    Write-Host "  [OK] Python $PyVer 설치됨 (3.9+ 기준 충족)"
  } else {
    Write-Host "  [!] Python $PyVer 감지됨 — Python 3.9 이상으로 업그레이드해 주세요 (winget install Python.Python.3.12)"
  }
}

if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
  Write-Host "  [OK] ffmpeg 설치됨"
} else {
  Write-Host "  [!] ffmpeg 미설치 → winget install Gyan.FFmpeg"
}

if ($PyCmd) {
  & $PyCmd -c "import playwright" 2>$null
  if ($LASTEXITCODE -ne 0) {
    Write-Host "  [!] playwright 패키지 미설치 → pip install playwright && playwright install chromium"
  } else {
    Write-Host "  [OK] playwright 패키지 설치됨"
    $CheckBrowser = "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); b = p.chromium.launch(headless=True); b.close(); p.stop()"
    & $PyCmd -c $CheckBrowser 2>$null
    if ($LASTEXITCODE -eq 0) {
      Write-Host "  [OK] Playwright Chromium 실행 확인됨"
    } else {
      Write-Host "  [!] Playwright Chromium 실행 실패 → playwright install chromium"
    }
  }
}

Write-Host ""
Write-Host "설치 완료! 이제 에이전트에게 이렇게 말해 보세요:"
Write-Host '  "안 쓰는 구독 정리하자는 쇼츠 만들어줘"'
