[app]

# App information
title = Multi Language Audio Transcriber
package.name = multilang_transcriber
package.domain = com.yourcompany

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf

version = 1.0.0

# Requirements
requirements = python3,kivy==2.3.0,openssl,requests,certifi,urllib3,chardet,idna,plyer

# Orientation
orientation = portrait

# Android specific
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,RECORD_AUDIO,READ_MEDIA_AUDIO
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True
android.arch = arm64-v8a

# Android build settings
android.release_artifact = aab
android.debug_artifact = apk

# Icons and splash (create these image files)
# icon.filename = %(source.dir)s/assets/icon.png
# presplash.filename = %(source.dir)s/assets/splash.png

# Presplash background
android.presplash_color = #0A0E1A

# Allow portrait mode
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
