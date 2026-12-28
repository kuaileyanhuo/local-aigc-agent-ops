<#
.SYNOPSIS
    Link one local Windows junction per skill. Inspect with -DryRun.
    逐个联接技能，先用 -DryRun 查看计划。仅撤销目标完全匹配的联接。
.EXAMPLE
    ./link-skills.ps1 -SharedSkillsDir $shared -TargetSkillsDirs $targets -DryRun
.EXAMPLE
    ./link-skills.ps1 -SharedSkillsDir $shared -TargetSkillsDirs $targets -Unlink -DryRun
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][string]$SharedSkillsDir,
    [Parameter(Mandatory)][string[]]$TargetSkillsDirs,
    [switch]$Unlink,
    [switch]$DryRun
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'Windows junctions only. See BLUEPRINT for other platforms.' }

function Resolve-SkillRoot([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force
    if ($item.PSProvider.Name -ne 'FileSystem' -or !$item.PSIsContainer -or
        $item.FullName -notmatch '^[A-Za-z]:\\' -or $item.FullName.Length -le 3) {
        throw "Expected an existing local skills folder / 需要本机技能目录: $Path"
    }
    for ($dir = $item; $null -ne $dir; $dir = $dir.Parent) {
        if ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Root includes a link / 根路径含链接: $($dir.FullName)"
        }
    }
    return $item.FullName.TrimEnd('\')
}
function Test-SkillTarget($Item, [string]$Source) {
    if (!$Item.PSIsContainer -or !($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        $Item.LinkType -ne 'Junction') { return $false }
    $to = @($Item.Target)
    if ($to.Count -ne 1 -or $to[0] -notmatch '^[A-Za-z]:\\') { return $false }
    return [string]::Equals([IO.Path]::GetFullPath($to[0]).TrimEnd('\'), $Source,
        [StringComparison]::OrdinalIgnoreCase)
}

$sourceRoot = Resolve-SkillRoot $SharedSkillsDir
$targets = @($TargetSkillsDirs | ForEach-Object { Resolve-SkillRoot $_ } | Sort-Object -Unique)
foreach ($target in $targets) {
    if (($target + '\').StartsWith($sourceRoot + '\', [StringComparison]::OrdinalIgnoreCase) -or
        ($sourceRoot + '\').StartsWith($target + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "Overlapping roots / 根目录重叠: $target"
    }
}
$skills = @(Get-ChildItem -LiteralPath $sourceRoot -Directory | Where-Object {
    !($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
        (Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf)
})
if (!$skills.Count) { Write-Warning 'No regular skill folders found / 未找到技能目录' }
foreach ($root in $targets) {
    foreach ($skill in $skills) {
        $src = $skill.FullName
        $dst = Join-Path $root $skill.Name
        $existing = @(Get-ChildItem -LiteralPath $root -Force | Where-Object Name -EQ $skill.Name)
        if ($existing.Count -gt 1) { throw "Ambiguous path / 路径不唯一: $dst" }
        if ($existing.Count -and !(Test-SkillTarget $existing[0] $src)) {
            Write-Warning "[Conflict] Unrelated entry preserved / 保留同名项: $dst"
            continue
        }
        if ($Unlink) {
            if (!$existing.Count) { continue }
            $action = 'Unlink'
        } else {
            if ($existing.Count) { Write-Output "[Verified] $dst -> $src"; continue }
            $action = 'Link'
        }
        if ($DryRun) { Write-Output "[DryRun][$action] $dst -> $src"; continue }
        if (!$PSCmdlet.ShouldProcess("$dst -> $src", $action)) { continue }
        if ($Unlink) {
            if (!(Test-SkillTarget (Get-Item -LiteralPath $dst -Force) $src)) {
                throw "Junction changed / 联接已变动: $dst"
            }
            [IO.Directory]::Delete($dst, $false)
            if (Get-ChildItem -LiteralPath $root -Force | Where-Object Name -EQ $skill.Name) {
                throw "Cannot verify removal / 无法核实撤销结果: $dst"
            }
            Write-Output "[Unlinked] $dst"
        } else {
            New-Item -ItemType Junction -Path $dst -Target $src -ErrorAction Stop | Out-Null
            if (!(Test-SkillTarget (Get-Item -LiteralPath $dst -Force) $src)) {
                throw "Cannot verify link / 无法核实联接: $dst"
            }
            Write-Output "[Linked] $dst -> $src"
        }
    }
}
