--- vm-systemd/qubes-early-vm-config.sh.orig	2026-10-20 18:36:35 UTC
+++ vm-systemd/qubes-early-vm-config.sh
@@ -12,14 +12,18 @@ if ! is_protected_file /etc/hostname ; then
 if ! is_protected_file /etc/hostname ; then
     name=$(qubesdb-read /name)
     if [ -n "$name" ]; then
-        hostname "$name"
+        if [ -f /usr/bin/hostname ] || [ -f /bin/hostname ]; then
+            hostname "$name"
+        else
+            echo "$name" > /etc/hostname
+        fi
         if [ -e /etc/debian_version ]; then
             ipv4_localhost_re="127\.0\.1\.1"
         else
             ipv4_localhost_re="127\.0\.0\.1"
         fi
-        sed -i "s/^\($ipv4_localhost_re\(\s.*\)*\s\).*$/\1${name}/" /etc/hosts
-        sed -i "s/^\(::1\(\s.*\)*\s\).*$/\1${name}/" /etc/hosts
+        sed -i -e "s/^\($ipv4_localhost_re\([[:space:]].*\)*[[:space:]]\).*$/\1${name}/" /etc/hosts
+        sed -i -e "s/^\(::1\([[:space:]].*\)*[[:space:]]\).*$/\1${name}/" /etc/hosts
     fi
 fi
 
