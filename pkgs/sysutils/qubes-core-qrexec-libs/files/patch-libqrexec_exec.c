--- libqrexec/exec.c.orig	2026-10-20 01:14:55 UTC
+++ libqrexec/exec.c
@@ -37,6 +37,10 @@
 #include "qrexec.h"
 #include "libqrexec-utils.h"
 
+#if !defined(euidaccess) && defined(__FreeBSD__)
+#define euidaccess eaccess
+#endif // !euidaccess && __FreeBSD__
+
 static do_exec_t *exec_func = NULL;
 void register_exec_func(do_exec_t *func) {
     if (exec_func != NULL)
