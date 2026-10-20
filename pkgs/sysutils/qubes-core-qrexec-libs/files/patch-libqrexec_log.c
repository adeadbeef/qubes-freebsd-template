--- libqrexec/log.c.orig	2026-10-20 01:02:56 UTC
+++ libqrexec/log.c
@@ -60,8 +60,14 @@ static void qrexec_logv(__attribute__((unused)) int le
     fprintf(stderr, "%s[%d]: ", qrexec_program_name, getpid());
     fprintf(stderr, "%s:%d:%s: ", file, line, func);
     vfprintf(stderr, fmt, ap);
+#ifdef __FreeBSD__
+    (void)err;
+    if (errnoval >= 0 && strerror_r(errnoval, buf, buf_len) != 0)
+        fprintf(stderr, ": %s", buf);
+#else
     if (errnoval >= 0 && (err = strerror_r(errnoval, buf, buf_len)))
         fprintf(stderr, ": %s", err);
+#endif // __FreeBSD__
     fprintf(stderr, "\n");
     fflush(stderr);
     errno = _errno;
