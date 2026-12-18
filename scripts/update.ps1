# scripts/update.ps1
# Updates the global Compound GPID installation.
# Because all projects use per-subdirectory junctions to the same shared
# .github/ subdirectories, this single command propagates changes to every
# linked project's prompts/, skills/, agents/, and instructions/ immediately.
#
# For copilot-instructions.md (a copied file, not a junction), this script also
# refreshes the copy through the shared ownership and legacy-backup policy.
#
# Structural migrations (folder moves, config field additions) are applied to
# the current working directory when it is a linked project. This enables a
# two-tier update model:
#   - Non-structural: prompt/skill/agent changes propagate instantly via junctions.
#   - Structural: folder-structure changes are migration-gated per project and
#     applied when cg-update is run from that project's root.
#
# Version pinning: users can pin to a specific GitHub Release (git tag) or
# return to tracking main at any time. The preference is stored per-user in
# .cg-version inside the global install directory.
#
# Run from anywhere:
#   cg-update               -- use current version preference (default: latest)
#   cg-update v0.2.0        -- pin to a specific release
#   cg-update latest        -- unpin and track main
#   cg-update --list        -- browse available releases
#   cg-update --fix         -- repair a broken installation

param(
    # Optional version argument: a tag (e.g. v0.2.0) or "latest" to unpin.
    # If omitted, the preference stored in .cg-version is used (default: latest).
    [string]$Version,
    # Display available releases and exit without updating.
    [switch]$List,
    # Repair the installation: clean untracked files, discard local changes,
    # and pull the latest code. Use when cg-update fails due to dirty state.
    [switch]$Fix
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Resolve the install location relative to this script's own directory
# (scripts/ -> parent = compound-gpid root). Works with any install path.
$CompoundGpidDir = Split-Path $PSScriptRoot -Parent

. (Join-Path $PSScriptRoot "helpers.ps1")

$earlyUpdateIsSourceInstall = [System.IO.Path]::GetFullPath((Get-Location).Path).TrimEnd('\', '/') -ieq
    [System.IO.Path]::GetFullPath($CompoundGpidDir).TrimEnd('\', '/')

# Clean up profile functions from early installs. Those functions invoke or
# dot-source the scripts directly and can shadow the CLM-safe .cmd wrappers on PATH.
# This runs before the git update so a normal cg-update repairs existing
# installations without requiring users to run install.ps1 again.
# Attempt cleanup but never fail an update if $PROFILE is inaccessible (e.g. CLM).
try {
    $removedLegacyCommands = Remove-LegacyProfileCommands
    if ($null -ne $removedLegacyCommands -and @($removedLegacyCommands).Count -gt 0) {
        [void](Remove-CgLegacyLiveFunctions -CommandNames @($removedLegacyCommands))
    }
} catch {
    Write-Warning "  Could not clean up old profile commands: $_"
    Write-Warning "  You may manually remove the old Compound GPID functions from: $PROFILE"
}

# File that stores the user's version preference inside the global install directory.
# Contains "latest" to track main, or a tag name (e.g. v0.2.0) to pin.
$VersionFile = Join-Path $CompoundGpidDir ".cg-version"

# Regex that matches 3-component release tags only (e.g. v0.2.0).
# Dev tags (4-component, e.g. v0.2.0.9000) are intentionally excluded -- they are
# invisible to users and must never appear in --list, the newer-release hint, or error suggestions.
$ReleaseTagPattern = '^v\d+\.\d+\.\d+$'

# Regex that accepts all valid version inputs: release tags, dev tags, and 'latest'.
# Used in the CLI argument guard and the .cg-version format validator.
# Case-sensitive (-cmatch/-cnotmatch): git tag names are case-sensitive; 'V0.2.0' != 'v0.2.0'.
$VersionAcceptPattern = '^(latest|v\d+\.\d+\.\d+(\.\d+)?)$'

# --- Validate install exists ---
if (-not (Test-Path $CompoundGpidDir)) {
    Write-Error "Compound GPID installation directory not found at: $CompoundGpidDir$CG_INSTALL_GUIDANCE"
    exit 1
}

# --- Verify git is available ---
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "git is not available. Install Git from https://git-scm.com/download/win"
    exit 1
}

# --- Handle --fix: repair a broken installation ---
if ($Fix.IsPresent) {
    Write-Host ""
    Write-Host "Repairing compound-gpid installation..." -ForegroundColor Cyan
    Write-Host "  Install dir: $CompoundGpidDir" -ForegroundColor DarkGray
    Write-Host ""

    Push-Location $CompoundGpidDir
    try {
        # Remove untracked files (e.g. stale .cg-docs left from old project links)
        Write-Host "  Cleaning untracked files..." -ForegroundColor DarkGray
        git clean -fd 2>&1 | ForEach-Object { Write-Host "    $_" -ForegroundColor DarkGray }

        # Discard any local modifications
        Write-Host "  Discarding local changes..." -ForegroundColor DarkGray
        git checkout . 2>&1 | ForEach-Object { Write-Host "    $_" -ForegroundColor DarkGray }

        # Pull the latest code
        Write-Host "  Pulling latest..." -ForegroundColor DarkGray
        git pull --ff-only
        if ($LASTEXITCODE -ne 0) {
            throw "git pull --ff-only failed with exit code $LASTEXITCODE"
        }

        Write-Host ""
        Write-Host "Repair complete." -ForegroundColor Green
        Write-Host "Run cg-update again to verify." -ForegroundColor DarkGray
        Write-Host ""
    } catch {
        Write-Error "Repair failed: $_"
        exit 1
    } finally {
        Pop-Location
    }
    exit 0
}

# --- Trim and validate the $Version argument ---
# Trim whitespace so " v0.2.0 " is treated identically to "v0.2.0".
if ($Version) { $Version = $Version.Trim() }

# Guard against garbage input early with a clear error (after trimming).
# Accepted: empty/null (read from file), "latest" (unpin), a release tag like
# "v0.2.0", or a dev tag like "v0.2.0.9000" (4-component, for maintainer testing).
if ($Version -and $Version -cnotmatch $VersionAcceptPattern) {
    Write-Error "Invalid version: '$Version'. Expected a tag like 'v0.2.0' (or 'v0.2.0.9000' for dev), 'latest', or use --list to browse."
    exit 1
}

# --- Resolve version mode ---
# User-supplied argument takes priority; fall back to .cg-version; default to latest.
# NOTE: The file write (Set-Content) is intentionally deferred to after successful
# tag validation and checkout in the pinned-mode branch -- never written on error.
if ($Version) {
    $versionMode = $Version
} elseif (Test-Path $VersionFile) {
    # Read first non-empty line and trim to guard against manual multi-line edits
    $raw = (Get-Content $VersionFile -Raw -ErrorAction SilentlyContinue)
    $versionMode = (($raw -split "`n" | Where-Object { $_.Trim() -ne "" } | Select-Object -First 1) + "").Trim()
    if ([string]::IsNullOrWhiteSpace($versionMode)) { $versionMode = "latest" }
} else {
    # .cg-version absent -- backward compat with pre-versioning installs
    $versionMode = "latest"
}

# Validate .cg-version content format (guards against manual edits with garbage values).
# CLI argument $Version is validated separately above; this catches the file-only path.
# Case-sensitive (-cnotmatch): git tag names are case-sensitive; 'V0.2.0' would pass git validation
# but fail at checkout with an unhelpful 'pathspec did not match' error.
if (-not $Version -and $versionMode -cnotmatch $VersionAcceptPattern) {
    Write-Error "Malformed .cg-version: '$versionMode'. Expected a tag like 'v0.2.0' or 'latest'. Edit or delete $VersionFile."
    exit 1
}

# Captured inside the pinned-mode branch; used at the end for the "newer release" hint.
$latestTag = $null

# Keep native checkout diagnostics visible without PS5.1 stderr promotion.
function Invoke-CgUpdateGit {
    param([string[]]$Arguments)
    $savedPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        & git @Arguments 2>&1 | ForEach-Object { Write-Host "  $_" }
        $gitExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $savedPreference
    }
    if ($gitExit -ne 0) { throw "git $($Arguments -join ' ') failed with exit code $gitExit" }
}

$pinnedOriginalCommit = $null
$pinnedOriginalBranch = $null
$pinnedOriginalPin = $null
$pinnedHadPin = $false
$pinnedCheckoutCommit = $null

try {
Push-Location $CompoundGpidDir

try {
    # --- Handle --list: show available releases and exit ---
    if ($List.IsPresent) {
        Write-Host ""
        Write-Host "Fetching available releases..." -ForegroundColor Cyan
        try { git fetch --tags 2>$null } catch { <# informational stderr -- ignore #> }
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "git fetch --tags failed (exit $LASTEXITCODE) -- showing cached tag data. Check your network connection."
        }

        $tags = @(git tag --list "v*" --sort=-version:refname 2>$null)
        # Only show 3-component release tags to users; dev tags (4-component) are
        # a maintainer-only escape hatch and must never appear in normal output.
        $releaseTags = @($tags | Where-Object { $_ -match $ReleaseTagPattern })

        # Use the already-resolved $versionMode (avoids redundant file read + normalisation)
        $currentPin = $versionMode

        $isDevPin = $currentPin -ne "latest" -and $currentPin -match '^v\d+\.\d+\.\d+\.\d+$'
        if ($currentPin -eq "latest") {
            $modeLabel = "main (latest)"
        } elseif ($isDevPin) {
            $modeLabel = "$currentPin (dev -- not listed above)"
        } else {
            $modeLabel = "$currentPin (pinned)"
        }

        # When not pinned ("latest" mode), determine which release tag HEAD points to
        # so the arrow can still appear next to the installed version.
        # git tag --points-at HEAD returns tags at the current commit; filter to
        # release tags only (3-component) to exclude dev tags from the marker logic.
        $installedTag = $null
        if ($currentPin -eq "latest") {
            $headTags = @(git tag --points-at HEAD 2>$null | Where-Object { $_ -match $ReleaseTagPattern })
            if ($headTags) { $installedTag = $headTags[0] }
        }

        Write-Host ""
        Write-Host "Available releases:" -ForegroundColor Cyan
        if ($releaseTags) {
            foreach ($tag in $releaseTags) {
                if ($tag -eq $currentPin -or $tag -eq $installedTag) { $marker = '  <-- current' } else { $marker = '' }
                Write-Host "  $tag$marker"
            }
        } else {
            Write-Host "  No releases found." -ForegroundColor DarkGray
            Write-Host "  See: https://github.com/GPID-WB/compound-gpid/releases" -ForegroundColor DarkGray
        }

        Write-Host ""
        Write-Host "Current: $modeLabel" -ForegroundColor DarkGray
        Write-Host ""
        Write-Host '  cg-update <version>  -- pin to a specific release' -ForegroundColor DarkGray
        Write-Host "  cg-update latest     -- unpin and track main" -ForegroundColor DarkGray
        Write-Host ""
        exit 0
    }

    # --- Show active mode upfront so users know what's happening ---
    if ($versionMode -eq "latest") {
        Write-Host "Mode: tracking main (latest)" -ForegroundColor DarkGray
    } else {
        Write-Host "Mode: pinned ($versionMode)" -ForegroundColor DarkGray
    }

    if ($versionMode -eq "latest") {
        # ---- Latest mode: track main HEAD ----
        # git fetch --tags not needed here; git pull handles all remote sync.
        # Tags stay current after any pinned-mode or --list run that fetched them.

        git diff --quiet
        if ($LASTEXITCODE -ne 0) { throw "Tracked changes remain; latest update will not discard user changes." }
        git diff --cached --quiet
        if ($LASTEXITCODE -ne 0) { throw "Staged changes remain; latest update will not discard user changes." }

        # Persist the "latest" preference when the user explicitly unpins with
        # 'cg-update latest'. Safe to write before git ops: "latest" is always valid.
        if ($Version -eq "latest") {
            Set-Content -Path $VersionFile -Value "latest" -NoNewline
        }

        # If previously pinned to a tag (detached HEAD), switch back to main first.
        # git rev-parse --abbrev-ref HEAD returns "HEAD" in detached HEAD state.
        $headBranch = (git rev-parse --abbrev-ref HEAD 2>$null)
        if ($LASTEXITCODE -ne 0) {
            throw "Could not determine current branch (git rev-parse failed with exit code $LASTEXITCODE)"
        }
        if ($headBranch -eq "HEAD") {
            Write-Host "Switching from pinned version back to main..." -ForegroundColor DarkGray
            try { git checkout main 2>$null } catch { <# informational stderr -- ignore #> }
            if ($LASTEXITCODE -ne 0) {
                throw "git checkout main failed with exit code $LASTEXITCODE"
            }
        }

        # Capture the commit hash before updating so we can show what changed
        $before = git rev-parse --short HEAD 2>$null

        Write-Host "Checking for updates..." -ForegroundColor Cyan

        # --ff-only ensures we never end up in a merge conflict state.
        # If the remote has diverged (shouldn't happen on main), it fails cleanly.
        # Write directly to terminal so any git messages (auth errors, etc.) are visible.
        git pull --ff-only
        if ($LASTEXITCODE -ne 0) {
            throw "git pull failed with exit code $LASTEXITCODE"
        }

        $after = git rev-parse --short HEAD 2>$null

        if ($before -ne $after) {
            Write-Host ""
            Write-Host "Updated: $before -> $after" -ForegroundColor Green
            Write-Host ""
            Write-Host "Changes:" -ForegroundColor Cyan
            # Show one-line log of new commits
            git log --oneline "$before..$after"
            Write-Host ""
            Write-Host "Managed subdirectories (prompts/, skills/, agents/, instructions/) are" -ForegroundColor DarkGray
            Write-Host "updated in all linked projects immediately via junctions." -ForegroundColor DarkGray
        } else {
            Write-Host "Already up to date." -ForegroundColor Green
        }

        # --- Regenerate the shared all-suite platform baseline after pull ---
        # If this is the compound-gpid source repo, regenerate .claude/, .agents/,
        # and .opencode/ from the updated .github/ canonical assets. Linked
        # consumer projects share this baseline; their suites: setting controls
        # workflow eligibility and must not filter the global tree per consumer.
        $targetMapping = Join-Path $CompoundGpidDir ".github/shared/target-mapping.json"
        $generatorScript = Join-Path $CompoundGpidDir "scripts/cg_generate_targets.py"
        if (-not (Test-Path $targetMapping)) {
            throw "Target mapping not found at: $targetMapping"
        }
        if (-not (Test-Path $generatorScript)) {
            throw "Platform tree generator not found at: $generatorScript"
        }
        $pyCmd = Resolve-PythonCommand
        if (-not $pyCmd) {
            throw "Python is required for platform tree generation but was not found (checked: python3, python, py)."
        }
        Write-Host ""
        Write-Host "Regenerating platform trees..." -ForegroundColor DarkGray
        $retirementScript = Join-Path $CompoundGpidDir "scripts/cg_retire_native_evidence.py"
        if (Test-Path -LiteralPath $retirementScript) {
            & $pyCmd $retirementScript --root $CompoundGpidDir
            if ($LASTEXITCODE -ne 0) { throw "Update is blocked by preserved native-evidence residue." }
        }
        # The pull already installed help. Keep advisory help independent of platform refresh.
        $generatorArgs = @("--root", $CompoundGpidDir, "--all")
        if (Test-Path -LiteralPath (Join-Path $CompoundGpidDir "scripts/help_catalog.py")) {
            $generatorUsage = & $pyCmd $generatorScript --help
            if ($LASTEXITCODE -ne 0) { throw "Cannot inspect platform generator options." }
            if ($generatorUsage -match '--help-catalog') {
                $generatorArgs += @("--help-catalog", "skip")
            }
        }
        & $pyCmd $generatorScript @generatorArgs 2>&1 | ForEach-Object { Write-Host "  $_" -ForegroundColor DarkGray }
        if ($LASTEXITCODE -ne 0) {
            throw "Platform tree generation failed with exit code $LASTEXITCODE"
        }
        Write-Host "  Platform trees regenerated." -ForegroundColor DarkGray

    } else {
        # ---- Pinned mode: checkout a specific tag (detached HEAD) ----

        Write-Host "Checking out $versionMode..." -ForegroundColor Cyan

        $pinnedOriginalCommit = (git rev-parse --verify HEAD)
        if ($LASTEXITCODE -ne 0) { throw "Cannot record the original commit." }
        $pinnedOriginalBranch = (git symbolic-ref --quiet HEAD)
        if ($LASTEXITCODE -notin @(0, 1)) { throw "Cannot record the original branch or detached state." }
        $pinnedHadPin = Test-Path -LiteralPath $VersionFile
        if ($pinnedHadPin) { $pinnedOriginalPin = [IO.File]::ReadAllBytes($VersionFile) }
        $pinPython = Resolve-PythonCommand
        if (-not $pinPython) { throw "Python is required for pinned target validation." }
        & $pinPython (Join-Path $CompoundGpidDir "scripts/cg_restore_installer_wrappers.py") --root $CompoundGpidDir
        if ($LASTEXITCODE -ne 0) { throw "Pinned update stopped; tracked user changes were preserved." }

        # A failed acquisition stops; do not hide Git errors behind cached tags.
        Invoke-CgUpdateGit -Arguments @("fetch", "--tags")

        # Capture all tags once; derive latestTag, tagExists, and similar from the same list.
        $allTags     = @(git tag --list "v*" --sort=-version:refname)
        if ($LASTEXITCODE -ne 0) { throw "git tag --list failed with exit code $LASTEXITCODE" }
        # Filter to release-only once; reuse for latestTag and similar -- never show dev tags to users.
        $releaseTags = @($allTags | Where-Object { $_ -match $ReleaseTagPattern })
        $latestTag   = $releaseTags | Select-Object -First 1

        # Validate the tag exists before attempting checkout or persisting preference.
        $tagExists = $versionMode -in $allTags
        if (-not $tagExists) {
            # Only show release tags in the suggestion -- never expose dev tags.
            $similar = $releaseTags | Select-Object -First 5
            if ($similar) {
                $hint = "`n`nAvailable releases:`n" + ($similar | ForEach-Object { "  $_" } | Out-String).TrimEnd()
            } else { $hint = "" }
            throw "Release '$versionMode' not found.$hint`n`nRun: cg-update --list   to see all available releases."
        }

        $requestedCommit = (git rev-parse --verify "refs/tags/$versionMode^{commit}")
        if ($LASTEXITCODE -ne 0) { throw "Cannot resolve the requested tag commit." }
        $pinnedCheckoutCommit = $requestedCommit
        Invoke-CgUpdateGit -Arguments @("checkout", "--detach", "refs/tags/$versionMode")

        foreach ($requiredScript in @(
            "link.ps1", "link.sh", "update.ps1", "update.sh", "helpers.ps1",
            "cg_generate_targets.py", "cg_project_manifest.py", "cg_project_projection.py",
            "cg_kilo_preflight.py", "cg_kilo_copy.py", "cg_migrate_research_layout.py",
            "research_layout.py", "secure_fs.py"
        )) {
            if (-not (Test-Path -LiteralPath (Join-Path $CompoundGpidDir "scripts/$requiredScript") -PathType Leaf)) {
                throw "Required target script is missing: scripts/$requiredScript"
            }
        }
        $pinArgs = @("--root", $CompoundGpidDir, "--all", "--dry-run")
        # Older tags may have a different cg-help implementation or no help.
        $catalogFiles = @(git ls-tree --name-only $requestedCommit -- scripts/help_catalog.py scripts/help_catalog.json)
        if ($LASTEXITCODE -ne 0) { throw "Cannot inspect the pinned help catalog package." }
        if ($catalogFiles.Count -gt 0) {
            if ($catalogFiles.Count -ne 2) { throw "Pinned target has an incomplete help catalog package." }
            $generatorUsage = & $pinPython (Join-Path $CompoundGpidDir "scripts/cg_generate_targets.py") --help
            if ($LASTEXITCODE -ne 0) { throw "Cannot inspect pinned generator options." }
            if ($generatorUsage -match '--help-catalog') {
                $pinArgs += @("--help-catalog", "verify")
            } else {
                # Early catalog releases support queries but lack the generator option.
                $helpReader = git ls-tree --name-only $requestedCommit -- scripts/cg_help.py
                if ($LASTEXITCODE -ne 0 -or $helpReader -ne "scripts/cg_help.py") { throw "Pinned target is missing the help reader." }
                & $pinPython -B (Join-Path $CompoundGpidDir "scripts/cg_help.py") query "installation" --root $CompoundGpidDir --format json | Out-Null
                if ($LASTEXITCODE -ne 0) { throw "Pinned target cannot read its packaged help catalog." }
            }
        }
        & $pinPython (Join-Path $CompoundGpidDir "scripts/cg_generate_targets.py") @pinArgs
        if ($LASTEXITCODE -ne 0) { throw "Pinned target generator validation failed with exit code $LASTEXITCODE" }
        $validatedCommit = (git rev-parse --verify HEAD)
        if ($LASTEXITCODE -ne 0 -or $validatedCommit -ne $pinnedCheckoutCommit) {
            throw "HEAD changed during target validation; pin was not written."
        }

        # Pin publication follows target validation; later failure still rolls back.
        Set-Content -Path $VersionFile -Value $versionMode -NoNewline

        Write-Host ""
        Write-Host "Pinned to $versionMode." -ForegroundColor Green
        Write-Host ""
        Write-Host "Managed subdirectories (prompts/, skills/, agents/, instructions/) are" -ForegroundColor DarkGray
        Write-Host "updated in all linked projects immediately via junctions." -ForegroundColor DarkGray
        Write-Host ""
        Write-Host "Run: cg-update latest   to return to tracking main." -ForegroundColor DarkGray
    }

} catch {
    throw
} finally {
    # Always return to the original directory, even on error
    Pop-Location
}

# Check consumer residue before replacing any ownership evidence. Older target
# packages have no helper; their inherited behavior is not changed here.
$retirementScript = Join-Path $CompoundGpidDir "scripts/cg_retire_native_evidence.py"
if ($versionMode -ne "latest" -and (Test-Path -LiteralPath $retirementScript)) {
    $retirementPython = Resolve-PythonCommand
    if (-not $retirementPython) { throw "Python is required for native-evidence residue checks." }
    & $retirementPython $retirementScript --root $CompoundGpidDir
    if ($LASTEXITCODE -ne 0) { throw "Update is blocked by preserved native-evidence residue." }
}
if (-not $env:CG_INTERNAL_CALL -and -not $earlyUpdateIsSourceInstall -and
    (Test-Path -LiteralPath $retirementScript)) {
    $retirementPython = Resolve-PythonCommand
    if (-not $retirementPython) { throw "Python is required for native-evidence residue checks." }
    & $retirementPython $retirementScript --root (Get-Location).Path
    if ($LASTEXITCODE -ne 0) { throw "Update is blocked by preserved native-evidence residue; review the diagnostics above." }
}

# --- Refresh copilot-instructions.md in the current project (if linked) ---
# Junction-linked subdirectories update automatically. The generated
# copilot-instructions.md must be refreshed explicitly.
# The shared worker preserves edited receipts and backs up unreceipted legacy files.
$cwdGithub      = Join-Path (Get-Location) ".github"
$cwdCopilotDest = Join-Path $cwdGithub "copilot-instructions.md"

# Skip refresh when called internally by cg-link (it handles its own Step 4 refresh)
if (-not $env:CG_INTERNAL_CALL -and -not $earlyUpdateIsSourceInstall -and
    (Test-Path $cwdGithub) -and (Test-Path $cwdCopilotDest)) {
    # Pass (Get-Location) as ProjectRoot -- after Pop-Location, this is
    # the consumer project root, not the compound-gpid install directory.
    $copilotPython = Resolve-PythonCommand
    if (-not $copilotPython) { throw "Python is required for Copilot instruction refresh." }
    $copilotErrorAction = $ErrorActionPreference
    try {
        # PS 5.1 must not turn a kept-file warning on stderr into an update failure.
        $ErrorActionPreference = "Continue"
        & $copilotPython -B (Join-Path $CompoundGpidDir "scripts/cg_kilo_copy.py") `
            --copilot-action update --source-root $CompoundGpidDir --project-root (Get-Location).Path 2>&1 |
            ForEach-Object { $_.ToString() } | Out-Host
    } finally { $ErrorActionPreference = $copilotErrorAction }
    if ($LASTEXITCODE -ne 0) { throw "Copilot instruction refresh failed with exit code $LASTEXITCODE" }
}

# --- Refresh manifest-managed copied platform files in the current project ---
# Directory install units update through junctions. Copied strict config files
# use a sidecar manifest so JSON remains valid and user edits are preserved.
$cwdManifestPath = Join-Path (Get-Location) ".compound-gpid/managed-files.json"
if (-not $env:CG_INTERNAL_CALL -and (Test-Path $cwdManifestPath)) {
    [void](Update-CgManagedPlatformFiles -ManifestPath $cwdManifestPath `
        -ProjectRoot (Get-Location).Path `
        -CompoundGpidDir $CompoundGpidDir `
        -ExcludeTargets @(".github/copilot-instructions.md"))
}

# Validate only legacy generated copies. Manifest projections have their own
# ownership validation below; user-level skill roots are not generated copies.
# Internal cg-link calls leave validation and the single note to link.ps1.
$cwdKiloSkills = Join-Path (Get-Location) ".kilo\skills"
$cwdHasCompatibilityRoot = (Test-Path -LiteralPath (Join-Path (Get-Location) ".agents\skills")) -or
    (Test-Path -LiteralPath (Join-Path (Get-Location) ".claude\skills"))
$cwdIsSourceInstall = [System.IO.Path]::GetFullPath((Get-Location).Path).TrimEnd('\', '/') -ieq
    [System.IO.Path]::GetFullPath($CompoundGpidDir).TrimEnd('\', '/')
if (-not $env:CG_INTERNAL_CALL -and -not $cwdIsSourceInstall -and
    (Test-Path -LiteralPath (Join-Path $cwdKiloSkills ".compound-gpid-managed-copy.json") -PathType Leaf)) {
    try {
        $kiloPreflight = Invoke-CgKiloPreflight -ProjectRoot (Get-Location).Path -LocalOnly
        Write-Host "Kilo preflight: $($kiloPreflight.status)" -ForegroundColor DarkGray
    } catch {
        throw "Update is blocked by local generated Kilo file validation: $_"
    }
}
if (-not $env:CG_INTERNAL_CALL -and (Test-Path -LiteralPath $cwdKiloSkills -PathType Container) -and $cwdHasCompatibilityRoot) {
    Write-Host "Note: Kilo and compatibility skills coexist. Use cg-kilo for an optional contained launch." -ForegroundColor Yellow
}

Write-Host ""
# --- Structural migration: docs/ -> .cg-docs/ ---
# Applies only when run from a linked project. Migrates docs/brainstorms/,
# docs/plans/, docs/solutions/ to .cg-docs/ if they still exist at the old path.
# Idempotent: safe to run multiple times across multiple projects.
if (Test-Path $cwdGithub) {
    $cwdRoot      = Get-Location
    $cgDocsDir    = Join-Path $cwdRoot ".cg-docs"
    $dirsToMigrate = @("brainstorms", "plans", "solutions")
    $migrated     = @()

    foreach ($dir in $dirsToMigrate) {
        $oldPath = Join-Path $cwdRoot "docs\$dir"
        $newPath = Join-Path $cgDocsDir $dir

        if (Test-Path $oldPath) {
            # Create .cg-docs/ if it doesn't exist yet
            if (-not (Test-Path $cgDocsDir)) {
                New-Item -ItemType Directory -Path $cgDocsDir -Force | Out-Null
            }

            if (-not (Test-Path $newPath)) {
                # Simple case: target doesn't exist -- just move
                Move-Item -Path $oldPath -Destination $newPath
                $migrated += $dir
                Write-Host "  Migrated: docs/$dir/ -> .cg-docs/$dir/" -ForegroundColor DarkGray
            } else {
                # Target already exists -- merge file by file, skip conflicts
                $conflicts = 0
                Get-ChildItem -Path $oldPath -Recurse -File | ForEach-Object {
                    $rel  = $_.FullName.Substring($oldPath.Length + 1)
                    $dest = Join-Path $newPath $rel
                    $destDir = Split-Path $dest -Parent
                    if (-not (Test-Path $destDir)) {
                        New-Item -ItemType Directory -Path $destDir -Force | Out-Null
                    }
                    if (-not (Test-Path $dest)) {
                        Move-Item -Path $_.FullName -Destination $dest
                    } else {
                        $conflicts++
                        Write-Warning "  Skipped (already exists): $rel"
                    }
                }
                # Remove old dir if now empty
                if (-not (Get-ChildItem -Path $oldPath -Recurse -File)) {
                    Remove-Item -Path $oldPath -Recurse -Force
                }
                $migrated += $dir
                if ($conflicts -gt 0) {
                    Write-Host "  Merged: docs/$dir/ -> .cg-docs/$dir/ ($conflicts files skipped - already exist)" -ForegroundColor Yellow
                } else {
                    Write-Host "  Migrated: docs/$dir/ -> .cg-docs/$dir/" -ForegroundColor DarkGray
                }
            }
        }
    }

    # Clean up empty docs/ directory if all CG subdirs moved and nothing else remains
    $oldDocsDir = Join-Path $cwdRoot "docs"
    if ((Test-Path $oldDocsDir) -and $migrated.Count -gt 0) {
        $remaining = Get-ChildItem -Path $oldDocsDir -ErrorAction SilentlyContinue
        if (-not $remaining) {
            Remove-Item -Path $oldDocsDir -Force
            Write-Host "  Removed empty docs/ directory." -ForegroundColor DarkGray
        }
    }

    if ($migrated.Count -gt 0) {
        Write-Host ""
        Write-Host "Structural migration complete: knowledge base moved to .cg-docs/" -ForegroundColor Green
        Write-Host ""
    }

    # --- Structural migration: legacy CR outputs -> c-research/ ---
    # Use the shared Python helper so Windows and macOS apply the same
    # conflict-safe, idempotent research-output migration.
    $legacyResearchRoot = Join-Path $cwdRoot ".cg-docs\research"
    $researchMigrationScript = Join-Path $CompoundGpidDir "scripts\cg_migrate_research_layout.py"
    $legacyResearchItem = Get-Item -LiteralPath $legacyResearchRoot -Force -ErrorAction SilentlyContinue
    if ($legacyResearchItem -and (Test-Path $researchMigrationScript)) {
        $researchPyCmd = Resolve-PythonCommand
        if (-not $researchPyCmd) {
            throw "Python is required for c-research migration but was not found (checked: python3, python, py)."
        }
        Write-Host "  Migrating legacy CR research outputs to c-research/..." -ForegroundColor DarkGray
        & $researchPyCmd $researchMigrationScript --root $cwdRoot
        if ($LASTEXITCODE -ne 0) {
            throw "c-research structural migration failed with exit code $LASTEXITCODE"
        }
    } elseif ($legacyResearchItem) {
        throw "Research-layout migration helper not found at: $researchMigrationScript"
    }

    # --- Schema version: stamp compound-gpid.local.md ---
    # Read current SCHEMA_VERSION from the global install
    $schemaVersionFile  = Join-Path $CompoundGpidDir "SCHEMA_VERSION"
    $cwdLocalConfig     = Join-Path $cwdRoot "compound-gpid.local.md"

    if ((Test-Path $schemaVersionFile) -and (Test-Path $cwdLocalConfig)) {
        $currentSchema  = (Get-Content $schemaVersionFile -Raw).Trim()
        $localConfig    = Get-Content $cwdLocalConfig -Raw

        if ($localConfig -match 'cg-schema-version:\s*"([^"]*)"') {
            $projectSchema = $Matches[1]
        } else {
            $projectSchema = ""
        }

        if ($projectSchema -ne $currentSchema) {
            if ($localConfig -match 'cg-schema-version:') {
                # Update existing field
                $localConfig = $localConfig -replace 'cg-schema-version:\s*"[^"]*"', "cg-schema-version: `"$currentSchema`""
            } else {
                # Add field after the last --- in frontmatter.
                # This regex depends on the "# Compound" heading existing
                # immediately after the closing --- in compound-gpid.local.md.
                $localConfig = $localConfig -replace '(---\s*\r?\n# Compound)', "cg-schema-version: `"$currentSchema`"`n---`n# Compound"
            }
            Set-Content -Path $cwdLocalConfig -Value $localConfig -NoNewline
            Write-Host "Schema version stamped: $currentSchema" -ForegroundColor DarkGray
        }
    }

    # --- Migration notice: project charter (compound-gpid.md) ---
    # Introduced in schema version 2026-03-25-project-charter.
    # Inform projects that do not yet have a charter. Do not create it
    # automatically -- the charter requires interactive user input via /cg-setup.
    $cwdCharter = Join-Path $cwdRoot "compound-gpid.md"
    if (-not (Test-Path $cwdCharter)) {
        Write-Host ""
        Write-Host "New feature: project charter." -ForegroundColor Cyan
        Write-Host "  Run /cg-setup in Copilot Chat to create 'compound-gpid.md' for shared project context." -ForegroundColor Cyan
        Write-Host "  The charter gives Copilot awareness of your project's goals, deliverables, and constraints." -ForegroundColor Cyan
    }

    # --- Migration warning: standalone .cg-docs/ in .gitignore ---
    # Projects configured before v0.1.1 (2026-03-23) may have .cg-docs/ as a
    # standalone line added by the pre-v0.1.1 version of Step A5 in
    # .github/prompts/cg-setup.prompt.md (that step was changed in v0.1.1 to
    # stop gitignoring .cg-docs/). The standalone line lives outside the CG
    # managed block, so the
    # remove-then-rewrite logic in link.ps1 does not touch it. Warn the user
    # so they can remove it manually.
    # Intentional: warn on every cg-update run until the user resolves it -- no
    # sentinel needed. A user who misses the first warning will see it again.
    $cwdGitignore = Join-Path $cwdRoot ".gitignore"
    if (Test-Path $cwdGitignore) {
        # -ErrorAction SilentlyContinue: this is a diagnostics-only path.
        # A permission error or race condition must never abort the update run.
        $giLines = Get-Content $cwdGitignore -ErrorAction SilentlyContinue
        # Match either separator (/ or \) -- git on Windows accepts both.
        # Leading/trailing whitespace is also matched: a padded entry like
        # '  .cg-docs/  ' would not be honoured by git, but we warn anyway
        # (harmless over-warning vs silently skipping).
        # Note: this regex detects what /cg-setup wrote as a standalone line --
        # independent of and complementary to link.ps1's block-rewrite pattern.
        $staleCgDocsLines = $giLines | Where-Object { $_ -match '(?i)^\s*\.cg-docs[/\\]\s*$' }
        if ($staleCgDocsLines) {
            Write-Host ""
            Write-Warning @"
Your .gitignore contains a standalone '.cg-docs/' entry from versions prior to
v0.1.1 (2026-03-23). .cg-docs/ should be committed -- it contains institutional
knowledge (brainstorms, plans, solutions) that must be shared with your team.

To fix:
  1. Remove the '.cg-docs/' line from your .gitignore
  2. Run: git rm -r --cached --ignore-unmatch .cg-docs/
  3. Run: git add .cg-docs/
  4. Commit the change
"@
        }
    }
}

# Apply the research migration for native-target-only projects that do not have
# a .github link. The linked-project block above handles the other case.
if (-not (Test-Path $cwdGithub)) {
    $cwdRoot = Get-Location
    $legacyResearchRoot = Join-Path $cwdRoot ".cg-docs\research"
    $researchMigrationScript = Join-Path $CompoundGpidDir "scripts\cg_migrate_research_layout.py"
    $legacyResearchItem = Get-Item -LiteralPath $legacyResearchRoot -Force -ErrorAction SilentlyContinue
    if ($legacyResearchItem -and (Test-Path $researchMigrationScript)) {
        $researchPyCmd = Resolve-PythonCommand
        if (-not $researchPyCmd) {
            throw "Python is required for c-research migration but was not found (checked: python3, python, py)."
        }
        Write-Host "  Migrating legacy CR research outputs to c-research/..." -ForegroundColor DarkGray
        & $researchPyCmd $researchMigrationScript --root $cwdRoot
        if ($LASTEXITCODE -ne 0) {
            throw "c-research structural migration failed with exit code $LASTEXITCODE"
        }
    } elseif ($legacyResearchItem) {
        throw "Research-layout migration helper not found at: $researchMigrationScript"
    }
}

# Remind users running from outside a linked project that per-project notices are skipped
if (-not $env:CG_INTERNAL_CALL -and -not (Test-Path $cwdGithub)) {
    Write-Host ""
    Write-Host "Tip: run cg-update from your project root to apply per-project migration notices." -ForegroundColor DarkGray
}

# --- Manifest-driven projection recovery/verification (consumer projects) ---
# A consumer project with a committed active manifest has a journaled,
# project-local projection. After the pull, recover any interrupted
# publication and verify ownership; do not rewrite the immutable selection.
$updateProjectRoot = (Get-Location).Path
$updateManagedDir = Join-Path $updateProjectRoot ".compound-gpid"
$updateIsSourceInstall = [System.IO.Path]::GetFullPath($updateProjectRoot).TrimEnd('\', '/') -ieq
    [System.IO.Path]::GetFullPath($CompoundGpidDir).TrimEnd('\', '/')
if (-not $env:CG_INTERNAL_CALL -and -not $updateIsSourceInstall -and
    (Test-Path -LiteralPath (Join-Path $updateManagedDir "active-manifest.json"))) {
    try {
        [void](Invoke-CgProjection -ProjectRoot $updateProjectRoot -SourceRoot $CompoundGpidDir -Mode sync)
        Write-Host "Project projection synced and verified in current project." -ForegroundColor DarkGray
    } catch {
        throw "Update is blocked by manifest projection failure: $_"
    }
}

# --- Version status display ---
# Show the current version state at the end of every successful update run.
Write-Host ""
if ($versionMode -eq "latest") {
    Write-Host "Current version: main (latest)" -ForegroundColor DarkGray
} else {
    $isDevPin = $versionMode -match '^v\d+\.\d+\.\d+\.\d+$'
    if ($isDevPin) { $pinLabel = "dev-pinned" } else { $pinLabel = "pinned" }
    Write-Host "Current version: $versionMode ($pinLabel)" -ForegroundColor DarkGray
    Write-Host "Run: cg-update latest   to unpin and track main." -ForegroundColor DarkGray
    if ($latestTag -and $latestTag -ne $versionMode) {
        Write-Host ""
        Write-Host "Newer release available: $latestTag" -ForegroundColor Yellow
        Write-Host "Run: cg-update $latestTag" -ForegroundColor Yellow
    }
}
Write-Host ""
} catch {
    $updateFailure = $_
    if ($pinnedCheckoutCommit) {
        Push-Location $CompoundGpidDir
        try {
            $currentCommit = (git rev-parse --verify HEAD)
            if ($LASTEXITCODE -ne 0 -or $currentCommit -ne $pinnedCheckoutCommit) {
                throw "HEAD changed after checkout. No restore attempted. Expected $pinnedCheckoutCommit; current HEAD: $currentCommit; pin: $VersionFile"
            }
            if ($pinnedOriginalBranch) {
                $branchCommit = (git rev-parse --verify $pinnedOriginalBranch)
                if ($LASTEXITCODE -ne 0 -or $branchCommit -ne $pinnedOriginalCommit) {
                    throw "Original branch changed; no restore attempted: $pinnedOriginalBranch"
                }
                $originalBranchName = $pinnedOriginalBranch.Substring("refs/heads/".Length)
                try { Invoke-CgUpdateGit -Arguments @("checkout", $originalBranchName) }
                catch { Write-Warning "Git reported a restore error: $_" }
            } else {
                try { Invoke-CgUpdateGit -Arguments @("checkout", "--detach", $pinnedOriginalCommit) }
                catch { Write-Warning "Git reported a restore error: $_" }
            }
            $restoredCommit = (git rev-parse --verify HEAD)
            if ($LASTEXITCODE -ne 0 -or $restoredCommit -ne $pinnedOriginalCommit) {
                throw "Could not restore the original commit; pin remains unchanged."
            }
            $restoredBranch = (git symbolic-ref --quiet HEAD)
            if ($LASTEXITCODE -notin @(0, 1) -or $restoredBranch -ne $pinnedOriginalBranch) {
                throw "Could not restore the original branch/detached state; pin remains unchanged."
            }
            if ($pinnedHadPin) {
                [IO.File]::WriteAllBytes($VersionFile, $pinnedOriginalPin)
            } elseif (Test-Path -LiteralPath $VersionFile) {
                Remove-Item -LiteralPath $VersionFile -Force
            }
            Write-Host "Restored original commit/branch and pin state." -ForegroundColor Yellow
        } catch {
            Write-Warning "Package restore stopped: $_"
        } finally {
            Pop-Location
        }
    }
    Write-Error "Update failed: $updateFailure" -ErrorAction Continue
    exit 1
}
