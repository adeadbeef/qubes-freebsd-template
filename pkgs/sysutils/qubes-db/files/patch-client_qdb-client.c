--- client/qdb-client.c.orig	2026-10-16 20:22:41 UTC
+++ client/qdb-client.c
@@ -116,7 +116,11 @@ static int connect_to_daemon(struct qdb_handle *qh) {
         snprintf(remote.sun_path, sizeof(remote.sun_path), QDB_DAEMON_LOCAL_PATH);
     }
 
+#ifdef __FreeBSD__
+    len = SUN_LEN(&remote);
+#else
     len = strlen(remote.sun_path) + sizeof(remote.sun_family);
+#endif // __FreeBSD__
     if (connect(fd, (struct sockaddr *) &remote, len) == -1) {
         goto error;
     }
