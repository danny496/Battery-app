[app]

title = Battery App
package.name = batteryapp
package.domain = org.oliom
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0

requirements = python3,kivy,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = BATTERY_STATS

android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.build_tools_version = 35.0.0

[buildozer]

log_level = 2
warn_on_root = 1
