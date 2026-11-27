--- gui-agent/vmside.c.orig	2026-10-27 02:29:48 UTC
+++ gui-agent/vmside.c
@@ -27,6 +27,7 @@
 #include <stdlib.h>
 #include <inttypes.h>
 #include <signal.h>
+#include <string.h>
 
 #include <unistd.h>
 #include <fcntl.h>
@@ -58,8 +59,13 @@
 #include "unistr.h"
 
 
+#ifndef __FreeBSD__
 #include <linux/input.h>
 #include <linux/uinput.h>
+#else
+#include <dev/evdev/input.h>
+#include <dev/evdev/uinput.h>
+#endif // __FreeBSD__
 #include <time.h>
 
 
