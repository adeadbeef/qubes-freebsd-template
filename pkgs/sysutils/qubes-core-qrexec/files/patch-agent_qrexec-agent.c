--- agent/qrexec-agent.c.orig	2023-07-21 03:17:11 UTC
+++ agent/qrexec-agent.c
@@ -46,6 +46,12 @@
 #include "libqrexec-utils.h"
 #include "qrexec-agent.h"
 
+#ifdef __FreeBSD__
+#include <libgen.h> // basename()
+
+extern char **environ;
+#endif
+
 struct connection_info {
     int pid; /* pid of child process handling the data */
     int fd;  /* socket to the process handling the data (wait for EOF here) */
@@ -355,7 +361,11 @@ static int my_sd_notify(int unset_environment, const c
         return -1;
     }
 
+#ifdef __FreeBSD__
+    if (connect(fd, (struct sockaddr *)&addr, SUN_LEN(&addr)) == -1) {
+#else
     if (connect(fd, &addr, sizeof(addr)) == -1) {
+#endif // __FreeBSD__
         PERROR("sd_notify connect");
         goto out;
     }
@@ -464,7 +474,11 @@ static int try_fork_server(int type, int connect_domai
         PERROR("socket");
         goto fail;
     }
+#ifdef __FreeBSD__
+    size_t len = SUN_LEN(&remote);
+#else
     size_t len = strlen(remote.sun_path) + sizeof(remote.sun_family);
+#endif // __FreeBSD__
     if (connect(s, (struct sockaddr *) &remote, (socklen_t)len) == -1) {
         if (errno != ECONNREFUSED && errno != ENOENT)
             PERROR("connect");
