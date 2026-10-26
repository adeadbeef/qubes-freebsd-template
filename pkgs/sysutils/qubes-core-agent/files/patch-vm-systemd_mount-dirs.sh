--- vm-systemd/mount-dirs.sh.orig	2026-10-20 18:34:30 UTC
+++ vm-systemd/mount-dirs.sh
@@ -6,13 +6,17 @@ set -e
 
 set -e
 
-/usr/lib/qubes/init/setup-rwdev.sh
+dev="$(rw_dev)"
+
+/usr/lib/qubes/init/setup-rwdev.sh "$dev"
 if [ -e /dev/xvdb ] ; then mount /rw ; fi
-/usr/lib/qubes/init/setup-rw.sh
+/usr/lib/qubes/init/setup-rw.sh "$dev"
 
 initialize_home "/rw/home" ifneeded
 echo "Mounting /rw/home onto /home" >&2
 mount /home
-echo "Mounting /rw/usrlocal onto /usr/local" >&2
-mount /usr/local
+if ! $IS_FREEBSD; then
+	echo "Mounting /rw/usrlocal onto /usr/local" >&2
+	mount /usr/local
+fi
 /usr/lib/qubes/init/bind-dirs.sh
