#!/bin/bash
# Prepara una máquina nueva (una sola vez por sesión). Tarda 2 a 4 minutos.
set -e
pip install -q --break-system-packages bpy==5.3.1 kokoro-onnx==0.6.1 soundfile scipy pillow 2>/dev/null || pip install -q bpy==5.3.1 kokoro-onnx==0.6.1 soundfile scipy pillow
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
[ -f /usr/share/fonts/opentype/inter/Inter-Bold.otf ] || apt-get install -y -qq fonts-inter
D=$(cd "$(dirname "$0")" && pwd)
if [ ! -f "$D/modelos/kokoro-v1.0.int8.onnx" ]; then
  mkdir -p "$D/modelos"
  curl -sL -o "$D/modelos/kokoro-v1.0.int8.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
  curl -sL -o "$D/modelos/voices-v1.0.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
fi
echo listo
