[app]

title = Battery App
package.name = batteryapp
package.domain = org.oliom
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

requirements = python3==3.12.10,hostpython3==3.12.10,kivy,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = BATTERY_STATS

android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.build_tools_version = 35.0.0
android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/28.2.13676358
android.skip_update = True

[buildozer]

log_level = 2
warn_on_root = 1
