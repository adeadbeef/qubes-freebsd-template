--- agent/qrexec-fork-server.c.orig	2026-10-20 00:29:16 UTC
+++ agent/qrexec-fork-server.c
@@ -33,6 +33,10 @@
 #include "libqrexec-utils.h"
 #include "qrexec-agent.h"
 
+#ifdef __FreeBSD__
+#include <libgen.h> // basename()
+#endif // __FreeBSD__
+
 extern char **environ;
 const bool qrexec_is_fork_server = true;
 
