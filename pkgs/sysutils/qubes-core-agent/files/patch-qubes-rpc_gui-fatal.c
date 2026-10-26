--- qubes-rpc/gui-fatal.c.orig	2026-10-20 17:33:10 UTC
+++ qubes-rpc/gui-fatal.c
@@ -8,6 +8,11 @@
 #include <unistd.h>
 #include <stdarg.h>
 
+#ifdef __FreeBSD__
+extern const char *__progname;
+#define program_invocation_short_name __progname
+#endif
+
 static void fix_display(void)
 {
     setenv("DISPLAY", ":0", 1);
