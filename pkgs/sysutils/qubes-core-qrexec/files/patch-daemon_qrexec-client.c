--- daemon/qrexec-client.c.orig	2026-10-20 00:31:55 UTC
+++ daemon/qrexec-client.c
@@ -181,7 +181,11 @@ static int connect_unix_socket(const char *domname)
     remote.sun_family = AF_UNIX;
     snprintf(remote.sun_path, sizeof remote.sun_path,
              "%s/qrexec.%s", socket_dir, domname);
+#ifdef __FreeBSD__
+    len = SUN_LEN(&remote);
+#else
     len = strlen(remote.sun_path) + sizeof(remote.sun_family);
+#endif // __FreeBSD__
     if (connect(s, (struct sockaddr *) &remote, len) == -1) {
         PERROR("connect");
         exit(1);
