--- tools/libs/vchan/init.c.orig	2026-10-15 14:20:18 UTC
+++ tools/libs/vchan/init.c
@@ -43,7 +43,9 @@
 #include <xenstore.h>
 #include <xen/xen.h>
 #include <xen/sys/evtchn.h>
+#ifndef __FreeBSD__
 #include <xen/sys/gntalloc.h>
+#endif // __FreeBSD__
 #include <xen/sys/gntdev.h>
 #include <libxenvchan.h>
 #include <xen-tools/common-macros.h>
