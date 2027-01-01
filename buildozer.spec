[app]

title = Persian Reminder

package.name = persianreminder
package.domain = org.mohammad

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,ttf,json,wav,mp3

version = 1.0

requirements = python3,kivy,arabic-reshaper,python-bidi,jdatetime

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.archs = arm64-v8a

android.accept_sdk_license = True
android.skip_update = False

android.permissions = POST_NOTIFICATIONS,SCHEDULE_EXACT_ALARM,RECEIVE_BOOT_COMPLETED,VIBRATE,WAKE_LOCK

[buildozer]

log_level = 2
warn_on_root = 1
