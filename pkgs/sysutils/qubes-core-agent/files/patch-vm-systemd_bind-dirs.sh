--- vm-systemd/bind-dirs.sh.orig	2026-10-20 18:31:14 UTC
+++ vm-systemd/bind-dirs.sh
@@ -39,7 +39,7 @@ init() {
 init() {
    [ -n "$rw_dest_dir" ] || rw_dest_dir="/rw/bind-dirs"
    [ -n "$symlink_level_max" ] || symlink_level_max="10"
-   mkdir --parents "$rw_dest_dir"
+   mkdir -p "$rw_dest_dir"
 }
 
 legacy() {
@@ -90,7 +90,7 @@ bind_dirs() {
       if [ -d "$fso_rw" ] || [ -f "$fso_rw" ]; then
          if [ ! -e "$fso_ro" ]; then
             ## Create empty file or directory if path exists in /rw to allow to bind mount none existing files/dirs.
-            test -d "$fso_rw" && mkdir --parents "$fso_ro"
+            test -d "$fso_rw" && mkdir -p "$fso_ro"
             test -f "$fso_rw" && touch "$fso_ro"
          fi
       else
@@ -106,7 +106,11 @@ bind_dirs() {
 
       # Bind the fso.
       echo "Bind mounting $fso_rw onto $fso_ro" >&2
-      mount --bind "$fso_rw" "$fso_ro"
+      if $IS_FREEBSD; then
+        mount -t nullfs "$fso_rw" "$fso_ro"
+      else
+        mount --bind "$fso_rw" "$fso_ro"
+      fi
    done
 }
 
