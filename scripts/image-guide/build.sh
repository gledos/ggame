#!/bin/sh
set -eu
out=$(cd "$(dirname "$0")/../../docs/js/compare" && pwd)
cd "$(dirname "$0")/kernel"
target=wasm32-unknown-unknown
set --
flags=""
if ! ls "$(rustc --print target-libdir --target "$target")"/libcore-*.rlib >/dev/null 2>&1; then
    # Homebrew 的 Rust 自带源码，按本地工具链为 wasm 单独构建 core。
    export RUSTC_BOOTSTRAP=1
    set -- -Zbuild-std=core
    flags="-C linker=wasm-ld"
fi
for variant in scalar simd; do
    feature=-simd128
    if [ "$variant" = simd ]; then feature=+simd128; fi
    RUSTFLAGS="$flags -C link-arg=-zstack-size=65536 -C target-feature=$feature" cargo build --locked "$@" --target "$target" --release
    cp "target/$target/release/ggalign.wasm" "$out/$variant.wasm"
done
