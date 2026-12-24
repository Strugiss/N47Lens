#!/bin/sh
# build_linux.sh — build portable Linux di N47Lens 0.3.0 (PyInstaller onedir + tar.gz).
# Uso: sh Packaging/build_linux.sh   dalla root del progetto, in un ambiente con pyinstaller.
set -eu
VERSIONE="0.3.0"
PROGETTO=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$PROGETTO"

# 1. Build PyInstaller onedir (stesso spec di Windows)
python3 -m PyInstaller --clean --noconfirm Packaging/N47Lens.spec

# 2. Cartella di stage col nome del bundle
BUNDLE="dist/N47Lens"
NOME="N47Lens-$VERSIONE-Linux-x86_64"
STAGE="dist/$NOME"
rm -rf "$STAGE"
mv "$BUNDLE" "$STAGE"

# 3. File leggibili in radice del bundle (oltre a _internal)
cp n47lens.example.toml "$STAGE/"
cp LICENSE "$STAGE/"
cp Packaging/LEGGIMI.txt "$STAGE/"

# 4. Script di avvio (bit di esecuzione nel tar)
cat > "$STAGE/n47lens.sh" <<'EOF'
#!/bin/sh
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$DIR/N47Lens" "$@"
EOF
chmod +x "$STAGE/n47lens.sh" "$STAGE/N47Lens"

# 5. tar.gz + SHA256 in Release/
mkdir -p Release
TAR="Release/$NOME.tar.gz"
rm -f "$TAR"
tar -C dist -czf "$TAR" "$NOME"
HASH=$(sha256sum "$TAR" | awk '{print $1}')
printf '%s  %s\n' "$HASH" "$NOME.tar.gz" > "$TAR.sha256"

echo "Bundle:    $PROGETTO/$STAGE"
echo "Artefatto: $PROGETTO/$TAR"
echo "Dimensione: $(wc -c < "$TAR") byte"
echo "SHA256:    $HASH"
