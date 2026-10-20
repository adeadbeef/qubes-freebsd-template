--- qrexec-lib/unpack.c.orig	2026-10-20 04:01:01 UTC
+++ qrexec-lib/unpack.c
@@ -19,6 +19,15 @@
 #include "ioall.h"
 #include "crc32.h"
 
+#ifdef __FreeBSD__ /* Mimic syncfs() */
+static inline int syncfs(int fd)
+{
+    (void)fd;
+    sync();
+    return 0;
+}
+#endif // __FreeBSD__
+
 static char untrusted_namebuf[MAX_PATH_LENGTH];
 static unsigned long long bytes_limit = 0;
 static unsigned long long files_limit = 0;
