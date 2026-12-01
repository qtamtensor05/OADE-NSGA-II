# Run from the repository root on Windows x64.
$ErrorActionPreference = 'Stop'
$toolchain = (rustup which rustc)
if ($LASTEXITCODE) { throw 'Rust compiler unavailable' }
$sysroot = & $toolchain --print sysroot
$linker = Join-Path $sysroot 'lib/rustlib/x86_64-pc-windows-msvc/bin/rust-lld.exe'
New-Item -ItemType Directory -Force tmp | Out-Null
& $toolchain "$PSScriptRoot/sort.rs" --crate-type cdylib -O -C panic=abort -C "linker=$linker" -C link-arg=/noentry -C link-arg=/nodefaultlib -o tmp/pareto_exp.dll
exit $LASTEXITCODE
