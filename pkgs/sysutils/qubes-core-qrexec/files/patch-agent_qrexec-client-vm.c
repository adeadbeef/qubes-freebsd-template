--- agent/qrexec-client-vm.c.orig	2026-10-20 00:27:58 UTC
+++ agent/qrexec-client-vm.c
@@ -61,7 +61,11 @@ static int connect_unix_socket(const char *path)
     remote.sun_family = AF_UNIX;
     strncpy(remote.sun_path, path,
             sizeof(remote.sun_path) - 1);
+#ifdef __FreeBSD__
+    len = SUN_LEN(&remote);
+#else
     len = strlen(remote.sun_path) + sizeof(remote.sun_family);
+#endif // __FreeBSD__
     if (connect(s, (struct sockaddr *) &remote, (socklen_t)len) == -1) {
         PERROR("connect");
         exit(1);
