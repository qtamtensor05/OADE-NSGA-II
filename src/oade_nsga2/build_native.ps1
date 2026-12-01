# Run from the repository root on Windows x64.
$ErrorActionPreference = 'Stop'
$toolchain = (rustup which rustc)
if ($LASTEXITCODE) { throw 'Rust compiler unavailable' }
$sysroot = & $toolchain --print sysroot
$linker = Join-Path $sysroot 'lib/rustlib/x86_64-pc-windows-msvc/bin/rust-lld.exe'

& $toolchain "$PSScriptRoot/kernels.rs" --crate-type cdylib -O -C panic=abort -C "linker=$linker" -C link-arg=/noentry -C link-arg=/nodefaultlib -o "$PSScriptRoot/oade_v1.dll"
exit $LASTEXITCODE

