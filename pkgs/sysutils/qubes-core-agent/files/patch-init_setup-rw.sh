--- init/setup-rw.sh.orig	2026-10-20 17:47:58 UTC
+++ init/setup-rw.sh
@@ -1,17 +1,33 @@
 #!/bin/sh
+. /usr/lib/qubes/init/functions
 
-dev=/dev/xvdb
+dev=$1
 
-if mountpoint -q /rw ; then
+if $IS_FREEBSD; then
+    mount | cut -w -f3 | grep -q '^/rw$'
+else
+    mountpoint -q /rw
+fi
+
+if [ $? -eq 0 ]; then
     # This means /rw is mounted now.
     echo "Checking /rw" >&2
 
     echo "Private device size management: enlarging $dev" >&2
-    if content=$(resize2fs "$dev" 2>&1) ; then
-        echo "Private device size management: resize2fs of $dev succeeded" >&2
+    if $IS_FREEBSD; then
+        if content=$(growfs -y "$dev" 2>&1) ; then
+            echo "Private device size management: growfs of $dev succeeded" >&2
+        else
+            echo "Private device size management: growfs $dev failed:" >&2
+            echo "$content" >&2
+        fi
     else
-        echo "Private device size management: resize2fs $dev failed:" >&2
-        echo "$content" >&2
+        if content=$(resize2fs "$dev" 2>&1) ; then
+            echo "Private device size management: resize2fs of $dev succeeded" >&2
+        else
+            echo "Private device size management: resize2fs $dev failed:" >&2
+            echo "$content" >&2
+        fi
     fi
 
     if ! [ -d /rw/config ] ; then
