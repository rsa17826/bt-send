#!/usr/bin/env bash
set -euo pipefail

rm -rf out
mkdir out

"$BUILD_TOOLS/aapt2" link -o out/base.apk -I "$ANDROID_JAR" --manifest AndroidManifest.xml
kotlinc MainActivity.kt -classpath "$ANDROID_JAR" -include-runtime -d out/app.jar
"$BUILD_TOOLS/d8" out/app.jar --lib "$ANDROID_JAR" --min-api 31 --output out
zip -j out/base.apk out/classes.dex
"$BUILD_TOOLS/zipalign" -f 4 out/base.apk out/aligned.apk

# signing key, created once
[[ -f key.jks ]] || keytool -genkeypair -keystore key.jks -alias app -keyalg RSA \
  -keysize 2048 -validity 10000 -storepass android -dname CN=me

"$BUILD_TOOLS/apksigner" sign --ks key.jks --ks-pass pass:android \
  --out app.apk out/aligned.apk
