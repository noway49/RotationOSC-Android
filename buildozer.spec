[app]
title = RotationOSC Remote
package.name = rotationosc
package.domain = org.noway
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.1
requirements = hostpython3==3.10.14,python3==3.10.14,kivy==2.3.0,python-osc
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE
android.archs = arm64-v8a
android.ndk = 25b
android.allow_backup = True
android.build_tools = 34.0.0

[buildozer]
log_level = 2
warn_on_root = 1
